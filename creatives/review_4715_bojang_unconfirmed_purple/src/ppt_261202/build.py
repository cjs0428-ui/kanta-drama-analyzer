import copy, io, sys
from pptx import Presentation
from pptx.oxml.ns import qn
from PIL import Image

W = '/tmp/claude-0/-home-user-kanta-drama-analyzer/841a2249-e19b-55c1-8188-ca8037a85c33/scratchpad/p4715new/'
DIS = '[하단 고지] 상기 내용은 메리츠화재의 의견이며, 계약체결에 따른 이익 또는 손실은 보험계약자 등에게 귀속됩니다.'

# small JPEG captures from the revised v2 video
CAP = {}
for t in ('1.8', '4.8', '8.5', '11.8', '14.2'):
    im = Image.open(W + f'f_{t}.png').convert('RGB').resize((540, 960), Image.LANCZOS)
    CAP[t] = W + f'cap_{t}.jpg'
    im.save(CAP[t], quality=82, optimize=True)
end = Image.open(W + 'f_17.0.png').convert('RGB')
end = end.crop((0, 0, 1080, int(1080 * 801 / 510))).resize((540, int(540 * 801 / 510)), Image.LANCZOS)
CAP['end'] = W + 'cap_end.jpg'
end.save(CAP['end'], quality=82, optimize=True)
SCENES = [('1.8', '4.8'), ('8.5', '11.8'), ('14.2', 'end')]


def set_blob(slide, pic, path):
    _, rId = slide.part.get_or_add_image_part(path)
    pic._element.blipFill.find(qn('a:blip')).set(qn('r:embed'), rId)


def append_lines(sh, lines):
    tb = sh.text_frame._txBody
    ps = tb.findall(qn('a:p'))
    proto = ps[-1]
    for ln in lines:
        np_ = copy.deepcopy(proto)
        rs = np_.findall(qn('a:r'))
        for r in rs[1:]:
            np_.remove(r)
        for br in np_.findall(qn('a:br')):
            np_.remove(br)
        if rs:
            rs[0].find(qn('a:t')).text = ln
        tb.append(np_)


def all_pics(shapes):
    for sh in shapes:
        if sh.shape_type == 6:
            yield from all_pics(sh.shapes)
        elif sh.shape_type == 13:
            yield sh


def compress(prs, max_px=1100, q=80, min_bytes=120_000):
    for slide in prs.slides:
        for pic in all_pics(slide.shapes):
            try:
                blob = pic.image.blob
            except Exception:
                continue
            if len(blob) < min_bytes:
                continue
            im = Image.open(io.BytesIO(blob))
            has_alpha = im.mode in ('RGBA', 'LA') or (im.mode == 'P' and 'transparency' in im.info)
            if has_alpha:
                im = im.convert('RGBA')
                if im.getextrema()[3][0] < 250:
                    im.thumbnail((max_px, max_px), Image.LANCZOS)
                    buf = io.BytesIO(); im.save(buf, 'PNG', optimize=True); ext = 'png'
                else:
                    im = im.convert('RGB'); has_alpha = False
            if not has_alpha:
                im = im.convert('RGB')
                im.thumbnail((max_px, max_px), Image.LANCZOS)
                buf = io.BytesIO(); im.save(buf, 'JPEG', quality=q, optimize=True); ext = 'jpg'
            if len(buf.getvalue()) >= len(blob):
                continue
            path = W + f'tmp_c.{ext}'
            open(path, 'wb').write(buf.getvalue())
            set_blob(slide, pic, path)


def drop_unused(prs):
    for part in [prs.part] + [s.part for s in prs.slides]:
        xml = part._element.xml if hasattr(part, '_element') else ''
        for rId, rel in list(part.rels.items()):
            if rel.is_external:
                continue
            if 'image' in rel.reltype and f'"{rId}"' not in xml:
                part.drop_rel(rId)


def build(src, out):
    p = Presentation(src)
    scene_slides = [s for s in p.slides if any(sh.has_text_frame and sh.text_frame.text.strip() == 'S#1' for sh in s.shapes)]
    start = list(p.slides).index(scene_slides[0])
    for k, (lt, rt) in enumerate(SCENES):
        s = p.slides[start + k]
        for sh in s.shapes:
            if sh.shape_type == 13:
                set_blob(s, sh, CAP[lt] if sh.left < 6000000 else CAP[rt])
            if sh.has_text_frame and sh.name.startswith('Google Shape;993') and 'Meritz' in sh.text_frame.text \
                    and '상기 내용은' not in sh.text_frame.text:
                append_lines(sh, [DIS])
    # 심의 원안 preview thumbnails (portrait video captures)
    for s in list(p.slides)[:start]:
        for pic in all_pics(s.shapes):
            try:
                w, h = pic.image.size
            except Exception:
                continue
            if (w, h) in ((482, 864),) or (h > w * 1.6 and pic.height > pic.width * 1.5 and 'Picture' not in pic.name and w < 700):
                set_blob(s, pic, CAP['1.8'])
    compress(p)
    drop_unused(p)
    for i, s in enumerate(p.slides):
        for sh in s.shapes:
            if sh.has_text_frame and '준법감시인 심의필 제OOOO' in sh.text_frame.text:
                print('LEFT 준법', i + 1)
    p.save(out)


if __name__ == '__main__':
    for src, out in [('A.pptx', 'out_tiktok.pptx'), ('B.pptx', 'out_meta.pptx'), ('C.pptx', 'out_google.pptx')]:
        build(W + src, W + out)
        print('saved', out)

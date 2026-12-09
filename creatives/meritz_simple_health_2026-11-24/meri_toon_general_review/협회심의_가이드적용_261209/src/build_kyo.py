"""메리웹툰(일반심사 가능) 심의안 → 협회심의 영상 양식(준법/협회 영역 구분) 적용
usage: python3 build_kyo.py <meta|tt> <template.pptx> <out.pptx>
"""
import sys, json, copy, io
from pptx import Presentation
from pptx.util import Inches, Pt, Emu
from pptx.dml.color import RGBColor
from pptx.opc.constants import RELATIONSHIP_TYPE as RT
from PIL import Image

D = '/tmp/claude-0/s/942863869570/scratchpad/kt/'
tag, TPL, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
SC = json.load(open(D + 'scenes.json'))[tag]
INK = RGBColor(0x22, 0x22, 0x22)


def find(s, name, nth=0):
    r = [sh for sh in s.shapes if sh.name == name]
    return r[nth]


def by_text(s, start):
    return [sh for sh in s.shapes if sh.has_text_frame and sh.text_frame.text.startswith(start)]


def set_text(sh, lines, size=None, color=None, bold=None):
    tf = sh.text_frame
    p0 = tf.paragraphs[0]
    r0 = p0.runs[0] if p0.runs else None
    rpr = copy.deepcopy(r0._r.get_or_add_rPr()) if r0 is not None else None
    ppr = copy.deepcopy(p0._p.pPr) if p0._p.pPr is not None else None
    for p in list(tf.paragraphs)[1:]:
        p._p.getparent().remove(p._p)
    for r in list(p0.runs):
        r._r.getparent().remove(r._r)
    if isinstance(lines, str):
        lines = lines.split('\n')
    for i, line in enumerate(lines):
        p = p0 if i == 0 else tf.add_paragraph()
        if i and ppr is not None:
            if p._p.pPr is not None:
                p._p.remove(p._p.pPr)
            p._p.insert(0, copy.deepcopy(ppr))
        r = p.add_run()
        r.text = line
        if rpr is not None:
            r._r.insert(0, copy.deepcopy(rpr))
            old = r._r.findall('{http://schemas.openxmlformats.org/drawingml/2006/main}rPr')
            for o in old[1:]:
                r._r.remove(o)
        if size: r.font.size = Pt(size)
        if color is not None: r.font.color.rgb = color
        if bold is not None: r.font.bold = bold


def set_pic(s, pic, path_or_bytes):
    data = open(path_or_bytes, 'rb').read() if isinstance(path_or_bytes, str) else path_or_bytes
    _, rid = s.part.get_or_add_image_part(io.BytesIO(data))
    pic._element.blipFill.blip.rEmbed = rid


def geom(sh, x, y, w, h):
    sh.left, sh.top, sh.width, sh.height = Inches(x), Inches(y), Inches(w), Inches(h)


def remove(sh):
    sh._element.getparent().remove(sh._element)


def dup_slide(p, src):
    new = p.slides.add_slide(src.slide_layout)
    for sh in list(new.shapes):
        remove(sh)
    for el in src.shapes._spTree.iterchildren():
        if el.tag.endswith('}nvGrpSpPr') or el.tag.endswith('}grpSpPr'):
            continue
        e = copy.deepcopy(el)
        for blip in e.iter('{http://schemas.openxmlformats.org/drawingml/2006/main}blip'):
            k = '{http://schemas.openxmlformats.org/officeDocument/2006/relationships}embed'
            old = blip.get(k)
            if old:
                blip.set(k, new.part.relate_to(src.part.related_part(old), RT.IMAGE))
        new.shapes._spTree.append(e)
    return new


def reorder(p, slides):
    lst = p.slides._sldIdLst
    ids = {int(el.get('id')): el for el in list(lst)}
    want = [s.slide_id for s in slides]
    for el in list(lst):
        lst.remove(el)
    for i in want:
        lst.append(ids[i])


def delete_slide(p, s):
    lst = p.slides._sldIdLst
    for el in list(lst):
        if int(el.get('id')) == s.slide_id:
            rid = el.get('{http://schemas.openxmlformats.org/officeDocument/2006/relationships}id')
            p.part.drop_rel(rid)
            lst.remove(el)


def letterbox_square(path):
    im = Image.open(path).convert('RGB')
    S = 1080
    bg = Image.new('RGB', (S, S), (0, 0, 0))
    w = round(S * im.width / im.height)
    bg.paste(im.resize((w, S), Image.LANCZOS), ((S - w) // 2, 0))
    b = io.BytesIO(); bg.save(b, 'JPEG', quality=90)
    return b.getvalue()


p = Presentation(TPL)
S = list(p.slides)

# 1 표지
s = S[0]
set_text(find(s, 'TextBox 6'), '올바른맞춤간편보험')
remove(find(s, 'Rectangle 8'))

# 5 기획의도 (기존 웹툰 심의안 내용 그대로)
src = Presentation('/tmp/claude-0/s/942863869570/scratchpad/toon/' +
                   ('심의안_메타_메리웹툰_v2_6컷_보험료확인.pptx' if tag == 'meta' else '심의안_틱톡_메리웹툰_보험료확인.pptx'))
SS = list(src.slides)
st = [sh for sh in SS[5].shapes if sh.has_table][0].table
tt = [sh for sh in S[4].shapes if sh.has_table][0].table
for r in range(1, 4):
    c = tt.cell(r, 1)
    set_text_cell = c.text_frame
    p0 = set_text_cell.paragraphs[0]
    run = p0.runs[0] if p0.runs else p0.add_run()
    for extra in p0.runs[1:]:
        extra._r.getparent().remove(extra._r)
    run.text = st.cell(r, 1).text
    run.font.color.rgb = INK

# 6 [심의원안1] 목업
s = S[5]
mock = {sh.name + str(round(sh.left / 914400, 2)): sh for sh in SS[4].shapes}
left_txt = [sh for sh in SS[4].shapes if sh.name.startswith('Google Shape;112') and sh.left / 914400 < 3][0].text_frame.text
right_txt = [sh for sh in SS[4].shapes if sh.name.startswith('Google Shape;112') and sh.left / 914400 > 7][0].text_frame.text
if tag == 'meta':
    set_text(find(s, 'TextBox 15'), '소재명: 간편건강 메리웹툰(일반심사 가능) (영상 1편 · 대표 사이즈 1080x1920 · 00초)')
    for sh in s.shapes:
        if sh.has_text_frame and sh.text_frame.text.startswith('[기본문구 입력]'):
            set_text(sh, left_txt, size=5.5)
            geom(sh, 0.47, 2.0, 2.62, 1.04)
        elif sh.has_text_frame and sh.text_frame.text.startswith('1)'):
            set_text(sh, ['1)'] + right_txt.split('\n'))
        elif sh.has_text_frame and sh.text_frame.text == '[제목 입력]':
            set_text(sh, '1분 간편 보험료 확인하기', size=7 if sh.left / 914400 < 3 else None)
    pic = find(s, '그림 5')
    set_pic(s, pic, letterbox_square(D + 'meta_1.jpg'))
else:
    set_text(find(s, 'TextBox 15'), '소재명: 간편건강 메리웹툰(일반심사 가능) (영상 1편 · 9:16 1080x1920 · 00초)')
    for sh in s.shapes:
        if not sh.has_text_frame: continue
        t = sh.text_frame.text
        if t.startswith('1)'):
            set_text(sh, ['1)'] + right_txt.split('\n'))
        elif t.startswith('[표시 이름 입력]'):
            set_text(sh, '메리츠화재')
        elif t == '[CTA 입력]' and sh.name.startswith('Google'):
            set_text(sh, '더 알아보기')
        elif sh.name in ('Rectangle 77', 'Rectangle 78'):
            remove(sh)  # 목업 이미지(틱톡 UI 노출 화면)에 광고 텍스트·CTA가 이미 노출되어 있어 겹침 방지
    set_pic(s, find(s, '그림 5'), D + 'tt_mock_Picture70.jpg')
    # 4 노출 지면 예시: 기존 웹툰 심의안의 틱톡 노출 예시 이미지 사용
    s4 = S[3]
    pc = find(s4, 'Picture 49')
    set_pic(s4, pc, D + 'tt_expo.jpg'); geom(pc, 0.43, 1.99, 12.16, 3.82)

# 장면 구성 페이지: 7장면(S#1~S#6 + S#7 엔드카드) → 4페이지
P1, P2, P3e = S[6], S[7], S[8]
P3 = dup_slide(p, P2)
pages = [P1, P2, P3, P3e]


def fill_col(s, x0, d, end=False):
    """x0: 0.35 or 6.85 column. Fill S# label, capture, three text blocks with re-laid heights."""
    col = [sh for sh in s.shapes if abs(sh.left / 914400 - x0) < 0.05 or abs(sh.left / 914400 - (x0 + 2.5)) < 0.05
           or abs(sh.left / 914400 - (x0 - 0.02)) < 0.05 or abs(sh.left / 914400 - (x0 + 0.7)) < 0.05
           or abs(sh.left / 914400 - (x0 + 0.1)) < 0.05]
    for sh in col:
        if sh.has_text_frame and sh.text_frame.text.startswith('S#'):
            set_text(sh, d['n'])
        if sh.shape_type == 13:
            set_pic(s, sh, D + d['img'])
    HN = ('[영상 내 텍스트]', '[영상 내 나레이션]', '[영상 내 모션 설명]')
    heads = {sh.text_frame.text: sh for sh in col if sh.has_text_frame and sh.text_frame.text in HN}
    bodies = [sh for sh in col if sh.has_text_frame and sh.text_frame.text.startswith('[') and sh.text_frame.text not in HN
              and abs(sh.left / 914400 - (x0 + 2.5)) < 0.05]
    bodies.sort(key=lambda b: b.top)
    hs = [heads['[영상 내 텍스트]'], heads['[영상 내 나레이션]'], heads['[영상 내 모션 설명]']]
    vals = [d.get('[영상 내 텍스트]', ''), d.get('[영상 내 나레이션]', ''), d.get('[영상 내 모션 설명]', '') or '(모션 설명 없음 · 엔드카드 고정 화면)']
    if end:
        hgt = [3.25, 0.32, 0.32]; sizes = [6.5, 9, 9]
    else:
        hgt = [1.62, 0.66, 0.78]; sizes = [9, 9, 9]
    x = x0 + 2.5
    y = 1.95
    for h, b, v, hh, sz in zip(hs, bodies, vals, hgt, sizes):
        geom(h, x, y, 3.6, 0.28)
        geom(b, x, y + 0.3, 3.6, hh)
        set_text(b, v, size=sz, color=INK)
        b.text_frame.word_wrap = True
        y += 0.3 + hh + 0.1


for k, pg in enumerate(pages):
    for sh in list(pg.shapes):
        if sh.has_text_frame and sh.text_frame.text.startswith('※ 장면 수에 맞게'):
            remove(sh)
    hdr = find(pg, '상단 박스')
    set_text(hdr, f'[심의원안1] 영상 장면 구성 ({k + 1}/4)')

fill_col(P1, 0.35, SC[0]); fill_col(P1, 6.85, SC[1])
fill_col(P2, 0.35, SC[2]); fill_col(P2, 6.85, SC[3])
fill_col(P3, 0.35, SC[4]); fill_col(P3, 6.85, SC[5])
# 마지막 페이지: 좌측 일반 장면 칼럼 삭제, 엔드카드 칼럼(S#7)을 왼쪽으로 이동
for sh in list(P3e.shapes):
    x = sh.left / 914400
    if sh.top / 914400 > 1.3 and x < 6.6:
        remove(sh)
for sh in list(P3e.shapes):
    x = sh.left / 914400
    if sh.top / 914400 > 1.3 and x >= 6.6:
        sh.left = sh.left - Inches(6.5)
fill_col(P3e, 0.35, SC[6], end=True)

# 증빙자료(소재 내 통계·수치 인용 없음) · 작성 가이드 페이지 삭제
ev, guide = S[9], S[10]
reorder(p, S[:6] + pages + [ev, guide])
delete_slide(p, guide)
delete_slide(p, ev)
p.save(OUT)
print('saved', OUT, len(p.slides))

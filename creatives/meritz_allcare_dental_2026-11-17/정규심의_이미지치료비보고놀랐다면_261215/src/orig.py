"""기존 심의안 디자인을 유지한 채 협회심의 기준(라벨·영역 표기·페이지 분리)만 반영하는 편집 헬퍼."""
import copy, io
from lxml import etree
from pptx import Presentation
from pptx.util import Inches, Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE, MSO_CONNECTOR
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.dml import MSO_LINE_DASH_STYLE
from pptx.oxml.ns import qn
from PIL import Image, ImageDraw, ImageFont

K = '/tmp/claude-0/-home-user-kanta-drama-analyzer/841a2249-e19b-55c1-8188-ca8037a85c33/scratchpad/kyo/'
FP = '/tmp/claude-0/-home-user-kanta-drama-analyzer/841a2249-e19b-55c1-8188-ca8037a85c33/scratchpad/bw/fontp/Pretendard-%s.otf'
BLUE = RGBColor(0x00, 0x70, 0xC0)
RED = RGBColor(0xFF, 0x00, 0x00)
DRED = RGBColor(0xC0, 0x00, 0x00)
GRAY = RGBColor(0x7F, 0x7F, 0x7F)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
BLACK = RGBColor(0, 0, 0)
FONT = '맑은 고딕'
KYO_PH = '손해보험협회 심의필 제OOOOOO호(2026.00.00~2027.00.00)'
TAG_EV = '[증빙 및 가이드]'


# ------------------------------------------------------------------ find / text

def shapes_all(shapes):
    for sh in shapes:
        yield sh
        if sh.shape_type == 6:
            yield from shapes_all(sh.shapes)


def find(slide, name=None, text=None, startswith=None, nth=0):
    hits = []
    for sh in slide.shapes:
        if name is not None and sh.name != name:
            continue
        if text is not None and not (sh.has_text_frame and sh.text_frame.text.strip() == text):
            continue
        if startswith is not None and not (sh.has_text_frame and sh.text_frame.text.strip().startswith(startswith)):
            continue
        hits.append(sh)
    return hits[nth] if len(hits) > nth else None


def set_text(sh, paras, size=None, color=None, bold=None):
    """Replace text keeping the first run's formatting. paras: str | list[str | list[(text, opts)]]"""
    tf = sh.text_frame
    txBody = tf._txBody
    ps = txBody.findall(qn('a:p'))
    proto_p = copy.deepcopy(ps[0])
    r0 = None
    for p in ps:
        r0 = p.find(qn('a:r'))
        if r0 is not None:
            break
    proto_r = copy.deepcopy(r0) if r0 is not None else None
    for p in ps:
        txBody.remove(p)
    if isinstance(paras, str):
        paras = paras.split('\n')
    for para in paras:
        np_ = copy.deepcopy(proto_p)
        for ch in list(np_):
            if ch.tag in (qn('a:r'), qn('a:br'), qn('a:fld')):
                np_.remove(ch)
        segs = para if isinstance(para, list) else [(para, {})]
        end = np_.find(qn('a:endParaRPr'))
        for t, o in segs:
            if proto_r is not None:
                r = copy.deepcopy(proto_r)
            else:
                r = etree.SubElement(np_, qn('a:r'))
                etree.SubElement(r, qn('a:rPr'), lang='ko-KR')
                etree.SubElement(r, qn('a:t'))
            r.find(qn('a:t')).text = t
            rPr = r.find(qn('a:rPr'))
            sz = o.get('size', size)
            if sz is not None:
                rPr.set('sz', str(int(sz * 100)))
            b = o.get('bold', bold)
            if b is not None:
                rPr.set('b', '1' if b else '0')
            col = o.get('color', color)
            if col is not None:
                for f in rPr.findall(qn('a:solidFill')):
                    rPr.remove(f)
                sf = etree.Element(qn('a:solidFill'))
                etree.SubElement(sf, qn('a:srgbClr'), val=str(col))
                rPr.insert(0, sf)
            if end is not None:
                end.addprevious(r)
            else:
                np_.append(r)
        txBody.append(np_)


def set_cell(cell, text, size=None, bold=None, color=None):
    tf = cell.text_frame
    p0 = tf.paragraphs[0]
    runs = p0.runs
    if runs:
        set_text_shape_like(cell, text, size, bold, color)
    else:
        r = p0.add_run(); r.text = text
        if size: r.font.size = Pt(size)
        if bold is not None: r.font.bold = bold
        if color is not None: r.font.color.rgb = color


def set_text_shape_like(cell, text, size, bold, color):
    class _S:  # adapter so set_text works on table cells
        pass
    s = _S(); s.text_frame = cell.text_frame
    set_text(s, text, size=size, bold=bold, color=color)


def remove(sh):
    el = sh._element
    el.getparent().remove(el)


def geom(sh, x=None, y=None, w=None, h=None):
    if x is not None: sh.left = Inches(x)
    if y is not None: sh.top = Inches(y)
    if w is not None: sh.width = Inches(w)
    if h is not None: sh.height = Inches(h)


def line_style(sh, col, w=3.0, dash=False):
    sh.line.color.rgb = col
    sh.line.width = Pt(w)
    if dash:
        sh.line.dash_style = MSO_LINE_DASH_STYLE.DASH


# ------------------------------------------------------------------ new shapes

def tb(slide, x, y, w, h, paras, size=11, color=BLACK, bold=False, align='left', anchor='top', fill=None, line=None,
       lw=1.0, dash=False, shape=MSO_SHAPE.RECTANGLE, margin=0.06):
    sh = slide.shapes.add_shape(shape, Inches(x), Inches(y), Inches(w), Inches(h))
    sh.shadow.inherit = False
    if fill is None:
        sh.fill.background()
    else:
        sh.fill.solid(); sh.fill.fore_color.rgb = fill
    if line is None:
        sh.line.fill.background()
    else:
        line_style(sh, line, lw, dash)
    tf = sh.text_frame; tf.word_wrap = True
    tf.margin_left = tf.margin_right = Inches(margin)
    tf.margin_top = tf.margin_bottom = Inches(0.03)
    tf.vertical_anchor = {'top': MSO_ANCHOR.TOP, 'middle': MSO_ANCHOR.MIDDLE, 'bottom': MSO_ANCHOR.BOTTOM}[anchor]
    if isinstance(paras, str):
        paras = paras.split('\n')
    for i, para in enumerate(paras):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = {'left': PP_ALIGN.LEFT, 'center': PP_ALIGN.CENTER, 'right': PP_ALIGN.RIGHT}[align]
        segs = para if isinstance(para, list) else [(para, {})]
        for t, o in segs:
            r = p.add_run(); r.text = t
            f = r.font; f.name = FONT; f.size = Pt(o.get('size', size)); f.bold = o.get('bold', bold)
            f.color.rgb = o.get('color', color)
            rPr = r._r.get_or_add_rPr()
            rPr.append(rPr.makeelement(qn('a:ea'), {'typeface': FONT}))
    return sh


def frame(slide, x, y, w, h, kind, pad=0.04, lw=None):
    sh = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(x - pad), Inches(y - pad), Inches(w + 2 * pad), Inches(h + 2 * pad))
    sh.fill.background(); sh.shadow.inherit = False
    if kind == 'jun':
        line_style(sh, BLUE, lw or 2.5, dash=True)
    elif kind == 'kyo':
        line_style(sh, RED, lw or 3.5)
    else:
        line_style(sh, GRAY, lw or 1.5, dash=True)
    return sh


def label(slide, x, y, w, kind, head, sub=None, h=None):
    col = {'jun': BLUE, 'kyo': RED, 'ref': GRAY}[kind]
    paras = [[(head, {'bold': True, 'size': 12, 'color': WHITE})]]
    if sub:
        paras.append([(sub, {'size': 9.5, 'color': WHITE})])
    return tb(slide, x, y, w, h or (0.62 if sub else 0.36), paras, fill=col, align='center', anchor='middle',
              shape=MSO_SHAPE.ROUNDED_RECTANGLE, margin=0.04)


def arrow(slide, x1, y1, x2, y2, kind):
    col = {'jun': BLUE, 'kyo': RED, 'ref': GRAY}[kind]
    c = slide.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, Inches(x1), Inches(y1), Inches(x2), Inches(y2))
    c.line.color.rgb = col; c.line.width = Pt(1.75)
    ln = c.line._get_or_add_ln()
    ln.append(ln.makeelement(qn('a:tailEnd'), {'type': 'triangle', 'w': 'med', 'len': 'med'}))
    return c


def legend(slide, x, y):
    tb(slide, x, y, 2.25, 0.3, [[('■ ', {'color': BLUE, 'size': 12}), ('준법심의 대상', {'bold': True, 'color': BLUE}),
                                ('  텍스트·CTA', {'size': 9, 'color': GRAY})]], size=11, anchor='middle')
    tb(slide, x + 2.25, y, 2.15, 0.3, [[('■ ', {'color': RED, 'size': 12}), ('협회심의 대상', {'bold': True, 'color': RED}),
                                     ('  이미지·영상', {'size': 9, 'color': GRAY})]], size=11, anchor='middle')


# ------------------------------------------------------------------ slides

def dup_slide(prs, src):
    new = prs.slides.add_slide(src.slide_layout)
    for shp in list(new.shapes):
        remove(shp)
    tree = new.shapes._spTree
    for el in src.shapes._spTree:
        if el.tag in (qn('p:sp'), qn('p:pic'), qn('p:grpSp'), qn('p:graphicFrame'), qn('p:cxnSp')):
            tree.append(copy.deepcopy(el))
    # background
    bg = src._element.cSld.find(qn('p:bg'))
    if bg is not None:
        new._element.cSld.insert(0, copy.deepcopy(bg))
    # remap relationships for embedded images / links
    for node in new._element.iter():
        for attr in (qn('r:embed'), qn('r:link'), qn('r:id')):
            rid = node.get(attr)
            if rid and rid in src.part.rels:
                rel = src.part.rels[rid]
                if rel.is_external:
                    nid = new.part.relate_to(rel.target_ref, rel.reltype, is_external=True)
                else:
                    nid = new.part.relate_to(rel.target_part, rel.reltype)
                node.set(attr, nid)
    return new


def slide_ids(prs):
    return list(prs.slides._sldIdLst)


def reorder(prs, order):
    """order: list of current slide objects in desired order (all slides must appear)."""
    lst = prs.slides._sldIdLst
    id_by_slide = {}
    for sid, s in zip(list(lst), prs.slides):
        id_by_slide[id(s)] = sid
    els = [id_by_slide[id(s)] for s in order]
    for e in list(lst):
        lst.remove(e)
    for e in els:
        lst.append(e)


def delete_slide(prs, slide):
    lst = prs.slides._sldIdLst
    for sid, s in zip(list(lst), prs.slides):
        if s is slide or s.slide_id == slide.slide_id:
            rid = sid.get(qn('r:id'))
            lst.remove(sid)
            prs.part.drop_rel(rid)
            renumber(prs)
            return


def set_blob(slide, pic, path):
    _, rId = slide.part.get_or_add_image_part(path)
    pic._element.blipFill.find(qn('a:blip')).set(qn('r:embed'), rId)


def table_rows(tbl_shape, n):
    """ensure table has n rows by cloning the last row / removing extra rows."""
    tbl = tbl_shape.table._tbl
    trs = tbl.findall(qn('a:tr'))
    while len(trs) < n:
        new = copy.deepcopy(trs[-1]); tbl.append(new); trs.append(new)
    while len(trs) > n:
        tbl.remove(trs[-1]); trs.pop()


def placeholder_img(path, w, h, lines, bg=(232, 232, 232), fg=(118, 118, 118)):
    im = Image.new('RGB', (w, h), bg)
    d = ImageDraw.Draw(im)
    d.rectangle([4, 4, w - 5, h - 5], outline=(170, 170, 170), width=4)
    fs = max(20, int(min(w, h) / 14))
    f = ImageFont.truetype(FP % 'Bold', fs)
    y = (h - len(lines) * fs * 1.5) / 2
    for ln in lines:
        x0, _, x1, _ = d.textbbox((0, 0), ln, font=f)
        d.text(((w - (x1 - x0)) / 2, y), ln, font=f, fill=fg)
        y += fs * 1.5
    im.save(path)
    return path


def compress(prs, max_px=1400, q=82, min_bytes=150_000):
    for slide in prs.slides:
        for pic in shapes_all(slide.shapes):
            if pic.shape_type != 13:
                continue
            try:
                blob = pic.image.blob
            except Exception:
                continue
            if len(blob) < min_bytes:
                continue
            im = Image.open(io.BytesIO(blob))
            if im.mode in ('RGBA', 'LA', 'P'):
                im = im.convert('RGBA')
                if im.getextrema()[3][0] < 250:
                    continue
            im = im.convert('RGB'); im.thumbnail((max_px, max_px), Image.LANCZOS)
            buf = io.BytesIO(); im.save(buf, 'JPEG', quality=q, optimize=True)
            if len(buf.getvalue()) >= len(blob):
                continue
            path = K + 'tmp_c.jpg'; open(path, 'wb').write(buf.getvalue())
            set_blob(slide, pic, path)
    for slide in prs.slides:
        xml = slide.part._element.xml
        for rId, rel in list(slide.part.rels.items()):
            if not rel.is_external and 'image' in rel.reltype and f'"{rId}"' not in xml:
                slide.part.drop_rel(rId)


def replace_in_shape(sh, old, new):
    hit = False
    if not getattr(sh, 'has_text_frame', True):
        return False
    for p in sh.text_frame.paragraphs:
        runs = p.runs
        full = ''.join(r.text for r in runs)
        if old in full:
            runs[0].text = full.replace(old, new)
            for r in runs[1:]:
                r.text = ''
            hit = True
    return hit


def replace_all(prs, mapping, slides=None):
    for i, s in enumerate(prs.slides):
        if slides is not None and i not in slides:
            continue
        for sh in shapes_all(s.shapes):
            for old, new in mapping:
                replace_in_shape(sh, old, new)
            if sh.has_table:
                for row in sh.table.rows:
                    for c in row.cells:
                        for old, new in mapping:
                            replace_in_shape(c, old, new)


def ph_pictures(prs, slides, lines_fn):
    """replace every picture on given slide indexes with a gray placeholder of the same aspect."""
    n = 0
    for i, s in enumerate(prs.slides):
        if i not in slides:
            continue
        for pic in list(shapes_all(s.shapes)):
            if pic.shape_type != 13:
                continue
            w, h = pic.width, pic.height
            r = w / h
            W = 1080 if r >= 1 else int(1080 * r)
            H = int(W / r)
            if r < 1:
                H = 1920 if r < 0.7 else 1080; W = int(H * r)
            path = K + f'ph_auto_{i}_{n}.png'; n += 1
            placeholder_img(path, max(W, 200), max(H, 200), lines_fn(i, pic, r))
            set_blob(s, pic, path)


def guide_slide(prs, base, keep_names, chip_name, title, rows, colw=(2.0, 10.6)):
    s = dup_slide(prs, base)
    for sh in list(s.shapes):
        if sh.name not in keep_names:
            remove(sh)
    c = find(s, chip_name)
    set_text(c, title); geom(c, w=5.2)
    gs = s.shapes.add_table(len(rows), 2, Inches(0.35), Inches(1.0), Inches(sum(colw)), Inches(0.5 * len(rows)))
    t = gs.table
    t.columns[0].width = Inches(colw[0]); t.columns[1].width = Inches(colw[1])
    for i, (a, b) in enumerate(rows):
        for j, val in enumerate((a, b)):
            cell = t.cell(i, j)
            cell.fill.solid()
            cell.fill.fore_color.rgb = RGBColor(0x40, 0x40, 0x40) if (i == 0 or j == 0) else WHITE
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
            cell.margin_left = cell.margin_right = Inches(0.1)
            tf = cell.text_frame; tf.word_wrap = True
            for k, ln in enumerate(val.split('\n')):
                p = tf.paragraphs[0] if k == 0 else tf.add_paragraph()
                if j == 0: p.alignment = PP_ALIGN.CENTER
                r = p.add_run(); r.text = ln
                r.font.size = Pt(11 if j == 0 or i == 0 else 10.5); r.font.name = FONT
                r.font.bold = (i == 0 or j == 0)
                r.font.color.rgb = WHITE if (i == 0 or j == 0) else BLACK
    return s


GUIDE_ROWS = [
    ('항목', '협회심의 파일 작성 기준 (2026.12~ 적용)'),
    ('접수 단위', '1개 파일 최대 10건 · 1페이지 = 1광고 (10건 초과 시 동일 준법 문서번호로 파일 분할)\n배너 10건씩 / 영상 1편 = 1광고 / 카카오·토스 텍스트 배너는 텍스트 조합 1개 = 1광고'),
    ('페이지 표기', '실제 심의 대상 광고: 상단에 [심의원안1], [심의원안2] … 표기\n매체 가이드 · 노출 지면 예시 · 조합 노출 예시 · 증빙자료: [증빙 및 가이드] 표기 (심의 대상 아님)'),
    ('영역 구분', '준법심의 대상(파란 점선) = 광고 문구 · 제목 · 설명 · CTA\n협회심의 대상(빨간 실선) = 이미지 · 영상'),
    ('심의필', '상품 소재 이미지 · 영상 내 협회 심의필 필수: ' + KYO_PH + '\n준법감시인 심의필 기재 시 반려 / 영상은 엔드카드에 기재'),
    ('사이즈', '대표 사이즈 1종만 정규심의 (여러 사이즈를 한 페이지에 나열 금지)\n단순 사이즈 vari는 정규심의 제외 → 변경심의로만 접수'),
    ('캐러셀·컬렉션', '이미지 1장 = 1페이지 (카드별 개별 페이지) · 조합/최종 노출 화면은 [증빙 및 가이드]\n빈 목업 등 불필요한 이미지는 삭제'),
]


def renumber(prs):
    from pptx.opc.packuri import PackURI
    for i, s in enumerate(prs.slides):
        s.part.partname = PackURI(f'/ppt/slides/slide{1000 + i}.xml')
    for i, s in enumerate(prs.slides):
        s.part.partname = PackURI(f'/ppt/slides/slide{i + 1}.xml')

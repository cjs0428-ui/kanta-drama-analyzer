"""협회심의 접수 양식 공통 빌더 (python-pptx, 16:9)."""
import io
from pptx import Presentation
from pptx.util import Inches, Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.dml import MSO_LINE_DASH_STYLE
from PIL import Image, ImageDraw, ImageFont

K = '/tmp/claude-0/-home-user-kanta-drama-analyzer/841a2249-e19b-55c1-8188-ca8037a85c33/scratchpad/kyo/'
FONT = '맑은 고딕'
FP = '/tmp/claude-0/-home-user-kanta-drama-analyzer/841a2249-e19b-55c1-8188-ca8037a85c33/scratchpad/bw/fontp/Pretendard-%s.otf'
LOGO = K + 'media/meta_s1_GoogleShape;96;p1.jpg'

NAVY = RGBColor(0x1B, 0x2A, 0x4A)
GRAY = RGBColor(0x6B, 0x72, 0x80)
LGRAY = RGBColor(0xF3, 0xF4, 0xF6)
MGRAY = RGBColor(0xD1, 0xD5, 0xDB)
DGRAY = RGBColor(0x37, 0x41, 0x51)
BLUE = RGBColor(0x1F, 0x6F, 0xEB)
LBLUE = RGBColor(0xE8, 0xF1, 0xFE)
RED = RGBColor(0xE5, 0x32, 0x2B)
LRED = RGBColor(0xFD, 0xEC, 0xEB)
ORANGE = RGBColor(0xF5, 0x9E, 0x0B)
LORANGE = RGBColor(0xFF, 0xF7, 0xE6)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
BLACK = RGBColor(0x11, 0x18, 0x27)

KYO_PH = '손해보험협회 심의필 제OOOOOO호(2026.00.00~2027.00.00)'

# ---------------------------------------------------------------- primitives

def new_prs():
    p = Presentation()
    p.slide_width, p.slide_height = Inches(13.333), Inches(7.5)
    return p


def blank(prs):
    return prs.slides.add_slide(prs.slide_layouts[6])


def box(s, x, y, w, h, fill=None, line=None, lw=1.0, dash=False, shape=MSO_SHAPE.RECTANGLE, radius=None):
    sh = s.shapes.add_shape(shape, Inches(x), Inches(y), Inches(w), Inches(h))
    if radius is not None and shape == MSO_SHAPE.ROUNDED_RECTANGLE:
        sh.adjustments[0] = radius
    if fill is None:
        sh.fill.background()
    else:
        sh.fill.solid(); sh.fill.fore_color.rgb = fill
    if line is None:
        sh.line.fill.background()
    else:
        sh.line.color.rgb = line; sh.line.width = Pt(lw)
        if dash:
            sh.line.dash_style = MSO_LINE_DASH_STYLE.DASH
    sh.shadow.inherit = False
    return sh


def text(s, x, y, w, h, runs, size=11, color=BLACK, bold=False, align='left', anchor='top', fill=None,
         line=None, lw=1.0, dash=False, shape=MSO_SHAPE.RECTANGLE, margin=0.06, lsp=None, radius=None):
    """runs: str | list of paragraphs; paragraph = str | list of (text, {opts})"""
    sh = box(s, x, y, w, h, fill, line, lw, dash, shape, radius)
    tf = sh.text_frame
    tf.word_wrap = True
    for m in ('margin_left', 'margin_right'):
        setattr(tf, m, Inches(margin))
    tf.margin_top = tf.margin_bottom = Inches(0.03)
    tf.vertical_anchor = {'top': MSO_ANCHOR.TOP, 'middle': MSO_ANCHOR.MIDDLE, 'bottom': MSO_ANCHOR.BOTTOM}[anchor]
    paras = runs if isinstance(runs, list) else [runs]
    for i, para in enumerate(paras):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = {'left': PP_ALIGN.LEFT, 'center': PP_ALIGN.CENTER, 'right': PP_ALIGN.RIGHT}[align]
        if lsp:
            p.line_spacing = lsp
        segs = para if isinstance(para, list) else [(para, {})]
        for t, o in segs:
            r = p.add_run(); r.text = t
            f = r.font; f.name = FONT; f.size = Pt(o.get('size', size)); f.bold = o.get('bold', bold)
            f.color.rgb = o.get('color', color)
            rPr = r._r.get_or_add_rPr()
            ea = rPr.makeelement('{http://schemas.openxmlformats.org/drawingml/2006/main}ea', {'typeface': FONT})
            rPr.append(ea)
    return sh


def pic(s, path, x, y, w=None, h=None, fit=None, border=None, bw=1.0):
    """fit=(w,h) box: contain image centered in box."""
    if fit:
        iw, ih = Image.open(path).size
        bwid, bh = fit
        sc = min(bwid / iw, bh / ih)
        w, h = iw * sc, ih * sc
        x, y = x + (bwid - w) / 2, y + (bh - h) / 2
    kw = {}
    if w: kw['width'] = Inches(w)
    if h: kw['height'] = Inches(h)
    p = s.shapes.add_picture(path, Inches(x), Inches(y), **kw)
    if border is not None:
        p.line.color.rgb = border; p.line.width = Pt(bw)
    return p, (Emu(p.left).inches, Emu(p.top).inches, Emu(p.width).inches, Emu(p.height).inches)


def table(s, x, y, w, rows, colw, rowh=0.32, size=10, head=True, head_fill=NAVY, first_col_fill=None, align0='center'):
    nr, nc = len(rows), len(rows[0])
    gs = s.shapes.add_table(nr, nc, Inches(x), Inches(y), Inches(w), Inches(rowh * nr))
    tb = gs.table
    tot = sum(colw)
    for j, cw in enumerate(colw):
        tb.columns[j].width = Inches(w * cw / tot)
    for i in range(nr):
        tb.rows[i].height = Inches(rowh)
        for j in range(nc):
            c = tb.cell(i, j)
            val = rows[i][j]
            c.margin_left = c.margin_right = Inches(0.07)
            c.margin_top = c.margin_bottom = Inches(0.03)
            c.vertical_anchor = MSO_ANCHOR.MIDDLE
            tf = c.text_frame; tf.word_wrap = True
            segs = val if isinstance(val, list) else [(val, {})]
            p = tf.paragraphs[0]
            for t, o in segs:
                r = p.add_run(); r.text = t
                r.font.name = FONT; r.font.size = Pt(o.get('size', size))
                r.font.bold = o.get('bold', head and i == 0)
                r.font.color.rgb = o.get('color', WHITE if (head and i == 0) else BLACK)
            if head and i == 0:
                c.fill.solid(); c.fill.fore_color.rgb = head_fill
                p.alignment = PP_ALIGN.CENTER
            else:
                c.fill.solid()
                if j == 0 and first_col_fill is not None:
                    c.fill.fore_color.rgb = first_col_fill
                    for r in p.runs: r.font.bold = True
                    p.alignment = {'center': PP_ALIGN.CENTER, 'left': PP_ALIGN.LEFT}[align0]
                else:
                    c.fill.fore_color.rgb = WHITE
    return gs


def placeholder_img(path, w, h, lines, bg=(229, 231, 235), fg=(107, 114, 128)):
    im = Image.new('RGB', (w, h), bg)
    d = ImageDraw.Draw(im)
    d.rectangle([6, 6, w - 7, h - 7], outline=(156, 163, 175), width=4)
    fs = max(22, int(min(w, h) / 16))
    f = ImageFont.truetype(FP % 'Bold', fs)
    tot = len(lines) * fs * 1.45
    y = (h - tot) / 2
    for ln in lines:
        x0, y0, x1, y1 = d.textbbox((0, 0), ln, font=f)
        d.text(((w - (x1 - x0)) / 2, y), ln, font=f, fill=fg)
        y += fs * 1.45
    im.save(path)
    return path


# ---------------------------------------------------------------- page chrome

TAGS = {
    'won': ('심의원안', NAVY),
    'ev': ('증빙 및 가이드', GRAY),
    'guide': ('작성 가이드 · 접수 시 삭제', ORANGE),
    'list': ('접수 소재 목록', NAVY),
}


def header(s, kind, title, media, n=None, sub=None, legend=False):
    label, col = TAGS[kind]
    if kind == 'won':
        label = f'심의원안{n}'
    tag = f'[{label}]'
    tw = {'won': 1.45, 'ev': 2.05, 'list': 1.95, 'guide': 3.2}[kind]
    box(s, 0, 0, 13.333, 0.08, fill=col)
    text(s, 0.35, 0.28, tw, 0.42, tag, size=14, bold=True, color=WHITE, fill=col, align='center', anchor='middle',
         shape=MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.18)
    text(s, 0.35 + tw + 0.15, 0.25, 7.6, 0.48, [[(title, {'bold': True, 'size': 18}),
                                                  ((f'   {sub}' if sub else ''), {'size': 11, 'color': GRAY})]],
         anchor='middle')
    pic(s, LOGO, 11.35, 0.3, w=1.6)
    text(s, 10.2, 0.56, 2.8, 0.26, f'{media} · 협회심의', size=9, color=GRAY, align='right')
    box(s, 0.35, 0.86, 12.63, 0.0, line=MGRAY, lw=0.75)
    if legend:
        legend_chips(s, 8.05, 0.97)


def legend_chips(s, x, y):
    box(s, x, y + 0.05, 0.22, 0.17, fill=LBLUE, line=BLUE, lw=1.5, dash=True)
    text(s, x + 0.27, y, 2.2, 0.28, [[('준법심의 영역', {'bold': True, 'color': BLUE}), ('  (협회 비대상)', {'color': GRAY, 'size': 9})]], size=10)
    box(s, x + 2.5, y + 0.05, 0.22, 0.17, fill=LRED, line=RED, lw=2)
    text(s, x + 2.77, y, 2.2, 0.28, [[('협회심의 영역', {'bold': True, 'color': RED}), ('  (심의 대상)', {'color': GRAY, 'size': 9})]], size=10)


def footer(s, page, note=None):
    if note:
        text(s, 0.35, 7.08, 11.5, 0.28, note, size=9, color=GRAY)
    text(s, 12.3, 7.08, 0.7, 0.28, str(page), size=9, color=GRAY, align='right')


def region_label(s, x, y, w, kind, label):
    col, lcol = (BLUE, LBLUE) if kind == 'jun' else (RED, LRED)
    head = '준법심의 영역' if kind == 'jun' else '협회심의 영역'
    return text(s, x, y, w, 0.5, [[(head, {'bold': True, 'size': 10.5, 'color': WHITE})], [(label, {'size': 8.5, 'color': WHITE})]],
                fill=col, align='center', anchor='middle', shape=MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.12, margin=0.03)


def connector(s, x1, y1, x2, y2, col):
    c = s.shapes.add_connector(1, Inches(x1), Inches(y1), Inches(x2), Inches(y2))
    c.line.color.rgb = col; c.line.width = Pt(1.25)
    return c


def frame(s, x, y, w, h, kind, pad=0.05):
    if kind == 'jun':
        return box(s, x - pad, y - pad, w + 2 * pad, h + 2 * pad, line=BLUE, lw=2, dash=True)
    return box(s, x - pad, y - pad, w + 2 * pad, h + 2 * pad, line=RED, lw=3)


def section_title(s, x, y, w, t, kind=None, sub=None):
    col = {'jun': BLUE, 'kyo': RED, None: NAVY}[kind]
    box(s, x, y + 0.05, 0.07, 0.25, fill=col)
    text(s, x + 0.12, y, w, 0.34, [[(t, {'bold': True, 'size': 12, 'color': col}), ((f'  {sub}' if sub else ''), {'size': 9, 'color': GRAY})]], anchor='middle')


# ---------------------------------------------------------------- common slides

def cover(prs, product, media, doc='', split='1 / 1', count='', approve='(  2026.    .    )', jun='', kyo=KYO_PH, note=None):
    s = blank(prs)
    box(s, 0, 0, 13.333, 0.08, fill=RED)
    pic(s, LOGO, 0.6, 0.55, w=2.0)
    text(s, 0.6, 1.5, 8, 0.5, '메리츠화재 온라인광고', size=20, color=DGRAY, bold=True)
    text(s, 0.6, 2.0, 9, 0.8, [[('협회심의 접수', {'size': 36, 'bold': True, 'color': BLACK}),
                                ('   ' + media, {'size': 22, 'bold': True, 'color': RED})]])
    text(s, 0.6, 2.85, 9, 0.45, product, size=16, bold=True, color=DGRAY)
    rows = [['구분', '내용'],
            ['준법 문서번호', doc],
            ['파일 분할', [(split, {}), ('   ※ 10건 초과 시 동일 문서번호로 파일 분할 (n / N)', {'size': 8.5, 'color': GRAY})]],
            ['접수 소재 수', [(count, {}), ('   ※ 1파일 최대 10건 · 1페이지 = 1광고', {'size': 8.5, 'color': GRAY})]],
            ['부서장 승인일', approve],
            ['준법감시인 심의필 번호', [(jun, {}), ('   ※ 소재 이미지 내 준법 심의필 기재 금지', {'size': 8.5, 'color': GRAY})]],
            ['협회 심의필 번호', [(kyo, {'bold': True, 'color': RED})]]]
    table(s, 0.6, 3.55, 8.6, rows, [2.2, 6.4], rowh=0.42, size=11, first_col_fill=LGRAY)
    # legend explainer
    text(s, 9.7, 3.55, 3.2, 0.36, '페이지 구분 표기', size=11, bold=True, color=NAVY)
    items = [('[심의원안N]', NAVY, '심의 대상 광고 (1페이지 = 1광고)'),
             ('[증빙 및 가이드]', GRAY, '매체가이드 · 노출예시 · 증빙 (심의 비대상)')]
    yy = 3.95
    for t, c, d in items:
        text(s, 9.7, yy, 1.55, 0.32, t, size=10, bold=True, color=WHITE, fill=c, align='center', anchor='middle',
             shape=MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.2)
        text(s, 9.7, yy + 0.34, 3.3, 0.3, d, size=9, color=DGRAY)
        yy += 0.75
    box(s, 9.7, yy + 0.05, 0.22, 0.17, fill=LBLUE, line=BLUE, lw=1.5, dash=True)
    text(s, 9.97, yy, 3.0, 0.28, [[('준법심의 영역', {'bold': True, 'color': BLUE}), (' 텍스트·제목·CTA', {'size': 9, 'color': GRAY})]], size=10)
    box(s, 9.7, yy + 0.42, 0.22, 0.17, fill=LRED, line=RED, lw=2)
    text(s, 9.97, yy + 0.37, 3.0, 0.28, [[('협회심의 영역', {'bold': True, 'color': RED}), (' 이미지·영상', {'size': 9, 'color': GRAY})]], size=10)
    if note:
        text(s, 0.6, 6.85, 12, 0.3, note, size=9, color=GRAY)
    return s


def guide_page(prs, media, page, extra):
    s = blank(prs)
    header(s, 'guide', '협회심의 파일 작성 기준', media, sub='이 페이지는 작성 참고용입니다. 접수 시 삭제해 주세요.')
    base = [
        ('접수 단위', ['1개 파일 최대 10건, 1페이지 = 1광고 (10건 초과 시 동일 준법 문서번호로 파일 분할)',
                     '배너 10건씩 / 영상 1편 = 1광고 / 카카오·토스 텍스트 배너는 텍스트 조합 1개 = 1광고']),
        ('페이지 표기', ['실제 심의 대상 광고: 상단에 [심의원안1], [심의원안2] … 순번 표기',
                       '매체 가이드·노출 지면 예시·조합 노출 예시·증빙자료: [증빙 및 가이드] 표기 (심의 비대상)']),
        ('영역 구분', ['준법심의 영역(파란 점선) = 광고 텍스트·제목·설명·CTA',
                     '협회심의 영역(빨간 실선) = 이미지·영상 (협회 심의 대상)']),
        ('심의필', [f'상품 소재 이미지·영상 내 협회 심의필 필수: {KYO_PH}',
                  '준법감시인 심의필 기재 시 반려 / 영상은 엔드카드에 기재']),
        ('사이즈', ['대표 사이즈 1종만 정규심의 (여러 사이즈를 한 페이지에 나열 금지)',
                  '단순 사이즈 vari는 정규심의 제외 → 변경심의로만 접수']),
        ('캐러셀·컬렉션', ['이미지 1장 = 1페이지 (카드별 개별 장표)',
                        '카드 조합·최종 노출 화면은 [증빙 및 가이드]로 표기, 심의 대상 아님']),
    ]
    y = 1.1
    for t, lines in base + extra:
        text(s, 0.5, y, 1.9, 0.62, t, size=11.5, bold=True, color=WHITE, fill=NAVY, align='center', anchor='middle')
        text(s, 2.45, y, 10.4, 0.62, [[('• ' + ln, {})] for ln in lines], size=10.5, fill=LGRAY, anchor='middle', margin=0.15)
        y += 0.7
    footer(s, page)
    return s


def list_page(prs, media, page, items, note=None):
    """items: (원안, 소재명, 유형, 영역, 대표사이즈, 페이지, 비고)"""
    s = blank(prs)
    header(s, 'list', '접수 소재 목록', media, sub=f'총 {sum(1 for i in items if i[0].startswith("심의원안"))}건 / 최대 10건')
    rows = [['No.', '구분', '소재명', '유형', '심의 영역', '대표 사이즈', '페이지', '비고']]
    for k, it in enumerate(items, 1):
        r = [str(k)] + list(it)
        area = it[3]
        r[4] = [(area, {'bold': True, 'color': RED if '협회' in area else BLUE})]
        rows.append(r)
    while len(rows) < 11:
        rows.append([str(len(rows)), '', '', '', '', '', '', ''])
    table(s, 0.5, 1.15, 12.33, rows, [0.5, 1.2, 3.2, 1.3, 1.3, 1.4, 0.8, 2.6], rowh=0.47, size=10)
    footer(s, page, note or '※ 1페이지 = 1광고 · 1파일 최대 10건 / [증빙 및 가이드] 페이지는 목록에서 제외')
    return s


def media_guide_page(prs, media, page, title, imgs, caption, url=None):
    s = blank(prs)
    header(s, 'ev', title, media, sub='심의 대상 아님')
    n = len(imgs)
    W, X0, Y0, H = 12.33, 0.5, 1.15, 5.1
    gap = 0.2
    if url:
        text(s, X0, Y0, W, 0.3, url, size=9, color=BLUE)
        Y0 += 0.35; H -= 0.35
    ws = []
    tot_ratio = 0
    for p_, lab in imgs:
        iw, ih = Image.open(p_).size; tot_ratio += iw / ih
    hh = min(H - 0.35, (W - gap * (n - 1)) / tot_ratio)
    x = X0 + (W - (hh * tot_ratio + gap * (n - 1))) / 2
    for p_, lab in imgs:
        iw, ih = Image.open(p_).size
        w = hh * iw / ih
        pic(s, p_, x, Y0, w=w, h=hh, border=MGRAY)
        if lab:
            text(s, x, Y0 + hh + 0.03, w, 0.3, lab, size=9.5, bold=True, color=DGRAY, align='center')
        x += w + gap
    text(s, X0, 6.55, W, 0.45, caption, size=10, color=DGRAY, fill=LGRAY, anchor='middle', margin=0.15)
    footer(s, page)
    return s


def intent_page(prs, media, page, rows):
    s = blank(prs)
    header(s, 'ev', '기획의도', media, sub='심의 대상 아님')
    table(s, 1.2, 1.5, 10.9, [['구분', '상세 내용']] + rows, [1.6, 9.3], rowh=0.9, size=11, first_col_fill=LORANGE)
    footer(s, page)
    return s


def evidence_page(prs, media, page, title, img, src_lines, target):
    s = blank(prs)
    header(s, 'ev', '증빙자료', media, sub=title)
    text(s, 0.5, 1.05, 12.3, 0.36, [[('증빙 대상  ', {'bold': True, 'color': NAVY}), (target, {})]], size=11, fill=LGRAY, anchor='middle', margin=0.15)
    if img:
        pic(s, img, 0.5, 1.6, fit=(7.4, 5.3), border=MGRAY)
    else:
        text(s, 0.5, 1.6, 7.4, 5.3, ['증빙 자료 캡처 삽입', '(출처 페이지 스크린샷 · 해당 문구 영역 표시)'], size=14, color=GRAY,
             fill=LGRAY, line=MGRAY, align='center', anchor='middle', dash=True)
    text(s, 8.15, 1.6, 4.65, 5.3, [[(ln, {})] for ln in src_lines], size=10.5, fill=NAVY, color=WHITE, margin=0.2, lsp=1.25)
    footer(s, page)
    return s


# ---------------------------------------------------------------- creative pages

def info_table(s, x, y, w, rows, rowh=0.36):
    return table(s, x, y, w, [['항목', '내용']] + rows, [1.35, w - 1.35], rowh=rowh, size=9.5, head_fill=RED, first_col_fill=LRED)


def jun_table(s, x, y, w, rows, rowh=0.36):
    return table(s, x, y, w, [['영역', '문구 (준법심의 확정 문구)']] + rows, [1.35, w - 1.35], rowh=rowh, size=9.5, head_fill=BLUE, first_col_fill=LBLUE)


def meta_mockup(s, x, y, w, img, body, title, cta, labels=True):
    """Meta feed mockup. returns bottom y."""
    iw, ih = Image.open(img).size
    imh = w * ih / iw
    box(s, x, y, w, 0.02, fill=None)
    card = box(s, x - 0.08, y - 0.08, w + 0.16, 0.1, fill=WHITE, line=MGRAY)  # resized later
    # profile row
    box(s, x, y, 0.32, 0.32, fill=RED, shape=MSO_SHAPE.OVAL)
    text(s, x + 0.38, y - 0.02, 2.5, 0.36, [[('메리츠화재', {'bold': True, 'size': 9})], [('광고 · ●', {'size': 7, 'color': GRAY})]], lsp=0.9)
    by = y + 0.42
    nlines = body.count('\n') + 1 + sum(len(l) // 34 for l in body.split('\n'))
    bh = 0.17 * nlines + 0.08
    text(s, x, by, w, bh, body, size=7.5, margin=0.02, lsp=1.0)
    frame(s, x, by, w, bh, 'jun')
    iy = by + bh + 0.1
    pic(s, img, x, iy, w=w, h=imh)
    frame(s, x, iy, w, imh, 'kyo', pad=0.03)
    ty = iy + imh + 0.06
    barh = 0.48
    box(s, x, ty, w, barh, fill=LGRAY)
    text(s, x + 0.08, ty + 0.03, w - 1.3, barh - 0.06, [[('MSTORE.MERITZFIRE.COM', {'size': 6, 'color': GRAY})], [(title, {'bold': True, 'size': 8.5})]], anchor='middle', margin=0.02, lsp=0.95)
    text(s, x + w - 1.1, ty + 0.1, 1.0, 0.28, cta, size=8, bold=True, fill=MGRAY, align='center', anchor='middle', shape=MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.2)
    frame(s, x, ty, w, barh, 'jun')
    bot = ty + barh + 0.08
    card.height = Inches(bot - (y - 0.08))
    # send card to back
    sp = card._element; sp.getparent().remove(sp); s.shapes._spTree.insert(2, sp)
    return dict(body=(by, bh), img=(iy, imh), bar=(ty, barh), bottom=bot)


def won_meta_image(prs, page, n, title, img, body, ttl, cta, info_rows, sub=None, note=None, media='메타'):
    s = blank(prs)
    header(s, 'won', title, media, n=n, sub=sub, legend=True)
    mx, mw = 2.15, 3.05
    g = meta_mockup(s, mx, 1.45, mw, img, body, ttl, cta)
    lx, lw_ = 0.3, 1.6
    for key, kind, lab in (('body', 'jun', '① 기본문구'), ('img', 'kyo', '심의 대상 이미지'), ('bar', 'jun', '② 제목 ③ 행동유도')):
        yy, hh = g[key]
        cy = yy + hh / 2
        region_label(s, lx, cy - 0.25, lw_, kind, lab)
        connector(s, lx + lw_, cy, mx - 0.07, cy, BLUE if kind == 'jun' else RED)
    rx, rw = 5.85, 7.0
    section_title(s, rx, 1.4, rw, '협회심의 영역', 'kyo', '심의 대상 이미지 정보')
    info_table(s, rx, 1.8, rw, info_rows)
    jy = 1.8 + 0.36 * (len(info_rows) + 1) + 0.3
    section_title(s, rx, jy, rw, '준법심의 영역', 'jun', '협회 비대상 · 노출 위치 참고')
    jun_table(s, rx, jy + 0.4, rw, [['① 기본문구', body.replace('\n', ' ')], ['② 제목', ttl], ['③ 행동유도', cta]], rowh=0.42)
    footer(s, page, note or '※ 텍스트 vari, 이미지 내 색상·배경 변경, 매체 가이드에 따른 사이즈 변경은 변경심의로 진행')
    return s


def won_image_only(prs, page, n, title, img, info_rows, media, sub=None, note=None, caption=None):
    """Image-only 협회 page (Google 반응형 / 캐러셀·컬렉션 카드)."""
    s = blank(prs)
    header(s, 'won', title, media, n=n, sub=sub, legend=True)
    bx, by, bw, bh = 0.6, 1.5, 6.4, 5.3
    _, (x, y, w, h) = pic(s, img, bx, by, fit=(bw, bh))
    frame(s, x, y, w, h, 'kyo', pad=0.05)
    region_label(s, x + w / 2 - 0.9, y - 0.05 - 0.25 - 0.02, 1.8, 'kyo', caption or '심의 대상 이미지') if False else None
    text(s, x, y - 0.42, w, 0.3, [[('협회심의 영역', {'bold': True, 'color': RED}), ('  ' + (caption or '심의 대상 이미지'), {'color': GRAY, 'size': 9.5})]], size=11)
    rx, rw = 7.45, 5.4
    section_title(s, rx, 1.4, rw, '협회심의 영역', 'kyo', '심의 대상 이미지 정보')
    info_table(s, rx, 1.8, rw, info_rows, rowh=0.42)
    footer(s, page, note or '※ 사이즈 vari·색상/배경 변경은 정규심의 제외 → 변경심의로 접수')
    return s


def won_text_jun(prs, page, n, title, media, groups, note=None, sub=None):
    """Google 반응형 텍스트 (준법심의 영역) page. groups: [(name, [lines])]"""
    s = blank(prs)
    header(s, 'won', title, media, n=n, sub=sub, legend=True)
    text(s, 0.5, 1.4, 12.33, 0.42, [[('준법심의 영역  ', {'bold': True, 'color': WHITE}),
                                     ('광고 제목 · 긴 광고 제목 · 설명은 준법심의 대상입니다. 협회심의 대상 이미지는 다음 페이지부터 이미지만 별도 장표로 구성', {'color': WHITE, 'size': 10})]],
         size=11.5, fill=BLUE, anchor='middle', margin=0.15)
    y = 2.0
    colx = [0.5, 6.75]
    # layout: group0 left, group1 right, group2 full bottom
    for gi, (name, lines) in enumerate(groups):
        if gi < 2:
            x, w = colx[gi], 6.08
            yy = y
        else:
            x, w = 0.5, 12.33
            yy = y + 0.4 + 0.3 * (max(len(groups[0][1]), len(groups[1][1])) + 1) + 0.2
        section_title(s, x, yy, w, name, 'jun')
        rows = [['NO.', '심의 문구']] + [[str(i), ln] for i, ln in enumerate(lines, 1)]
        table(s, x, yy + 0.38, w, rows, [0.5, w - 0.5], rowh=0.3, size=9.5, head_fill=BLUE)
    frame(s, 0.5, 1.95, 12.33, 4.95, 'jun', pad=0.0)
    footer(s, page, note or '※ 텍스트 조합은 준법심의 영역 / 이미지와의 조합 노출 화면은 [증빙 및 가이드] 참고')
    return s


def video_mockup(s, x, y, w, cap, brand, caption, cta, platform='tiktok'):
    h = w * 16 / 9
    box(s, x - 0.06, y - 0.06, w + 0.12, h + 0.12, fill=BLACK, shape=MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.05)
    pic(s, cap, x, y, w=w, h=h)
    frame(s, x, y, w, h, 'kyo', pad=0.02)
    # overlay text (준법)
    oy = y + h - 1.25
    ov = text(s, x + 0.08, oy, w - 0.5, 0.78, [[(brand, {'bold': True, 'size': 8.5, 'color': WHITE})],
                                                [(caption, {'size': 7, 'color': WHITE})],
                                                [('광고', {'size': 6.5, 'color': MGRAY})]], fill=RGBColor(0x30, 0x30, 0x30), margin=0.05, lsp=1.0)
    ov.fill.transparency = 0.3 if False else 0
    frame(s, x + 0.08, oy, w - 0.5, 0.78, 'jun', pad=0.02)
    ctab = text(s, x + 0.08, y + h - 0.4, w - 0.16, 0.3, cta, size=8.5, bold=True, color=WHITE,
                fill=RGBColor(0xFE, 0x2C, 0x55) if platform == 'tiktok' else BLUE, align='center', anchor='middle',
                shape=MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.15)
    frame(s, x + 0.08, y + h - 0.4, w - 0.16, 0.3, 'jun', pad=0.02)
    return dict(video=(y, h), text=(oy, 0.78), cta=(y + h - 0.4, 0.3))


def won_video(prs, page, n, title, media, cap, brand, caption, cta, info_rows, jun_rows, sub=None, note=None, platform='tiktok'):
    s = blank(prs)
    header(s, 'won', title, media, n=n, sub=sub or '영상 1편 = 1광고', legend=True)
    mx, mw = 2.3, 2.95
    g = video_mockup(s, mx, 1.35, mw, cap, brand, caption, cta, platform)
    lx, lw_ = 0.3, 1.7
    for key, kind, lab in (('video', 'kyo', '심의 대상 영상'), ('text', 'jun', '① 브랜드명·광고문구'), ('cta', 'jun', '② CTA 버튼')):
        yy, hh = g[key]
        cy = yy + (hh / 3 if key == 'video' else hh / 2)
        region_label(s, lx, cy - 0.25, lw_, kind, lab)
        connector(s, lx + lw_, cy, mx - 0.05, cy, BLUE if kind == 'jun' else RED)
    rx, rw = 5.85, 7.0
    section_title(s, rx, 1.4, rw, '협회심의 영역', 'kyo', '심의 대상 영상 정보')
    info_table(s, rx, 1.8, rw, info_rows)
    jy = 1.8 + 0.36 * (len(info_rows) + 1) + 0.3
    section_title(s, rx, jy, rw, '준법심의 영역', 'jun', '협회 비대상 · 노출 위치 참고')
    jun_table(s, rx, jy + 0.4, rw, jun_rows, rowh=0.42)
    footer(s, page, note or '※ 씬 구성은 다음 페이지 참고 (동일 심의원안) / 자막·나레이션 변경 시 변경심의')
    return s


def won_scenes(prs, page, n, media, scenes, part, total, sub=None):
    """scenes: list of (img, scene_no, 화면, 자막/나레이션, flag) up to 4 per page."""
    s = blank(prs)
    header(s, 'won', f'영상 씬 구성 ({part}/{total})', media, n=n, sub=sub or '동일 심의원안 · 협회심의 영역(영상)', legend=True)
    k = len(scenes)
    W = 12.33
    cw = (W - 0.25 * (k - 1)) / k if k else W
    cw = min(cw, 2.9)
    x0 = 0.5 + (W - (cw * k + 0.25 * (k - 1))) / 2
    for i, (img, sno, scr, nar, flag) in enumerate(scenes):
        x = x0 + i * (cw + 0.25)
        text(s, x, 1.4, cw, 0.32, sno, size=10.5, bold=True, color=WHITE, fill=NAVY, align='center', anchor='middle')
        ih = 3.1
        _, (px, py, pw, ph) = pic(s, img, x, 1.8, fit=(cw, ih))
        frame(s, px, py, pw, ph, 'kyo', pad=0.03)
        if flag:
            text(s, px + 0.05, py + ph - 0.38, pw - 0.1, 0.32, flag, size=8, bold=True, color=WHITE, fill=RED, align='center', anchor='middle',
                 shape=MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.2)
        text(s, x, 5.0, cw, 0.28, '화면', size=8.5, bold=True, color=DGRAY, fill=LGRAY, margin=0.08, anchor='middle')
        text(s, x, 5.28, cw, 0.62, scr, size=8.5, line=MGRAY, margin=0.08)
        text(s, x, 5.95, cw, 0.28, '자막 / 나레이션', size=8.5, bold=True, color=DGRAY, fill=LGRAY, margin=0.08, anchor='middle')
        text(s, x, 6.23, cw, 0.78, nar, size=8.5, line=MGRAY, margin=0.08)
    footer(s, page, '※ 영상 내 협회 심의필은 엔드카드에 기재 (최소 높이 1/40 이상) · 고지문구는 해당 주장과 동일 화면·유사 크기로 표기')
    return s


def compress(prs, max_px=1400, q=82):
    from pptx.oxml.ns import qn
    for slide in prs.slides:
        for sh in slide.shapes:
            if sh.shape_type != 13:
                continue
            blob = sh.image.blob
            if len(blob) < 150_000:
                continue
            im = Image.open(io.BytesIO(blob))
            if im.mode in ('RGBA', 'LA', 'P'):
                im = im.convert('RGBA')
                if im.getextrema()[3][0] < 250:
                    continue
            im = im.convert('RGB')
            im.thumbnail((max_px, max_px), Image.LANCZOS)
            buf = io.BytesIO(); im.save(buf, 'JPEG', quality=q, optimize=True)
            if len(buf.getvalue()) >= len(blob):
                continue
            path = K + 'tmp_c.jpg'; open(path, 'wb').write(buf.getvalue())
            _, rId = slide.part.get_or_add_image_part(path)
            sh._element.blipFill.find(qn('a:blip')).set(qn('r:embed'), rId)
    for slide in prs.slides:
        xml = slide.part._element.xml
        for rId, rel in list(slide.part.rels.items()):
            if not rel.is_external and 'image' in rel.reltype and f'"{rId}"' not in xml:
                slide.part.drop_rel(rId)

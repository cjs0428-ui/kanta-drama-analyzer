"""edited/<key>.png(최종) + plate/<key>.png(무문자 배경판) → ../이미지_261215/svg/*.svg  (레이어 분리 · 자체 포함)
레이어: background(배경판) / objects(로고·박스·버튼 등 투명 PNG) / headline(디자인 서체 글리프 투명 PNG + 숨김 라이브 텍스트)
        / text_layers(Pretendard 서브셋 내장 라이브 <text>: 상단카피·조건·특약·CTA·유의문구·심의필)
usage: python3 make_svg.py"""
import os, io, json, base64, numpy as np, cv2
from PIL import Image, ImageFont, ImageDraw
from fontTools import subset
from fontTools.ttLib import TTFont
H = os.path.dirname(os.path.abspath(__file__)); OUT = H + '/../이미지_261215/svg'; os.makedirs(OUT, exist_ok=True)
WF = {300: 'Light', 400: 'Regular', 500: 'Medium', 600: 'SemiBold', 700: 'Bold', 800: 'ExtraBold'}
FP = '/root/.fonts/Pretendard-%s.otf'
KYO = json.load(open(H + '/edited/kyo.json'))
CTA = '내 예상 보험료 확인하기 >'
NOTE1 = ['* 암진단비(유사암제외)특약 : 가입 91일 이후 보장, 1년 미만 50% 지급, 소액암은 1년 미만', '20% 지급',
         '* 뇌혈관질환진단비특약/허혈성심장질환진단비특약 : 1년 미만 50% 지급',
         '* 유사암 : 갑상선암, 기타피부암, 제자리암, 경계성종양 / 소액암 : 유방암, 자궁체부암,', '자궁경부암, 방광암, 전립선암']
NOTE2 = ['* 암진단비(유사암제외)특약 : 가입 91일 이후 보장, 1년 미만 50% 지급,', '소액암은 1년 미만 20% 지급',
         '* 뇌혈관질환진단비특약/허혈성심장질환진단비특약 : 1년 미만 50% 지급',
         '* 유사암 : 갑상선암, 기타피부암, 제자리암, 경계성종양 / 소액암 : 유방암,', '자궁체부암, 자궁경부암, 방광암, 전립선암']
LOGO = ('logo_meritz_올바른100세건강보험', 'meritz 메리츠화재 | 올바른 100세건강보험')
# 요소: ('obj', id, bbox) 래스터 오브젝트 / ('glyph', id, bbox, 숨김 라이브 텍스트) / ('text', id, bbox, 문자열) / ('box', id, bbox, 내부 문자열)
def P(dy, cta):
    return [('obj', LOGO[0], (25, 30 + dy, 650, 84 + dy)), ('text', 'text_top_보험료인상걱정', (164, 201 + dy, 910, 249 + dy), '보험료 인상 걱정된다면? 올해 가입하면'),
            ('box', 'pill_2056년까지인상없는', (198, 287 + dy, 882, 377 + dy), '2056년 까지 인상없는'),
            ('glyph', 'headline_비갱신형100세', (113, 417 + dy, 969, 545 + dy), '비갱신형 100세'),
            ('glyph', 'headline_건강보험', (291, 578 + dy, 790, 705 + dy), '건강보험'),
            ('text', 'text_condition_30년납100세만기', (185, 782 + dy, 894, 843 + dy), '(30년납, 100세 만기 가입 시)'), cta]
def G(dy, cta, notes, nb):
    return ([('obj', LOGO[0], (25, 30 + dy, 650, 84 + dy)), ('glyph', 'headline_실비는기본', (275, 150 + dy - (dy and 0), 804, 207 + dy), '실비는 기본! 그럼 건강보험은요?'),
             ('box', '특약box_암진단비_뇌혈관', (98, 235 + dy, 983, 300 + dy), '암진단비(유사암제외)특약 · 뇌혈관질환 진단비 특약'),
             ('box', '특약box_허혈성심장질환', (298, 311 + dy, 783, 375 + dy), '허혈성심장질환 진단비 특약'),
             ('glyph', 'headline_비갱신형100세', (201, 403 + dy, 881, 504 + dy), '비갱신형 100세'),
             ('glyph', 'headline_건강보험', (342, 522 + dy, 739, 622 + dy), '건강보험'), cta]
            + [('text', f'text_note_{i+1}', b, t) for i, (b, t) in enumerate(zip(nb, notes))])
D = lambda o: [('obj', LOGO[0], (25, 30 + o[0], 780, 90 + o[0])), ('glyph', 'bubble_너이거알았어', o[1], '너 이거 알았어? @@'),
               ('glyph', 'headline_실비말고세컨보험도_필요한이유', o[2], '실비 말고 세컨보험도 / 필요한 이유')]
SPEC = {
 'P1': ('보라_비갱신형100세_1080x1080', P(0, ('box', 'cta_bar_내예상보험료', (0, 952, 1080, 1080), CTA))),
 'P2': ('보라_비갱신형100세_1080x1920', P(270, ('box', 'cta_btn_내예상보험료', (40, 1222, 1040, 1354), CTA))),
 'G1': ('초록_비갱신형100세특약_1080x1080', G(0, ('box', 'cta_btn_내예상보험료', (119, 653, 944, 740), CTA), NOTE1,
        [(28, 769, 1010, 798), (28, 812, 140, 838), (28, 855, 822, 881), (28, 898, 949, 927), (27, 941, 346, 970)])),
 'G2': ('초록_비갱신형100세특약_1080x1920', G(288, ('box', 'cta_btn_내예상보험료', (40, 1037, 1040, 1143), CTA), NOTE2,
        [(25, 1226, 941, 1260), (25, 1270, 395, 1299), (25, 1312, 960, 1343), (25, 1356, 951, 1389), (24, 1399, 559, 1432)])),
 'D1': ('세컨보험_실비말고세컨보험도_1080x1080', D((0, (200, 330, 880, 425), (0, 425, 1080, 740)))),
 'D2': ('세컨보험_실비말고세컨보험도_1080x1920', D((270, (200, 560, 980, 705), (0, 705, 1080, 1090)))),
}
def png64(im):
    b = io.BytesIO(); im.save(b, 'PNG', optimize=True); return base64.b64encode(b.getvalue()).decode()
def extract(F, B, box, off, pad=0, hard=None):
    """F=aC+(1-a)B 분해: 박스 영역에서 a=clip((|F-B|-off)/40) · C=(F-(1-a)B)/a → 투명 PNG"""
    h, w = F.shape[:2]; x0, y0, x1, y1 = box; x0, y0, x1, y1 = max(0, x0 - pad), max(0, y0 - pad), min(w, x1 + pad), min(h, y1 + pad)
    f = F[y0:y1, x0:x1].astype(float); b = B[y0:y1, x0:x1].astype(float)
    a = np.clip((np.abs(f - b).max(2) - off) / 40., 0, 1)
    if hard is not None: a = np.maximum(a, hard[y0:y1, x0:x1])
    c = np.where(a[..., None] > 0, (f - (1 - a[..., None]) * b) / np.maximum(a[..., None], 1e-3), 0)
    rgba = np.dstack([np.clip(c, 0, 255), a * 255]).astype(np.uint8)
    return (x0, y0), Image.fromarray(rgba[..., [2, 1, 0, 3]], 'RGBA')
def fit_text(F, bb, s, colmask=None):
    """잉크 bbox에 맞게 굵기·크기 적합(렌더 차이 최소) → (weight, size, x, baseline, color)"""
    x0, y0, x1, y1 = bb; reg = F[y0:y1, x0:x1].astype(int)
    m = colmask[y0:y1, x0:x1] if colmask is not None else None
    col = np.median(reg[m], 0)[::-1] if m is not None and m.any() else np.array([255, 255, 255])
    best = None
    for wgt in (300, 400, 500, 600, 700, 800):
        ft0 = ImageFont.truetype(FP % WF[wgt], 100); b = ft0.getbbox(s, anchor='ls')
        sz = 100 * (x1 - x0) / (b[2] - b[0]); ft = ImageFont.truetype(FP % WF[wgt], sz); b = ft.getbbox(s, anchor='ls')
        bx, by = x0 - b[0], y1 - b[3] if not any(c in s for c in 'gjpqy') else y0 - b[1]
        by = y0 - b[1] if abs((b[3] - b[1]) - (y1 - y0)) > 3 else by
        im = Image.new('L', (x1 - x0 + 20, y1 - y0 + 20)); ImageDraw.Draw(im).text((bx - x0 + 10, by - y0 + 10), s, font=ft, fill=255, anchor='ls')
        r = np.asarray(im)[10:-10, 10:-10] > 127
        sc = (r ^ m).mean() if m is not None else 0
        if best is None or sc < best[0]: best = (sc, wgt, sz, bx, by)
    return best[1:] + ('#%02x%02x%02x' % tuple(int(v) for v in col),)
used = {w: set() for w in WF}; docs = {}
for k, (name, els) in SPEC.items():
    F = cv2.imread(f'{H}/edited/{k}.png'); B = cv2.imread(f'{H}/plate/{k}.png'); h, w = F.shape[:2]
    off = 20 if k[0] == 'D' else 0
    dist = np.abs(F.astype(int) - B).max(2)
    objs, glyphs, texts = [], [], []
    Fw = F.copy()  # 라이브 텍스트 자리 지운 작업본(박스 내부 글자 → 박스색)
    for e in els:
        typ, eid, bb = e[0], e[1], e[2]
        x0, y0, x1, y1 = bb
        if typ == 'box':
            reg = F[y0:y1, x0:x1].astype(int); inner = dist[y0:y1, x0:x1] > 25
            bc = np.median(reg[inner], 0)
            dd = np.abs(reg - bc).max(2)
            shape = cv2.erode(cv2.morphologyEx(cv2.copyMakeBorder(inner.astype(np.uint8), 30, 30, 30, 30, cv2.BORDER_CONSTANT, value=0), cv2.MORPH_CLOSE, np.ones((25, 25), np.uint8)), np.ones((9, 9), np.uint8))[30:-30, 30:-30] > 0
            tm = (dd > 60) & shape   # 박스 도형 내부(가장자리·둥근 모서리 제외)의 글자 픽셀
            ys, xs = np.nonzero(tm)
            tb = (x0 + xs.min(), y0 + ys.min(), x0 + xs.max() + 1, y0 + ys.max() + 1)
            full = np.zeros(F.shape[:2], bool); full[y0:y1, x0:x1] = tm
            texts.append((eid.split('_')[0] + '_text_' + '_'.join(eid.split('_')[1:]), e[3], fit_text(F, tb, e[3], full)))
            tmd = cv2.dilate(tm.astype(np.uint8), np.ones((5, 5), np.uint8)) > 0
            sub = Fw[y0:y1, x0:x1]; sub[tmd] = bc.astype(np.uint8)
            hard = np.zeros(F.shape[:2]); hard[y0:y1, x0:x1][tmd] = 1
            objs.append((eid, extract(Fw, B, bb, off, 2, hard)))
        elif typ == 'text':
            m = dist > 40
            texts.append((eid, e[3], fit_text(F, bb, e[3], m)))
        elif typ == 'obj':
            objs.append((eid, extract(F, B, bb, off, 2)))
        else:
            glyphs.append((eid, e[3], extract(F, B, bb, off, 40 if k[0] == 'P' else 4)))
    t = KYO[k]; texts.append(('text_심의필', t['text'], (t['weight'], t['size'], t['x'], t['y'], t['color'])))
    for _, s, (wg, *_r) in texts: used[wg] |= set(s)
    docs[k] = (name, w, h, B, objs, glyphs, texts)
css = ''
for wg, ch in used.items():
    if not ch: continue
    f = TTFont(FP % WF[wg]); o = subset.Options(); o.flavor = 'woff2'; sb = subset.Subsetter(o); sb.populate(text=''.join(ch)); sb.subset(f)
    b = io.BytesIO(); f.flavor = 'woff2'; f.save(b)
    css += f"@font-face{{font-family:'Pretendard';font-weight:{wg};src:url(data:font/woff2;base64,{base64.b64encode(b.getvalue()).decode()}) format('woff2')}}"
esc = lambda s: s.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')
for k, (name, w, h, B, objs, glyphs, texts) in docs.items():
    img = lambda i, xy, im: f'<image id="{i}" x="{xy[0]}" y="{xy[1]}" width="{im.width}" height="{im.height}" xlink:href="data:image/png;base64,{png64(im)}"/>'
    g_obj = ''.join(img(i, xy, im) for i, (xy, im) in objs)
    g_gl = ''.join(f'<g id="{i}">{img(i + "_glyphs", xy, im)}<text id="{i}_live" display="none" font-family="Pretendard" font-weight="800" font-size="60" x="{w//2}" y="{xy[1]+im.height//2}" text-anchor="middle">{esc(s)}</text></g>' for i, s, (xy, im) in glyphs)
    g_tx = ''.join(f'<text id="{i}" x="{x:.2f}" y="{y:.2f}" font-family="Pretendard, sans-serif" font-weight="{wg}" font-size="{sz:.2f}" fill="{c}" xml:space="preserve">{esc(s)}</text>' for i, s, (wg, sz, x, y, c) in texts)
    bg = Image.fromarray(cv2.cvtColor(B, cv2.COLOR_BGR2RGB))
    svg = (f'<svg width="{w}" height="{h}" viewBox="0 0 {w} {h}" xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink"><style>{css}</style>'
           f'<g id="background">{img("background_plate", (0, 0), bg)}</g><g id="objects">{g_obj}</g><g id="headline">{g_gl}</g><g id="text_layers">{g_tx}</g></svg>')
    open(f'{OUT}/{name}.svg', 'w').write(svg); print(name, len(svg) // 1024, 'KB', [t[0] for t in texts])

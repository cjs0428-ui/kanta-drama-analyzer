"""edited/ → 이미지_261215/svg/*.svg (레이어 분리 · 자체 포함)
layers: background(심의필 문구 제거 배경판, 래스터) / text_header_product(컬렉션 4장: 원 글리프 래스터 + 숨김 라이브 텍스트)
        / text_layers > text_심의필 (Pretendard Regular 서브셋 내장 라이브 텍스트)"""
import os, io, json, base64, numpy as np
from PIL import Image, ImageFont
from fontTools import subset
from fontTools.ttLib import TTFont
HERE = os.path.dirname(os.path.abspath(__file__)); E = HERE + '/edited'
OUT = os.path.join(HERE, '..', '이미지_261215', 'svg'); os.makedirs(OUT, exist_ok=True)
FONT = '/root/.fonts/Pretendard-Regular.otf'
NAMES = {'b05d2d1f98': '1_치료비보고놀랐다면1', 'b32b47a664': '2_치료비보고놀랐다면2', 'b3427b18df': '3_잇몸질환2000만명1_뉴스',
         '2c6020ef28': '4_잇몸질환2000만명2', '38ad9beadd': '5_컬렉션커버_웹툰', 'a8a52e7520': '6_컬렉션카드1_보철치료',
         '62ea633703': '7_컬렉션카드2_골라담는', 'bf97b19d3f': '8_컬렉션카드3_온가족'}
HDR_TXT = '올케어 꽉 채운 치아보험'
T = json.load(open(E + '/text.json'))
chars = set(''.join(''.join(v['lines']) for v in T.values()) + HDR_TXT)
opt = subset.Options(); opt.flavor = 'woff2'
f = TTFont(FONT); s = subset.Subsetter(opt); s.populate(text=''.join(chars)); s.subset(f)
b = io.BytesIO(); f.flavor = 'woff2'; f.save(b); FB64 = base64.b64encode(b.getvalue()).decode()
asc, desc = ImageFont.truetype(FONT, 20).getmetrics()
def png64(im):
    bb = io.BytesIO(); im.save(bb, 'PNG', optimize=True); return base64.b64encode(bb.getvalue()).decode()
for h, nm in NAMES.items():
    fin = Image.open(f'{E}/{h}.png').convert('RGB'); pl = np.asarray(Image.open(f'{E}/plate/{h}.png').convert('RGB')).copy()
    t = T[h]; parts = []
    hd = ''
    if 'header' in t:
        ox, ch0, ch1, y0, y1 = t['header']; x1 = ch1 + 104
        crop = fin.crop((ox - 2, y0, x1, y1))
        pl[y0:y1, ox - 2:x1] = np.median(pl[y0:y1, x1:x1 + 20].reshape(-1, 3), 0).astype(np.uint8)
        hd = (f'<g id="text_header_product"><image id="text_header_product_glyphs" x="{ox-2}" y="{y0}" width="{crop.width}" height="{crop.height}" '
              f'xlink:href="data:image/png;base64,{png64(crop)}"/>'
              f'<text id="text_header_product_live" display="none" x="{ox}" y="{y0 + 50 if y0 == 0 else y0 + 30}" font-family="Pretendard" font-size="27" '
              f'fill="#777">{HDR_TXT}</text></g>')
    col = '#%02x%02x%02x' % tuple(t['color'])
    tx = ''.join(f'<text x="{t["x"]}" y="{y + (asc - desc) / 2:.2f}" text-anchor="{t["anchor"]}" font-family="Pretendard, sans-serif" '
                 f'font-weight="400" font-size="20" fill="{col}" xml:space="preserve">{ln}</text>' for ln, y in zip(t['lines'], t['ys']))
    svg = (f'<svg width="1080" height="1080" viewBox="0 0 1080 1080" xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink">'
           f"<style>@font-face{{font-family:'Pretendard';font-weight:400;src:url(data:font/woff2;base64,{FB64}) format('woff2')}}</style>"
           f'<g id="background"><image x="0" y="0" width="1080" height="1080" xlink:href="data:image/png;base64,{png64(Image.fromarray(pl))}"/></g>'
           f'{hd}<g id="text_layers"><g id="text_심의필">{tx}</g></g></svg>')
    open(f'{OUT}/{nm}_1080x1080.svg', 'w').write(svg); print(nm, len(svg))

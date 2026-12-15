"""수정 이미지(../../이미지_261215/*.png) 의 '준법감시인 심의필 OOOOOO호 (…)' → '손해보험협회 심의필 제OOOOOO호(2026.00.00~2027.00.00)'
같은 위치(좌측 x·잉크 상단)·같은 크기·같은 색, 배경은 make_plate.py 무문자 배경판 픽셀로 채움(블러/모자이크 없음) → edited/<key>.png
usage: python3 make_plate.py && python3 make_edited.py"""
import cv2, numpy as np, os, json
from PIL import Image, ImageDraw, ImageFont
H = os.path.dirname(os.path.abspath(__file__)); I = H + '/../../이미지_261215/'
os.makedirs(H + '/edited', exist_ok=True)
KYO = '손해보험협회 심의필 제OOOOOO호(2026.00.00~2027.00.00)'
FONT = '/root/.fonts/Pretendard-Light.otf'
# key: (파일, 잉크 좌측 x, 잉크 상단 y, 기존문구 bbox(x0,y0,x1,y1), 폰트 px)
SPEC = {'P1': ('P1_sq', 26, 902, (20, 896, 690, 934), 27), 'G1': ('G1_sq', 26, 1025, (20, 1019, 690, 1057), 27),
        'P2': ('P2_tall', 26, 1172, (20, 1166, 690, 1204), 27), 'G2': ('G2_tall', 26, 1498, (20, 1492, 690, 1530), 27),
        'D1': ('D1_sq', 56, 1008, (48, 1000, 860, 1046), 33), 'D2': ('D2_tall', 56, 1278, (48, 1270, 860, 1316), 33)}
meta = {}
for k, (f, x, yt, (x0, y0, x1, y1), sz) in SPEC.items():
    o = cv2.imread(I + f + '.png'); pl = cv2.imread(f'{H}/plate/{k}.png')
    reg = o[y0:y1, x0:x1].astype(int); d = np.abs(reg - pl[y0:y1, x0:x1].astype(int)).sum(2)
    col = np.median(reg[d > np.percentile(d, 96)], 0)[::-1]          # 원 글자색 (RGB)
    o[y0:y1, x0:x1] = pl[y0:y1, x0:x1]
    im = Image.fromarray(cv2.cvtColor(o, cv2.COLOR_BGR2RGB)); dr = ImageDraw.Draw(im)
    ft = ImageFont.truetype(FONT, sz); bx = ft.getbbox(KYO, anchor='ls')
    base = yt - bx[1]; xx = x - bx[0]
    dr.text((xx, base), KYO, font=ft, fill=tuple(int(c) for c in col), anchor='ls')
    im.save(f'{H}/edited/{k}.png')
    meta[k] = dict(x=xx, y=base, size=sz, weight=300, color='#%02x%02x%02x' % tuple(int(c) for c in col), text=KYO)
    print(k, meta[k])
json.dump(meta, open(H + '/edited/kyo.json', 'w'), ensure_ascii=False, indent=1)

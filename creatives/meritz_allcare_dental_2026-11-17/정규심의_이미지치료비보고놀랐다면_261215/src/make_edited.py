"""원본 크리에이티브 이미지 래스터 수정 → src/edited/<md5[:10]>.png
1) 준법감시인 심의필 → 손해보험협회 심의필 제OOOOOO호(2026.00.00~2027.00.00) (8장)
2) 컬렉션 4장(심의안 5~8p) 상단 '올케어 치아보험' → '올케어 꽉 채운 치아보험' (1~4p 헤더 글리프 그대로 사용)
usage: python3 make_edited.py <원본 pptx>"""
import sys, os, hashlib, cv2, numpy as np
from pptx import Presentation
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = HERE + '/edited'
os.makedirs(OUT, exist_ok=True)
FONT = '/root/.fonts/Pretendard-Regular.otf'
L1, L2 = '손해보험협회 심의필 제OOOOOO호', '(2026.00.00~2027.00.00)'

imgs = {}
def walk(shs):
    for sh in shs:
        if sh.shape_type == 6: walk(sh.shapes)
        elif sh.shape_type == 13:
            b = sh.image.blob; imgs[hashlib.md5(b).hexdigest()[:10]] = b
for s in Presentation(sys.argv[1]).slides: walk(s.shapes)
def load(h): return cv2.imdecode(np.frombuffer(imgs[h], np.uint8), cv2.IMREAD_COLOR)

def erase(a, box, thr=45):
    x0, y0, x1, y1 = box
    bg = cv2.medianBlur(a, 25)
    d = np.abs(a.astype(int) - bg.astype(int)).sum(2)
    m = np.zeros(d.shape, np.uint8); m[y0:y1, x0:x1] = (d[y0:y1, x0:x1] > thr) * 255
    core = m > 0
    col = np.median(a[core & (d > np.percentile(d[core], 70))], 0)  # 원 글자색
    m = cv2.dilate(m, np.ones((5, 5), np.uint8))
    return cv2.inpaint(a, m, 4, cv2.INPAINT_TELEA), col

def draw(a, lines, col, size, anchor):
    im = Image.fromarray(cv2.cvtColor(a, cv2.COLOR_BGR2RGB)); d = ImageDraw.Draw(im)
    f = ImageFont.truetype(FONT, size); c = tuple(int(v) for v in col[::-1])
    for (x, y, t) in lines: d.text((x, y), t, font=f, fill=c, anchor=anchor)
    return cv2.cvtColor(np.asarray(im), cv2.COLOR_RGB2BGR)

TOP = ['b05d2d1f98', 'b32b47a664', 'b3427b18df', '2c6020ef28']   # 우상단 2줄 (우측정렬 x=1060)
BOT = {'38ad9beadd': 1047, 'a8a52e7520': 981, '62ea633703': 981, 'bf97b19d3f': 981}  # 하단 1줄 중앙 x=553
res = {}; plate = {}; TXT = {}   # plate: 심의필 문구만 지운 배경판 (SVG 레이어용)
for h in TOP:
    a, col = erase(load(h), (772, 18, 1072, 66))
    res[h] = draw(a, [(1061, 33, L1), (1061, 56, L2)], col, 20, 'rm'); plate[h] = (a, (772, 18, 1072, 66))
    TXT[h] = dict(anchor='end', x=1061, ys=[33, 56], lines=[L1, L2], color=[int(v) for v in col[::-1]])
for h, yc in BOT.items():
    a, col = erase(load(h), (150, yc - 14, 930, yc + 14))
    res[h] = draw(a, [(553, yc, L1 + L2)], col, 20, 'mm'); plate[h] = (a, (150, yc - 14, 930, yc + 14))
    TXT[h] = dict(anchor='middle', x=553, ys=[yc], lines=[L1 + L2], color=[int(v) for v in col[::-1]])

# 헤더: 2c6020ef28(파랑) 헤더의 '꽉 채운' 글리프 알파 추출 → 컬렉션 4장에 삽입, '치아보험' 우측 이동
blue = load('2c6020ef28').astype(float)
kx0, kx1, ky0, ky1 = 455, 557, 20, 62          # '꽉 채운' 영역 (올케어 시작 x=367)
patch = blue[ky0:ky1, kx0:kx1]
bgc = np.median(np.concatenate([blue[ky0:ky1, 452:455].reshape(-1, 3), blue[ky0:ky1, 557:559].reshape(-1, 3)]), 0)
tc = np.array([255., 255., 255.])
alpha = np.clip(((patch - bgc) @ (tc - bgc)) / ((tc - bgc) @ (tc - bgc)), 0, 1)
# 원 이미지 실측: '올케어' 시작 x, '치아보험' x범위, 헤더 행 범위
HDR = {'38ad9beadd': (372, 466, 576, 0, 70), 'a8a52e7520': (573, 667, 777, 100, 160),
       '62ea633703': (573, 667, 777, 100, 160), 'bf97b19d3f': (573, 667, 777, 100, 160)}
for h, (ox, ch0, ch1, y0, y1) in HDR.items():
    a = res[h]
    seg = a[y0:y1, ox:ch1 + 1]; m = seg.max(2) < 160
    rows = np.nonzero((a[y0:y1, ox:ox + 82].max(2) < 200).any(1))[0]
    dy, dx = (y0 + rows.min()) - 29, ox - 367        # 원 헤더(2c6020ef28): 올케어 x=367, 상단 y=29
    col = np.median(seg[m], 0).astype(float)          # 헤더 회색
    bgw = np.median(a[y0:y1, ch1 + 5:ch1 + 25].reshape(-1, 3), 0)
    chi = a[y0:y1, ch0 - 2:ch1 + 3].copy()
    a[y0:y1, ch0 - 2:ch1 + 3] = bgw                   # 기존 '치아보험' 제거(단색 흰 배경)
    nx = ch0 + 100                                    # 1~4p 헤더와 동일 간격 (치 x: 466→566)
    a[y0:y1, nx - 2:nx - 2 + chi.shape[1]] = chi
    py, px = ky0 + dy, kx0 + dx
    reg = a[py:py + alpha.shape[0], px:px + alpha.shape[1]].astype(float)
    reg = reg * (1 - alpha[..., None]) + col * alpha[..., None]
    a[py:py + alpha.shape[0], px:px + alpha.shape[1]] = np.clip(reg + .5, 0, 255).astype(np.uint8)
import json
os.makedirs(OUT + '/plate', exist_ok=True)
for h, a in res.items():
    cv2.imwrite(f'{OUT}/{h}.png', a)
    e, (x0, y0, x1, y1) = plate[h]; pl = a.copy(); pl[y0:y1, x0:x1] = e[y0:y1, x0:x1]
    cv2.imwrite(f'{OUT}/plate/{h}.png', pl); print(h)
for h in HDR: TXT[h]['header'] = HDR[h]
json.dump(TXT, open(OUT + '/text.json', 'w'), ensure_ascii=False, indent=1)

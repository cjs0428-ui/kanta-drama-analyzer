# 4783 v26 S#13: remove "지금 바로" (title line 1 + subtitle), frames 842-999
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
D = '/tmp/claude-0/s/942863869570/scratchpad/d83/'
L1 = np.load(D + 'L1full.npy'); L2 = np.load(D + 'L2full.npy')
Y0, Y1, X0, X1 = 400, 800, 120, 960
PX, PY = 537.0, 599.0          # pop-in scale pivot (title block centre)
E61 = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (61, 61)); E41 = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (41, 41))

def scaled(L, s):
    M = np.float32([[s, 0, PX * (1 - s)], [0, s, PY * (1 - s)]])
    return cv2.warpAffine(L, M, (1080, 1920), flags=cv2.INTER_NEAREST)

def masks(scales):
    H1 = np.zeros((1920, 1080), np.uint8); H2 = H1.copy(); L1u = H1.copy()
    for s in scales:
        l1 = scaled(L1, s); l2 = scaled(L2, s)
        h1 = cv2.dilate(l1, E61); h1[int(PY + (598 - PY) * s):] = 0; h1 = np.maximum(h1, l1)
        H1 |= h1; H2 |= cv2.dilate(l2, E41); L1u |= l1
    unk = ((H1 | H2)[Y0:Y1, X0:X1]).astype(bool)
    w = cv2.GaussianBlur(H1[Y0:Y1, X0:X1].astype(np.float32), (0, 0), 5)
    w = np.maximum(w, L1u[Y0:Y1, X0:X1].astype(np.float32))[..., None]
    return unk, w

MASKS = {'steady': masks([1.0])}
POP = {842: np.linspace(0.6, 1.0, 9), 843: np.linspace(0.85, 1.0, 7),
       844: [1.01, 1.03, 1.05], 845: [1.03, 1.05, 1.07], 846: [1.01, 1.03, 1.05], 847: [0.99, 1.01, 1.03]}
for k, v in POP.items(): MASKS[k] = masks(v)

def membrane(roi, unk):
    levels = []; r, k = roi.astype(np.float32), unk
    for _ in range(4):
        levels.append((r, k))
        r = cv2.resize(r, (r.shape[1] // 2, r.shape[0] // 2), interpolation=cv2.INTER_AREA)
        k = cv2.resize(k.astype(np.uint8), (k.shape[1] // 2, k.shape[0] // 2), interpolation=cv2.INTER_NEAREST).astype(bool)
    levels.append((r, k)); est = None
    for r, k in reversed(levels):
        v = r.copy()
        if est is None: v[k] = r[~k].mean(0)
        else: v[k] = cv2.resize(est, (r.shape[1], r.shape[0]), interpolation=cv2.INTER_LINEAR)[k]
        for _ in range(150):
            avg = 0.25 * (np.roll(v, 1, 0) + np.roll(v, -1, 0) + np.roll(v, 1, 1) + np.roll(v, -1, 1)); v[k] = avg[k]
        est = v
    return est

def title(fr, n):
    unk, w = MASKS.get(n, MASKS['steady'])
    roi = fr[Y0:Y1, X0:X1].astype(np.float32); u = membrane(roi, unk)
    out = fr.copy(); out[Y0:Y1, X0:X1] = np.clip(roi * (1 - w) + u * w, 0, 255).astype(np.uint8); return out

# ---- subtitle: old box x110-969 y1470-1567 -> new "내 보험료 확인해 보세요!" ----
OB = (1466, 1572, 106, 974)       # old box + 4px margin
F = ImageFont.truetype('/root/.fonts/Pretendard-ExtraBold.otf', 58)
parts = [('내 보험료', (244, 206, 71)), (' 확인해 보세요!', (251, 251, 251))]
tw = sum(F.getlength(t) for t, _ in parts); PAD = 30
bw = max(int(round(tw + 2 * PAD)), 614); bx0 = 540 - bw // 2; by0, by1 = 1470, 1568
sub = Image.new('RGB', (bw, by1 - by0), (0, 0, 0)); d = ImageDraw.Draw(sub)
asc = F.getbbox('내')[1]; x = (bw - tw) / 2
for t, c in parts: d.text((x, 1495 - by0 - asc), t, font=F, fill=c); x += F.getlength(t)
SUB = np.array(sub)

def subtitle(fr):
    y0, y1, x0, x1 = OB; out = fr.copy()
    L = fr[y0:y1, x0 - 6:x0].astype(np.float32).mean(1); R = fr[y0:y1, x1:x1 + 6].astype(np.float32).mean(1)
    t = np.linspace(0, 1, x1 - x0)[None, :, None]
    out[y0:y1, x0:x1] = np.clip(L[:, None] * (1 - t) + R[:, None] * t, 0, 255).astype(np.uint8)
    out[by0:by1, bx0:bx0 + bw] = SUB; return out

def fix(fr, n):
    fr = title(fr, n)
    if n >= 920: fr = subtitle(fr)
    return fr

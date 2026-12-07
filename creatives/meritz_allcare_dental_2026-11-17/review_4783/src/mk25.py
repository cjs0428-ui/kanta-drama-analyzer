import numpy as np, cv2, subprocess, sys
from PIL import Image, ImageDraw, ImageFont
W, H = 1080, 1920
D = '/tmp/claude-0/s/942863869570/scratchpad/v25/'
SRC = D + '../w/v24.mp4'
OUT = D + 'v25.mp4'
PREVIEW = len(sys.argv) > 1

# ---------- S#1 subtitle (frames 22-82) ----------
F = ImageFont.truetype('/root/.fonts/Pretendard-ExtraBold.otf', 58)
parts = [('저 영수증 보고 ', (251, 251, 251)), ('기절할 뻔했어요', (247, 208, 71)), ('!', (251, 251, 251))]
tw = sum(F.getlength(t) for t, _ in parts)
PAD = 30
bw = int(round(tw + 2 * PAD)); bw = max(bw, 614)
bx0 = 540 - bw // 2; by0, by1 = 1470, 1568
sub = Image.new('RGB', (bw, by1 - by0), (0, 0, 0)); d = ImageDraw.Draw(sub)
# match glyph top at y=1495 like original
asc = F.getbbox('저')[1]
x = (bw - tw) / 2
for t, c in parts:
    d.text((x, 1495 - by0 - asc), t, font=F, fill=c); x += F.getlength(t)
SUB1 = np.array(sub)
print('S1 box', bx0, bx0 + bw)

# ---------- S#12 ----------
seg = np.load(D + 'seg.npy', mmap_mode='r')   # v23 frames 770..850
def S(f): return np.ascontiguousarray(seg[f - 770]).astype(np.float32)
K781 = S(781); T842 = S(842)
_f = S(850).astype(int); _m = ((_f[..., 0] > 200) & (_f[..., 2] > 150) & (_f[..., 1] < 120)).astype(np.uint8); _m[:300] = 0; _m[1000:] = 0
_m = cv2.dilate(_m, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (41, 41)))
T842 = cv2.inpaint(T842.astype(np.uint8), _m * 255, 15, cv2.INPAINT_TELEA).astype(np.float32)
f800 = S(800).astype(int)
r, g, b = f800[..., 0], f800[..., 1], f800[..., 2]
fill = ((g > 150) & (g - b > 80) & (g - r > 20)).astype(np.uint8)
core = cv2.dilate(fill, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (19, 19)))
core = cv2.morphologyEx(core, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (15, 15)))
coreA = cv2.GaussianBlur(core.astype(np.float32), (0, 0), 2.0)[..., None]
halo = cv2.dilate(fill, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (81, 81)))
BOXES = {'a': (1470, 1568, 329, 751), 'b': (1470, 1568, 271, 808)}
boxmask = np.zeros((H, W), np.uint8)
for y0, y1, x0, x1 in BOXES.values(): boxmask[y0 - 4:y1 + 4, x0 - 4:x1 + 4] = 1
# clean desk plate from 836
D836 = S(836)
D_clean = cv2.inpaint(D836.astype(np.uint8), ((halo | boxmask) * 255).astype(np.uint8), 9, cv2.INPAINT_TELEA).astype(np.float32)
# estimation mask (exclude overlays)
M = np.ones((H, W), bool); M[380:700] = False; M[1440:1600] = False

def gray(x, s=0.25): return cv2.resize(cv2.cvtColor(x.astype(np.uint8), cv2.COLOR_RGB2GRAY), None, fx=s, fy=s).astype(np.float32)
gD = gray(D_clean); gm = cv2.resize(M.astype(np.uint8) * 255, None, fx=0.25, fy=0.25, interpolation=cv2.INTER_NEAREST)
A = {}
for t in range(790, 837, 2):
    Wm = np.eye(2, 3, dtype=np.float32)
    try:
        _, Wm = cv2.findTransformECC(gray(S(t)), gD, Wm, cv2.MOTION_AFFINE, (cv2.TERM_CRITERIA_EPS | cv2.TERM_CRITERIA_COUNT, 100, 1e-6), gm, 5)
    except cv2.error: continue
    A[t] = Wm  # maps frame_t coords -> D_clean coords (quarter scale)
ts = np.array(sorted(A)); P = np.array([A[t].ravel() for t in ts])
coef = np.polyfit(ts, P, 1)
def warpD(t):
    Wq = (coef[0] * t + coef[1]).reshape(2, 3).astype(np.float32).copy()
    Wq[:, 2] *= 4
    return cv2.warpAffine(D_clean, Wq, (W, H), flags=cv2.INTER_LINEAR | cv2.WARP_INVERSE_MAP, borderMode=cv2.BORDER_REFLECT)

NEWsrc = cv2.cvtColor(cv2.imread(D + 'gen/s12_cute.png'), cv2.COLOR_BGR2RGB)
NEWbase = cv2.resize(NEWsrc, (W, H), interpolation=cv2.INTER_LANCZOS4).astype(np.float32)
def NEW(t):
    s = 1.0 + 0.07 * (t - 782) / (841 - 782)
    cx, cy = 540, 1150
    Mz = np.float32([[s, 0, cx - s * cx], [0, s, cy - s * cy]])
    return cv2.warpAffine(NEWbase, Mz, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)

def ls(y, bases):
    Xm = np.stack([bb[M].ravel()[::7] for bb in bases], 1); ym = y[M].ravel()[::7]
    return np.linalg.lstsq(Xm, ym, rcond=None)[0]

def textpresent(fr, box):
    y0, y1, x0, x1 = box
    z = fr[y0 + 20:y1 - 20, x0 + 20:x1 - 20]
    return (z.min(2) > 200).sum() > 300

core = cv2.dilate(fill, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (15, 15)))
coreA = cv2.GaussianBlur(core.astype(np.float32), (0, 0), 1.5)[..., None]
haloF = cv2.GaussianBlur(halo.astype(np.float32), (0, 0), 12)[..., None]
GL = cv2.GaussianBlur(np.clip(S(800) - warpD(800), 0, None), (0, 0), 8) * haloF * (1 - coreA)
F800 = S(800)
gfill = fill.astype(bool)
g785 = S(785)[..., 1][gfill].mean(); g800 = F800[..., 1][gfill].mean()
_fr = S(841); _Dz = warpD(841); _c, _w = ls(_fr, [_Dz, T842])
TP = np.clip((_fr - _c * _Dz) / _w, 0, 255)
print('TP', _c, _w)

# ---- title matte from two backgrounds (desk@800 vs tooth@841) ----
_reg = cv2.dilate(fill, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (61, 61))).astype(bool)
_B800 = warpD(800)
_f842 = S(842).astype(np.uint8)
_B841 = cv2.inpaint(_f842, (_reg * 255).astype(np.uint8), 15, cv2.INPAINT_TELEA).astype(np.float32)
_B841 = 0.125 * warpD(841) + 0.875 * _B841
_f800 = S(800); _f841 = S(841)
_num = np.abs(_f800 - _f841).sum(2); _den = np.maximum(np.abs(_B800 - _B841).sum(2), 40)
TA = 1 - np.clip(_num / _den, 0, 1)
TA[fill.astype(bool)] = 1
TA[~_reg] = 0
TA = cv2.GaussianBlur(TA.astype(np.float32), (0, 0), 0.8)
TC = np.where(TA[..., None] > 0.05, (_f800 - (1 - TA[..., None]) * _B800) / np.maximum(TA[..., None], 0.05), 0)
TC = np.clip(TC, 0, 255)
TA3 = TA[..., None]
def s12(t):
    fr = S(t); N = NEW(t)
    if t <= 787:
        Dz = warpD(t)
        if t <= 785: k, c = ls(fr, [K781, Dz])
        else: k = 0.0; c = ls(fr, [Dz])[0]
        c = float(np.clip(c, 0, 1)); k = float(np.clip(k, 0, 1))
        out = k * K781 + c * N
    elif t >= 838:
        Dz = warpD(t); c, w = ls(fr, [Dz, T842]); c = float(np.clip(c, 0, 1)); w = float(np.clip(w, 0, 1))
        out = c * N + w * TP
    else:
        c = 1.0; out = N.copy()
    # title layer
    if t >= 786:
        if t >= 788:
            a = 1.0; out = out * (1 - TA3) + TC * TA3
        else:
            a = float(np.clip((fr[..., 1][gfill].mean() - g785) / (g800 - g785), 0, 1))
            out = out * (1 - a * TA3) + TC * (a * TA3)
    if 787 <= t <= 841:
        y0, y1, x0, x1 = BOXES['a'] if t <= 809 else BOXES['b']
        out[y0:y1, x0:x1] = fr[y0:y1, x0:x1]
    return np.clip(out, 0, 255).astype(np.uint8), c

if PREVIEW:
    sel = [int(v) for v in sys.argv[1:]]
    ims = []
    for t in sel:
        o, c = s12(t); print(t, round(c, 3))
        im = cv2.cvtColor(cv2.resize(o, (360, 640)), cv2.COLOR_RGB2BGR); cv2.putText(im, str(t), (5, 25), 0, 0.8, (0, 0, 255), 2); ims.append(im)
    cv2.imwrite(D + 'prev.png', np.hstack(ims)); sys.exit()

dec = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', SRC, '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE)
enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', '30', '-i', '-',
                        '-i', D + '../sep/patched.wav', '-map', '0:v', '-map', '1:a', '-c:v', 'libx264', '-crf', '16', '-preset', 'medium', '-pix_fmt', 'yuv420p',
                        '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', OUT], stdin=subprocess.PIPE)
n = 0
while True:
    buf = dec.stdout.read(W * H * 3)
    if len(buf) < W * H * 3: break
    fr = np.frombuffer(buf, np.uint8).reshape(H, W, 3).copy()
    if 22 <= n <= 82:
        fr[by0:by1, bx0:bx0 + bw] = SUB1
    if 782 <= n <= 841:
        fr, _ = s12(n)
    enc.stdin.write(fr.tobytes()); n += 1
enc.stdin.close(); enc.wait(); print('frames', n)

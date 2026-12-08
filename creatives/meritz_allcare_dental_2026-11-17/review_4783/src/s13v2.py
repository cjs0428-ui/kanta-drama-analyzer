# 4783 v26 S#13: rebuild title as one line "내 보험료 확인!" (original line-2 artwork, recentred)
# on a text-free plate from Kling 3.0 Omni Edit; subtitle -> "내 보험료 확인해 보세요!"
import numpy as np, cv2, sys
sys.path.insert(0, '/tmp/claude-0/s/942863869570/scratchpad/d83')
import plate as P, s13fix as S
D = '/tmp/claude-0/s/942863869570/scratchpad/d83/'
PL, FPS = P.load_plate(D + 'kling_edit.mp4')
L1 = np.load(D + 'L1full.npy'); L2 = np.load(D + 'L2full.npy'); TXT = L1 | L2
# ---- title artwork RGBA (crop y560-790, x110-970 of the original frame) ----
CY0, CX0 = 560, 110
med = np.load(D + 'l2_med.npy'); core = np.load(D + 'cc_105_9.npy').astype(np.float32)
prof = np.load(D + 'glow_prof.npy'); cols = np.load(D + 'glow_cols.npy')
M = 40
h, w = core.shape
core_p = np.pad(core, M); med_p = np.pad(med, ((M, M), (M, M), (0, 0)))
dist = cv2.distanceTransform((1 - core_p).astype(np.uint8), cv2.DIST_L2, 5)
idx = np.clip(dist / 2 - 0.5, 0, len(prof) - 1)
ga = np.interp(idx, np.arange(len(prof)), np.clip(prof - 0.065, 0, 1) / (1 - 0.065)); ga[dist > 34] = 0
gc = np.stack([np.interp(idx, np.arange(len(prof)), cols[:, c]) for c in range(3)], -1)
ca = cv2.GaussianBlur(core_p, (0, 0), 0.7); ca = np.maximum(ca, core_p * 0.0)
A = ca + ga * (1 - ca)
RGB = (med_p * ca[..., None] + gc * (ga * (1 - ca))[..., None]) / np.maximum(A, 1e-4)[..., None]
TW, TH = RGB.shape[1], RGB.shape[0]
ys, xs = np.where(core > 0)
OCX = (xs.min() + xs.max()) / 2 + CX0; OCY = (ys.min() + ys.max()) / 2 + CY0   # original line-2 centre
NCX, NCY = 539.5, 599.0                                                          # new centre = old 2-line block centre
POP = {842: (0.85, 0.35), 843: (0.95, 0.8), 844: (1.03, 1), 845: (1.05, 1), 846: (1.03, 1), 847: (1.01, 1)}
def draw_title(fr, n):
    s, al = POP.get(n, (1.0, 1.0))
    # map artwork pixel (u,v) -> frame: centre of artwork core goes to (NCX,NCY), scaled by s
    cx = OCX - CX0 + M; cy = OCY - CY0 + M
    Mx = np.float32([[s, 0, NCX - s * cx], [0, s, NCY - s * cy]])
    rgb = cv2.warpAffine(RGB.astype(np.float32), Mx, (1080, 1920), flags=cv2.INTER_LINEAR)
    a = cv2.warpAffine(A.astype(np.float32), Mx, (1080, 1920), flags=cv2.INTER_LINEAR)[..., None] * al
    return np.clip(fr.astype(np.float32) * (1 - a) + rgb * a, 0, 255).astype(np.uint8)
# ---- fill masks for the old title (pop-in aware) ----
E = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (71, 71))
SC = {842: np.linspace(0.6, 1.0, 9), 843: np.linspace(0.85, 1.0, 7), 844: [1.01, 1.03, 1.05], 845: [1.03, 1.05, 1.07], 846: [1.01, 1.03, 1.05], 847: [0.99, 1.01, 1.03]}
def fillmask(scales):
    m = np.zeros((1920, 1080), np.uint8)
    for s in scales: m |= cv2.dilate(S.scaled(TXT, s), E)
    return cv2.GaussianBlur(m.astype(np.float32), (0, 0), 6)[..., None]
FM = {k: fillmask(v) for k, v in SC.items()}; FM['steady'] = fillmask([1.0])
SUBM = np.zeros((1920, 1080), np.float32); SUBM[1462:1576, 102:978] = 1; SUBM = cv2.GaussianBlur(SUBM, (0, 0), 2)[..., None]
def matched_plate(fr, n):
    p, cc = P.align(P.plate_for(PL, FPS, n), fr)
    k = P.KNOWN[300:1700] > 0
    for c in range(3):
        a = p[300:1700, :, c][k]; b = fr[300:1700, :, c][k].astype(np.float32)
        g = np.cov(a, b)[0, 1] / a.var(); p[..., c] = p[..., c] * g + (b.mean() - g * a.mean())
    return p
def fix(fr, n):
    p = matched_plate(fr, n); f = fr.astype(np.float32)
    m = FM.get(n, FM['steady'])
    f = f * (1 - m) + p * m
    if n >= 920:
        f = f * (1 - SUBM) + p * SUBM
    out = np.clip(f, 0, 255).astype(np.uint8)
    out = draw_title(out, n)
    if n >= 920: out[S.by0:S.by1, S.bx0:S.bx0 + S.bw] = S.SUB
    return out

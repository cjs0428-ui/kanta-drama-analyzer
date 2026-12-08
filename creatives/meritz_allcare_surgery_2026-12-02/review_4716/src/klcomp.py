# 4716 v9: composite Kling-animated stills into v8 (overlays kept from v8)
import numpy as np, cv2
D = '/tmp/claude-0/s/942863869570/scratchpad/surg/kl/'
# key: (first, last, base frame, square top y in frame)
SC = {'A': (0, 88, 2, 480), 'B': (89, 158, 92, 480), 'C': (159, 203, 166, 480), 'D': (204, 303, 206, 480),
      'E': (304, 405, 312, 420), 'F': (406, 503, 410, 480), 'G': (631, 722, 640, 480), 'I': (838, 969, 845, 420)}
BAND = {'A': (600, 1440), 'B': (600, 1440), 'C': (600, 1440), 'D': (600, 1440), 'F': (600, 1440), 'G': (600, 1440),
        'E': (420, 1500), 'I': (420, 1500)}
orb = cv2.ORB_create(4000)
def sim(src, dst, mask=None):
    """similarity transform mapping src->dst (gray uint8)"""
    k1, d1 = orb.detectAndCompute(src, mask); k2, d2 = orb.detectAndCompute(dst, mask)
    m = cv2.BFMatcher(cv2.NORM_HAMMING, crossCheck=True).match(d1, d2)
    m = sorted(m, key=lambda x: x.distance)[:800]
    p1 = np.float32([k1[x.queryIdx].pt for x in m]); p2 = np.float32([k2[x.trainIdx].pt for x in m])
    A, inl = cv2.estimateAffinePartial2D(p1, p2, method=cv2.RANSAC, ransacReprojThreshold=2.0, maxIters=5000)
    return A, int(inl.sum())
def gray(x): return cv2.cvtColor(x, cv2.COLOR_RGB2GRAY)
def load_video(path):
    cap = cv2.VideoCapture(path); fr = []
    while True:
        ok, f = cap.read()
        if not ok: break
        fr.append(cv2.cvtColor(f, cv2.COLOR_BGR2RGB))
    return fr, cap.get(cv2.CAP_PROP_FPS)
def to3(A): return np.vstack([A, [0, 0, 1]])
def plate(k):
    p = cv2.cvtColor(cv2.imread(D + f'nb_{k}.png'), cv2.COLOR_BGR2RGB)
    return cv2.resize(p, (1080, 1080), interpolation=cv2.INTER_AREA).astype(np.float32)
E5 = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (9, 9)); E3 = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (3, 3))
def composite(k, orig, Kf, P, T, thr=48):
    a, b, nb, sy = SC[k]; y0, y1 = BAND[k]
    M3 = to3(T) @ np.float32([[1, 0, 0], [0, 1, sy], [0, 0, 1]]); A = M3[:2]
    kw = cv2.warpAffine(Kf, A, (1080, 1920), flags=cv2.INTER_LINEAR)
    pw = cv2.warpAffine(P, A, (1080, 1920), flags=cv2.INTER_LINEAR)
    valid = cv2.warpAffine(np.ones((1080, 1080), np.float32), A, (1080, 1920), flags=cv2.INTER_LINEAR)
    o = orig.astype(np.float32)
    d = np.abs(o - pw).max(2)
    m = (d > thr).astype(np.uint8)
    m = cv2.morphologyEx(m, cv2.MORPH_OPEN, E3); m = cv2.dilate(m, E5)
    m = cv2.GaussianBlur(m.astype(np.float32), (0, 0), 1.5)
    w = (1 - m) * (valid > 0.999)
    w[:y0] = 0; w[y1:] = 0
    w = w[..., None]
    out = o * (1 - w) + kw * w
    return np.clip(out, 0, 255).astype(np.uint8), m
G = lambda x, s=25: cv2.GaussianBlur(x, (0, 0), s)
def kling_frame(frames, i):
    t = i / 30 * 24; j = min(int(t), len(frames) - 2); a = t - j
    f = frames[j].astype(np.float32) * (1 - a) + frames[j + 1].astype(np.float32) * a
    return cv2.resize(f, (1080, 1080), interpolation=cv2.INTER_AREA)
SRC_C = None
def remove_red_marks(Kf, P):
    global SRC_C
    if SRC_C is None: SRC_C = cv2.cvtColor(cv2.imread(D + 'src_C.jpg'), cv2.COLOR_BGR2RGB).astype(np.float32)
    P = SRC_C   # the Nano plate itself carries a faint mark; the source frame's wall is clean there
    # Kling hallucinated red "!!" next to the ear in clip C (square y210-300, x817-889)
    box = np.zeros((1080, 1080), np.uint8); box[195:315, 800:905] = 1
    r = (Kf[..., 0] > 140) & (Kf[..., 1] < 120) & (Kf[..., 2] < 120) & (box > 0)
    m = cv2.GaussianBlur(cv2.dilate(r.astype(np.uint8), np.ones((9, 9), np.uint8)).astype(np.float32), (0, 0), 2)[..., None]
    return Kf * (1 - m) + P * m
FIXED = {'E': (1360, None), 'I': (1360, 470)}
def _fixmask(k, o):
    ymax, xmax = FIXED[k]
    w = np.zeros((1920, 1080), np.float32); w[420:ymax] = 1
    if xmax: w[:, xmax:] = 0
    sub = np.zeros((1920, 1080), np.uint8); sub[1280:] = (o[1280:].max(2) > 50)   # keep the original subtitle
    w[cv2.dilate(sub, np.ones((15, 15), np.uint8)) > 0] = 0
    return G(w, 3)[..., None]
def zone(k):
    z = np.zeros((1920, 1080), np.uint8); z[1205 if k in 'FG' else 1285:] = 1   # subtitle / label zone
    if k in 'FG': z[600:740, :130] = 1                        # numbered badge
    return z
def composite2(k, orig, Kf, P, T, thr=48, base=None):
    a, b, nb, sy = SC[k]; y0, y1 = BAND[k]
    o = orig.astype(np.float32)
    if k in FIXED:
        A = np.float32([[1, 0, 0], [0, 1, sy]])
        kw = cv2.warpAffine(Kf, A, (1080, 1920), flags=cv2.INTER_LINEAR)
        w = _fixmask(k, o)
        return np.clip(o * (1 - w) + kw * w, 0, 255).astype(np.uint8)
    M3 = to3(T) @ np.float32([[1, 0, 0], [0, 1, sy], [0, 0, 1]]); A = M3[:2]
    kw = cv2.warpAffine(Kf, A, (1080, 1920), flags=cv2.INTER_LINEAR)
    pw = cv2.warpAffine(P, A, (1080, 1920), flags=cv2.INTER_LINEAR)
    valid = (cv2.warpAffine(np.ones((1080, 1080), np.float32), A, (1080, 1920), flags=cv2.INTER_LINEAR) > 0.999).astype(np.float32)
    valid[:y0] = 0; valid[y1:] = 0
    v = valid.copy()
    for it in range(2):   # low-frequency gain (vignette / grade) from original vs plate, overlays excluded
        field = (G(o * v[..., None]) + 1) / (G(pw * v[..., None]) + 1)
        d = np.abs(o - pw * field).max(2)
        m = (d > thr).astype(np.uint8)
        if base is not None:   # overlays = fixed zones + marks that appear after the base frame
            bw = cv2.warpAffine(base.astype(np.float32), T, (1080, 1920), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
            ap = (np.abs(o - bw).max(2) > thr).astype(np.uint8)
            ap = cv2.dilate(cv2.morphologyEx(ap, cv2.MORPH_OPEN, E3), E5)
            m = m & (zone(k) | ap)
        m = cv2.morphologyEx(m, cv2.MORPH_OPEN, E3); m = cv2.dilate(m, E5)
        v = valid * (1 - m)
    m = cv2.GaussianBlur(m.astype(np.float32), (0, 0), 1.5)
    w = ((1 - m) * valid)[..., None]
    return np.clip(o * (1 - w) + kw * field * w, 0, 255).astype(np.uint8)

# --- v10 additions -------------------------------------------------------------------------
def _boxes(o, zm):
    # pure-white subtitle/label boxes inside the overlay zone: fill the bounding box of large, dense white components
    wm = ((o.min(2) > 242) & (zm > 0)).astype(np.uint8)
    wm = cv2.morphologyEx(wm, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_RECT, (25, 25)))
    n, lab, st, _ = cv2.connectedComponentsWithStats(wm)
    out = np.zeros_like(wm)
    for i in range(1, n):
        x, y, w, h, a = st[i]
        if w > 120 and h > 35 and a > 0.75 * w * h:
            out[max(y - 2, 0):y + h + 2, max(x - 2, 0):x + w + 2] = 1
    return out
def _photo_rows(o, y0, y1):
    # rows of the band where the original frame is real photo (side margins not pure black)
    side = np.concatenate([o[:, :90], o[:, -90:]], 1).mean((1, 2))
    r = np.zeros(1920, np.float32); ys = [y for y in range(y0, y1) if side[y] > 4]
    if ys: r[min(ys):max(ys) + 1] = 1
    return r
def composite3(k, orig, Kf, P, T, thr=48, base=None):
    a, b, nb, sy = SC[k]; y0, y1 = BAND[k]
    o = orig.astype(np.float32)
    if k in FIXED:
        return composite_fixed3(k, orig, Kf, sy)
    M3 = to3(T) @ np.float32([[1, 0, 0], [0, 1, sy], [0, 0, 1]]); A = M3[:2]
    kw = cv2.warpAffine(Kf, A, (1080, 1920), flags=cv2.INTER_LINEAR)
    pw = cv2.warpAffine(P, A, (1080, 1920), flags=cv2.INTER_LINEAR)
    valid = (cv2.warpAffine(np.ones((1080, 1080), np.float32), A, (1080, 1920), flags=cv2.INTER_LINEAR) > 0.999).astype(np.float32)
    valid[:y0] = 0; valid[y1:] = 0
    valid *= _photo_rows(o, y0, y1)[:, None]
    zm = zone(k); bx = _boxes(o, zm)
    v = valid.copy()
    for it in range(2):
        field = (G(o * v[..., None]) + 1) / (G(pw * v[..., None]) + 1)
        d = np.abs(o - pw * field).max(2)
        m = (d > thr).astype(np.uint8)
        if base is not None:
            bw = cv2.warpAffine(base.astype(np.float32), T, (1080, 1920), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
            ap = (np.abs(o - bw).max(2) > thr).astype(np.uint8)
            ap = cv2.dilate(cv2.morphologyEx(ap, cv2.MORPH_OPEN, E3), E5)
            m = m & (zm | ap)
        m = cv2.morphologyEx(m, cv2.MORPH_OPEN, E3); m = cv2.dilate(m, E5)
        m = m | bx
        v = valid * (1 - m)
    m = cv2.GaussianBlur(m.astype(np.float32), (0, 0), 1.5)
    w = ((1 - m) * valid)[..., None]
    return np.clip(o * (1 - w) + kw * field * w, 0, 255).astype(np.uint8)
def _fixmask3(k, o):
    # E: whole band. I: everything left of the big phone (phone outline found per frame, so the
    # original mascot never peeks out and the clip never covers the phone); subtitle always kept.
    ymax, xmax = FIXED[k]
    w = np.zeros((1920, 1080), np.float32); w[420:ymax] = 1
    if k == 'I':
        nz = (o.max(2) > 25).astype(np.uint8)
        n, lab, st, _ = cv2.connectedComponentsWithStats(nz)
        scr = (o[:, 560:].min(2) > 200)
        ids = set(np.unique(lab[:, 560:][scr])) - {0}
        ph = np.isin(lab, list(ids)).astype(np.uint8)
        ph[1280:] = 0
        ph = cv2.dilate(ph, np.ones((9, 9), np.uint8))
        xs = np.where(ph.any(1), ph.argmax(1), 540)       # phone left edge per row
        xs = np.minimum(xs, 560)
        cols = np.arange(1080)[None, :]
        w[cols >= xs[:, None]] = 0
    sub = np.zeros((1920, 1080), np.uint8); sub[1280:] = (o[1280:].max(2) > 50)
    w[cv2.dilate(sub, np.ones((15, 15), np.uint8)) > 0] = 0
    return G(w, 3)[..., None]
def composite_fixed3(k, orig, Kf, sy):
    o = orig.astype(np.float32)
    kw = cv2.warpAffine(Kf, np.float32([[1, 0, 0], [0, 1, sy]]), (1080, 1920), flags=cv2.INTER_LINEAR)
    w = _fixmask3(k, o)
    return np.clip(o * (1 - w) + kw * w, 0, 255).astype(np.uint8)

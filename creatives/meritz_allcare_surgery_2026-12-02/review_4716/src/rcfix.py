import numpy as np, cv2, sys
BOX = [(89, 109, (470, 700, 700, 1268)), (110, 130, (580, 830, 700, 1268)), (131, 158, (640, 980, 620, 1268))]
RIGHT = 0.62  # fraction of paper width where amount column starts

def fix(fr, n):
    box = None
    for a, b, bx in BOX:
        if a <= n <= b: box = bx
    if box is None: return fr, None
    x0, x1, y0, y1 = box
    roi = fr[y0:y1, x0:x1].astype(np.int16)
    mx = roi.max(2); mn = roi.min(2)
    paper = (mn > 175) & ((mx - mn) < 30)
    paper_u = paper.astype(np.uint8)
    # close small gaps (ink) to get paper body
    body = cv2.morphologyEx(paper_u, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_RECT, (9, 9)))
    body = cv2.morphologyEx(body, cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_RECT, (11, 11)))
    # keep the largest tall component (receipt strip)
    nl, lab, st, _ = cv2.connectedComponentsWithStats(body)
    if nl <= 1: return fr, None
    best = max(range(1, nl), key=lambda k: st[k, cv2.CC_STAT_HEIGHT] * 10 + st[k, cv2.CC_STAT_AREA] / 1000)
    strip = (lab == best).astype(np.uint8)
    # right column band per row (inside strip, eroded to keep paper edges)
    core = cv2.erode(strip, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (7, 7)))
    cols = np.zeros(strip.shape, np.float32)
    for y in range(strip.shape[0]):
        xs = np.where(strip[y])[0]
        if len(xs) < 8: continue
        xl, xr = xs.min(), xs.max()
        xc = int(xl + RIGHT * (xr - xl))
        cols[y, xc:xr + 1] = 1
    m = cols * core
    m = cv2.GaussianBlur(m, (0, 0), 2.0)[..., None]
    src = np.ascontiguousarray(fr[y0:y1, x0:x1])
    clean = np.stack([cv2.morphologyEx(src[..., c], cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_RECT, (13, 13))) for c in range(3)], 2)
    clean = cv2.GaussianBlur(clean, (0, 0), 3.0).astype(np.float32)
    out = fr.copy()
    out[y0:y1, x0:x1] = np.clip(src * (1 - m) + clean * m, 0, 255).astype(np.uint8)
    return out, (strip, m)

if __name__ == '__main__':
    a = np.load(sys.argv[1], mmap_mode='r')
    ims = []
    for n in [int(v) for v in sys.argv[2:]]:
        fr = np.ascontiguousarray(a[n]); o, info = fix(fr, n)
        x0, x1, y0, y1 = [bx for aa, bb, bx in BOX if aa <= n <= bb][0]
        A = fr[y0:y1, x0:x1]; B = o[y0:y1, x0:x1]
        v = np.hstack([A, B]); v = cv2.resize(v, (v.shape[1] * 560 // v.shape[0], 560))
        ims.append(cv2.cvtColor(v, cv2.COLOR_RGB2BGR))
    cv2.imwrite('rcprev.png', np.hstack(ims))

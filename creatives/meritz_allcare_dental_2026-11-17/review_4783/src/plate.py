import numpy as np, cv2
D = '/tmp/claude-0/s/942863869570/scratchpad/d83/'
def load_plate(path):
    cap = cv2.VideoCapture(path); fr = []
    while True:
        ok, f = cap.read()
        if not ok: break
        fr.append(cv2.cvtColor(f, cv2.COLOR_BGR2RGB))
    return fr, cap.get(cv2.CAP_PROP_FPS)
L1 = np.load(D + 'L1full.npy'); L2 = np.load(D + 'L2full.npy')
TXT = cv2.dilate(L1 | L2, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (81, 81)))
KNOWN = np.ones((1920, 1080), np.uint8); KNOWN[TXT > 0] = 0; KNOWN[1440:1620] = 0
KNOWN[:300] = 0   # keep alignment local to the mid frame
def plate_for(frames, fps, n, start=838):
    t = (n - start) / 30 * fps; j = min(int(t), len(frames) - 2); a = t - j
    p = frames[j].astype(np.float32) * (1 - a) + frames[j + 1].astype(np.float32) * a
    return cv2.resize(p, (1080, 1920), interpolation=cv2.INTER_CUBIC)
def align(p, fr):
    s = 0.5
    g1 = cv2.resize(cv2.cvtColor(fr, cv2.COLOR_RGB2GRAY), None, fx=s, fy=s).astype(np.float32)
    g2 = cv2.resize(cv2.cvtColor(np.clip(p, 0, 255).astype(np.uint8), cv2.COLOR_RGB2GRAY), None, fx=s, fy=s).astype(np.float32)
    m = cv2.resize(KNOWN, None, fx=s, fy=s, interpolation=cv2.INTER_NEAREST)
    w = np.eye(3, dtype=np.float32)
    try: cc, w = cv2.findTransformECC(g1, g2, w, cv2.MOTION_HOMOGRAPHY, (cv2.TERM_CRITERIA_EPS | cv2.TERM_CRITERIA_COUNT, 200, 1e-6), m, 5)
    except cv2.error: cc = -1
    S = np.diag([1 / s, 1 / s, 1]).astype(np.float32); W = S @ w @ np.linalg.inv(S)
    return cv2.warpPerspective(p, W, (1080, 1920), flags=cv2.INTER_LINEAR | cv2.WARP_INVERSE_MAP, borderMode=cv2.BORDER_REPLICATE), cc

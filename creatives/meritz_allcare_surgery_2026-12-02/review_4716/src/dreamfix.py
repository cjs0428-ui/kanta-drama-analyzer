import numpy as np, cv2
HX0, HX1, HY0, HY1 = 22, 183, 612, 680   # hole (label pill + margin)
def fill(fr):
    out = fr.copy()
    f = fr.astype(np.float32)
    L = f[HY0:HY1, max(HX0 - 6, 0):HX0].mean(1)       # left strip
    R = f[HY0:HY1, HX1:HX1 + 6].mean(1)               # right strip
    L = cv2.GaussianBlur(L[None], (0, 0), (0.1, 1.5))[0] if False else L
    t = np.linspace(0, 1, HX1 - HX0)[None, :, None]
    patch = L[:, None, :] * (1 - t) + R[:, None, :] * t
    # blend edges toward top/bottom boundary rows to avoid seams
    top = f[HY0 - 1, HX0:HX1]; bot = f[HY1, HX0:HX1]
    h = HY1 - HY0; w = np.zeros((h, 1, 1), np.float32)
    for k in range(4):
        w[k] = w[h - 1 - k] = (4 - k) / 5
    corr_top = (top - patch[0])[None]; corr_bot = (bot - patch[-1])[None]
    yy = np.arange(h)[:, None, None]
    patch = patch + np.where(yy < h / 2, corr_top * w, corr_bot * w)
    out[HY0:HY1, HX0:HX1] = np.clip(patch, 0, 255).astype(np.uint8)
    return out

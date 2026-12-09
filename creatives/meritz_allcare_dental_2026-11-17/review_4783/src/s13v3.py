# 4783 v28 S#13: "내 보험료 확인!" title re-drawn as clean vector text (Pretendard Black, gradient fill,
# dark-purple outline, pink glow) instead of the artwork lifted from the AI frame (blotchy counters looked like holes)
import numpy as np, cv2, sys
sys.path.insert(0, '/tmp/claude-0/s/942863869570/scratchpad/d83')
import s13v2 as V
from PIL import Image
D = '/tmp/claude-0/s/942863869570/scratchpad/d83/'
TW_TARGET = 760
im = Image.open(D + 't29/tB.png'); im = im.crop(im.getbbox())
im = im.resize((TW_TARGET, round(im.height * TW_TARGET / im.width)), Image.LANCZOS)
t = np.asarray(im).astype(np.float32)
core = t[..., 3] / 255; med = t[..., :3]
M = 40
core_p = np.pad(core, M); med_p = np.pad(med, ((M, M), (M, M), (0, 0)))
prof = V.prof; cols = V.cols
dist = cv2.distanceTransform((core_p < 0.5).astype(np.uint8), cv2.DIST_L2, 5)
idx = np.clip(dist / 2 - 0.5, 0, len(prof) - 1)
ga = np.interp(idx, np.arange(len(prof)), np.clip(prof - 0.065, 0, 1) / (1 - 0.065)); ga[dist > 34] = 0
gc = np.stack([np.interp(idx, np.arange(len(prof)), cols[:, c]) for c in range(3)], -1)
A = core_p + ga * (1 - core_p)
RGB = (med_p * core_p[..., None] + gc * (ga * (1 - core_p))[..., None]) / np.maximum(A, 1e-4)[..., None]
V.RGB, V.A = RGB, A
V.OCX, V.OCY, V.CX0, V.CY0 = (core_p.shape[1] - 1) / 2, (core_p.shape[0] - 1) / 2, M, M   # artwork centre -> (NCX,NCY)
fix = V.fix
if __name__ == '__main__':
    print('title px', im.size)
    fr = cv2.imread(D + 'f900.png')[..., ::-1] if False else None

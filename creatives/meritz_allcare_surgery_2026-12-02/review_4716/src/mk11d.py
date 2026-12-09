# 4716 v11 (from mk10): ①/③ badge zone widened, S#10 Meri legs kept static. v10 = v8 with the still images animated by MAGI-2 (4s, 25fps; clean plates: Nano Banana Pro); overlays kept from v8
# + opening 「※ AI 제작 영상」 footnote (same style as the S#6 footnote: Pretendard SemiBold 50, white on black, centered)
import numpy as np, cv2, subprocess, sys
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, '/tmp/claude-0/s/942863869570/scratchpad/surg')
import klcomp as K
HEM0, HEM1 = int(sys.argv[2]), int(sys.argv[3])
def zone(k):
    z = np.zeros((1920, 1080), np.uint8); z[1205 if k in 'FG' else 1285:] = 1
    if k in 'FG': z[570:800, :180] = 1      # numbered badge (widened: the circle reaches x~140, y~745)
    return z
K.zone = zone
_fm = K._fixmask3
def fixmask(k, o):
    w = _fm(k, o)
    if k == 'I':   # S#10: clip only above the shirt hem, original still (grounded legs) below
        r = np.ones((1920, 1, 1), np.float32); r[HEM1:] = 0; r[HEM0:HEM1, 0, 0] = np.linspace(1, 0, HEM1 - HEM0)
        w = w * r
    return w
K._fixmask3 = fixmask
def composite_fixed3(k, orig, Kf, sy):
    # as klcomp.composite_fixed3; S#10 hem band: where the clip shows background but the still shows its
    # (differently placed) shirt corner, keep the clip -> no faint red ghost at the shirt corners
    o = orig.astype(np.float32)
    kw = cv2.warpAffine(Kf, np.float32([[1, 0, 0], [0, 1, sy]]), (1080, 1920), flags=cv2.INTER_LINEAR)
    w = K._fixmask3(k, o)
    if k == 'I':
        b0, b1 = HEM0 - 30, HEM1
        bg = ((kw[b0:b1].max(2) < 45) & (o[b0:b1, :, 0] - o[b0:b1, :, 1] > 60)).astype(np.float32)
        bg = cv2.GaussianBlur(cv2.dilate(bg, np.ones((5, 5), np.uint8)), (0, 0), 1.5); bg[:, 520:] = 0   # shirt area only (phone untouched)
        band = w[b0:b1, :, 0] if w.ndim == 3 else w[b0:b1]
        nb = np.maximum(band, bg)
        if w.ndim == 3: w[b0:b1, :, 0] = nb
        else: w[b0:b1] = nb
    return np.clip(o * (1 - w) + kw * w, 0, 255).astype(np.uint8)
K.composite_fixed3 = composite_fixed3
SRC, OUT = 'v8.mp4', sys.argv[1]
KEEP = set(range(159, 164)) | set(range(304, 307))   # transition / pop-in frames stay as in v8
AI_LAST = 88                                          # opening scene (A) only
ft = ImageFont.truetype('/root/.fonts/Pretendard-SemiBold.otf', 50); t = '※ AI 제작 영상'; bb = ft.getbbox(t)
L = Image.new('L', (1080, 1920), 0); ImageDraw.Draw(L).text(((1080 - (bb[2] - bb[0])) / 2 - bb[0], 1498 - bb[1]), t, font=ft, fill=255)
AI = (np.array(L).astype(np.float32) / 255)[..., None]
def clip_frame(frames, i, n_scene, fps=25):
    # map output frame i (30fps) to clip time; slow down slightly only when the scene is longer than the clip
    rate = fps / 30 * min(1.0, (len(frames) - 1) / ((n_scene - 1) / 30 * fps))
    j = min(int(round(i * rate)), len(frames) - 1)            # nearest clip frame (no blending -> no double images)
    f = frames[j].astype(np.float32)
    return cv2.resize(f, (1080, 1080), interpolation=cv2.INTER_AREA)
owner = {}
for k, (a, b, nb, sy) in K.SC.items():
    for f in range(a, b + 1): owner[f] = k
dec = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', SRC, '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE)
enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', '1080x1920', '-r', '30', '-i', '-',
                        '-i', SRC, '-map', '0:v', '-map', '1:a', '-c:v', 'libx264', '-crf', '16', '-preset', 'medium', '-pix_fmt', 'yuv420p',
                        '-c:a', 'copy', '-movflags', '+faststart', OUT], stdin=subprocess.PIPE)
cur = None; n = 0
while True:
    buf = dec.stdout.read(1080 * 1920 * 3)
    if len(buf) < 1080 * 1920 * 3: break
    fr = np.frombuffer(buf, np.uint8).reshape(1920, 1080, 3).copy()
    k = owner.get(n)
    if k and n not in KEEP:
        if cur != k:
            kv, _ = K.load_video(K.D + f'mg_{k}.mp4'); T = np.load(K.D + f'T_{k}.npy'); P = K.plate(k); cur = k
            base = np.array(np.load(K.D + f'frames_{k}.npy', mmap_mode='r')[K.SC[k][2] - K.SC[k][0]])
        a, b = K.SC[k][0], K.SC[k][1]; Kf = clip_frame(kv, n - a, b - a + 1)
        if k == 'C': Kf = K.remove_red_marks(Kf, P)
        fr = K.composite3(k, fr, Kf, P, T[n - a], base=base)
    if n <= AI_LAST:
        fr = (fr.astype(np.float32) * (1 - AI) + 255 * AI).astype(np.uint8)
    enc.stdin.write(fr.tobytes()); n += 1
enc.stdin.close(); enc.wait(); print('frames', n)

# 4716 v10 = v8 with the still images animated by MAGI-2 (4s, 25fps; clean plates: Nano Banana Pro); overlays kept from v8
# + opening 「※ AI 제작 영상」 footnote (same style as the S#6 footnote: Pretendard SemiBold 50, white on black, centered)
import numpy as np, cv2, subprocess, sys
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, '/tmp/claude-0/s/942863869570/scratchpad/surg')
import klcomp as K
SRC, OUT = 'v8.mp4', 'v10.mp4'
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

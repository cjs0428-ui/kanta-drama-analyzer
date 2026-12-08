# 4783 v27 = v26 with the opening 「AI 제작 영상」 label moved from top-left to a bottom footnote line
import numpy as np, cv2, subprocess, sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter
SRC, CLEAN, OUT = sys.argv[1], sys.argv[2], sys.argv[3]   # v26, v23 (no label), out
W, H = 1080, 1920
LBL = (slice(86, 210), slice(26, 400))                    # old label area (36,96 + size, padded)
# footnote layer: white SemiBold 48, dark stroke + soft shadow, centered under the subtitle
ft = ImageFont.truetype('/root/.fonts/Pretendard-SemiBold.otf', 48); t = '※ AI 제작 영상'
bb = ft.getbbox(t); x = (W - (bb[2] - bb[0])) / 2 - bb[0]; y = 1602 - bb[1]
sh = Image.new('L', (W, H), 0); ImageDraw.Draw(sh).text((x + 2, y + 3), t, font=ft, fill=255, stroke_width=4)
sh = np.array(sh.filter(ImageFilter.GaussianBlur(5))).astype(np.float32) / 255 * 0.75
tx = Image.new('L', (W, H), 0); ImageDraw.Draw(tx).text((x, y), t, font=ft, fill=255)
tx = np.array(tx).astype(np.float32) / 255
st = Image.new('L', (W, H), 0); ImageDraw.Draw(st).text((x, y), t, font=ft, fill=255, stroke_width=2)
st = np.array(st).astype(np.float32) / 255 * 0.85
ROW = slice(1560, 1700)
def rd(p): return subprocess.Popen(['ffmpeg', '-v', 'error', '-i', p, '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE)
d, c = rd(SRC), rd(CLEAN)
enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', '30', '-i', '-',
                        '-i', SRC, '-map', '0:v', '-map', '1:a', '-c:v', 'libx264', '-crf', '16', '-preset', 'medium', '-pix_fmt', 'yuv420p',
                        '-c:a', 'copy', '-movflags', '+faststart', OUT], stdin=subprocess.PIPE)
n = 0
while True:
    b = d.stdout.read(W * H * 3)
    if len(b) < W * H * 3: break
    f = np.frombuffer(b, np.uint8).reshape(H, W, 3).copy()
    if n <= 84:
        g = np.frombuffer(c.stdout.read(W * H * 3), np.uint8).reshape(H, W, 3)
        f[LBL] = g[LBL]                                       # restore clean background where the label was
        a = 1.0 if n <= 77 else (84 - n) / 7                  # same fade as the old label (S#1 crossfade)
        r = f[ROW].astype(np.float32)
        for m, col in ((sh[ROW], 0), (st[ROW], 20), (tx[ROW], 255)):
            al = (m * a)[..., None]; r = r * (1 - al) + col * al
        f[ROW] = r.clip(0, 255).astype(np.uint8)
    enc.stdin.write(f.tobytes()); n += 1
enc.stdin.close(); enc.wait(); print('frames', n)

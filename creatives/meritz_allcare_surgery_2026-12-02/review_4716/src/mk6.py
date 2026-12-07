import numpy as np, cv2, subprocess, sys
from PIL import Image, ImageDraw, ImageFont
from rcfix import fix
W, H = 1080, 1920
D = '/tmp/claude-0/s/942863869570/scratchpad/surg/'
SRC = D + 'v5.mp4'; OUT = D + 'v6.mp4'
FB = '/root/.fonts/Pretendard-Bold.otf'; FS = '/root/.fonts/Pretendard-SemiBold.otf'

# overlay layer for 전신마취 scene (frames 406-503)
ov = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
# [기본계약] badge directly above subtitle line 1 (box x242, top 1297), same height/size as subtitle
fb = ImageFont.truetype(FB, 52)
t = '[기본계약]'; tw = fb.getlength(t)
bx0, by0, bh = 242, 1219, 70
d.rounded_rectangle((bx0, by0, bx0 + int(tw) + 40, by0 + bh), 10, fill=(247, 208, 71, 255))
asc = fb.getbbox('기')
d.text((bx0 + 20, by0 + (bh - (asc[3] - asc[1])) / 2 - asc[1]), t, font=fb, fill=(20, 20, 20, 255))
# 지급제한 고지 below image (black area), >=48px
fs = ImageFont.truetype(FS, 50)
lines = ['※ 지급한도, 면책사항 등에 따라', '보험금 지급이 제한될 수 있습니다.']
y = 1490
for ln in lines:
    w = fs.getlength(ln); d.text(((W - w) / 2, y), ln, font=fs, fill=(225, 225, 225, 255)); y += 68
OV = np.array(ov).astype(np.float32); OA = OV[..., 3:] / 255; OC = OV[..., :3]

def proc(fr, n):
    if 89 <= n <= 158: fr, _ = fix(fr, n)
    if 406 <= n <= 503:
        fr = (fr * (1 - OA) + OC * OA).astype(np.uint8)
    return fr

if len(sys.argv) > 1:
    ims = []
    for n in map(int, sys.argv[1:]):
        b = subprocess.run(['ffmpeg', '-v', 'error', '-i', SRC, '-vf', f'select=eq(n\\,{n})', '-frames:v', '1', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True).stdout
        fr = np.frombuffer(b, np.uint8).reshape(H, W, 3).copy()
        ims.append(cv2.cvtColor(proc(fr, n), cv2.COLOR_RGB2BGR))
    cv2.imwrite(D + 'p6.png', cv2.resize(np.hstack(ims), None, fx=0.5, fy=0.5)); sys.exit()

dec = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', SRC, '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE)
enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', '30', '-i', '-',
                        '-i', SRC, '-map', '0:v', '-map', '1:a', '-c:v', 'libx264', '-crf', '16', '-preset', 'medium', '-pix_fmt', 'yuv420p',
                        '-c:a', 'copy', '-movflags', '+faststart', OUT], stdin=subprocess.PIPE)
n = 0
while True:
    b = dec.stdout.read(W * H * 3)
    if len(b) < W * H * 3: break
    enc.stdin.write(proc(np.frombuffer(b, np.uint8).reshape(H, W, 3).copy(), n).tobytes()); n += 1
enc.stdin.close(); enc.wait(); print('frames', n)

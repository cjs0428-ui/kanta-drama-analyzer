import numpy as np, cv2, subprocess, sys
from PIL import Image, ImageDraw, ImageFont
from rcfix import fix
from dreamfix import fill as dreamfill
W, H = 1080, 1920
D = '/tmp/claude-0/s/942863869570/scratchpad/surg/'
SRC = D + 'v5.mp4'; OUT = D + 'v8.mp4'; AUD = D + 'au/patched.wav'
FD = '/root/.fonts/'
def font(n, s): return ImageFont.truetype(FD + 'Pretendard-' + n + '.otf', s)
def layer(): im = Image.new('RGBA', (W, H), (0, 0, 0, 0)); return im, ImageDraw.Draw(im)
def arr(im): a = np.array(im).astype(np.float32); return a[..., 3:] / 255, a[..., :3]
def comp(fr, L): A, C = L; return (fr * (1 - A) + C * A).astype(np.uint8)

# --- S#6 (406-503): [기본계약] badge + 지급제한 line (same as v6)
im, d = layer()
fb = font('Bold', 52); t = '[기본계약]'; tw = fb.getlength(t); bx0, by0, bh = 242, 1219, 70
d.rounded_rectangle((bx0, by0, bx0 + int(tw) + 40, by0 + bh), 10, fill=(247, 208, 71, 255))
bb = fb.getbbox('기'); d.text((bx0 + 20, by0 + (bh - (bb[3] - bb[1])) / 2 - bb[1]), t, font=fb, fill=(20, 20, 20, 255))
fs = font('SemiBold', 50); y = 1490
for ln in ['※ 지급한도, 면책사항 등에 따라', '보험금 지급이 제한될 수 있습니다.']:
    d.text(((W - fs.getlength(ln)) / 2, y), ln, font=fs, fill=(225, 225, 225, 255)); y += 68
L6 = arr(im)

# --- S#8 (631-743): footnote enlarged to 50px, two lines
im, d = layer()
d.rectangle((0, 1448, W, 1500), fill=(0, 0, 0, 255))
y = 1462
for ln in ['※ 특약 가입 시, 각 연간 1회 한도', '(종합병원 성인 주요질환 수술)']:
    d.text(((W - fs.getlength(ln)) / 2, y), ln, font=fs, fill=(225, 225, 225, 255)); y += 68
L8 = arr(im)

# --- S#10 (838-969): top subtitle line '지금 바로' -> '내 보험료'
im, d = layer()
F10 = font('SemiBold', 58); t = '내 보험료'; bb = F10.getbbox(t)
d.rectangle((420, 1300, 662, 1363), fill=(255, 255, 255, 255))
d.text((541 - (bb[2] - bb[0]) / 2 - bb[0], 1304 - bb[1]), t, font=F10, fill=(0, 0, 0, 255))
L10 = arr(im)

# --- end card (970-1034): static plate edited once
def protection_mark(s):
    w, h = int(134 * s), int(87 * s)
    m = Image.new('RGBA', (w, h), (255, 255, 255, 0)); d = ImageDraw.Draw(m)
    R, N = (217, 22, 42, 255), (32, 55, 118, 255)
    d.rounded_rectangle((0, 0, w - 1, h - 1), int(4 * s), fill=(255, 255, 255, 255))
    bt, sw = int(7 * s), int(6 * s)
    d.rounded_rectangle((0, 0, w - 1, int(27 * s)), int(4 * s), fill=R)
    d.rectangle((sw, bt, w - 1 - sw, int(27 * s)), fill=(255, 255, 255, 255))
    d.rounded_rectangle((0, int(60 * s), w - 1, h - 1), int(4 * s), fill=N)
    d.rectangle((sw, int(60 * s), w - 1 - sw, h - 1 - bt), fill=(255, 255, 255, 255))
    for txt, fn, (x0, y0, x1, y1) in [('예금보험공사', 'Bold', (34, 15, 100, 25)), ('보호금융상품', 'ExtraBold', (10, 33, 126, 52)), ('1인당 최고 1억원', 'Bold', (30, 63, 112, 71))]:
        F = font(fn, 200); b = F.getbbox(txt)
        t = Image.new('L', (b[2] - b[0] + 4, b[3] - b[1] + 4), 0); ImageDraw.Draw(t).text((2 - b[0], 2 - b[1]), txt, font=F, fill=255)
        t = t.resize((int((x1 - x0) * s), int((y1 - y0) * s)), Image.LANCZOS)
        col = Image.new('RGBA', t.size, N); m.paste(col, (int(x0 * s), int(y0 * s)), t)
    return m
def end_plate(fr):
    out = fr.copy(); src = fr.copy()
    # button: drop '지금 바로', re-center
    out[505:551, 228:852] = np.array([218, 33, 32], np.uint8)
    for (x0, x1, dx) in [(234, 470, 64), (600, 846, -65)]:
        blk = src[505:551, x0:x1]
        tgt = out[505:551, x0 + dx:x1 + dx]
        msk = (blk.min(2) > 120)[..., None] | (np.abs(blk.astype(int) - [218, 33, 32]).sum(2) > 40)[..., None]
        out[505:551, x0 + dx:x1 + dx] = np.where(msk, blk, tgt)
    # 필수고지 line: prefix '*'
    FS = font('Regular', 34); adv = int(round(FS.getlength('*')))
    out[1096:1142, 90 + adv:1000] = src[1096:1142, 90:1000 - adv]
    out[1096:1142, 90:90 + adv] = 255
    im = Image.fromarray(out); d = ImageDraw.Draw(im)
    gb = FS.getbbox('지'); d.text((95, 1102 - gb[1]), '*', font=FS, fill=(17, 17, 17))
    # protection mark top-left
    pm = protection_mark(1.8); im.paste(pm, (56, 56), pm)
    return np.array(im)
END = None

def proc(fr, n):
    global END
    if n <= 158: fr = dreamfill(fr)
    if 89 <= n <= 158: fr, _ = fix(fr, n)
    if 406 <= n <= 503: fr = comp(fr, L6)
    if 631 <= n <= 743: fr = comp(fr, L8)
    if 838 <= n <= 969 and fr[1300:1362, 415:428].min() > 225: fr = comp(fr, L10)
    if n >= 970:
        if END is None: END = end_plate(fr)
        fr = END
    return fr

if len(sys.argv) > 1:
    ims = []
    for n in map(int, sys.argv[1:]):
        b = subprocess.run(['ffmpeg', '-v', 'error', '-i', SRC, '-vf', f'select=eq(n\\,{n})', '-frames:v', '1', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True).stdout
        fr = np.frombuffer(b, np.uint8).reshape(H, W, 3).copy()
        ims.append(cv2.cvtColor(proc(fr, n), cv2.COLOR_RGB2BGR))
    cv2.imwrite(D + 'p7.png', np.hstack(ims)); sys.exit()

dec = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', SRC, '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE)
enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', '30', '-i', '-',
                        '-i', AUD, '-map', '0:v', '-map', '1:a', '-c:v', 'libx264', '-crf', '16', '-preset', 'medium', '-pix_fmt', 'yuv420p',
                        '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', OUT], stdin=subprocess.PIPE)
n = 0
while True:
    b = dec.stdout.read(W * H * 3)
    if len(b) < W * H * 3: break
    enc.stdin.write(proc(np.frombuffer(b, np.uint8).reshape(H, W, 3).copy(), n).tobytes()); n += 1
enc.stdin.close(); enc.wait(); print('frames', n)

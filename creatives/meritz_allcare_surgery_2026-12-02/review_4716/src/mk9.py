# 4716 v9 = v8 with the still images animated by Kling 3.0 (clean plates: Nano Banana Pro); overlays kept from v8
import numpy as np, cv2, subprocess, sys
sys.path.insert(0, '/tmp/claude-0/s/942863869570/scratchpad/surg')
import klcomp as K
SRC, OUT = 'v8.mp4', 'v9.mp4'
KEEP = set(range(159, 164)) | set(range(304, 307))   # transition / pop-in frames stay as in v8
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
            kv, _ = K.load_video(K.D + f'kv_{k}.mp4'); T = np.load(K.D + f'T_{k}.npy'); P = K.plate(k); cur = k
            base = np.array(np.load(K.D + f'frames_{k}.npy', mmap_mode='r')[K.SC[k][2] - K.SC[k][0]])
        a = K.SC[k][0]; Kf = K.kling_frame(kv, n - a)
        if k == 'C': Kf = K.remove_red_marks(Kf, P)
        fr = K.composite2(k, fr, Kf, P, T[n - a], base=base)
    enc.stdin.write(fr.tobytes()); n += 1
enc.stdin.close(); enc.wait(); print('frames', n)

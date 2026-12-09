# 4783 v28 = v27 with the S#13 title "내 보험료 확인!" re-drawn as clean vector text (s13v3)
import numpy as np, subprocess, sys
sys.path.insert(0, '/tmp/claude-0/s/942863869570/scratchpad/d83')
import s13v3 as S
D = '/tmp/claude-0/s/942863869570/scratchpad/'
W, H = 1080, 1920
V25, V27, OUT = D + 'd83/v25.mp4', D + 'ai/v27.mp4', D + 'd83/v28.mp4'
WF = {988: .002, 989: .011, 990: .029, 991: .062, 992: .111, 993: .207, 994: .339, 995: .469, 996: .542, 997: .718, 998: .88, 999: .996}
def rd(p): return subprocess.Popen(['ffmpeg', '-v', 'error', '-i', p, '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE)
a, b = rd(V25), rd(V27)
enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', '30', '-i', '-',
                        '-i', V27, '-map', '0:v', '-map', '1:a', '-c:v', 'libx264', '-crf', '16', '-preset', 'medium', '-pix_fmt', 'yuv420p',
                        '-c:a', 'copy', '-movflags', '+faststart', OUT], stdin=subprocess.PIPE)
n = 0; delta = None
while True:
    fb = b.stdout.read(W * H * 3); fa = a.stdout.read(W * H * 3)
    if len(fb) < W * H * 3: break
    f27 = np.frombuffer(fb, np.uint8).reshape(H, W, 3)
    if 842 <= n <= 999:
        fr = np.frombuffer(fa, np.uint8).reshape(H, W, 3).copy()
        if n <= 987:
            out = S.fix(fr, n)
            if n == 987: delta = out.astype(np.float32) - fr.astype(np.float32)
        else:
            out = np.clip(fr.astype(np.float32) + (1 - WF[n]) * delta, 0, 255).astype(np.uint8)
        enc.stdin.write(out.tobytes())
    else:
        enc.stdin.write(f27.tobytes())
    n += 1
enc.stdin.close(); enc.wait(); print('frames', n)

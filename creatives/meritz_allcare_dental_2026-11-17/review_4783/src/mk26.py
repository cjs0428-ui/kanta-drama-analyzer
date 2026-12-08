# 4783 v26 = v25 with "지금 바로" removed from S#13: title rebuilt as one line on a Kling-edited clean plate, subtitle and narration
import numpy as np, subprocess, sys
sys.path.insert(0, '/tmp/claude-0/s/942863869570/scratchpad/d83')
import s13v2 as S
D = '/tmp/claude-0/s/942863869570/scratchpad/d83/'
W, H = 1080, 1920
SRC, OUT, AUD = D + 'v25.mp4', D + 'v26.mp4', D + 'patched.wav'
# crossfade weights to the end card (estimated against frame 1000)
WF = {988: .002, 989: .011, 990: .029, 991: .062, 992: .111, 993: .207, 994: .339, 995: .469, 996: .542, 997: .718, 998: .88, 999: .996}
dec = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', SRC, '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE)
enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', '30', '-i', '-',
                        '-i', AUD, '-map', '0:v', '-map', '1:a', '-c:v', 'libx264', '-crf', '16', '-preset', 'medium', '-pix_fmt', 'yuv420p',
                        '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', OUT], stdin=subprocess.PIPE)
n = 0; delta = None
while True:
    buf = dec.stdout.read(W * H * 3)
    if len(buf) < W * H * 3: break
    fr = np.frombuffer(buf, np.uint8).reshape(H, W, 3).copy()
    if 842 <= n <= 987:
        out = S.fix(fr, n)
        if n == 987: delta = out.astype(np.float32) - fr.astype(np.float32)
        fr = out
    elif 988 <= n <= 999:
        fr = np.clip(fr.astype(np.float32) + (1 - WF[n]) * delta, 0, 255).astype(np.uint8)
    enc.stdin.write(fr.tobytes()); n += 1
enc.stdin.close(); enc.wait(); print('frames', n)

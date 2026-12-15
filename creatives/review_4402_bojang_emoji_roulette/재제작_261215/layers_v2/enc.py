import numpy as np,subprocess,sys
sys.argv=['x']; from anim import frame
W,H=1080,1920
b=subprocess.run(['ffmpeg','-loglevel','error','-i','../out/emoji_v4.mp4','-f','rawvideo','-pix_fmt','rgb24','-'],capture_output=True,check=True).stdout
v=np.frombuffer(b,np.uint8).reshape(-1,H,W,3); E=v[-1].astype(np.float32)
out=subprocess.Popen(['ffmpeg','-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r','30','-i','-','-i','../in/emoji.mp4',
 '-map','0:v','-map','1:a','-c:v','libx264','-preset','slow','-crf','16','-pix_fmt','yuv420p','-profile:v','high','-c:a','copy','-movflags','+faststart','../out/emoji_rebuild2.mp4'],stdin=subprocess.PIPE)
for i in range(len(v)):
    if i<190:
        m=frame(i)[...,::-1].astype(np.float32)
        if i>=180: a=(i-179)/10; m=(1-a)*m+a*E
        f=np.clip(m,0,255).astype(np.uint8)
    else: f=v[i]
    out.stdin.write(np.ascontiguousarray(f).tobytes())
out.stdin.close(); out.wait(); print(len(v))

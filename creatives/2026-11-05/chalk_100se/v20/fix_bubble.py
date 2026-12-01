import numpy as np,subprocess,cv2
from PIL import Image,ImageDraw
W,H=1080,1920
V='/home/user/kanta-drama-analyzer/creatives/2026-11-05/meritz_100se_chalk_v20_음악볼륨다운_나레이션선명.mp4'
fr=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',V,'-f','rawvideo','-pix_fmt','rgb24','-'],capture_output=True).stdout,np.uint8).reshape(-1,H,W,3)
enc=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1080x1920','-r','30','-i','-','-i',V,'-map','0:v','-map','1:a','-c:v','libx264','-crf','16','-pix_fmt','yuv420p','-c:a','copy','-shortest','out.mp4'],stdin=subprocess.PIPE)
hits=[]
SS=3
for i in range(len(fr)):
    f=fr[i]
    out=f
    if 20*30<=i<=29*30:
        reg=f[1000:1300,150:440].astype(int)
        red=(reg[:,:,0]>200)&(reg[:,:,1]<120)&(reg[:,:,2]<140)
        wh=(reg.min(2)>215)
        n,lab,st,cen=cv2.connectedComponentsWithStats(wh.astype(np.uint8),8)
        best=None
        for k in range(1,n):
            x,y,w,h,a=st[k]
            if 1500<a<9000 and 50<w<130 and 40<h<130:
                # must contain red exclamation pixels inside bbox
                if red[y:y+h,x:x+w].sum()>30: best=(x,y,w,h); break
        if best:
            x,y,w,h=best; x0=x+150; y0=y+1000; x1=x0+w; y1=y0+h
            hits.append(i)
            im=Image.fromarray(f).convert('RGBA'); big=Image.new('RGBA',(W*SS,H*SS),(0,0,0,0)) if False else None
            # draw at supersampled patch
            pw,ph=w+60,h+80; px,py=x0-30,y0-60
            patch=Image.new('RGBA',(pw*SS,ph*SS),(0,0,0,0)); d=ImageDraw.Draw(patch)
            cx=(x0+x1)/2-px; bw=w+4; body_bot=(y1-px*0)-py - h*0.16; bh=bw*0.86; top=body_bot-bh
            s=lambda v:v*SS
            d.rounded_rectangle((s(cx-bw/2),s(top),s(cx+bw/2),s(body_bot)),radius=s(bw*0.40),fill=(255,255,255,255))
            d.polygon([(s(cx-bw*0.34),s(body_bot-6)),(s(cx-bw*0.44),s(y1-py+2)),(s(cx-bw*0.08),s(body_bot-6))],fill=(255,255,255,255))
            RC=(236,72,92,255); bwid=bw*0.12
            d.rounded_rectangle((s(cx-bwid/2),s(top+bh*0.17),s(cx+bwid/2),s(top+bh*0.60)),radius=s(bwid/2),fill=RC)
            r=bw*0.075; d.ellipse((s(cx-r),s(top+bh*0.70),s(cx+r),s(top+bh*0.70+2*r)),fill=RC)
            patch=patch.resize((pw,ph),Image.LANCZOS)
            # soft shadow
            sh=Image.new('RGBA',(pw,ph),(0,0,0,0)); a=np.array(patch)[...,3]
            sha=Image.fromarray((a*0.18).astype(np.uint8)).filter(__import__('PIL.ImageFilter',fromlist=['x']).GaussianBlur(4))
            shadow=Image.new('RGBA',(pw,ph),(0,0,0,255)); shadow.putalpha(sha)
            im.alpha_composite(shadow,(px+2,py+4)); im.alpha_composite(patch,(px,py))
            out=np.array(im.convert('RGB'))
    enc.stdin.write(np.ascontiguousarray(out).tobytes())
enc.stdin.close(); enc.wait()
print('fixed frames',len(hits), hits[:1], hits[-1:])

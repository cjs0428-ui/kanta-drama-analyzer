import subprocess,numpy as np,cv2,sys
from PIL import Image
SRC,OUT=sys.argv[1],sys.argv[2]
T='/tmp/claude-0/s/942863869570/scratchpad/t/'
W,H=1080,1920
def rgba(p):
    a=np.array(Image.open(p).convert('RGBA')).astype(np.float32); return a[...,:3],a[...,3:4]/255.
ai_c,ai_a=rgba('ailabel.png'); bd_c,bd_a=rgba('badge.png')
AX,AY=36,96
D=np.load(T+'rowD.npy').astype(np.float32); RY0,RY1,RX0,RX1=515,648,470,1005
ref8=np.array(Image.open(T+'sel_000.png').convert('L')).astype(np.float32)
# row1 alpha estimators: text pixels of '충치 등' vs plain pixels
tm=ref8[565:603,855:967]<170; pm=(slice(560,610),slice(700,840))
ink=ref8[565:603,855:967][tm].mean(); PL=249.
from PIL import ImageDraw,ImageFont
def cov(t):
    im=Image.new('L',(1080,1920),0); d=ImageDraw.Draw(im); ft=ImageFont.truetype('/root/.fonts/Pretendard-Medium.otf',37)
    bb=ft.getbbox(t); d.text((963-bb[2],568-bb[1]),t,font=ft,fill=255); return np.array(im)[RY0:RY1,RX0:RX1].astype(np.float32)/255.
MOLD=cov('충치 등'); MNEW=cov('충치 등 · [기본계약]')
TPL=cv2.cvtColor(np.array(Image.open(T+'sel_000.png').convert('RGB')),cv2.COLOR_RGB2GRAY)[560:610,850:972]
OMASK=cv2.dilate((MOLD>0.02).astype(np.uint8)*255,np.ones((15,15),np.uint8))
tr=np.load(T+'track.npy'); track={int(r[0]):(r[1],r[2],r[3],r[4]) for r in tr}
ref9=np.array(Image.open(T+'sel_090.png').convert('L')).astype(np.float32)
# card contrast: '보존치료' text region (template coords) vs white plain
txt9=(slice(880-470,950-470),slice(140-50,410-50)); wh9=(slice(1030-470,1060-470),slice(100-50,400-50))
cref=ref9[470:1090,50:500]; tmask=cref[txt9]<120
c_ref=cref[wh9].mean()-cref[txt9][tmask].mean()
def badge_at(f,s,x,y,a):
    # badge right edge at card-local x=421, top at y=-24 (template coords)
    bw,bh=bd_c.shape[1],bd_c.shape[0]
    sw,sh=max(1,int(round(bw*s))),max(1,int(round(bh*s)))
    c=cv2.resize(bd_c,(sw,sh),interpolation=cv2.INTER_AREA); al=cv2.resize(bd_a[...,0],(sw,sh),interpolation=cv2.INTER_AREA)[...,None]*a
    X=int(round(x+421*s))-sw; Y=int(round(y-24*s))
    reg=f[Y:Y+sh,X:X+sw].astype(np.float32); f[Y:Y+sh,X:X+sw]=(reg*(1-al)+c*al).clip(0,255).astype(np.uint8)
def paper_mask(f):
    g=cv2.cvtColor(f,cv2.COLOR_RGB2GRAY)
    m=(g>95).astype(np.uint8); m[:600]=0; m[1455:]=0
    m=cv2.morphologyEx(m,cv2.MORPH_CLOSE,np.ones((25,25),np.uint8))
    m=cv2.dilate(m,np.ones((9,9),np.uint8))
    return cv2.GaussianBlur(m.astype(np.float32),(0,0),6)[...,None]
yy=np.arange(H,dtype=np.float32)
VM=(np.clip((yy-600)/50,0,1)*np.clip((1462-yy)/12,0,1))[:,None]*np.ones((1,W),np.float32)
dec=subprocess.Popen(['ffmpeg','-loglevel','error','-i',SRC,'-f','rawvideo','-pix_fmt','rgb24','-'],stdout=subprocess.PIPE)
enc=subprocess.Popen(['ffmpeg','-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1080x1920','-r','30','-i','-','-i',SRC,'-map','0:v','-map','1:a','-c:v','libx264','-pix_fmt','yuv420p','-crf','16','-preset','medium','-c:a','copy','-shortest',OUT],stdin=subprocess.PIPE)
i=0; m12=None; log=[]
while True:
    b=dec.stdout.read(W*H*3)
    if len(b)<W*H*3: break
    f=np.frombuffer(b,np.uint8).reshape(H,W,3).copy()
    # S#1 AI label (fade with S#1 crossfade 77-84)
    if i<=84:
        a=1.0 if i<=77 else (84-i)/7
        h,w=ai_c.shape[:2]; reg=f[AY:AY+h,AX:AX+w].astype(np.float32); al=ai_a*a
        f[AY:AY+h,AX:AX+w]=(reg*(1-al)+ai_c*al).clip(0,255).astype(np.uint8)
    # S#8 row1 '[기본계약]'
    if 486<=i<=562:
        gy=cv2.cvtColor(f,cv2.COLOR_RGB2GRAY)
        sr=gy[RY0:RY1+50,830:990]
        r=cv2.matchTemplate(sr,TPL,cv2.TM_CCOEFF_NORMED); _,mx,_,loc=cv2.minMaxLoc(r)
        dy=loc[1]-(560-RY0); dx=loc[0]-(850-830); a=0.0
        if (mx>0.45 or (i>=550 and mx>0.2)) and abs(dx)<=3:
            y0=RY0+dy; reg=f[y0:y0+(RY1-RY0),RX0:RX1]
            bgI=cv2.inpaint(reg,OMASK,5,cv2.INPAINT_TELEA).astype(np.float32)
            diff=reg.astype(np.float32)-bgI
            w=MOLD[...,None]; dl=(w*diff).sum((0,1))/max((w*w).sum(),1e-6)
            a=float(-dl.mean()/140.)
            f[y0:y0+(RY1-RY0),RX0:RX1]=(bgI+MNEW[...,None]*dl).clip(0,255).astype(np.uint8)
        dx=(dy,round(mx,2))
        log.append(('r',i,dx,round(a,2)))
    # S#9 보존 card badge
    if 557<=i<=659 and i in track:
        mx,s,x,y=track[i]
        gy=cv2.cvtColor(f,cv2.COLOR_RGB2GRAY).astype(np.float32)
        def P(yy,xx): return gy[int(y+yy*s),int(x+xx*s)]
        cr=cv2.resize(gy[int(y):int(y+620*s),int(x):int(x+450*s)],(450,620))
        yy=int(y+300*s); ins=gy[yy-20:yy+20,int(x+40*s):int(x+80*s)].mean(); out=gy[yy-20:yy+20,5:int(x)-8].mean() if x>20 else 0
        a=float(np.clip((ins-out)/max(255-out,1),0,1)) if mx>0.6 else 0
        if a>0.03: badge_at(f,s,x,y,a)
        log.append(('b',i,s,round(a,2)))
    # S#12 receipts: blur away printed figures
    if 783<=i<=843:
        k=1.0 if 786<=i<=839 else 0.0
        bl=cv2.GaussianBlur(f,(0,0),16).astype(np.float32)
        m=(VM*k)[...,None]
        f=(f*(1-m)+bl*m).clip(0,255).astype(np.uint8)
    enc.stdin.write(f.tobytes()); i+=1
enc.stdin.close(); enc.wait(); print('frames',i)
for l in log[::4]: print(l)

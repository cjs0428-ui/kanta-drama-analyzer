import sys,json,subprocess,numpy as np,cv2
sys.path.insert(0,'/tmp/claude-0/s/916618789697/scratchpad/scripts')
from fx_scan import frames
from PIL import Image,ImageFont,ImageDraw
FP='/tmp/claude-0/s/916618789697/scratchpad/fonts/NotoSansJP-VF.ttf'
src,W,H,out=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),sys.argv[4]; RX1=int(sys.argv[5]) if len(sys.argv)>5 else W
STB=500; K=0.5
def font(fs,wt): f=ImageFont.truetype(FP,fs); f.set_variation_by_axes([wt]); return f
def bluemask(a): a=a.astype(int); return (a[:,:,2]>200)&(a[:,:,0]<140)&(a[:,:,1]>150)
def boxof(fr,ylo):
    m=bluemask(fr); m[:ylo]=False; m[:,RX1:]=False
    if m.sum()<4: return None
    m=cv2.morphologyEx(m.astype(np.uint8),cv2.MORPH_CLOSE,np.ones((15,15),np.uint8))
    n,lab,stt,_=cv2.connectedComponentsWithStats(m)
    if n<2: return None
    k=1+int(np.argmax(stt[1:,4])); x,y,w,h,a=stt[k]
    return x,y,x+w-1,y+h-1,a
# pass0: stable frame
for i,fr in enumerate(frames(src,W,H)):
    if i==STB: st=fr.copy(); break
bx0,by0,bx1,by1,_=boxof(st,H//3); BW,BH=bx1-bx0+1,by1-by0+1; BCX,BCY=(bx0+bx1)/2,(by0+by1)/2
_bm=bluemask(st); _bm[:by0]=False; _bm[by1+1:]=False; _bm[:,:bx0]=False; _bm[:,bx1+1:]=False; BLUE=np.median(st[_bm].reshape(-1,3),axis=0)
g=st.mean(2); tm=g<70; tm[:by0-8]=False; tm[by1+8:]=False; tm[:,:bx0-int(BW*0.12)]=False; tm[:,bx1+int(BW*0.12):]=False
ys,xs=np.where(tm); tx0,ty0,tx1,ty1=xs.min(),ys.min(),xs.max(),ys.max(); INK=np.median(st[tm].reshape(-1,3),axis=0)
BG=np.median(np.concatenate([st[by0:by1,max(0,bx0-60):bx0-40].reshape(-1,3),st[by0:by1,bx1+40:bx1+60].reshape(-1,3)]),axis=0)
print('box',(bx0,by0,bx1,by1),'text',(tx0,ty0,tx1,ty1),'blue',BLUE,'ink',INK,'bg',BG)
def ink(t,fs,wt):
    im=Image.new('L',(int(fs*10),int(fs*3)),0); ImageDraw.Draw(im).text((fs,fs),t,font=font(fs,wt),fill=255); a=np.array(im)
    ys,xs=np.where(a>60); return a,(xs.min(),ys.min(),xs.max(),ys.max())
# ---- v12 design: keep ORIGINAL 15%OFF pixels; add 追加 inside the extended box; re-center block ----
dh=ty1-ty0+1
KS=None
for k in range(20,600):
    fs=k/2; _,(a_,b_,c_,d_)=ink('追加',fs,900)
    if d_-b_+1>=0.6*dh: KS=fs; break
_,(ka,kb,kc,kd)=ink('追加',KS,900); kw=kc-ka+1
gap=int(round(0.12*dh)); pad=max(8,int(ty0-by0))
kx1=tx0-gap; kx0=kx1-kw+1; nb0=kx0-pad
L0=min(bx0,tx0); R0=max(bx1,tx1); c0=(L0+R0)/2
nb1=max(bx1,tx1+pad); dx=int(round(c0-(nb0+nb1)/2))
print('font 追加',KS,'gap',gap,'pad',pad,'dx',dx)
lay=np.zeros((H,W,4),np.float32)
lay[by0:by1+1,nb0+dx:nb1+1+dx,:3]=BLUE; lay[by0:by1+1,nb0+dx:nb1+1+dx,3]=255
for yy in (by0-1,by1+1):   # soft top/bottom edge rows, sampled from original box edge
    ec=np.median(st[yy,bx0+2:bx0+12].reshape(-1,3),axis=0)
    lay[yy,nb0+dx:bx0+dx,:3]=ec; lay[yy,nb0+dx:bx0+dx,3]=255
    lay[yy,bx1+2+dx:nb1+1+dx,:3]=ec; lay[yy,bx1+2+dx:nb1+1+dx,3]=255
lay[by0-1:by1+2,bx0+dx:bx1+2+dx,:3]=st[by0-1:by1+2,bx0:bx1+2]; lay[by0-1:by1+2,bx0+dx:bx1+2+dx,3]=255
Lum=st.astype(np.float32).mean(2); bgl=float(BG.mean()); inkl=float(INK.mean())
AL=np.clip((bgl-Lum)/(bgl-inkl),0,1)
ya,yb_=ty0-4,ty1+5
# left overhang (now inside the extended box): ink over blue
xa,xb=tx0-3,bx0
if xb>xa:
    a=AL[ya:yb_,xa:xb,None]; lay[ya:yb_,xa+dx:xb+dx,:3]=INK*a+BLUE*(1-a); lay[ya:yb_,xa+dx:xb+dx,3]=255
# right overhang (now inside the extended box): ink over blue
xa,xb=bx1+2,min(tx1+4,nb1+1)
if xb>xa:
    a=AL[ya:yb_,xa:xb,None]; lay[ya:yb_,xa+dx:xb+dx,:3]=INK*a+BLUE*(1-a); lay[ya:yb_,xa+dx:xb+dx,3]=255
# old box vertical edges (antialiased blue/bg columns) -> re-composite as ink over blue, using green channel
Gc=st[:,:,1].astype(np.float32); gb=float(BLUE[1]); gi=float(INK[1])
for c0_,c1_ in ((bx0-2,bx0+3),(bx1-2,bx1+3)):
    a=np.clip((gb-Gc[by0:by1+1,c0_:c1_])/(gb-gi),0,1)[:,:,None]
    lay[by0:by1+1,c0_+dx:c1_+dx,:3]=INK*a+BLUE*(1-a); lay[by0:by1+1,c0_+dx:c1_+dx,3]=255
# 追加: ink right edge = kx1, ink bottom = text bottom
m=Image.new('L',(W,H),0); fk=font(KS,900)
ImageDraw.Draw(m).text((kx0+dx-(ka-KS),ty1-(kd-KS)),'追加',font=fk,fill=255)
mm=np.array(m).astype(np.float32)[:,:,None]/255
lay[:,:,:3]=lay[:,:,:3]*(1-mm)+INK*mm; lay[:,:,3:]=np.maximum(lay[:,:,3:],mm*255)
NL=lay
X0n=nb0+dx; X1n=nb1+dx
RY0=int(BCY-BH*0.5*1.25-12); RY1=int(BCY+BH*0.5*1.25+12)
RXa=int(max(0,min(X0n,tx0,bx0)-0.2*BW-10)); RXb=int(min(RX1,max(X1n,tx1,bx1)+0.2*BW+10))
print('new box',(nb0+dx,nb1+dx),'R',(RXa,RY0,RXb,RY1))
def compose_new(base,scale,cx=None,cy=None,b=None):
    """erase old design (box + text, at current scale) on base region, then draw new design scaled about center"""
    cx=BCX if cx is None else cx; cy=BCY if cy is None else cy
    reg=base.copy()
    if b is None: b=(bx0,by0,bx1,by1)
    ex0=min(b[0],cx+(tx0-BCX)*scale); ex1=max(b[2],cx+(tx1-BCX)*scale)
    ey0=min(b[1],cy+(ty0-BCY)*scale); ey1=max(b[3],cy+(ty1-BCY)*scale)
    X0=max(0,int(ex0)-4-RXa); X1=min(RXb-RXa,int(ex1)+5-RXa); Y0=max(0,int(ey0)-4-RY0); Y1=min(RY1-RY0,int(ey1)+5-RY0)
    reg[Y0:Y1,X0:X1]=BG
    lay=Image.fromarray(NL.astype(np.uint8),'RGBA').crop((RXa,RY0,RXb,RY1))
    lx,ly=BCX-RXa,BCY-RY0; dx,dy=cx-BCX,cy-BCY
    if abs(scale-1)>1e-3 or abs(dx)>0.01 or abs(dy)>0.01:
        Wd,Hd=lay.size
        lay=lay.transform((Wd,Hd),Image.AFFINE,(1/scale,0,lx-(lx+dx)/scale,0,1/scale,ly-(ly+dy)/scale),resample=Image.BICUBIC)
    a=np.array(lay).astype(np.float32); al=a[:,:,3:]/255
    return reg*(1-al)+a[:,:,:3]*al
OLDR=st[RY0:RY1,RXa:RXb].astype(np.float32); NEWR=compose_new(OLDR,1.0)
Image.fromarray(np.clip(NEWR,0,255).astype(np.uint8)).save(out+'_newR.png')
def hp(x): g=x.mean(2); return g-cv2.GaussianBlur(g,(0,0),3)
HO=hp(OLDR); den=(HO*HO).sum()
enc=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r','30','-i','-','-c:v','libx264','-pix_fmt','yuv420p','-crf','16','-preset','medium','-movflags','+faststart',out],stdin=subprocess.PIPE)
log=[]
for i,fr in enumerate(frames(src,W,H)):
    F=fr.astype(np.float32)
    if 455<=i<STB:
        b=boxof(fr,RY0)
        if b is not None and b[1]>=RY0-5:
            s=(b[2]-b[0]+1)/BW; F[RY0:RY1,RXa:RXb]=compose_new(F[RY0:RY1,RXa:RXb],s,(b[0]+b[2])/2,(b[1]+b[3])/2,b); log.append((i,'pop',round(float(s),3)))
    elif STB<=i:
        R=F[RY0:RY1,RXa:RXb]; dd=np.abs(R-OLDR).mean()
        if dd<1.5: F[RY0:RY1,RXa:RXb]=NEWR; 
        else:
            a=float((hp(R)*HO).sum()/den); a=min(1,max(0,a))
            if a>0.01: F[RY0:RY1,RXa:RXb]=R+a*(NEWR-OLDR); log.append((i,'xf',round(a,3),round(float(dd),1)))
    enc.stdin.write(np.clip(F,0,255).astype(np.uint8).tobytes())
enc.stdin.close(); enc.wait(); print(log)

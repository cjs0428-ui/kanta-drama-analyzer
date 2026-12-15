import cv2,numpy as np,subprocess,math,sys
W,H=1080,1920
BG=cv2.imread('lay_bg.png').astype(np.float32)
def lay(k):
    a=cv2.imread(f'lay_{k}.png',cv2.IMREAD_UNCHANGED).astype(np.float32); return a[...,:3],a[...,3:]/255
WAVE=np.load('wave.npy')[...,None]
PL=cv2.resize(cv2.imread('up4k.png'),(W,H),interpolation=cv2.INTER_AREA).astype(np.float32)
LAY={k:lay(k) for k in ['phone','emo','bub','hand']}
SH={}
d=np.load('shadows.npz'); SH={k:d[k] for k in d.files}
def ease_out(t): t=min(max(t,0),1); return 1-(1-t)**3
def back(t,s=1.7):
    t=min(max(t,0),1); t-=1; return t*t*((s+1)*t+s)+1
def M(cx,cy,sc,rot,tx,ty):
    m=cv2.getRotationMatrix2D((cx,cy),rot,sc); m[0,2]+=tx; m[1,2]+=ty; return m
def put(F,k,m,op=1.0):
    r,a=LAY[k]
    rw=cv2.warpAffine(r,m,(W,H),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_CONSTANT)
    aw=cv2.warpAffine(a,m,(W,H),flags=cv2.INTER_LINEAR)[...,None]*op
    if k in SH:
        s=cv2.warpAffine(SH[k],m,(W,H),flags=cv2.INTER_LINEAR,borderValue=1.0)
        s=1-(1-s)*op; F*=s[...,None]
    return F*(1-aw)+rw*aw
def frame(i):
    t=i/30; F=BG.copy()
    # phone: settle 0-1s, then float
    e=ease_out(i/30); fl=math.sin(2*math.pi*(t-1)/3.2)*4 if t>1 else 0
    F=put(F,'phone',M(763,1600,1,2.5*(1-e)+0.5*fl/4*min(1,max(0,t-1)*2),0,0))
    F=F*(1-WAVE)+PL*WAVE
    # emoji: pop 0-0.8s scale .94->1, bob
    s=0.94+0.06*back(i/24); bob=math.sin(2*math.pi*t/2.4)*7; rot=math.sin(2*math.pi*t/2.4+1)*1.3
    F=put(F,'emo',M(278,1340,s,rot,0,bob))
    # bubble: pop at frame 67, anchor tail
    if i>=67:
        u=(i-67)/11; sc=back(u,2.2); fb=math.sin(2*math.pi*(t-2.6)/2.8)*4 if i>78 else 0
        F=put(F,'bub',M(190,1108,max(sc,0.01),0,0,fb),op=min(1,(i-67)/4+0.25))
    # hand 112-156
    if 112<=i<=156:
        ein=ease_out((i-112)/9); op=1 if i<150 else (156-i)/6
        tap=0
        for tp in (124,138):
            if abs(i-tp)<4: tap=max(tap,1-abs(i-tp)/4)
        F=put(F,'hand',M(824,1871,1-0.1*tap,0,90*(1-ein),110*(1-ein)-8*tap),op=op)
    return F.clip(0,255).astype(np.uint8)
if __name__=='__main__':
    sel=[int(x) for x in sys.argv[1:]]
    for i in sel: cv2.imwrite(f'chk{i}.png',frame(i))

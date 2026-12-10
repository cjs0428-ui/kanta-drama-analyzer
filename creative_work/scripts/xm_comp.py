import numpy as np,cv2,sys,subprocess,math,json,os
from PIL import Image,ImageDraw,ImageFont,ImageFilter
D='/tmp/claude-0/s/916618789697/scratchpad/xmas/'
FP='/tmp/claude-0/s/916618789697/scratchpad/fonts/NotoSansJP-VF.ttf'
FMT,CA,CB,OUT=sys.argv[1:5]; ONLY=[int(x) for x in sys.argv[5:]]
W,H={'916':(1080,1920),'11':(1080,1080),'169':(1920,1080)}[FMT]
FPS=30
BLUE=(53,197,240)
def font(fs,wt): f=ImageFont.truetype(FP,int(round(fs))); f.set_variation_by_axes([wt]); return f
def ease(x): x=min(1,max(0,x)); return x*x*(3-2*x)
def eob(x,k=1.70158):
    x=min(1,max(0,x)); x-=1; return 1+x*x*((k+1)*x+k)
def lerp(a,b,t): return a+(b-a)*t
def load(p):
    cap=cv2.VideoCapture(p); fps=cap.get(cv2.CAP_PROP_FPS); fr=[]
    while True:
        ok,f=cap.read()
        if not ok: break
        h,w=f.shape[:2]; s=max(W/w,H/h); f=cv2.resize(f,(round(w*s),round(h*s)),interpolation=cv2.INTER_AREA if s<1 else cv2.INTER_CUBIC)
        y0=(f.shape[0]-H)//2; x0=(f.shape[1]-W)//2; fr.append(f[y0:y0+H,x0:x0+W])
    return fr,fps
FA,fa=load(CA); FB,fb=load(CB)
# ---- v6: remove hand-held jitter from the B clip, keep its smooth push-in ----
def _g(f): return cv2.cvtColor(cv2.resize(f,None,fx=0.5,fy=0.5,interpolation=cv2.INTER_AREA),cv2.COLOR_BGR2GRAY).astype(np.float32)
_R=_g(FB[0]); _c=np.eye(2,3,dtype=np.float32); WBk=[]
for f in FB:
    try: _,_c=cv2.findTransformECC(_R,_g(f),_c.copy(),cv2.MOTION_AFFINE,(3,80,1e-6),None,5)
    except cv2.error: pass
    Wf=_c.copy(); Wf[:,2]*=2; WBk.append(Wf)
_P=np.array([w.ravel() for w in WBk],np.float64); _t=np.arange(len(FB))/fb; _I=np.eye(2,3).ravel()
_A=np.stack([_t,_t**2,_t**3],1); _co,*_=np.linalg.lstsq(_A,_P-_I,rcond=None)   # smooth path through identity at t=0
SBk=[(_I+_A[k]@_co).reshape(2,3) for k in range(len(FB))]
if os.environ.get('LOCK','1')=='1': SBk=[np.eye(2,3) for _ in FB]   # full lock: camera fixed, only our smooth digital zoom moves
def _h(M): return np.vstack([M,[0,0,1]])
_res=[]
for k in range(len(FB)):
    M=(_h(WBk[k])@np.linalg.inv(_h(SBk[k])))[:2].astype(np.float32)
    _res.append(float(np.abs(M-np.eye(2,3)).max()))
    FB[k]=cv2.warpAffine(FB[k],M,(W,H),flags=cv2.INTER_CUBIC|cv2.WARP_INVERSE_MAP,borderMode=cv2.BORDER_REFLECT)
print('B jitter removed, max corr',round(max(_res),3),file=sys.stderr)
LA_,LB_=len(FA)/fa,len(FB)/fb
XF=0.0
DUR=LA_+LB_; NF=int(DUR*FPS)
# lamp detection (orange glowing shade)
def lamp(f):
    B,G,R=[f[...,i].astype(np.int16) for i in range(3)]
    m=((R>215)&(R-B>110)&(G>90)).astype(np.uint8)
    n,lab,st,cen=cv2.connectedComponentsWithStats(m)
    if n<2: return None
    k=1+int(np.argmax(st[1:,4]))
    if st[k,4]<0.0004*W*H: return None
    return cen[k][0],cen[k][1]-st[k,3]*0.15,st[k,2]
la=np.array([float(f.mean()) for f in FA]); lo,hi=la[:3].mean(),la[-3:].mean()
T_ON=int(np.argmax(la>lo+0.25*(hi-lo)))/fa
# ---- stabilise everything to the lit geometry of B[0] (removes model jumps / drift) ----
def g2(f): return cv2.cvtColor(cv2.resize(f,None,fx=0.5,fy=0.5,interpolation=cv2.INTER_AREA),cv2.COLOR_BGR2GRAY).astype(np.float32)
REF=g2(FB[0]); CRIT=(cv2.TERM_CRITERIA_EPS|cv2.TERM_CRITERIA_COUNT,80,1e-6)
def align(f,init):
    try:
        cc,Wm=cv2.findTransformECC(REF,g2(f),init.copy(),cv2.MOTION_AFFINE,CRIT,None,5); return Wm,cc
    except cv2.error: return init,0.0
def full(Wh): Wf=Wh.copy(); Wf[:,2]*=2; return Wf
I23=np.eye(2,3,dtype=np.float32)
WB=[I23]
WA=[None]*len(FA); cur=I23; ccs=[]
for k in range(len(FA)-1,-1,-1):
    if k/fa < T_ON+0.25: break
    cur,cc=align(FA[k],cur); WA[k]=full(cur); ccs.append(cc)
first=next(i for i,w in enumerate(WA) if w is not None)
for k in range(first): WA[k]=WA[first]
print('stab: A ref frame',first,'scale',round(float(np.sqrt(abs(np.linalg.det(WA[0][:,:2])))),4),'B end scale',round(float(np.sqrt(abs(np.linalg.det(WB[-1][:,:2])))),4),'min cc',round(min(ccs),3),file=sys.stderr)
def stab(f,Wf): return cv2.warpAffine(f,Wf,(W,H),flags=cv2.INTER_CUBIC|cv2.WARP_INVERSE_MAP,borderMode=cv2.BORDER_REFLECT)
r=(la-lo)/(hi-lo); RISE=max(3,int(np.argmax(r>0.012)))
def eqg(f):
    g=cv2.cvtColor(f,cv2.COLOR_BGR2GRAY); return cv2.createCLAHE(3.0,(8,8)).apply(g)
def feat_align(src,dst,init):
    sift=cv2.SIFT_create(6000); k1,d1=sift.detectAndCompute(eqg(src),None); k2,d2=sift.detectAndCompute(eqg(dst),None)
    m=cv2.BFMatcher().knnMatch(d1,d2,k=2); good=[a for a,b in m if a.distance<0.75*b.distance]
    p1=np.float32([k1[a.queryIdx].pt for a in good]); p2=np.float32([k2[a.trainIdx].pt for a in good])
    # start from the ECC estimate: keep matches consistent with it, then refine (affine)
    Mi=cv2.invertAffineTransform(init); pr=(p1@Mi[:,:2].T)+Mi[:,2]; keep=np.hypot(*(pr-p2).T)<60
    M,inl=cv2.estimateAffine2D(p1[keep],p2[keep],method=cv2.RANSAC,ransacReprojThreshold=2.5,maxIters=5000,refineIters=50)
    return M,int(inl.sum()),len(good)
Md,ninl,ng=feat_align(FA[0],FB[0],WA[0])
print('dark->B0 affine inliers',ninl,'/',ng,'M',np.round(Md,4).tolist(),file=sys.stderr)
DK=cv2.warpAffine(FA[0],Md,(W,H),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REFLECT)
# relight B[0] with the lights-off image's low-frequency light: geometry/detail from B[0], light from DK
def lin_(a): return (a.astype(np.float32)/255)**2.2
sg=float(os.environ.get('RSIG','5'))*W/1080
lb,ld=lin_(FB[0]),lin_(DK)
Yb=lb@np.float32([0.114,0.587,0.299]); Yd=ld@np.float32([0.114,0.587,0.299])
bY=lambda x: cv2.GaussianBlur(x,(0,0),sg)
Yh=Yb*np.clip((bY(Yd)+2e-4)/(bY(Yb)+2e-4),0,1.6)            # luminance detail from B[0], level from DK
chrom=cv2.GaussianBlur(ld,(0,0),sg*2)/(cv2.GaussianBlur(Yd,(0,0),sg*2)[...,None]+2e-4)   # colour from DK
hy=Yh[...,None]*np.clip(chrom,0,3)
# lamp neighbourhood (emissive shade, hot table): take the aligned lights-off image directly
_l=lamp(FB[0]); yy_,xx_=np.mgrid[0:H,0:W].astype(np.float32)
if _l:
    lx_,ly_,lw_=_l; d_=np.sqrt(((xx_-lx_)/(lw_*1.25))**2+((yy_-ly_-lw_*0.35)/(lw_*1.0))**2)
    Mk=np.clip((1.25-d_)/0.45,0,1)[...,None]
else: Mk=0
hy=hy*(1-Mk)+ld*Mk
HY=(np.clip(hy,0,1)**(1/2.2)*255).astype(np.uint8)
FA=[HY]   # single lights-off frame, identical geometry to B[0] -> clean match cut
DARK=float(os.environ.get('DARK','1.8')); T_ON=DARK
DUR=DARK+LB_; NF=int(DUR*FPS)
print('RISE',RISE,'dark src s',round(RISE/fa,2),file=sys.stderr)
_a=lamp(FB[0]); LAMP0=(_a[0],_a[1]) if _a else (W/2,H/2)
ZR=float(os.environ.get('ZR','0.020'))   # zoom per second, constant -> seamless across the match cut
ANC=(min(max(LAMP0[0],0.3*W),0.7*W),min(max(LAMP0[1],0.3*H),0.7*H))
def Zt(t): return 1.0+ZR*t
def zoom(f,t):
    z=Zt(t); ax,ay=ANC
    M=np.array([[z,0,ax*(1-z)],[0,z,ay*(1-z)]],np.float32)
    return cv2.warpAffine(f,M,(W,H),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REFLECT)
def bg(t):
    f=FA[min(len(FA)-1,int(t*fa))] if t<T_ON else FB[min(len(FB)-1,int((t-T_ON)*fb))]
    return zoom(f,t).astype(np.float32)
TR=[]
for i in range(NF):
    t=i/FPS; TR.append(lamp(bg(t).astype(np.uint8)) if t>=T_ON else None)
first=next(p for p in TR if p is not None)
ax_,ay_=ANC; xs=np.zeros(NF); ys=np.zeros(NF); ws=np.zeros(NF)
for i in range(NF):
    t=i/FPS; k=min(len(FB)-1,max(0,int((t-T_ON)*fb))); S_=SBk[k]
    px=S_[0,0]*LAMP0[0]+S_[0,1]*LAMP0[1]+S_[0,2]; py=S_[1,0]*LAMP0[0]+S_[1,1]*LAMP0[1]+S_[1,2]
    z=Zt(t); xs[i]=ax_+z*(px-ax_); ys[i]=ay_+z*(py-ay_)
ok=np.array([p is not None and i/FPS>=T_ON for i,p in enumerate(TR)])
if ok.sum()>10:
    ii=np.where(ok)[0]; tt_=ii/FPS
    for arr,j in ((xs,0),(ys,1)):
        d=np.array([TR[i][j] for i in ii])-arr[ii]; c=np.polyfit(tt_,d,1); arr+=np.polyval(c,np.arange(NF)/FPS)
        print('lamp path resid',j,'rms',round(float((d-np.polyval(c,tt_)).std()),2),file=sys.stderr)
print('T_ON',round(T_ON,3),'DUR',round(DUR,3),'lamp0',first, file=sys.stderr)
json.dump({'T_ON':T_ON,'DUR':DUR},open(OUT+'.json','w'))
yy,xx=np.mgrid[0:H,0:W].astype(np.float32)
VIG=(1-0.22*np.clip(((xx-W/2)/(W*0.75))**2+((yy-H/2)/(H*0.75))**2,0,1))[...,None]
# ---------- UI sprites ----------
SC={'916':1.0,'11':0.82,'169':0.82}[FMT]; CS=1.15
def rr(w,h,r,fill,ss=2):
    im=Image.new('RGBA',(w*ss,h*ss),(0,0,0,0)); ImageDraw.Draw(im).rounded_rectangle((0,0,w*ss-1,h*ss-1),r*ss,fill=fill); return im.resize((w,h),Image.LANCZOS)
# ---- editorial year-end palette (ref: inap_xmas_callout) ----
BURG=(142,42,42); TG1=(191,75,75); TG2=(145,9,9); TG3=(145,0,0)
INK=(17,17,17); INK2=(51,51,51); GREY=(90,90,90); LINE=(226,220,214)
def grad_img(w,h,grain=True,seed=3):
    yy_,xx_=np.mgrid[0:h,0:w].astype(np.float32); u=np.clip(xx_/w*0.6+yy_/h*0.4,0,1)[...,None]
    c1,c2,c3=[np.array(c,np.float32) for c in (TG1,TG2,TG3)]
    c=np.where(u<0.52,c1+(c2-c1)*(u/0.52),c2+(c3-c2)*((u-0.52)/0.48))
    if grain:
        r=np.random.RandomState(seed); n=r.normal(0,1,(h,w)).astype(np.float32)
        sp=(r.rand(h,w)>0.985).astype(np.float32)*r.uniform(20,60,(h,w)).astype(np.float32)
        c=c+(n*7+sp)[...,None]
    im=np.zeros((h,w,4),np.uint8); im[...,:3]=np.clip(c,0,255).astype(np.uint8); im[...,3]=255
    return Image.fromarray(im,'RGBA')
def label(txt,hot=False):
    f=font(36*SC,700); bb=f.getbbox(txt); tw=bb[2]-bb[0]; th=int(58*SC); pw=int(tw+48*SC); r=int(5*SC)
    mk=rr(pw,th,r,(255,255,255,255)).split()[3]
    if hot: im=grad_img(pw,th,True,11); im.putalpha(mk); col=(255,255,255,255)
    else:
        im=Image.new('RGBA',(pw,th),(0,0,0,0)); im.alpha_composite(rr(pw,th,r,LINE+(255,)))
        im.alpha_composite(rr(pw-4,th-4,max(1,r-2),(252,250,247,255)),(2,2)); col=INK2+(255,)
    d=ImageDraw.Draw(im); d.text(((pw-tw)/2-bb[0],(th-(bb[3]-bb[1]))/2-bb[1]),txt,font=f,fill=col)
    return shadow(im,int(10*SC),int(4*SC),55)[0]
LBX,LBY={'916':(64,300),'11':(48,118),'169':(56,112)}[FMT]
def shadow(im,rad=14,off=6,a=70,col=(70,46,30)):
    w,h=im.size; p=rad*2; S=Image.new('RGBA',(w+2*p,h+2*p+off),(0,0,0,0))
    al=im.split()[3].point(lambda v:v*a//255); sh=Image.new('RGBA',im.size,col+(255,)); sh.putalpha(al)
    S.paste(sh,(p,p+off),sh); S=S.filter(ImageFilter.GaussianBlur(rad)); S.alpha_composite(im,(p,p)); return S,p
LB,LA=label('Before'),label('After',True)
# product card - white editorial callout, burgundy-framed thumbnail
def card():
    s=SC*CS; th=int(128*s); pad=int(18*s); w=int(720*s); h=th+2*pad; r=int(5*s)
    im=Image.new('RGBA',(w,h),(0,0,0,0)); im.alpha_composite(rr(w,h,r,LINE+(255,)))
    im.alpha_composite(rr(w-4,h-4,max(1,r-2),(255,255,255,246)),(2,2)); d=ImageDraw.Draw(im)
    fr=rr(th,th,int(6*s),BURG+(255,)); im.alpha_composite(fr,(pad,pad))
    bw=max(2,int(2.2*s)); im.alpha_composite(rr(th-2*bw,th-2*bw,int(5*s),(255,255,255,255)),(pad+bw,pad+bw))
    ins=int(7*s); tw_=th-2*ins
    pt=Image.open(D+'dl/img/01.png').convert('RGB'); m=min(pt.size); pt=pt.crop(((pt.width-m)//2,(pt.height-m)//2,(pt.width+m)//2,(pt.height+m)//2)).resize((tw_,tw_),Image.LANCZOS)
    im.paste(pt,(pad+ins,pad+ins),rr(tw_,tw_,int(3*s),(255,255,255,255)).split()[3])
    x=pad+th+int(22*s); f1=font(24*s,500); f2=font(29*s,700); f3=font(36*s,800)
    d.text((x,pad+int(6*s)),'【1月中発送予定】',font=f1,fill=GREY+(255,))
    d.text((x,pad+int(40*s)),'マッシュルーム ムードライト［7色］',font=f2,fill=INK+(255,))
    d.text((x,pad+int(80*s)),'¥4,890',font=f3,fill=BURG+(255,))
    cx=w-int(30*s); cy=h//2; L=int(10*s); d.line([(cx-L//2,cy-L),(cx+L//2,cy),(cx-L//2,cy+L)],fill=(160,154,148,255),width=max(2,int(3*s)),joint='curve')
    return shadow(im,int(14*s),int(8*s),60)
CARD,CP=card()
def dot():
    r=int(12*SC); ss=4; R=r+3; im=Image.new('RGBA',(2*R*ss,2*R*ss),(0,0,0,0)); d=ImageDraw.Draw(im)
    d.ellipse(((R-r)*ss,(R-r)*ss,(R+r)*ss,(R+r)*ss),fill=(255,255,255,255),outline=(120,112,106,255),width=int(2.5*ss))
    return im.resize((2*R,2*R),Image.LANCZOS)
DOT=dot()
# CTA - burgundy gradient ticket tag with punched hole + white string (ref motif)
def cta():
    s=SC*(1.0 if FMT!='169' else 0.95); w=int({'916':780,'11':640,'169':600}[FMT]*(1 if FMT=='916' else 1)*(SC if FMT=='916' else 1)); h=int(150*s)
    if FMT!='916': w=int(w*SC/0.82*0.82)
    hr=int(11*s); hx=w-int(34*s); hy=int(34*s)          # hole (top-right, like the ref tag)
    up=int(110*s); side=int(70*s)                       # canvas room for the string loop
    ss=3; Wc,Hc=w+side,h+up
    tag=grad_img(w,h,True,5)
    mk=Image.new('L',(w*ss,h*ss),0); md=ImageDraw.Draw(mk); md.rounded_rectangle((0,0,w*ss-1,h*ss-1),int(6*s)*ss,fill=255)
    md.ellipse(((hx-hr)*ss,(hy-hr)*ss,(hx+hr)*ss,(hy+hr)*ss),fill=0); tag.putalpha(mk.resize((w,h),Image.LANCZOS)); ImageDraw.Draw(tag).ellipse((hx-hr-int(3*s),hy-hr-int(3*s),hx+hr+int(3*s),hy+hr+int(3*s)),outline=(110,0,0,255),width=max(1,int(2*s)))
    d=ImageDraw.Draw(tag); f=font(46*s,800); txt='照明でムード演出'
    bb=f.getbbox(txt); tw=bb[2]-bb[0]; gap=int(22*s); cw=int(14*s); tot=tw+gap+cw; x0=(w-tot)/2-int(8*s)
    d.text((x0-bb[0],(h-(bb[3]-bb[1]))/2-bb[1]+int(4*s)),txt,font=f,fill=(255,255,255,255))
    cx=x0+tw+gap+cw/2; cy=h/2+int(4*s); L=int(13*s); d.line([(cx-L*0.55,cy-L),(cx+L*0.45,cy),(cx-L*0.55,cy+L)],fill=(255,255,255,255),width=max(3,int(5*s)),joint='curve')
    S_,p=shadow(tag,int(14*s),int(10*s),85,(90,30,20))
    C=Image.new('RGBA',(S_.width+side,S_.height+up),(0,0,0,0)); C.alpha_composite(S_,(0,up))
    # string: from hole up-right into a soft loop
    ox,oy=p+hx,up+p+hy; Ls=Image.new('RGBA',(C.width*ss,C.height*ss),(0,0,0,0)); ld=ImageDraw.Draw(Ls)
    def bz(P,n=60):
        out=[]
        for k in range(n+1):
            t=k/n; x=(1-t)**3*P[0][0]+3*(1-t)**2*t*P[1][0]+3*(1-t)*t*t*P[2][0]+t**3*P[3][0]
            y=(1-t)**3*P[0][1]+3*(1-t)**2*t*P[1][1]+3*(1-t)*t*t*P[2][1]+t**3*P[3][1]; out.append((x*ss,y*ss))
        return out
    q=s*1.0
    pts=bz([(ox,oy),(ox-46*q,oy-70*q),(ox+20*q,oy-118*q),(ox+30*q,oy-62*q)])+bz([(ox+30*q,oy-62*q),(ox+36*q,oy-30*q),(ox+10*q,oy-8*q),(ox,oy)])[1:]
    md2=ImageDraw.Draw(Ls)
    ld.line(pts,fill=(255,255,255,240),width=int(2.4*s*ss),joint='curve'); Ls=Ls.resize(C.size,Image.LANCZOS)
    C.alpha_composite(Ls)
    return C,(ox,oy),(p+w/2,up+p+h/2)   # sprite, pivot(hole), tag-body centre (sprite px)
CTA,CPIV,COFF=cta()
CTY={'916':1500,'11':930,'169':935}[FMT]
def ring(r,a,wd=3):
    ss=2; R=int(r)+wd+2; im=Image.new('RGBA',(2*R*ss,2*R*ss),(0,0,0,0)); d=ImageDraw.Draw(im)
    d.ellipse(((R-r)*ss,(R-r)*ss,(R+r)*ss,(R+r)*ss),outline=(255,255,255,int(255*a)),width=wd*ss)
    return im.resize((2*R,2*R),Image.LANCZOS)
def tapdot(r,a):
    ss=2; R=int(r)+2; im=Image.new('RGBA',(2*R*ss,2*R*ss),(0,0,0,0)); ImageDraw.Draw(im).ellipse(((R-r)*ss,(R-r)*ss,(R+r)*ss,(R+r)*ss),fill=(255,255,255,int(200*a)))
    return im.resize((2*R,2*R),Image.LANCZOS)
def paste(base,im,cx,cy,sc=1.0,op=1.0):
    if op<=0.01 or sc<=0.01: return
    if abs(sc-1)>1e-3: im=im.resize((max(1,int(im.width*sc)),max(1,int(im.height*sc))),Image.LANCZOS)
    if op<0.999: a=im.split()[3].point(lambda v:int(v*op)); im=im.copy(); im.putalpha(a)
    base.alpha_composite(im,(int(round(cx-im.width/2)),int(round(cy-im.height/2))))

# ================= year-end template v5 (editorial / warm bokeh) =================
TPL=os.environ.get('TPL','1')=='1'
U=(W/1080) if FMT!='169' else (H/1080)
rbk=np.random.RandomState(21); BOK=[]
CORN={'916':[(0.04,0.06),(0.96,0.10),(0.02,0.80),(0.97,0.86)],'11':[(0.03,0.05),(0.97,0.08),(0.02,0.95),(0.98,0.93)],'169':[(0.03,0.06),(0.97,0.07),(0.02,0.94),(0.98,0.92)]}[FMT]
for (cx_,cy_) in CORN:
    for k in range(4):
        x=cx_+(rbk.rand()-0.5)*0.22; y=cy_+(rbk.rand()-0.5)*0.12*(W/H if H>W else 1)*1.6
        r=(34+rbk.rand()*60)*U; col=[(255,176,92),(255,196,120),(255,160,80),(255,212,150)][rbk.randint(4)]
        BOK.append((x,y,r,col,0.30+rbk.rand()*0.25,rbk.rand()*6.28,0.5+rbk.rand()*0.8,(rbk.rand()-0.5)*8*U))
def bok_sprite(r,col):
    n=int(r*1.6)+3; yy_,xx_=np.mgrid[-n:n+1,-n:n+1].astype(np.float32); d_=np.sqrt(xx_**2+yy_**2)/r
    a=1/(1+np.exp((d_-0.82)*9))                      # soft-edged disc, no hard rim
    return a[...,None]*np.array(col[::-1],np.float32)[None,None,:]
BSPR=[bok_sprite(b[2],b[3]) for b in BOK]
def bokeh(img,t):
    if t<T_ON: return img
    pw=ease((t-T_ON)/0.25); L=np.zeros_like(img)
    for (x,y,r,col,a,ph,fr,vx),sp in zip(BOK,BSPR):
        al=pw*a*(0.75+0.25*math.sin(t*fr*2.2+ph)); cx=int(x*W+vx*(t-T_ON)); cy=int(y*H-6*U*(t-T_ON)); n=sp.shape[0]//2
        x0,y0=cx-n,cy-n; x1,y1=x0+sp.shape[1],y0+sp.shape[0]
        sx0,sy0=max(0,-x0),max(0,-y0); X0,Y0=max(0,x0),max(0,y0); X1,Y1=min(W,x1),min(H,y1)
        if X1<=X0 or Y1<=Y0: continue
        L[Y0:Y1,X0:X1]+=sp[sy0:sy0+Y1-Y0,sx0:sx0+X1-X0]*al
    L=np.clip(L,0,255)
    return 255-(255-img)*(255-L)/255.0      # screen
def draw_tpl(base,t): pass
T_TAP=T_ON-0.3; T_DOT=T_ON+1.0; T_CARD=T_ON+1.25; T_CTA=T_ON+2.6; T_PRESS=T_CTA+1.3
def frame(i):
    t=i/FPS
    img=bg(t)*VIG
    if TPL: img=bokeh(img,t)
    fi=ease(t/0.35); img=img*fi
    base=Image.fromarray(np.clip(img,0,255).astype(np.uint8)[:,:,::-1]).convert('RGBA')
    if TPL: draw_tpl(base,t)
    if os.environ.get('NOUI'): return base.convert('RGB')
    lx,ly=xs[i],ys[i]
    if t<T_ON+0.15:
        a=ease((t-0.3)/0.3)*(1-ease((t-T_ON+0.2)/0.18)); paste(base,LB,LBX+LB.width/2,LBY+LB.height/2-12*ease((t-T_ON+0.2)/0.18),1,a)
    if t>T_ON+0.3:
        u=(t-T_ON-0.3)/0.3; paste(base,LA,LBX+LA.width/2,LBY+LA.height/2+10*(1-ease(u)),1,ease(u))
    if T_TAP-0.25<t<T_ON+0.6:
        u=(t-(T_TAP-0.25))/0.25; paste(base,tapdot(30*SC,1),lx,ly,0.6+0.4*ease(u)-0.12*ease((t-T_ON+0.1)/0.1),min(1,ease(u))*(1-ease((t-T_ON)/0.25)))
        if t>T_ON-0.05:
            v=(t-T_ON+0.05)/0.55; paste(base,ring((30+150*ease(v))*SC,1-v,3),lx,ly,1,1-ease(v))
    dx,dy=lx,ly
    if t>T_DOT:
        u=(t-T_DOT)/0.3; paste(base,DOT,dx,dy,eob(u,2.0),min(1,u*3))
        ph=((t-T_DOT)%1.8)/1.8
        if t>T_DOT+0.3: paste(base,ring(13*SC*(1+1.3*ph),0.8,2),dx,dy,1,(1-ph)*0.7)
    cw,ch=CARD.size; vw,vh=cw-2*CP,ch-2*CP; mg=36*SC; G=118*SC
    if dx>W*0.6: cx=dx-56*SC-vw/2
    elif dx<W*0.4: cx=dx+56*SC+vw/2
    else: cx=dx
    cx=min(W-mg-vw/2,max(mg+vw/2,cx)); cy=dy-G-vh/2
    if t>T_DOT+0.12:
        if cx-vw/2+20*SC<=dx<=cx+vw/2-20*SC: P=[(dx,dy),(dx,cy+vh/2)]
        else: ex=cx+vw/2 if dx>cx else cx-vw/2; P=[(dx,dy),(dx,cy),(ex,cy)]
        seg=[math.dist(P[k],P[k+1]) for k in range(len(P)-1)]; Lt=sum(seg)*ease((t-T_DOT-0.12)/0.32); Q=[P[0]]
        for k,sg in enumerate(seg):
            if Lt<=0: break
            f_=min(1,Lt/sg); Q.append((lerp(P[k][0],P[k+1][0],f_),lerp(P[k][1],P[k+1][1],f_))); Lt-=sg
        lw=max(2,int(2.2*SC)); r0=DOT.width/2
        ov=Image.new('RGBA',base.size,(0,0,0,0)); od=ImageDraw.Draw(ov)
        if len(Q)>1: od.line([(int(q[0]),int(q[1])) for q in Q],fill=(248,244,238,235),width=lw,joint='curve')
        od.ellipse((dx-r0,dy-r0,dx+r0,dy+r0),fill=(0,0,0,0)); base.alpha_composite(ov)
        paste(base,DOT,dx,dy,1,1)
    if t>T_CARD:
        u=(t-T_CARD)/0.45; s=0.94+0.06*eob(u,1.6)
        paste(base,CARD,cx,cy+(CP*0)+14*SC*(1-ease(u)),s,min(1,u*2.2))
    if t>T_CTA:
        u=(t-T_CTA)/0.55; pr=1.0
        if t>T_PRESS: v=(t-T_PRESS)/0.22; pr=1-0.05*math.sin(math.pi*min(1,v))
        # hang & settle: damped swing about the hole
        ang=7.0*math.exp(-3.2*max(0,t-T_CTA))*math.cos(7.5*max(0,t-T_CTA))
        spr=CTA
        if abs(pr-1)>1e-3: spr=spr.resize((int(spr.width*pr),int(spr.height*pr)),Image.LANCZOS)
        piv=(CPIV[0]*pr,CPIV[1]*pr)
        rot=spr.rotate(ang,resample=Image.BICUBIC,center=piv)
        # place so the tag body (not the string) is centred at (W/2,CTY)
        bodyc=COFF
        X=W/2-bodyc[0]*pr; Y=CTY-bodyc[1]*pr+60*SC*(1-eob(u,1.3))
        op=min(1,u*2.5)
        if op<0.999: rot=rot.copy(); rot.putalpha(rot.split()[3].point(lambda v:int(v*op)))
        base.alpha_composite(rot,(int(round(X)),int(round(Y))))
        if T_PRESS-0.3<t<T_PRESS+0.7:
            fx=W/2+CTA.width*0.22; u2=(t-T_PRESS+0.3)/0.3
            paste(base,tapdot(28*SC,1),fx,CTY+8,0.7+0.3*ease(u2),min(1,ease(u2))*(1-ease((t-T_PRESS)/0.3)))
            if t>T_PRESS: v=(t-T_PRESS)/0.6; paste(base,ring((28+90*ease(v))*SC,1-v,3),fx,CTY+8,1,1-ease(v))
    return base.convert('RGB')
json.dump({'T_ON':T_ON,'DUR':DUR,'T_CTA':T_CTA},open(OUT+'.json','w'))
if ONLY:
    for i in ONLY: frame(i).save(f'{OUT}_{i:03d}.png')
    sys.exit()
enc=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-c:v','libx264','-pix_fmt','yuv420p','-crf','17','-preset','medium','-movflags','+faststart',OUT],stdin=subprocess.PIPE)
for i in range(NF): enc.stdin.write(np.asarray(frame(i)).tobytes())
enc.stdin.close(); enc.wait()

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
ZR=float(os.environ.get('ZR','0.010'))   # zoom per second, constant -> seamless across the match cut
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
xs=np.array([p[0] if p else np.nan for p in TR]); ys=np.array([p[1] if p else np.nan for p in TR]); ws=np.array([p[2] if p else np.nan for p in TR])
for a in (xs,ys,ws):
    idx=np.arange(NF); ok=~np.isnan(a); a[:]=np.interp(idx,idx[ok],a[ok])
def sm(a,r=7): k=np.ones(2*r+1)/(2*r+1); p=np.pad(a,r,mode='edge'); return np.convolve(p,k,'valid')
xs,ys,ws=sm(xs),sm(ys),sm(ws)
print('T_ON',round(T_ON,3),'DUR',round(DUR,3),'lamp0',first, file=sys.stderr)
json.dump({'T_ON':T_ON,'DUR':DUR},open(OUT+'.json','w'))
yy,xx=np.mgrid[0:H,0:W].astype(np.float32)
VIG=(1-0.22*np.clip(((xx-W/2)/(W*0.75))**2+((yy-H/2)/(H*0.75))**2,0,1))[...,None]
# ---------- UI sprites ----------
SC={'916':1.0,'11':0.82,'169':0.82}[FMT]; CS=1.15
def rr(w,h,r,fill,ss=2):
    im=Image.new('RGBA',(w*ss,h*ss),(0,0,0,0)); ImageDraw.Draw(im).rounded_rectangle((0,0,w*ss-1,h*ss-1),r*ss,fill=fill); return im.resize((w,h),Image.LANCZOS)
def label(txt):
    f=font(40*SC,700); bb=f.getbbox(txt); tw=bb[2]-bb[0]; th=int(56*SC); pw=int(tw+44*SC)
    im=rr(pw,th,th//2,(0,0,0,120)); d=ImageDraw.Draw(im); d.text(((pw-tw)/2-bb[0],(th-(bb[3]-bb[1]))/2-bb[1]),txt,font=f,fill=(255,255,255,255)); return im
LB,LA=label('Before'),label('After')
LBX,LBY={'916':(64,300),'11':(48,48),'169':(56,52)}[FMT]
def shadow(im,rad=14,off=6,a=70):
    w,h=im.size; p=rad*2; S=Image.new('RGBA',(w+2*p,h+2*p+off),(0,0,0,0))
    al=im.split()[3].point(lambda v:v*a//255); sh=Image.new('RGBA',im.size,(0,0,0,255)); sh.putalpha(al)
    S.paste(sh,(p,p+off),sh); S=S.filter(ImageFilter.GaussianBlur(rad)); S.alpha_composite(im,(p,p)); return S,p
# product card
def card():
    s=SC*CS; th=int(132*s); pad=int(18*s); w=int(720*s); h=th+2*pad
    im=rr(w,h,int(18*s),(255,255,255,250)); d=ImageDraw.Draw(im)
    pt=Image.open(D+'dl/img/01.png').convert('RGB'); m=min(pt.size); pt=pt.crop(((pt.width-m)//2,(pt.height-m)//2,(pt.width+m)//2,(pt.height+m)//2)).resize((th,th),Image.LANCZOS)
    mk=rr(th,th,int(12*s),(255,255,255,255)); im.paste(pt,(pad,pad),mk.split()[3])
    x=pad+th+int(20*s); f1=font(25*s,500); f2=font(29*s,700); f3=font(36*s,800)
    d.text((x,pad+int(4*s)),'【1月中発送予定】',font=f1,fill=(130,130,130,255))
    d.text((x,pad+int(40*s)),'マッシュルーム ムードライト［7色］',font=f2,fill=(30,30,30,255))
    d.text((x,pad+int(82*s)),'¥4,890',font=f3,fill=(20,20,20,255))
    # chevron
    cx=w-int(30*s); cy=h//2; L=int(10*s); d.line([(cx-L//2,cy-L),(cx+L//2,cy),(cx-L//2,cy+L)],fill=(150,150,150,255),width=max(2,int(3*s)),joint='curve')
    return shadow(im,int(16*s),int(6*s),80)
CARD,CP=card()
def dot():
    r=int(26*SC); ss=4; im=Image.new('RGBA',(2*r*ss,2*r*ss),(0,0,0,0)); d=ImageDraw.Draw(im)
    d.ellipse((0,0,2*r*ss-1,2*r*ss-1),fill=BLUE+(255,)); d.ellipse((3*ss,3*ss,2*r*ss-1-3*ss,2*r*ss-1-3*ss),outline=(255,255,255,255),width=int(3*ss))
    L=int(r*0.5*ss); c=r*ss; w=int(4*ss)
    d.rectangle((c-L,c-w//2,c+L,c+w//2),fill=(255,255,255,255)); d.rectangle((c-w//2,c-L,c+w//2,c+L),fill=(255,255,255,255))
    return im.resize((2*r,2*r),Image.LANCZOS)
DOT=dot()
def cta():
    s=SC*(1.0 if FMT!='169' else 0.95); w=int({'916':820,'11':760,'169':700}[FMT]*SC/ (1 if FMT=='916' else 0.82)*(0.82 if FMT!='916' else 1)); h=int(112*s)
    im=rr(w,h,h//2,BLUE+(255,)); d=ImageDraw.Draw(im); f=font(42*s,800); txt='照明でムード演出'
    bb=f.getbbox(txt); tw=bb[2]-bb[0]; gap=int(22*s); cw=int(14*s); tot=tw+gap+cw; x0=(w-tot)/2
    d.text((x0-bb[0],(h-(bb[3]-bb[1]))/2-bb[1]),txt,font=f,fill=(255,255,255,255))
    cx=x0+tw+gap+cw/2; cy=h/2; L=int(13*s); d.line([(cx-L*0.55,cy-L),(cx+L*0.45,cy),(cx-L*0.55,cy+L)],fill=(255,255,255,255),width=max(3,int(5*s)),joint='curve')
    return shadow(im,int(18*s),int(8*s),90)
CTA,CTP=cta()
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
T_TAP=T_ON-0.3; T_DOT=T_ON+1.0; T_CARD=T_ON+1.25; T_CTA=T_ON+2.6; T_PRESS=T_CTA+1.3
def frame(i):
    t=i/FPS
    img=bg(t)*VIG
    fi=ease(t/0.35); img=img*fi
    base=Image.fromarray(np.clip(img,0,255).astype(np.uint8)[:,:,::-1]).convert('RGBA')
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
        u=(t-T_DOT)/0.35; paste(base,DOT,dx,dy,eob(u,2.2),min(1,u*3))
        ph=((t-T_DOT)%1.6)/1.6
        if t>T_DOT+0.3: paste(base,ring(26*SC*(1+1.0*ph),0.8,3),dx,dy,1,(1-ph)*0.8)
    if t>T_CARD:
        u=(t-T_CARD)/0.45; cw,ch=CARD.size; vw,vh=cw-2*CP,ch-2*CP; mg=36*SC
        if dx>W*0.6: cx=dx-40*SC-vw/2
        elif dx<W*0.4: cx=dx+40*SC+vw/2
        else: cx=dx
        cx=min(W-mg-vw/2,max(mg+vw/2,cx)); cy=dy-46*SC-vh/2
        cx+=0; cy+=CP*0  # sprite centre == visual centre (shadow pad symmetric except offset)
        s=0.82+0.18*eob(u,1.6); ox=(dx-cx)*(1-s); oy=(dy-cy)*(1-s)
        paste(base,CARD,cx+ox,cy+oy,s,min(1,u*2.2))
    if t>T_CTA:
        u=(t-T_CTA)/0.5; pr=1.0
        if t>T_PRESS: v=(t-T_PRESS)/0.22; pr=1-0.05*math.sin(math.pi*min(1,v))
        paste(base,CTA,W/2,CTY+60*SC*(1-eob(u,1.3)),pr,min(1,u*2.5))
        if T_PRESS-0.3<t<T_PRESS+0.7:
            fx=W/2+CTA.width*0.36; u2=(t-T_PRESS+0.3)/0.3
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

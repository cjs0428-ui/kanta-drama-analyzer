import numpy as np,cv2,sys,subprocess,math
from PIL import Image,ImageDraw,ImageFont,ImageFilter
D='/tmp/claude-0/s/916618789697/scratchpad/xmas/'
FP='/tmp/claude-0/s/916618789697/scratchpad/fonts/NotoSansJP-VF.ttf'
FMT=sys.argv[1]; OUT=sys.argv[2]; ONLY=[int(x) for x in sys.argv[3:]]
W,H={'916':(1080,1920),'11':(1080,1080),'169':(1920,1080)}[FMT]
FPS=30; DUR=10.0; NF=int(DUR*FPS)
BLUE=(53,197,240)
def font(fs,wt): f=ImageFont.truetype(FP,int(round(fs))); f.set_variation_by_axes([wt]); return f
def ease(x): x=min(1,max(0,x)); return x*x*(3-2*x)
def eob(x,k=1.70158):  # ease out back
    x=min(1,max(0,x)); x-=1; return 1+x*x*((k+1)*x+k)
def lerp(a,b,t): return a+(b-a)*t
# ---------- masters (linear) ----------
def lin(p): return (cv2.imread(p)[:,:,::-1].astype(np.float32)/255)**2.2
DK=lin(D+'work/dark_m.png'); AF=lin(D+'work/after_m.png'); MH,MW=DK.shape[:2]
LIGHT=AF-DK
LX,LY=0.7013*MW,0.4828*MH
# bloom: blurred bright warm part of the light layer
br=np.clip(LIGHT-0.15,0,None); BLOOM=cv2.GaussianBlur(br,(0,0),60)*0.9+cv2.GaussianBlur(br,(0,0),18)*0.5
# city twinkle: small bright spots in window region of dark master
lum=DK.mean(2); wm=np.zeros((MH,MW),np.uint8); cv2.rectangle(wm,(0,0),(int(0.40*MW),int(0.42*MH)),1,-1)
spots=((lum>0.10)&(wm>0)).astype(np.uint8)
n,lab=cv2.connectedComponents(spots); rs=np.random.RandomState(7)
grp=rs.randint(0,6,n); grp[0]=-1; GL=grp[lab]; SPOT=DK*spots[...,None]
PH=rs.rand(6)*6.28; SP=0.6+rs.rand(6)*0.9
# ---------- camera ----------
T_TAP=1.70; T_ON=1.95
def cam(t):
    if FMT=='916':
        if t<T_ON: u=ease(t/T_ON); cx=lerp(1150,2010,u); z=lerp(1.06,1.0,u)
        else: u=ease((t-T_ON)/(DUR-T_ON)); cx=lerp(2010,2140,u); z=lerp(1.0,1.22,u)
        cy=lerp(1200,1150,ease(t/DUR)); cw=MH*(W/H)/z
    elif FMT=='11':
        if t<T_ON: u=ease(t/T_ON); cx=lerp(1450,1840,u); z=lerp(1.05,1.0,u)
        else: u=ease((t-T_ON)/(DUR-T_ON)); cx=lerp(1840,1960,u); z=lerp(1.0,1.14,u)
        cy=lerp(1200,1170,ease(t/DUR)); cw=MH/z
    else:
        if t<T_ON: u=ease(t/T_ON); cx=lerp(1600,1600,u); z=lerp(1.04,1.0,u); cy=lerp(1150,1200,u)
        else: u=ease((t-T_ON)/(DUR-T_ON)); cx=lerp(1600,1840,u); z=lerp(1.0,1.15,u); cy=lerp(1200,1170,u)
        cw=MW/z
    s=cw/W; cx=min(max(cx,s*W/2),MW-s*W/2); cy=min(max(cy,s*H/2),MH-s*H/2)
    return cx,cy,s
def warp(img,c):
    cx,cy,s=c; M=np.array([[s,0,cx-s*W/2],[0,s,cy-s*H/2]],np.float32)
    return cv2.warpAffine(img,M,(W,H),flags=cv2.INTER_LINEAR|cv2.WARP_INVERSE_MAP,borderMode=cv2.BORDER_REFLECT)
def to_scr(x,y,c): cx,cy,s=c; return (x-(cx-s*W/2))/s,(y-(cy-s*H/2))/s
# ---------- lamp intensity ----------
FL=[0.0,0.55,0.12,0.0,0.7,0.95,1.0]
def lamp_I(t):
    if t<T_ON: return 0.0
    k=int((t-T_ON)*FPS)
    if k<len(FL): return FL[k]
    return 1.0+0.05*math.exp(-(t-T_ON-0.23)*3.5)+0.015*math.sin((t-T_ON)*2.4)
def reveal_R(t): return 0 if t<T_ON else min(3.0,(t-T_ON)/0.32*1.2)
yy,xx=np.mgrid[0:H,0:W].astype(np.float32)
VIG=(1-0.38*np.clip(((xx-W/2)/(W*0.75))**2+((yy-H/2)/(H*0.75))**2,0,1))[...,None]
GR=[np.random.RandomState(i).randn(H,W,1).astype(np.float32)*2.2 for i in range(4)]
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
# ---------- timeline ----------
T_DOT=3.35; T_CARD=3.6; T_CTA=5.3; T_PRESS=6.6
def frame(i):
    t=i/FPS; c=cam(t)
    dk=warp(DK,c); li=warp(LIGHT,c); bl=warp(BLOOM,c)
    lx,ly=to_scr(LX,LY,c)
    I=lamp_I(t); R=reveal_R(t)
    d=np.sqrt((xx-lx)**2+(yy-ly)**2)/H
    rv=np.clip((R-d)/0.35,0,1)[...,None] if I>0 else 0
    img=dk+li*(I*rv)+bl*(I*rv*(0.22+0.28*max(0,1.0-(t-T_ON)/1.0)) if t>T_ON else 0)
    # twinkle
    if True:
        g=np.array([0.10*math.sin(t*SP[k]*3+PH[k]) for k in range(6)]+[0],np.float32)
        tw=warp((SPOT*g[GL][...,None]).astype(np.float32),c) if i%2==0 or True else 0
        img=img+tw
    # fade in from black
    fi=ease(t/0.45); img=img*fi
    img=np.where(img<0.8,img,0.8+0.2*(1-np.exp(-(img-0.8)/0.2)))
    o=np.clip(img,0,1)**(1/2.2)*255*VIG+GR[i%4]
    base=Image.fromarray(np.clip(o,0,255).astype(np.uint8)).convert('RGBA')
    # labels
    if t<T_ON+0.15:
        a=ease((t-0.35)/0.3)*(1-ease((t-T_ON+0.2)/0.18)); paste(base,LB,LBX+LB.width/2,LBY+LB.height/2-12*ease((t-T_ON+0.2)/0.18),1,a)
    if t>T_ON+0.3:
        u=(t-T_ON-0.3)/0.3; paste(base,LA,LBX+LA.width/2,LBY+LA.height/2+10*(1-ease(u)),1,ease(u))
    # tap cue on lamp
    if T_TAP-0.25<t<T_ON+0.6:
        u=(t-(T_TAP-0.25))/0.25; paste(base,tapdot(30*SC,1),lx,ly,0.6+0.4*ease(u)-0.12*ease((t-T_ON+0.1)/0.1),min(1,ease(u))*(1-ease((t-T_ON)/0.25)))
        if t>T_ON-0.05:
            v=(t-T_ON+0.05)/0.55; paste(base,ring((30+150*ease(v))*SC,1-v,3),lx,ly,1,1-ease(v))
    # tag dot + card
    dx,dy=lx,ly-8*SC
    if t>T_DOT:
        u=(t-T_DOT)/0.35; paste(base,DOT,dx,dy,eob(u,2.2),min(1,u*3))
        ph=((t-T_DOT)%1.6)/1.6
        if t>T_DOT+0.3: paste(base,ring(26*SC*(1+1.0*ph),0.8,3),dx,dy,1,(1-ph)*0.8)
    if t>T_CARD:
        u=(t-T_CARD)/0.45; cw,ch=CARD.size
        cx=min(W-cw/2+CP-36*SC, max(cw/2-CP+36*SC, dx-cw/2+CP+70*SC)); cy=dy-ch/2+CP-40*SC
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
if ONLY:
    for i in ONLY: frame(i).save(f'{OUT}_{i:03d}.png')
    sys.exit()
enc=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-c:v','libx264','-pix_fmt','yuv420p','-crf','17','-preset','medium','-movflags','+faststart',OUT],stdin=subprocess.PIPE)
for i in range(NF): enc.stdin.write(np.asarray(frame(i)).tobytes())
enc.stdin.close(); enc.wait()

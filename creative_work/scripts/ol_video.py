import sys,math,subprocess,json
sys.path.insert(0,'/tmp/claude-0/s/916618789697/scratchpad/scripts')
from ol_data import *
import numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageFilter
FMT,OUT=sys.argv[1],sys.argv[2]; ONLY=[int(a) for a in sys.argv[3:]]
W,H={'916':(1080,1920),'11':(1080,1080),'169':(1920,1080)}[FMT]; FPS=30
U=min(W,H)/1080
def font(fs,wt): f=ImageFont.truetype(FP,int(round(fs))); f.set_variation_by_axes([wt]); return f
def ease(x): x=min(1,max(0,x)); return x*x*(3-2*x)
def eout(x): x=min(1,max(0,x)); return 1-(1-x)**3
def eob(x,k=1.7): x=min(1,max(0,x)); x-=1; return 1+x*x*((k+1)*x+k)
def rr(w,h,r,fill,ss=3):
    im=Image.new('RGBA',(w*ss,h*ss),(0,0,0,0)); ImageDraw.Draw(im).rounded_rectangle((0,0,w*ss-1,h*ss-1),r*ss,fill=fill); return im.resize((w,h),Image.LANCZOS)
def shadow(im,rad,off,a):
    w,h=im.size; p=rad*2; S=Image.new('RGBA',(w+2*p,h+2*p+off),(0,0,0,0))
    sh=Image.new('RGBA',im.size,(60,45,30,255)); sh.putalpha(im.split()[3].point(lambda v:v*a//255))
    S.paste(sh,(p,p+off),sh); S=S.filter(ImageFilter.GaussianBlur(rad)); S.alpha_composite(im,(p,p)); return S,p
def paste(base,im,cx,cy,sc=1.0,op=1.0):
    if op<=0.01: return
    if abs(sc-1)>1e-3: im=im.resize((max(1,int(im.width*sc)),max(1,int(im.height*sc))),Image.LANCZOS)
    if op<0.999: im=im.copy(); im.putalpha(im.split()[3].point(lambda v:int(v*op)))
    base.alpha_composite(im,(int(round(cx-im.width/2)),int(round(cy-im.height/2))))
def text_im(txt,fs,wt,col):
    f=font(fs,wt); bb=f.getbbox(txt); im=Image.new('RGBA',(bb[2]-bb[0]+4,bb[3]-bb[1]+4),(0,0,0,0))
    ImageDraw.Draw(im).text((2-bb[0],2-bb[1]),txt,font=f,fill=col+(255,)); return im
def cover(img,w,h,fx=0.5,fy=0.5):
    iw,ih=img.size; s=max(w/iw,h/ih); nw,nh=int(iw*s+0.5),int(ih*s+0.5); im=img.resize((nw,nh),Image.LANCZOS)
    x0=int(min(max(fx*nw-w/2,0),nw-w)); y0=int(min(max(fy*nh-h/2,0),nh-h)); return im.crop((x0,y0,x0+w,y0+h))
PH={p['id']:Image.open(D+'img/'+p['img']).convert('RGB') for p in P}
# pre-zoomed covers (1.10x) so Ken Burns can crop inside
def kb(p,w,h,t,dur,z0=1.0,z1=1.08):
    big=KB[(p['id'],w,h)]; z=z0+(z1-z0)*ease(t/dur); bw,bh=big.size; cw,ch=int(bw/1.10*z0/z*1.0),int(bh/1.10*z0/z)
    cw,ch=int(w*1.10/z*bw/(w*1.10)),int(h*1.10/z*bh/(h*1.10))
    x0=(bw-cw)//2; y0=(bh-ch)//2; return big.crop((x0,y0,x0+cw,y0+ch)).resize((w,h),Image.BILINEAR)
KB={}
BOX={'916':(64,300,952,952),'11':(0,0,W,H),'169':(W-80-920,80,920,920)}[FMT]; BR=int({'916':28,'11':0,'169':28}[FMT])
for p in P: KB[(p['id'],BOX[2],BOX[3])]=cover(PH[p['id']],int(BOX[2]*1.10),int(BOX[3]*1.10),p['fx'],p['fy'])
BMASK=rr(BOX[2],BOX[3],max(1,BR),(255,255,255,255)).split()[3] if BR else None
# ---------- timeline ----------
T1=2.3; TP=1.15; T2=T1+TP*6; T3=T2+2.4; T4=T3+2.6; DUR=T4
print('DUR',DUR,file=sys.stderr)
# ---- scene 1 assets: split layout ----
if FMT=='916': PANEL=(0,0,W,700); PHOTO=(0,700,W,H-700)
elif FMT=='11': PANEL=(0,0,W,400); PHOTO=(0,400,W,H-400)
else: PANEL=(0,0,860,H); PHOTO=(860,0,W-860,H)
hero=P[0]; HERO=cover(PH[hero['id']],int(PHOTO[2]*1.08),int(PHOTO[3]*1.08),0.5,0.55)
HS={'916':92,'11':74,'169':84}[FMT]*1.0
H1=text_im(C['h1'],HS,800,INK); H2=text_im(C['h2'],HS,800,BLUE)
def pill_im(txt,fs,fill,col,padx=None,h=None):
    t=text_im(txt,fs,700,col); h=h or int(fs*1.9); padx=padx or int(fs*0.8); im=rr(t.width+2*padx,h,h//2,fill+(255,)); im.alpha_composite(t,(padx,(h-t.height)//2)); return im
TAG=pill_im(C['tag'],{'916':30,'11':26,'169':30}[FMT],BLUE,(255,255,255))
if FMT=='916': TX,TY=72,250
elif FMT=='11': TX,TY=60,56
else: TX,TY=96,300
# ---- scene 2 product card ----
def pcard(p):
    s={'916':1.25,'11':1.0,'169':1.05}[FMT]; w=int({'916':W-128,'11':W-112,'169':760}[FMT]); h=int(150*s)
    im=rr(w,h,int(22*s),(255,255,255,245)); d=ImageDraw.Draw(im); pad=int(30*s)
    d.text((pad,int(24*s)),p['name'],font=font(30*s,600),fill=INK2+(255,))
    multi=p['id']!=2226438; badge=('最大' if multi else '')+f"{p['off']}%OFF"
    b=pill_im(badge,26*s,RED,(255,255,255),padx=int(14*s),h=int(48*s)); b=rr(b.width,b.height,int(8*s),RED+(255,)); bt=text_im(badge,26*s,800,(255,255,255)); b.alpha_composite(bt,((b.width-bt.width)//2,(b.height-bt.height)//2))
    im.alpha_composite(b,(pad,int(80*s)))
    pr=text_im(yen(p['price'])+('〜' if multi else ''),44*s,800,INK); im.alpha_composite(pr,(pad+b.width+int(16*s),int(80*s)+(b.height-pr.height)//2))
    return shadow(im,int(18*s),int(8*s),70)[0]
CARDS=[pcard(p) for p in P]
CARD_C={'916':(W/2,1400),'11':(W/2,H-140),'169':(96+380,H/2+40)}[FMT]
# counter dots
# ---- scene 3 calendar ----
def calendar(sel_a):
    s={'916':1.2,'11':0.9,'169':0.9}[FMT]; cw,ch=int(760*s),int(600*s)
    im=rr(cw,ch,int(28*s),(255,255,255,255)); d=ImageDraw.Draw(im)
    hd=text_im('2026年12月',34*s,800,INK); im.alpha_composite(hd,((cw-hd.width)//2,int(30*s)))
    wk='日月火水木金土'; gx=int(40*s); gw=(cw-2*gx)/7; gy=int(110*s); rh=int(82*s)
    for i,c in enumerate(wk):
        t=text_im(c,22*s,600,(RED if i==0 else (BLUE if i==6 else GREY))); im.alpha_composite(t,(int(gx+gw*i+gw/2-t.width/2),gy))
    pos={}
    for dday in range(1,32):
        idx=dday+1  # Dec 1 2026 = Tue -> index 2
        r,c=divmod(idx,7); cx=gx+gw*c+gw/2; cy=gy+int(50*s)+r*rh+rh/2-int(10*s); pos[dday]=(cx,cy)
        active=dday>=16
        if dday==30 and sel_a>0:
            R=int(30*s*eob(sel_a,2.0)); d.ellipse((cx-R,cy-R,cx+R,cy+R),fill=BLUE+(255,))
        col=(255,255,255) if (dday==30 and sel_a>0.4) else (INK if active else (190,186,180))
        t=text_im(str(dday),26*s,700 if active else 400,col); im.alpha_composite(t,(int(cx-t.width/2),int(cy-t.height/2)))
    return im,pos
CAL_C={'916':(W/2,800),'11':(W/2,430),'169':(W*0.34,H/2)}[FMT]
SUBI=text_im(C['sub'],{'916':60,'11':48,'169':56}[FMT],800,INK)
CHIPS=[]
for c in C['chips']:
    fs={'916':32,'11':26,'169':30}[FMT]; t=text_im(c,fs,600,INK2); h=int(fs*1.8); im=rr(t.width+int(fs*1.4),h,h//2,LINE+(255,)); im2=rr(im.width-4,h-4,(h-4)//2,(255,255,255,255)); im.alpha_composite(im2,(2,2)); im.alpha_composite(t,((im.width-t.width)//2,(h-t.height)//2)); CHIPS.append(im)
SUB_C={'916':(W/2,1360),'11':(W/2,850),'169':(W*0.78,H/2-60)}[FMT]
# ---- scene 4 end card = static image ----
END=Image.open(f'/tmp/claude-0/s/916618789697/scratchpad/outlet/out/ohouse_outlet_image_{FMT}.png').convert('RGBA').resize((W,H),Image.LANCZOS)
CTAR={'916':(64,1636,952,96),'11':(56,962,968,66),'169':(88,800,640,96)}[FMT]
CTAIM=END.crop((CTAR[0]-4,CTAR[1]-4,CTAR[0]+CTAR[2]+4,CTAR[1]+CTAR[3]+4))
def ring(r,a,wd=4):
    R=int(r)+wd+2; im=Image.new('RGBA',(2*R,2*R),(0,0,0,0)); ImageDraw.Draw(im).ellipse((R-r,R-r,R+r,R+r),outline=(255,255,255,int(255*a)),width=wd); return im
def tapdot(r,a,col=(255,255,255)):
    R=int(r)+2; im=Image.new('RGBA',(2*R,2*R),(0,0,0,0)); ImageDraw.Draw(im).ellipse((R-r,R-r,R+r,R+r),fill=col+(int(170*a),)); return im
BGI=Image.new('RGBA',(W,H),BG+(255,))
def frame(i):
    t=i/FPS; base=BGI.copy()
    if t<T1+0.25:
        u=t
        ph=HERO; z=1.0+0.06*ease(u/(T1+0.25)); pw,phh=PHOTO[2],PHOTO[3]; cw,ch=int(ph.width/z/1.08*1.08*1.0/1.0),0
        cw,ch=int(pw*1.08/z),int(phh*1.08/z); x0=(ph.width-cw)//2; y0=(ph.height-ch)//2
        base.paste(ph.crop((x0,y0,x0+cw,y0+ch)).resize((pw,phh),Image.BILINEAR),(PHOTO[0],PHOTO[1]))
        a=eout((t-0.15)/0.35); paste(base,TAG,TX+TAG.width/2,TY+TAG.height/2+20*(1-a),1,a)
        gap=int(HS*0.28)
        y1=TY+TAG.height+int(HS*0.55); a1=eout((t-0.3)/0.45); paste(base,H1,TX+H1.width/2,y1+H1.height/2+30*(1-a1),1,a1)
        y2=y1+H1.height+gap; a2=eout((t-0.6)/0.45); paste(base,H2,TX+H2.width/2,y2+H2.height/2+30*(1-a2),1,a2)
        if FMT=='169':
            pass
    if T1<=t<T2+0.3:
        k=min(5,int((t-T1)/TP)); lt=t-T1-k*TP; bw,bh=BOX[2],BOX[3]
        cur=kb(P[k],bw,bh,lt,TP)
        sl=0.24
        if lt<sl and k>0:
            prev=kb(P[k-1],bw,bh,TP,TP); u=eout(lt/sl); x=int(bw*u)
            boxim=Image.new('RGB',(bw,bh)); 
            if bw-x>0: boxim.paste(prev.crop((x,0,bw,bh)),(0,0))
            if x>0: boxim.paste(cur.crop((0,0,x,bh)),(bw-x,0))
        else: boxim=cur
        lay=Image.new('RGBA',(W,H),(0,0,0,0)); lay.paste(BGI,(0,0))
        if BMASK is not None:
            sh,pp=shadow(Image.merge('RGBA',(*boxim.split(),BMASK)),int(20*U),int(8*U),50); lay.alpha_composite(sh,(BOX[0]-pp,BOX[1]-pp))
        else: lay.paste(boxim,(BOX[0],BOX[1]))
        c=CARDS[k]
        if k==0: a=eout((t-T1-0.1)/0.3); paste(lay,c,CARD_C[0],CARD_C[1]+40*U*(1-a),1,a)
        else:
            if lt<0.14: paste(lay,CARDS[k-1],CARD_C[0],CARD_C[1],1,1-ease(lt/0.14))
            a=eout((lt-0.08)/0.22); paste(lay,c,CARD_C[0],CARD_C[1]+14*U*(1-a),1,a)
        n=6; r=int(7*U); gap=int(26*U); d=ImageDraw.Draw(lay)
        if FMT=='11': cx0=CARD_C[0]-gap*(n-1)/2; cy=CARD_C[1]-c.height/2-int(30*U); on,off=(255,255,255,255),(255,255,255,130)
        elif FMT=='916': cx0=W/2-gap*(n-1)/2; cy=BOX[1]+BOX[3]+int(40*U); on,off=BLUE+(255,),(200,194,186,255)
        else: cx0=CARD_C[0]-gap*(n-1)/2; cy=CARD_C[1]-c.height/2-int(40*U); on,off=BLUE+(255,),(200,194,186,255)
        for j in range(n):
            cx=cx0+gap*j; rr_=r if j==k else int(r*0.7); d.ellipse((cx-rr_,cy-rr_,cx+rr_,cy+rr_),fill=on if j==k else off)
        if FMT=='169':
            paste(lay,TAG,96+TAG.width/2,CARD_C[1]-c.height/2-int(110*U),1,1)
        fa=ease((t-T1)/0.25) if t<T1+0.25 else (1-ease((t-T2)/0.3) if t>T2 else 1)
        if fa<0.999: lay.putalpha(int(255*fa)) if False else None; base=Image.blend(base,lay,fa) if fa>0 else base
        else: base=lay
    if T2<=t<T3+0.25:
        u=eout((t-T2)/0.3)
        lt=t-T2; sel=ease((lt-1.0)/0.25)
        cal,pos=calendar(sel); cs,cp=shadow(cal,int(22*U),int(10*U),60)
        a=eout((lt-0.15)/0.4); paste(base,cs,CAL_C[0],CAL_C[1]+50*U*(1-a),0.96+0.04*a,a)
        ox=CAL_C[0]-cs.width/2+cp; oy=CAL_C[1]-cs.height/2+cp
        px,py=pos[30]; px+=ox; py+=oy
        if 0.7<lt<1.5:
            v=(lt-0.7)/0.3; paste(base,tapdot(30*U,1,(40,40,40)),px,py,0.7+0.3*ease(v),min(1,ease(v))*(1-ease((lt-1.05)/0.25)))
            if lt>1.0: w_=(lt-1.0)/0.5; paste(base,ring((30+70*ease(w_))*U,1-w_,int(4*U)).convert('RGBA'),px,py,1,1-ease(w_))
        sa=eob((lt-1.15)/0.35,1.6) if lt>1.15 else 0
        if sa>0:
            paste(base,SUBI,SUB_C[0],SUB_C[1],0.85+0.15*sa,min(1,(lt-1.15)/0.2))
            tw=sum(c.width for c in CHIPS)+int(16*U)*(len(CHIPS)-1); x=SUB_C[0]-tw/2
            for j,c in enumerate(CHIPS):
                aa=eout((lt-1.4-0.1*j)/0.3); paste(base,c,x+c.width/2,SUB_C[1]+SUBI.height/2+int(28*U)+c.height/2+16*U*(1-aa),1,aa); x+=c.width+int(16*U)
    if t>=T3:
        lt=t-T3; a=ease(lt/0.3); z=1.03-0.03*eout(lt/0.8)
        e=END if abs(z-1)<1e-3 else END.resize((int(W*z),int(H*z)),Image.BILINEAR).crop((int(W*(z-1)/2),int(H*(z-1)/2),int(W*(z-1)/2)+W,int(H*(z-1)/2)+H))
        if a<0.999: e=e.copy(); e.putalpha(int(255*a))
        base.alpha_composite(e)
        TPR=1.5
        if lt>TPR-0.2:
            v=(lt-TPR)/0.22; pr=1-0.04*math.sin(math.pi*min(1,max(0,v)))
            cx,cy=CTAR[0]+CTAR[2]/2,CTAR[1]+CTAR[3]/2
            if pr<0.999: 
                d=ImageDraw.Draw(base); d.rectangle((CTAR[0]-4,CTAR[1]-4,CTAR[0]+CTAR[2]+4,CTAR[1]+CTAR[3]+4),fill=BG+(255,)); paste(base,CTAIM,cx,cy,pr,1)
            fx=cx+CTAR[2]*0.3; u2=(lt-TPR+0.2)/0.2
            if lt<TPR+0.6:
                paste(base,tapdot(26*U,1),fx,cy,0.7+0.3*ease(u2),min(1,ease(u2))*(1-ease((lt-TPR)/0.3)))
                if lt>TPR: w_=(lt-TPR)/0.6; paste(base,ring((26+80*ease(w_))*U,1-w_,int(4*U)),fx,cy,1,1-ease(w_))
    return base.convert('RGB')
json.dump({'DUR':DUR,'T1':T1,'TP':TP,'T2':T2,'T3':T3,'TAP':T2+1.0,'PRESS':T3+1.5},open(OUT+'.json','w'))
if ONLY:
    for i in ONLY: frame(i).save(f'{OUT}_{i:03d}.png')
    sys.exit()
NF=int(DUR*FPS)
enc=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-c:v','libx264','-pix_fmt','yuv420p','-crf','17','-preset','medium','-movflags','+faststart',OUT],stdin=subprocess.PIPE)
for i in range(NF): enc.stdin.write(np.asarray(frame(i)).tobytes())
enc.stdin.close(); enc.wait()

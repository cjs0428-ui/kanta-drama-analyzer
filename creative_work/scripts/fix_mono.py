import sys,json,subprocess,numpy as np,cv2
sys.path.insert(0,'/tmp/claude-0/s/916618789697/scratchpad/scripts')
from fx_scan import frames,pill_bbox
from PIL import Image,ImageFont,ImageDraw
FP='/tmp/claude-0/s/916618789697/scratchpad/fonts/NotoSansJP-VF.ttf'
NEW='追加15%OFF'
src,W,H,out=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),sys.argv[4]
REF=150; refbox=tuple(map(int,sys.argv[5].split(',')))  # search region for pill at REF
def font(fs,wt): f=ImageFont.truetype(FP,fs); f.set_variation_by_axes([wt]); return f
def inkbb(a,thr=60):
    ys,xs=np.where(a>thr); return xs.min(),ys.min(),xs.max(),ys.max()
def fit(t,wt,target_w):
    best=None
    for k in range(20,140):
        fs=k/2; f=font(fs,wt); im=Image.new('L',(800,200),0); ImageDraw.Draw(im).text((50,50),t,font=f,fill=255)
        x0,y0,x1,y1=inkbb(np.array(im)); w=x1-x0+1
        if best is None or abs(w-target_w)<abs(best[1]-target_w): best=(fs,w)
    return best[0]
def textlayer(t,fs,wt,ref_ink_left,ref_ink_top,mode='left',center_x=None):
    """returns (L mask, origin) such that '15%OFF' would have ink top at ref_ink_top; new text placed with ink-left at ref_ink_left or centered"""
    f=font(fs,wt)
    im=Image.new('L',(1000,300),0); ImageDraw.Draw(im).text((100,100),'15%OFF',font=f,fill=255); bx0,by0,_,_=inkbb(np.array(im))
    im2=Image.new('L',(1000,300),0); ImageDraw.Draw(im2).text((100,100),t,font=f,fill=255); a=np.array(im2); nx0,ny0,nx1,ny1=inkbb(a,1)
    # baseline shift so that 15%OFF top -> ref_ink_top
    oy=ref_ink_top-(by0-100)-100   # image row 0 maps to frame y = oy
    if mode=='left': ox=ref_ink_left-nx0
    else: ox=int(round(center_x-(nx0+nx1)/2))
    return a.astype(np.float32)/255,ox,oy,(nx0,ny0,nx1,ny1)
# ---------- pass 0: reference measurements
it=frames(src,W,H); f0=None
for i,fr in enumerate(it):
    if i==0: f0=fr.copy()
    if i==REF: fref=fr.copy(); break
it.close() if hasattr(it,'close') else None
# cover
a=f0.astype(int); bm=(a[:,:,2]>200)&(a[:,:,0]<140)&(a[:,:,1]>150); ys,xs=np.where(bm)
cx0,cy0,cx1,cy1=xs.min(),ys.min(),xs.max(),ys.max(); BLUE=tuple(int(v) for v in np.median(a[bm&(a[:,:,0]<80)],axis=0)) if (bm&(a[:,:,0]<80)).sum()>20 else (53,197,240)
cfs=fit('15%OFF',850,cx1-cx0+1)
cmask,cox,coy,cnb=textlayer(NEW,cfs,850,None,cy0,'center',(cx0+cx1)/2)
print('cover',(cx0,cy0,cx1,cy1),'fs',cfs,'blue',BLUE)
# pill
px,py,pw,ph=pill_bbox(fref,*refbox); O=fref[py:py+ph,px:px+pw].astype(np.float32)
g=O.mean(2); tx0,ty0,tx1,ty1=inkbb(g,140); PK=tuple(int(v) for v in np.median(O[g<60],axis=0))
pfs=fit('15%OFF',800,tx1-tx0+1)
pmask,pox,poy,pnb=textlayer(NEW,pfs,800,tx0,ty0,'left')
nw=tx0+(pnb[2]-pnb[0]+1)+(pw-1-tx1)
N=np.zeros((ph,nw,3),np.float32); N[:]=PK
# paste text mask into N (coords relative to pill)
for yy in range(ph):
    r=yy-poy
    if 0<=r<pmask.shape[0]:
        row=pmask[r, max(0,-pox):max(0,-pox)+nw]
        N[yy,:len(row)]=N[yy,:len(row)]*(1-row[:,None])+255*row[:,None]
print('pill',(px,py,pw,ph),'fs',pfs,'new w',nw,'pk',PK)
Image.fromarray(np.clip(N,0,255).astype(np.uint8)).resize((nw*4,ph*4),Image.NEAREST).save(out+'_newpill.png')
# ---------- pass 1: scan pill positions
tg=cv2.cvtColor(O.astype(np.uint8),cv2.COLOR_RGB2GRAY).astype(np.float32); wm=tg>128; dm=tg<60; den=tg[wm].mean()-tg[dm].mean()
PAD=pw+10; pos={}; allf=[]
def alpha_at(g,x,y):
    c=g[y:y+ph,x+PAD:x+PAD+pw] if False else None
for i,fr in enumerate(frames(src,W,H)):
    gg=cv2.cvtColor(fr,cv2.COLOR_RGB2GRAY).astype(np.float32); gp=cv2.copyMakeBorder(gg,0,0,PAD,0,cv2.BORDER_REPLICATE)
    r=cv2.matchTemplate(gp,tg,cv2.TM_CCOEFF_NORMED); _,mx,_,(x,y)=cv2.minMaxLoc(r); x-=PAD
    if mx>=0.8:
        c=gp[y:y+ph,x+PAD:x+PAD+pw]; a_=(c[wm].mean()-c[dm].mean())/den; pos[i]=[x,y,float(min(1,max(0,a_))),float(mx)]
json.dump(pos,open(out+'_pos.json','w'))
# fill low-alpha entrance frames: look backwards from each segment start, targeted search
starts=[i for i in sorted(pos) if i-1 not in pos]
need={}
for s in starts:
    x,y,a_,_=pos[s]
    if a_<0.95:
        for k in range(1,8): need[s-k]=(x,y,s)
if need:
    for i,fr in enumerate(frames(src,W,H)):
        if i in need:
            x,ys_,s=need[i]; gg=cv2.cvtColor(fr,cv2.COLOR_RGB2GRAY).astype(np.float32)
            best=None
            for yy in range(ys_,ys_+40):
                c=gg[yy:yy+ph,x:x+pw]; 
                if c.shape!=tg.shape: continue
                sc=np.corrcoef(c.ravel(),tg.ravel())[0,1]
                if best is None or sc>best[0]: best=(sc,yy)
            sc,yy=best; c=gg[yy:yy+ph,x:x+pw]; a_=(c[wm].mean()-c[dm].mean())/den
            if sc>0.3 and a_>0.02: pos[i]=[x,yy,float(min(1,a_)),float(sc)]
# exit extrapolation (pill partially off left edge)
for e in [i for i in sorted(pos) if i+1 not in pos]:
    if e-1 in pos and pos[e][0]<pos[e-1][0]-20:
        x1=pos[e][0]; d=pos[e][0]-pos[e-1][0]; k=e+1
        while True:
            d*=1.1; x1=int(x1+d)
            if x1+nw<=0 or k-e>4: break
            pos[k]=[x1,pos[e][1],1.0,0.0]; k+=1
print('pill frames',len(pos))
# ---------- pass 2: render
enc=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r','30','-i','-','-c:v','libx264','-pix_fmt','yuv420p','-crf','16','-preset','medium','-movflags','+faststart',out],stdin=subprocess.PIPE)
CW,CH_=cmask.shape[1],cmask.shape[0]; ncov=0
for i,fr in enumerate(frames(src,W,H)):
    F=fr.astype(np.float32)
    if i<130:
        a=fr.astype(int); bm=(a[:,:,2]>200)&(a[:,:,0]<140)&(a[:,:,1]>150); bm[:max(0,cy0-30)]=False; bm[cy1+30:]=False
        ys,xs=np.where(bm)
        if len(xs)>30:
            dx=int(xs.max()-cx1); ncov+=1
            # erase old ink (pad 3)
            e0=max(0,cx0+dx-3); e1=min(W,cx1+dx+4)
            if e1>e0: F[cy0-3:cy1+4,e0:e1]=255
            # draw new text
            X0=cox+dx; Y0=coy
            xa,xb=max(0,X0),min(W,X0+CW); ya,yb=max(0,Y0),min(H,Y0+CH_)
            if xb>xa:
                m=cmask[ya-Y0:yb-Y0,xa-X0:xb-X0][:,:,None]; F[ya:yb,xa:xb]=F[ya:yb,xa:xb]*(1-m)+np.array(BLUE,np.float32)*m
    if str(i) in pos or i in pos:
        x,y,a_,_=pos[i] if i in pos else pos[str(i)]
        # old region
        xa,xb=max(0,x),min(W,x+pw)
        if xb>xa: F[y:y+ph,xa:xb]+=a_*(N[:,xa-x:xb-x]-O[:,xa-x:xb-x])
        xa,xb=max(0,x+pw),min(W,x+nw)
        if xb>xa: F[y:y+ph,xa:xb]=F[y:y+ph,xa:xb]*(1-a_)+a_*N[:,xa-x:xb-x]
    enc.stdin.write(np.clip(F,0,255).astype(np.uint8).tobytes())
enc.stdin.close(); enc.wait(); print('done cover frames',ncov)

import numpy as np,cv2,sys
D='/tmp/claude-0/s/916618789697/scratchpad/xmas/'
ORIG=cv2.imread(D+'dl/full/after.jpg')
JOBS={'916':('vari/op916b.png',(1700,0,3968,3024)),'11':('vari/op11.png',(0,0,4032,3024)),'169':('vari/op169.png',(0,0,4032,3024))}
def place(op,src):
    # find scale & offset of src inside op via multi-scale template match on grayscale
    g=cv2.cvtColor(op,cv2.COLOR_BGR2GRAY).astype(np.float32); best=None
    for s in np.linspace(0.85,1.15,31):
        sc=min(op.shape[1]/src.shape[1],op.shape[0]/src.shape[0])*s
        w,h=int(src.shape[1]*sc),int(src.shape[0]*sc)
        if w>op.shape[1] or h>op.shape[0]: continue
        t=cv2.cvtColor(cv2.resize(src,(w,h),interpolation=cv2.INTER_AREA),cv2.COLOR_BGR2GRAY).astype(np.float32)
        f=0.25; r=cv2.matchTemplate(cv2.resize(g,None,fx=f,fy=f),cv2.resize(t,None,fx=f,fy=f),cv2.TM_CCOEFF_NORMED)
        _,mx,_,loc=cv2.minMaxLoc(r)
        if best is None or mx>best[0]: best=(mx,sc,loc[0]/f,loc[1]/f)
    return best
def lin(a): return (a.astype(np.float32)/255)**2.2
def srgb(a): return (np.clip(a,0,1)**(1/2.2)*255).astype(np.uint8)
def make_dark(img):
    l=lin(img); B,G,R=l[...,0],l[...,1],l[...,2]; H,W=B.shape
    sat=(R-B)/(R+1e-4); shade=((R>0.45)&(G>0.10)&(sat>0.85)).astype(np.uint8)
    n,lab,st,cen=cv2.connectedComponentsWithStats(shade); k=1+int(np.argmax(st[1:,4])); LX,LY=cen[k]; SW=st[k,2]
    yy,xx=np.mgrid[0:H,0:W].astype(np.float32); dist=np.sqrt((xx-LX)**2+(yy-LY)**2)
    lum0=l.mean(2)
    # lamp light is R>>G, B~0 -> blue channel ~ ambient-only. Use it as the lamp-off luminance.
    Bd=cv2.bilateralFilter(B.astype(np.float32),9,0.02,5)
    far=(dist>0.3*max(W,H))&(lum0>0.003)&(lum0<0.5)
    s_=float(np.median(lum0[far]/(Bd[far]+1e-4)))
    lb=Bd*s_
    rx,ry=SW*5.0,SW*5.5
    ell=np.sqrt(((xx-LX)/rx)**2+((yy-LY-SW*0.4)/ry)**2); M=np.clip((1.2-ell)/0.5,0,1)
    lf=lum0*(1-M)+np.minimum(lum0,lb)*M
    # suppress bulb hot-spots (clipped white) near the lamp
    loc=cv2.medianBlur(np.clip(lf*255/ max(float(lf.max()),1e-6),0,255).astype(np.uint8),31).astype(np.float32)/255*max(float(lf.max()),1e-6)
    hot=np.clip((lf/(loc+1e-5)-1.5)/1.0,0,1)*np.clip((SW*3.5-dist)/SW,0,1)
    hot=cv2.GaussianBlur(cv2.dilate(hot,np.ones((7,7),np.uint8)),(0,0),3)
    lf=lf*(1-hot)+loc*hot
    cool=np.array([1.35,0.95,0.55],np.float32)
    room=lf[...,None]*cool*0.30
    shm=((R>0.30)&(sat>0.6)&(dist<SW*1.3)).astype(np.float32)
    sh=cv2.GaussianBlur(cv2.dilate(shm,np.ones((5,5),np.uint8)),(0,0),2)[...,None]
    room=room*(1-sh*0.6)
    # other warm practical lights (desk lamp, ceiling panel) off; city windows kept
    warm=np.clip((R-1.5*B)/(R+1e-4),0,1)*np.clip(R/0.05,0,1)
    city=((B>1.08*R)&(yy<0.62*H)).astype(np.uint8)
    city=cv2.morphologyEx(city,cv2.MORPH_CLOSE,np.ones((25,25),np.uint8)); city=cv2.morphologyEx(city,cv2.MORPH_OPEN,np.ones((15,15),np.uint8))
    city=cv2.GaussianBlur(city.astype(np.float32),(0,0),W/250)[...,None]
    wwarm=(cv2.GaussianBlur(cv2.dilate(warm,np.ones((15,15),np.uint8)),(0,0),8)*(1-M))[...,None]
    wl=l*(1-wwarm)+room*wwarm
    out=room*(1-city)+wl*0.85*city*np.array([1.05,1.0,0.92],np.float32)
    return srgb(out),(LX/W,LY/H)
for k,(opp,box) in JOBS.items():
    if len(sys.argv)>1 and k not in sys.argv[1:]: continue
    op=cv2.imread(D+opp); src=ORIG[box[1]:box[3],box[0]:box[2]]
    big=cv2.resize(op,None,fx=1.5,fy=1.5,interpolation=cv2.INTER_CUBIC)
    cv2.imwrite(D+f'vari/lit_{k}.png',big)
    dk,lp=make_dark(big); cv2.imwrite(D+f'vari/dark_{k}.png',dk); print(k,'size',big.shape[1],big.shape[0],'lamp',lp)
    a=cv2.resize(np.hstack([dk,big]),None,fx=700/big.shape[0],fy=700/big.shape[0]); cv2.imwrite(D+f'vari/pair_{k}.jpg',a)

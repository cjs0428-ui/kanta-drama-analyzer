import sys,subprocess,numpy as np,cv2,json
def frames(path,W,H):
    p=subprocess.Popen(['ffmpeg','-loglevel','error','-i',path,'-f','rawvideo','-pix_fmt','rgb24','-'],stdout=subprocess.PIPE)
    n=W*H*3
    while True:
        b=p.stdout.read(n)
        if len(b)<n: break
        yield np.frombuffer(b,np.uint8).reshape(H,W,3)
def pill_bbox(fr,x0,y0,x1,y1,thr=40):
    g=fr[y0:y1,x0:x1].mean(2); m=(g<thr).astype(np.uint8)
    m=cv2.morphologyEx(m,cv2.MORPH_CLOSE,np.ones((9,9),np.uint8))
    n,lab,st,_=cv2.connectedComponentsWithStats(m)
    best=None
    for i in range(1,n):
        x,y,w,h,a=st[i]
        if h>=20 and w>=2.2*h and w<=5*h and a>0.85*w*h:
            if best is None or a>best[4]: best=(x,y,w,h,a)
    if best is None: return None
    x,y,w,h,a=best; return int(x+x0),int(y+y0),int(w),int(h)
if __name__=='__main__':
    path,W,H=sys.argv[1],int(sys.argv[2]),int(sys.argv[3])
    ref_i=int(sys.argv[4]); rx0,ry0,rx1,ry1=map(int,sys.argv[5].split(','))
    fs=list(frames(path,W,H)); ref=fs[ref_i]
    bb=pill_bbox(ref,rx0,ry0,rx1,ry1); print('bbox',bb)

def scan(path,W,H,tpl,thr=0.55):
    tg=cv2.cvtColor(tpl,cv2.COLOR_RGB2GRAY).astype(np.float32)
    wm=tg>128; bm=tg<60; out=[]
    for i,fr in enumerate(frames(path,W,H)):
        g=cv2.cvtColor(fr,cv2.COLOR_RGB2GRAY).astype(np.float32)
        r=cv2.matchTemplate(g,tg,cv2.TM_CCOEFF_NORMED); _,mx,_,loc=cv2.minMaxLoc(r)
        if mx<thr: out.append(None); continue
        x,y=loc; c=g[y:y+tg.shape[0],x:x+tg.shape[1]]
        a=(c[wm].mean()-c[bm].mean())/(tg[wm].mean()-tg[bm].mean())
        out.append((x,y,round(float(mx),3),round(float(a),3)))
    return out

import sys,numpy as np,subprocess,json,cv2
from PIL import Image,ImageDraw
sys.path.insert(0,'/tmp/claude-0/s/916618789697/scratchpad/scripts')
from fx_scan import frames
o,f,W,H,out=sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4]),sys.argv[5]
bbs=[]
for i,(a,b) in enumerate(zip(frames(o,W,H),frames(f,W,H))):
    A=cv2.GaussianBlur(a,(5,5),0).astype(int); B=cv2.GaussianBlur(b,(5,5),0).astype(int)
    d=(np.abs(A-B).max(2)>30).astype(np.uint8); d=cv2.morphologyEx(d,cv2.MORPH_OPEN,np.ones((3,3),np.uint8))
    n,lab,st,_=cv2.connectedComponentsWithStats(d); keep=[k for k in range(1,n) if st[k,4]>=40]
    if not keep: bbs.append(None); continue
    bbs.append((min(st[k,0] for k in keep),min(st[k,1] for k in keep),max(st[k,0]+st[k,2] for k in keep),max(st[k,1]+st[k,3] for k in keep)))
segs=[];cur=None
for i,b in enumerate(bbs):
    if b is None:
        if cur: segs.append(cur); cur=None
        continue
    if cur is None: cur=[i,i,list(b)]
    else: cur[1]=i; cur[2]=[min(cur[2][0],b[0]),min(cur[2][1],b[1]),max(cur[2][2],b[2]),max(cur[2][3],b[3])]
if cur: segs.append(cur)
segs=[s for s in segs if s[1]-s[0]>=2]
print(json.dumps([[s[0],s[1],[int(v) for v in s[2]]] for s in segs]))
picks=[]
for s0,s1,bb in segs:
    for fr in sorted(set([s0+1,(s0+s1)//2,s1-1,min(s1,s0+6)])): picks.append((fr,bb))
need={p[0] for p in picks}; got={}
for tag,src in (('o',o),('f',f)):
    for i,a in enumerate(frames(src,W,H)):
        if i in need: got[(tag,i)]=a
tiles=[]
for fr,bb in picks:
    x0,y0,x1,y1=max(0,bb[0]-70),max(0,bb[1]-70),min(W,bb[2]+70),min(H,bb[3]+70)
    A=Image.fromarray(got[('o',fr)][y0:y1,x0:x1]); B=Image.fromarray(got[('f',fr)][y0:y1,x0:x1])
    sc=min(1.0,560/A.width); A=A.resize((int(A.width*sc),int(A.height*sc))); B=B.resize(A.size)
    t=Image.new('RGB',(A.width*2+30,A.height+24),'white'); t.paste(A,(0,24)); t.paste(B,(A.width+30,24))
    ImageDraw.Draw(t).text((4,4),f'frame {fr}  orig | fixed',fill='red'); tiles.append(t)
cols=2; rows=(len(tiles)+cols-1)//cols; tw=max(t.width for t in tiles); th=max(t.height for t in tiles)
c=Image.new('RGB',(tw*cols,th*rows),'#888')
for k,t in enumerate(tiles): c.paste(t,((k%cols)*tw,(k//cols)*th))
c.save(out)

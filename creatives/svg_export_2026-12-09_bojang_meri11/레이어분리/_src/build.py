import numpy as np,cv2,json,base64,io,os,sys
from PIL import Image,ImageFont
from scipy import ndimage as nd
S='/tmp/claude-0/-home-user-kanta-drama-analyzer/841a2249-e19b-55c1-8188-ca8037a85c33/images/'
M='/tmp/claude-0/s/942863869570/scratchpad/m11/'
OUT=sys.argv[1]
FONT={'B':'/root/.fonts/Pretendard-Bold.otf','SB':'/root/.fonts/Pretendard-SemiBold.otf','M':'/root/.fonts/Pretendard-Medium.otf','R':'/root/.fonts/Pretendard-Regular.otf'}
WT={'B':700,'SB':600,'M':500,'R':400}
CIR=json.load(open(M+'circles.json'))
OUTER=(234,245,254); CIRC=(210,230,254)

def b64(im):
    b=io.BytesIO(); im.save(b,'PNG',optimize=True); return base64.b64encode(b.getvalue()).decode()

def keep_largest(alpha,extra=0):
    lab,n=nd.label(alpha>128)
    if n<=1: return alpha
    sz=nd.sum(np.ones_like(lab),lab,range(1,n+1)); keep=np.argmax(sz)+1
    m=cv2.dilate((lab==keep).astype(np.uint8),np.ones((9,9),np.uint8)).astype(bool)
    return np.where(m,alpha,0).astype(np.uint8)

def flat_obj(src,box,mode):
    a=np.asarray(src.crop(box).convert('RGB')).astype(int)
    d=np.min([np.abs(a-np.array(c)).max(2) for c in (OUTER,CIRC,(238,246,254),(242,250,254),(248,246,247),(246,246,246))],axis=0)
    soft=np.clip((d-6)/14,0,1)
    if mode=='flood':
        bg=(d<=12).astype(np.uint8); lab,n=nd.label(bg)
        border=set(np.unique(np.r_[lab[0],lab[-1],lab[:,0],lab[:,-1]]))-{0}
        outside=np.isin(lab,list(border))
        outside=cv2.dilate(outside.astype(np.uint8),np.ones((3,3),np.uint8)).astype(bool)
        alpha=np.where(outside,soft,1.0)
    else:  # key: all bg-coloured pixels transparent
        alpha=soft
    rgba=np.dstack([a,(alpha*255).astype(int)]).astype(np.uint8)
    return Image.fromarray(rgba,'RGBA')

def hf_obj(name):
    im=Image.open(M+f'hf/{name}_cut.png').convert('RGBA'); a=np.asarray(im).copy()
    a[...,3]=keep_largest(a[...,3]); return Image.fromarray(a,'RGBA')

def ink_lines(src,region,n,thr=110,color=None):
    a=np.asarray(src.crop(region).convert('RGB')).astype(int)
    if color is None: ink=a.mean(2)<thr
    else: ink=np.abs(a-np.array(color)).max(2)<60
    rows=ink.sum(1)>0
    # group rows
    segs=[];y=0;H=len(rows)
    while y<H:
        if rows[y]:
            s=y
            while y<H and rows[y]: y+=1
            segs.append([s,y])
        else: y+=1
    # merge small gaps until n segments
    while len(segs)>n:
        gaps=[segs[i+1][0]-segs[i][1] for i in range(len(segs)-1)]; i=int(np.argmin(gaps)); segs[i]=[segs[i][0],segs[i+1][1]]; segs.pop(i+1)
    res=[]
    for s,e in segs:
        cols=np.nonzero(ink[s:e].sum(0))[0]; res.append((region[0]+cols[0],region[1]+s,region[0]+cols[-1]+1,region[1]+e))
    return res

def fit_text(txt,w_ink,wt):
    lo,hi=4,400
    for _ in range(30):
        mid=(lo+hi)/2; f=ImageFont.truetype(FONT[wt],int(round(mid*4))); bb=f.getbbox(txt,anchor='ls')
        if (bb[2]-bb[0])/4>w_ink: hi=mid
        else: lo=mid
    fs=round(lo,1); f=ImageFont.truetype(FONT[wt],int(round(fs*4))); bb=f.getbbox(txt,anchor='ls')
    return fs,bb[0]/4,bb[1]/4

def esc(s): return s.replace('&','&amp;').replace('<','&lt;').replace('>','&gt;').replace('"','&quot;')

def text_el(src,region,lines,wt,fill,thr=110,color=None,anchor='middle',ids=None):
    """lines: list of strings or list of [(text,fill,highlight)] spans"""
    boxes=ink_lines(src,region,len(lines),thr,color)
    els=[]
    for i,(ln,bx) in enumerate(zip(lines,boxes)):
        spans=ln if isinstance(ln,list) else [(ln,fill,None)]
        full=''.join(s[0] for s in spans)
        fs,ox,oy=fit_text(full,bx[2]-bx[0],wt)
        x=bx[0]-ox; y=bx[1]-oy
        f=ImageFont.truetype(FONT[wt],int(round(fs*4)))
        pre=''; hl=''
        tsp=''
        for t,c,h in spans:
            x0=x+f.getlength(pre)/4; wd=f.getlength(t)/4
            if h: hl+=f'<rect x="{x0:.1f}" y="{y-fs*0.92:.1f}" width="{wd:.1f}" height="{fs*1.12:.1f}" fill="{h}"/>'
            tsp+=f'<tspan fill="{c}">{esc(t)}</tspan>'; pre+=t
        if anchor=='middle':
            cx=x+f.getlength(full)/8
            el=f'<text x="{cx:.1f}" y="{y:.1f}" text-anchor="middle" font-family="Pretendard, \'Pretendard Variable\', sans-serif" font-weight="{WT[wt]}" font-size="{fs}" xml:space="preserve">{tsp}</text>'
        else:
            el=f'<text x="{x:.1f}" y="{y:.1f}" font-family="Pretendard, \'Pretendard Variable\', sans-serif" font-weight="{WT[wt]}" font-size="{fs}" xml:space="preserve">{tsp}</text>'
        els.append(hl+el)
    return els

class Slide:
    def __init__(s,tag,src,size=None):
        s.tag=tag; s.src=Image.open(src).convert('RGB')
        if size: s.src=s.src.resize(size,Image.LANCZOS)
        s.w,s.h=s.src.size; s.layers=[]; s.objdir=f'{OUT}/{tag}/objects'; os.makedirs(s.objdir,exist_ok=True); s.n=0
    def raw(s,id_,svg): s.layers.append(f'<g id="{id_}">{svg}</g>')
    def img(s,name,im,x,y):
        s.n+=1; fn=f'{s.n:02d}_{name}.png'; im.save(f'{s.objdir}/{fn}')
        s.layers.append(f'<g id="{name}"><image x="{x}" y="{y}" width="{im.width}" height="{im.height}" xlink:href="data:image/png;base64,{b64(im)}"/></g>')
    def flat(s,name,box,mode='flood'): s.img(name,flat_obj(s.src,box,mode),box[0],box[1])
    def hf(s,name,box): s.img(name,hf_obj(name if name.startswith(s.tag) else f'{s.tag}_{name}'),box[0],box[1])
    def text(s,id_,*a,**k): s.raw(id_,''.join(text_el(s.src,*a,**k)))
    def save(s):
        svg=f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="{s.w}" height="{s.h}" viewBox="0 0 {s.w} {s.h}">'+''.join(s.layers)+'</svg>'
        p=f'{OUT}/{s.tag}/{s.tag}_layered.svg'; open(p,'w').write(svg); return p

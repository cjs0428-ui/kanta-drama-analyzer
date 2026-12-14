# shared SVG helpers (editable text, measured with the same font)
import base64,io,html
from PIL import Image,ImageFont
from ol_data import *
_F={}
def tw(txt,fs,wt=800):
    k=(int(fs),wt)
    if k not in _F: f=ImageFont.truetype(FP,int(fs)); f.set_variation_by_axes([wt]); _F[k]=f
    return _F[k].getlength(txt)
def rgb(c): return c if isinstance(c,str) else '#%02X%02X%02X'%c
def T(x,y,txt,fs,wt=400,col=INK,anchor='start',id_=None,extra=''):
    i=f' id="{id_}"' if id_ else ''
    return f'<text{i} x="{x:.1f}" y="{y:.1f}" font-family="Noto Sans JP" font-size="{fs}" font-weight="{wt}" fill="{rgb(col)}" text-anchor="{anchor}"{extra}>{html.escape(txt)}</text>'
def TS(x,y,parts,fs,wt=800,anchor='start',id_=None):
    """multi-colour line: parts=[(text,col),...]"""
    i=f' id="{id_}"' if id_ else ''
    sp=''.join(f'<tspan fill="{rgb(c)}">{html.escape(t)}</tspan>' for t,c in parts)
    return f'<text{i} x="{x:.1f}" y="{y:.1f}" font-family="Noto Sans JP" font-size="{fs}" font-weight="{wt}" text-anchor="{anchor}">{sp}</text>'
def plate(cx,y,parts,fs,padx=22,h=None,anchor='middle',id_=None,fill=INK):
    """black plate with white/blue text like the INAP carousel. y=top"""
    w=sum(tw(t,fs,800) for t,_ in parts)+2*padx; h=h or fs*1.42
    x=cx-w/2 if anchor=='middle' else cx
    return (f'<g id="{id_ or "plate"}"><rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" fill="{rgb(fill)}"/>'+
            TS(x+padx,y+h*0.73,parts,fs,800)+'</g>'),w,h
def img_b64(path,w,h,fx=0.5,fy=0.5,sc=2,q=88):
    im=Image.open(path).convert('RGB'); W,H=im.size; ar=w/h
    if W/H>ar: cw,ch=int(H*ar),H
    else: cw,ch=W,int(W/ar)
    x0=int(min(max(fx*W-cw/2,0),W-cw)); y0=int(min(max(fy*H-ch/2,0),H-ch))
    im=im.crop((x0,y0,x0+cw,y0+ch)).resize((int(w*sc),int(h*sc)),Image.LANCZOS)
    b=io.BytesIO(); im.save(b,'JPEG',quality=q); return base64.b64encode(b.getvalue()).decode()
def image(path,x,y,w,h,fx=0.5,fy=0.5,rx=0,id_=None,cid='c'):
    clip=''
    if rx: clip=f'<clipPath id="{cid}"><rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}"/></clipPath>'
    return clip+f'<image{(" id=%s" % chr(34)+id_+chr(34)) if id_ else ""} href="data:image/jpeg;base64,{img_b64(path,w,h,fx,fy)}" x="{x}" y="{y}" width="{w}" height="{h}" preserveAspectRatio="xMidYMid slice"{(" clip-path=%surl(#%s)%s" % (chr(34),cid,chr(34))) if rx else ""}/>'
def svg(W,H,body,defs=''):
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}"><defs>{defs}<filter id="sh" x="-20%" y="-20%" width="140%" height="150%"><feDropShadow dx="0" dy="8" stdDeviation="14" flood-color="#3C2D1E" flood-opacity="0.18"/></filter></defs>\n{body}\n</svg>'

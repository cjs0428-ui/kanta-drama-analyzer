import sys,base64,io,html
sys.path.insert(0,'/tmp/claude-0/s/916618789697/scratchpad/scripts')
from ol_data import *
from PIL import Image
def crop_b64(p,w,h,fx,fy,sc=2):
    im=Image.open(D+'img/'+p['img']).convert('RGB'); W,H=im.size; ar=w/h
    if W/H>ar: cw,ch=int(H*ar),H
    else: cw,ch=W,int(W/ar)
    x0=int(min(max(fx*W-cw/2,0),W-cw)); y0=int(min(max(fy*H-ch/2,0),H-ch))
    im=im.crop((x0,y0,x0+cw,y0+ch)).resize((int(w*sc),int(h*sc)),Image.LANCZOS)
    b=io.BytesIO(); im.save(b,'JPEG',quality=88); return base64.b64encode(b.getvalue()).decode()
def rgb(c): return '#%02X%02X%02X'%c
def T(x,y,s,txt,fs,wt=400,col=INK,anchor='start',ls=0,id_=None):
    i=f' id="{id_}"' if id_ else ''
    return f'<text{i} x="{x:.1f}" y="{y:.1f}" font-family="Noto Sans JP" font-size="{fs}" font-weight="{wt}" fill="{rgb(col)}" text-anchor="{anchor}" letter-spacing="{ls}">{html.escape(txt)}</text>'
def cal_icon(x,y,s,col):  # simple calendar glyph
    return (f'<g id="icon_calendar" transform="translate({x},{y}) scale({s/24})" fill="none" stroke="{rgb(col)}" stroke-width="2" stroke-linecap="round">'
            '<rect x="3" y="5" width="18" height="16" rx="3"/><path d="M3 10h18M8 3v4M16 3v4"/><path d="M9 15l2 2 4-4" stroke-width="2.2"/></g>')
def card(p,x,y,w,ph,k,fs=1.0):
    multi=p['id']!=2226438
    s=[f'<g id="card_{p["id"]}">',
       f'<clipPath id="cp{k}"><rect x="{x}" y="{y}" width="{w}" height="{ph}" rx="{12*fs}"/></clipPath>',
       f'<image href="data:image/jpeg;base64,{crop_b64(p,w,ph,p["fx"],p["fy"])}" x="{x}" y="{y}" width="{w}" height="{ph}" clip-path="url(#cp{k})" preserveAspectRatio="xMidYMid slice"/>']
    ty=y+ph+34*fs
    s.append(T(x+2,ty,0,p['name'],int(22*fs),500,INK2,id_=f'name_{p["id"]}'))
    badge=('最大' if multi else '')+f'{p["off"]}%OFF'
    bw=(len(badge)*13.2+ (8 if multi else 0)+22)*fs; by=ty+14*fs; bh=34*fs
    s.append(f'<rect x="{x}" y="{by:.1f}" width="{bw:.1f}" height="{bh:.1f}" rx="{6*fs}" fill="{rgb(RED)}"/>')
    s.append(T(x+bw/2,by+bh*0.72,0,badge,int(19*fs),800,(255,255,255),'middle',id_=f'off_{p["id"]}'))
    s.append(T(x+bw+10*fs,by+bh*0.82,0,yen(p['price'])+('〜' if multi else ''),int(30*fs),800,INK,id_=f'price_{p["id"]}'))
    s.append('</g>'); return '\n'.join(s)
def pill(x,y,txt,fs,fill,col,pad=18,h=None):
    h=h or fs*1.9; w=len(txt)*fs*1.0+2*pad
    return f'<rect x="{x}" y="{y}" width="{w:.1f}" height="{h:.1f}" rx="{h/2:.1f}" fill="{fill}"/>'+T(x+w/2,y+h*0.69,0,txt,fs,700,col,'middle'),w
def chip(x,y,txt,fs):
    h=fs*1.75; w=len(txt)*fs+28
    return f'<rect x="{x}" y="{y}" width="{w:.1f}" height="{h:.1f}" rx="{h/2:.1f}" fill="#FFFFFF" stroke="{rgb(LINE)}" stroke-width="2"/>'+T(x+w/2,y+h*0.69,0,txt,fs,600,INK2,'middle'),w
def cta(x,y,w,h,fs):
    tw=len(C['cta'])*fs
    return (f'<g id="cta"><rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{h/2}" fill="{rgb(BLUE)}"/>'+
            T(x+w/2-fs*0.4,y+h*0.66,0,C['cta'],fs,800,(255,255,255),'middle')+
            f'<path d="M{x+w/2+tw/2+fs*0.15} {y+h/2-fs*0.38} l{fs*0.36} {fs*0.38} l{-fs*0.36} {fs*0.38}" fill="none" stroke="#fff" stroke-width="{fs*0.14:.1f}" stroke-linecap="round" stroke-linejoin="round"/></g>')
def build(fmt):
    L=[]
    if fmt=='11':
        W,H=1080,1080; M=56
        L.append(f'<rect width="{W}" height="{H}" fill="{rgb(BG)}"/>')
        g,pw=pill(M,52,C['tag'],24,rgb(BLUE),(255,255,255)); L.append(f'<g id="tag">{g}</g>')
        L.append(T(W-M,82,0,C['period']+'｜'+C['limit'],22,600,INK2,'end',id_='period'))
        L.append(T(M,168,0,C['h1'],60,800,INK,id_='headline1')); L.append(T(M,242,0,C['h2'],60,800,BLUE,id_='headline2'))
        L.append(cal_icon(M,268,34,INK)); L.append(T(M+46,296,0,C['sub'],30,800,INK,id_='sub'))
        x=M+46+len(C['sub'])*30+18
        for c in C['chips']: g,w=chip(x,268,c,20); L.append(g); x+=w+10
        cw=(W-2*M-2*20)/3; ph=222; ch=300
        for k,p in enumerate(P):
            L.append(card(p,M+(k%3)*(cw+20),338+(k//3)*(ch+10),cw,ph,k,0.92))
        L.append(cta(M,962,W-2*M,66,29)); L.append(T(W/2,1058,0,C['note'],14,400,GREY,'middle',id_='note'))
    elif fmt=='916':
        W,H=1080,1920; M=64
        L.append(f'<rect width="{W}" height="{H}" fill="{rgb(BG)}"/>')
        g,pw=pill(M,250,C['tag'],28,rgb(BLUE),(255,255,255)); L.append(f'<g id="tag">{g}</g>')
        L.append(T(M,400,0,C['h1'],84,800,INK,id_='headline1')); L.append(T(M,504,0,C['h2'],84,800,BLUE,id_='headline2'))
        L.append(cal_icon(M,548,40,INK)); L.append(T(M+54,581,0,C['sub'],36,800,INK,id_='sub'))
        x=M+54+len(C['sub'])*36+20
        for c in C['chips']: g,w=chip(x,548,c,24); L.append(g); x+=w+12
        L.append(T(M,652,0,C['period']+'｜'+C['limit'],28,600,INK2,id_='period'))
        cw=(W-2*M-24)/2; ph=214; ch=300
        for k,p in enumerate(P):
            L.append(card(p,M+(k%2)*(cw+24),690+(k//2)*(ch+12),cw,ph,k,1.0))
        L.append(cta(M,1636,W-2*M,96,40)); L.append(T(W/2,1772,0,C['note'],18,400,GREY,'middle',id_='note'))
    else:
        W,H=1920,1080; M=88
        L.append(f'<rect width="{W}" height="{H}" fill="{rgb(BG)}"/>')
        g,pw=pill(M,170,C['tag'],28,rgb(BLUE),(255,255,255)); L.append(f'<g id="tag">{g}</g>')
        L.append(T(M,320,0,C['h1'],80,800,INK,id_='headline1')); L.append(T(M,418,0,C['h2'],80,800,BLUE,id_='headline2'))
        L.append(cal_icon(M,470,40,INK)); L.append(T(M+54,503,0,C['sub'],36,800,INK,id_='sub'))
        x=M
        for c in C['chips']: g,w=chip(x,540,c,24); L.append(g); x+=w+12
        L.append(T(M,650,0,C['period'],30,700,INK,id_='period')); L.append(T(M,694,0,C['limit'],26,500,INK2,id_='limit'))
        L.append(cta(M,800,640,96,38)); L.append(T(M,948,0,C['note'],17,400,GREY,id_='note'))
        gx=820; cw=(W-gx-M-2*24)/3; ph=250; ch=350
        for k,p in enumerate(P):
            L.append(card(p,gx+(k%3)*(cw+24),150+(k//3)*(ch+30),cw,ph,k,1.05))
    return W,H,f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">\n'+'\n'.join(L)+'\n</svg>'
if __name__=='__main__':
    out=sys.argv[1]
    for f in sys.argv[2:]:
        W,H,s=build(f); open(f'{out}/ohouse_outlet_image_{f}.svg','w').write(s); print(f,W,H)

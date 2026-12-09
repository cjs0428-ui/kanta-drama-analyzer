import sys,json,re,io,base64,os,subprocess
from PIL import Image,ImageDraw,ImageFont
B='/tmp/claude-0/s/916618789697/scratchpad/'
T12=B+'table12/'; FMT=sys.argv[1]
L=T12+f'layers/{FMT}/'; os.makedirs(L,exist_ok=True)
FNT=ImageFont.truetype(B+'fonts/NotoSansJP-VF.ttf',100)
def tw(t,sz,wt): FNT.set_variation_by_axes([wt]); return ImageDraw.Draw(Image.new('L',(1,1))).textlength(t,font=FNT)*sz/100
def esc(t): return t.replace('&','&amp;').replace('<','&lt;')
FF='font-family="Noto Sans JP, sans-serif"'
def T(x,y,t,sz,wt,col,anchor='start',extra=''): return f'<text x="{x:.1f}" y="{y:.1f}" {FF} font-size="{sz:.1f}" font-weight="{wt}" fill="{col}" text-anchor="{anchor}" {extra}>{esc(t)}</text>'
def b64(im,fmt='JPEG'):
    buf=io.BytesIO(); (im.convert('RGB').save(buf,'JPEG',quality=90) if fmt=='JPEG' else im.save(buf,'PNG')); return f"data:image/{'jpeg' if fmt=='JPEG' else 'png'};base64,"+base64.b64encode(buf.getvalue()).decode()
def cover(path,w,h,s=2):
    im=Image.open(path).convert('RGB'); w2,h2=int(w*s),int(h*s); sc=max(w2/im.width,h2/im.height); im=im.resize((int(im.width*sc)+1,int(im.height*sc)+1),Image.LANCZOS)
    ox=(im.width-w2)//2; oy=(im.height-h2)//2; return im.crop((ox,oy,ox+w2,oy+h2))
import budoux; _BP=budoux.load_default_japanese_parser()
def wrap(t,sz,wt,maxw):
    ch=[q for ph in _BP.parse(t) for q in re.split(r'(\s+)',ph) if q]; lines=[]; cur=''
    for c in ch:
        if tw(cur+c,sz,wt)<=maxw or not cur.strip(): cur+=c
        else: lines.append(cur.rstrip()); cur=c.lstrip()
        while tw(cur,sz,wt)>maxw:
            k=len(cur)
            while k>1 and tw(cur[:k],sz,wt)>maxw: k-=1
            lines.append(cur[:k]); cur=cur[k:]
    if cur.strip(): lines.append(cur.rstrip())
    return lines
def clean(n): return re.sub(r'\s+',' ',re.sub(r'[［\[][^］\]]*[］\]]','',n)).strip()
BLU='#35C5F0'; INK='#1B1D1F'; GR='#9EA4AA'; TX='#2F3438'; BG='#F5F8FA'
IMG={11:T12+'opt/p11_1.jpg'}
PS=json.load(open(T12+'top12.json'))
for p in PS: p['nm']=clean(p['name']); p['path']=IMG.get(p['rank'],T12+f"img/p{p['rank']}.jpg")
LOGO=os.environ.get('LOGO',B+'logo_dl/logo_placeholder.png'); lg=Image.open(LOGO).convert('RGBA'); LR=lg.width/lg.height
LOGO64=b64(lg,'PNG')
def logo(x,y,h): return f'<image id="ohouse_logo" x="{x:.1f}" y="{y:.1f}" width="{h*LR:.1f}" height="{h:.1f}" xlink:href="{LOGO64}"/>'
DEF=('<defs><filter id="sh" x="-20%" y="-20%" width="140%" height="150%"><feDropShadow dx="0" dy="14" stdDeviation="18" flood-color="#1B3A4B" flood-opacity="0.13"/></filter>'
     '<filter id="sh2" x="-30%" y="-30%" width="160%" height="180%"><feDropShadow dx="0" dy="8" stdDeviation="10" flood-color="#1B3A4B" flood-opacity="0.16"/></filter></defs>')
JOBS=[]
def svg(body,fn,w,h,t=1):
    open(L+fn+'.svg','w').write(f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="{w:.0f}" height="{h:.0f}" viewBox="0 0 {w:.0f} {h:.0f}">'+DEF+body+'</svg>')
    JOBS.append(dict(i=L+fn+'.svg',o=L+fn+'.png',w=int(w),h=int(h),t=t))
NOTE1='※2026.12.9時点 Ohouse「テーブル」カテゴリ人気順'
NOTE2='※価格は代表オプション基準です。変動する場合があります。'
C={'916':dict(W=1080,H=1920,mode='row',lg=(70,92,58),ti=(70,290,70),chip=(70,372),chipfs=34,cards=[(70,440+i*462,940,422) for i in range(3)],dots=1822,note=(1866,1898,20),
            intro=dict(y=[760,900,1100],fs=[64,130,130],lg=(540,560,74)),
            out=dict(hy=[400,520],hfs=86,cols=4,th=206,gap=22,gy=650,cta=(540,1560),ctah=124,lgy=(540,170,66))),
   '11':dict(W=1080,H=1080,mode='col',lg=(48,46,44),ti=(48,175,50),chip=(1032,163),chipfs=28,cards=[(48+i*(316+16),232,316,650) for i in range(3)],dots=935,note=(1018,1048,15),
            intro=dict(y=[420,540,700],fs=[46,96,96],lg=(540,270,58)),
            out=dict(hy=[230,320],hfs=62,cols=6,th=148,gap=14,gy=400,cta=(540,840),ctah=104,lgy=(540,96,48))),
   '169':dict(W=1920,H=1080,mode='col',lg=(240,58,50),ti=(240,190,56),chip=(1700,178),chipfs=32,cards=[(240+i*(460+40),236,460,750) for i in range(3)],dots=1014,note=(1046,1070,16),
            intro=dict(y=[400,575,790],fs=[60,150,140],lg=(960,245,72)),
            out=dict(hy=[250,350],hfs=70,cols=6,th=188,gap=22,gy=430,cta=(960,920),ctah=110,lgy=(960,110,54)))}[FMT]
W,H=C['W'],C['H']
dots=''.join(f'<circle cx="{x}" cy="{y}" r="2.2"/>' for x in range(30,W,48) for y in range(30,H,48))
svg(f'<rect width="{W}" height="{H}" fill="{BG}"/><g fill="#DCE6EC">{dots}</g>','bg',W,H,0)
lx,ly,lh=C['lg']; tx,ty,tfs=C['ti']
svg(logo(lx,ly,lh)+T(tx,ty,'人気テーブル ',tfs,900,INK)+T(tx+tw('人気テーブル ',tfs,900),ty,'TOP12',tfs,900,BLU),'header',W,H)
for s in range(4):
    t=f'No.{s*3+1} – {s*3+3}'; fs=C['chipfs']; cw=tw(t,fs,800)+fs*1.4; ch=fs*1.7; cx,cy=C['chip']
    x=cx if C['mode']=='row' else cx-cw
    svg(f'<rect x="{x:.1f}" y="{cy-ch*0.72:.1f}" width="{cw:.1f}" height="{ch:.1f}" rx="{ch/2:.1f}" fill="{INK}"/>'+T(x+cw/2,cy+fs*0.28,t,fs,800,'#FFFFFF','middle'),f'chip{s}',W,H)
M=40; LAY=[]
def price_row(x,y,p,fs):
    b=''; xx=x
    if p['disc']>0: b+=T(xx,y,f"{p['disc']}%",fs,900,BLU); xx+=tw(f"{p['disc']}%",fs,900)+fs*0.3
    b+=T(xx,y,f"{p['price']:,}",fs*1.05,900,INK); xx+=tw(f"{p['price']:,}",fs*1.05,900)+3; b+=T(xx,y,'円',fs*0.62,700,INK)
    return b
def star(x,y,p,fs): return T(x,y,'★',fs,700,BLU)+T(x+fs*1.15,y,f"{p['rev']}",fs,800,TX)+T(x+fs*1.15+tw(f"{p['rev']}",fs,800)+fs*0.35,y,f"レビュー {p['revn']:,}",fs*0.92,500,GR)
def badge(cx,cy,r,n): return f'<g filter="url(#sh2)"><circle cx="{cx}" cy="{cy}" r="{r}" fill="{BLU}" stroke="#FFFFFF" stroke-width="{r*0.12:.1f}"/></g>'+T(cx,cy+r*0.36,str(n),r*1.0,900,'#FFFFFF','middle')
for i,p in enumerate(PS):
    k=i%3; X,Y,CW,CH=C['cards'][k]; o=M
    if C['mode']=='row':
        PH=CH-56; px,py=o+28,o+28; ix=px+PH+40; iw=CW-(ix-o)-40
        im=b64(cover(p['path'],PH,PH))
        b=f'<g filter="url(#sh)"><rect x="{o}" y="{o}" width="{CW}" height="{CH}" rx="34" fill="#FFFFFF"/></g>'
        b+=f'<clipPath id="c{i}"><rect x="{px}" y="{py}" width="{PH}" height="{PH}" rx="24"/></clipPath><image x="{px}" y="{py}" width="{PH}" height="{PH}" preserveAspectRatio="xMidYMid slice" clip-path="url(#c{i})" xlink:href="{im}"/>'
        b+=badge(px+30,py+30,44,p['rank'])
        b+=T(ix,o+86,p['brand'],27,700,GR)
        nfs=40; nl=wrap(p['nm'],nfs,800,iw-70)
        if len(nl)>3: nfs=35; nl=wrap(p['nm'],nfs,800,iw-30)
        for j,l in enumerate(nl[:3]): b+=T(ix,o+148+j*nfs*1.3,l,nfs,800,INK)
        b+=star(ix,o+CH-118,p,27)+price_row(ix,o+CH-44,p,46)
        bm=(o+CW-58,o+70)
    else:
        pad=18 if FMT=='11' else 24; PW=CW-2*pad; PH=PW if FMT=='11' else int(PW*0.8); px,py=o+pad,o+pad; ix=px+6; iw=PW-12
        S=1.0 if FMT=='11' else 1.28
        im=b64(cover(p['path'],PW,PH))
        b=f'<g filter="url(#sh)"><rect x="{o}" y="{o}" width="{CW}" height="{CH}" rx="{28*S:.0f}" fill="#FFFFFF"/></g>'
        b+=f'<clipPath id="c{i}"><rect x="{px}" y="{py}" width="{PW}" height="{PH}" rx="{20*S:.0f}"/></clipPath><image x="{px}" y="{py}" width="{PW}" height="{PH}" preserveAspectRatio="xMidYMid slice" clip-path="url(#c{i})" xlink:href="{im}"/>'
        b+=badge(px+30*S,py+30*S,32*S,p['rank'])
        y0=py+PH+44*S; b+=T(ix,y0,p['brand'],21*S,700,GR)
        nfs=29*S; nl=wrap(p['nm'],nfs,800,iw-4)
        if len(nl)>3: nfs=25*S; nl=wrap(p['nm'],nfs,800,iw-4)
        for j,l in enumerate(nl[:3]): b+=T(ix,y0+44*S+j*nfs*1.32,l,nfs,800,INK)
        b+=star(ix,o+CH-82*S,p,20*S)+price_row(ix,o+CH-30*S,p,34*S)
        bm=(o+CW-pad-22*S,y0+6*S)
    svg(b,f'card{i+1:02d}',CW+2*o,CH+2*o)
    LAY.append(dict(x=X-o,y=Y-o,w=CW+2*o,h=CH+2*o,bm=bm))
def bmk(x,y,k,filled):
    d=f'M{x},{y+4*k} Q{x},{y} {x+4*k},{y} H{x+40*k} Q{x+44*k},{y} {x+44*k},{y+4*k} V{y+54*k} L{x+22*k},{y+41*k} L{x},{y+54*k} Z'
    return f'<path d="{d}" fill="{BLU if filled else "#FFFFFF"}" stroke="{BLU if filled else INK}" stroke-width="{3.4*k:.1f}" stroke-linejoin="round"/>'
BK=1.0 if FMT=='916' else (0.72 if FMT=='11' else 0.9)
for st in (0,1): svg(bmk(10,10,BK,st),f'bm_{st}',int(64*BK)+20,int(74*BK)+20)
CS=1.0 if FMT=='916' else 0.8
svg(f'<g transform="scale({CS})"><path d="M20,10 L20,110 L45,88 L62,128 L80,120 L63,81 L98,81 Z" fill="#FFFFFF" stroke="#1B1D1F" stroke-width="7" stroke-linejoin="round"/></g>','cursor',int(120*CS),int(140*CS))
n1,n2,nfs=C['note']; svg(T(W/2,n1,NOTE1,nfs,500,'#8D959B','middle')+T(W/2,n2,NOTE2,nfs,500,'#8D959B','middle'),'note',W,H)
I=C['intro']; lx,ly,lh=I['lg']
ib=logo(lx-lh*LR/2,ly-lh/2,lh)+T(W/2,I['y'][0],'いま売れてる',I['fs'][0],800,TX,'middle')+T(W/2,I['y'][1],'人気テーブル',I['fs'][1],900,INK,'middle','letter-spacing="-2"')
fs=I['fs'][2]; t='TOP12'; cw=tw(t,fs,900)+fs*0.7; ch=fs*1.25; cy=I['y'][2]
ib+=f'<rect x="{W/2-cw/2:.1f}" y="{cy-ch*0.8:.1f}" width="{cw:.1f}" height="{ch:.1f}" rx="{ch*0.24:.1f}" fill="{BLU}"/>'+T(W/2,cy+fs*0.08,t,fs,900,'#FFFFFF','middle')
svg(ib,'intro',W,H)
O_=C['out']; lx,ly,lh=O_['lgy']
ob=logo(lx-lh*LR/2,ly-lh/2,lh)+T(W/2,O_['hy'][0],'お気に入りのテーブル、',O_['hfs'],900,INK,'middle','letter-spacing="-2"')
ob+=T(W/2,O_['hy'][1],'Ohouseで見つけよう',O_['hfs'],900,INK,'middle','letter-spacing="-2"')
svg(ob,'outro',W,H)
th=O_['th']
for i,p in enumerate(PS):
    im=b64(cover(p['path'],th,th)); o=24
    b=f'<g filter="url(#sh2)"><rect x="{o-6}" y="{o-6}" width="{th+12}" height="{th+12}" rx="24" fill="#FFFFFF"/></g><clipPath id="t{i}"><rect x="{o}" y="{o}" width="{th}" height="{th}" rx="18"/></clipPath><image x="{o}" y="{o}" width="{th}" height="{th}" preserveAspectRatio="xMidYMid slice" clip-path="url(#t{i})" xlink:href="{im}"/>'
    r=th*0.15; b+=badge(o+r*0.95,o+r*0.95,r,p['rank'])
    svg(b,f'th{i+1:02d}',th+2*o,th+2*o)
for st in (0,1):
    h=O_['ctah']; w=h*5.0; fs=h*0.4
    b=f'<rect x="4" y="4" width="{w-8}" height="{h-8}" rx="{(h-8)/2}" fill="{BLU if st==0 else "#1FA9D6"}"/>'+T(w/2-h*0.18,h/2+fs*0.36,'いますぐチェック',fs,900,'#FFFFFF','middle')
    ax=w-h*0.72; ay=h/2; b+=f'<polyline points="{ax},{ay-h*0.13} {ax+h*0.13},{ay} {ax},{ay+h*0.13}" fill="none" stroke="#FFFFFF" stroke-width="{h*0.07:.1f}" stroke-linecap="round" stroke-linejoin="round"/>'
    svg(b,f'cta_{st}',w,h)
json.dump(dict(C=C,LAY=LAY,BK=BK),open(L+'layout.json','w'))
json.dump(JOBS,open(L+'jobs.json','w'))
subprocess.run(['node',B+'nr/batch.js',L+'jobs.json'],check=True)
print('ok',FMT,len(JOBS))

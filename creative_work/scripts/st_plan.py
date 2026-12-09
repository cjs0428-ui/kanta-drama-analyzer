import json,re,io,base64,os,subprocess
from PIL import Image,ImageDraw,ImageFont
B='/tmp/claude-0/s/916618789697/scratchpad/'; ST=B+'storage/'; O=ST+'plan/'; os.makedirs(O+'frames',exist_ok=True)
FJ=ImageFont.truetype(B+'fonts/NotoSansJP-VF.ttf',100); FK=ImageFont.truetype(B+'fonts/NotoSansKR-VF.ttf',100)
def tw(t,sz,wt,kr=False):
    f=FK if kr else FJ; f.set_variation_by_axes([wt]); return ImageDraw.Draw(Image.new('L',(1,1))).textlength(t,font=f)*sz/100
def esc(t): return t.replace('&','&amp;').replace('<','&lt;')
def T(x,y,t,sz,wt,col,anchor='start',extra='',kr=False):
    ff='Noto Sans KR' if kr else 'Noto Sans JP'
    return f'<text x="{x:.1f}" y="{y:.1f}" font-family="{ff}, sans-serif" font-size="{sz:.1f}" font-weight="{wt}" fill="{col}" text-anchor="{anchor}" {extra}>{esc(t)}</text>'
def K(*a,**k): return T(*a,kr=True,**k)
def b64(im,fmt='JPEG'):
    buf=io.BytesIO(); (im.convert('RGB').save(buf,'JPEG',quality=90) if fmt=='JPEG' else im.save(buf,'PNG')); return f"data:image/{'jpeg' if fmt=='JPEG' else 'png'};base64,"+base64.b64encode(buf.getvalue()).decode()
def cover(path,w,h,s=1.5):
    im=Image.open(path).convert('RGB'); w2,h2=int(w*s),int(h*s); sc=max(w2/im.width,h2/im.height); im=im.resize((int(im.width*sc)+1,int(im.height*sc)+1),Image.LANCZOS)
    ox=(im.width-w2)//2; oy=(im.height-h2)//2; return im.crop((ox,oy,ox+w2,oy+h2))
import budoux; _BP=budoux.load_default_japanese_parser()
def wrap(t,sz,wt,maxw,kr=False):
    ch=[q for ph in (_BP.parse(t) if not kr else [t]) for q in re.split(r'(\s+)',ph) if q]; lines=[]; cur=''
    for c in ch:
        if tw(cur+c,sz,wt,kr)<=maxw or not cur.strip(): cur+=c
        else: lines.append(cur.rstrip()); cur=c.lstrip()
        while tw(cur,sz,wt,kr)>maxw:
            k=len(cur)
            while k>1 and tw(cur[:k],sz,wt,kr)>maxw: k-=1
            lines.append(cur[:k]); cur=cur[k:]
    if cur.strip(): lines.append(cur.rstrip())
    return lines
def clean(n): return re.sub(r'\s+',' ',re.sub(r'[［\[][^］\]]*[］\]]','',n)).strip()
BLU='#35C5F0'; BLD='#0FA3D9'; INK='#1B1D1F'; GR='#9EA4AA'; TX='#2F3438'; BG='#F5F8FA'; LB='#E6F7FD'
lg=Image.open(B+'logo_dl/logo_placeholder.png').convert('RGBA'); LR=lg.width/lg.height; L64=b64(lg,'PNG')
def logo(x,y,h): return f'<image x="{x:.1f}" y="{y:.1f}" width="{h*LR:.1f}" height="{h:.1f}" xlink:href="{L64}"/>'
DEF=('<defs><filter id="sh" x="-20%" y="-20%" width="140%" height="150%"><feDropShadow dx="0" dy="12" stdDeviation="16" flood-color="#1B3A4B" flood-opacity="0.12"/></filter>'
     '<filter id="sh2" x="-30%" y="-30%" width="160%" height="180%"><feDropShadow dx="0" dy="6" stdDeviation="8" flood-color="#1B3A4B" flood-opacity="0.15"/></filter></defs>')
JOBS=[]
def svg(body,fn,w,h,bg=True):
    p=O+fn+'.svg'; open(p,'w').write(f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="{w}" height="{h}" viewBox="0 0 {w} {h}">'+DEF+body+'</svg>')
    JOBS.append(dict(i=p,o=O+fn+'.png',w=w,h=h,t=0))
PS=json.load(open(ST+'picks.json'))
for p in PS: p['nm']=clean(p['name']); p['path']=ST+f"img/{p['id']}.jpg"
ZONES=[('closet','クローゼット','ハンガーをそろえるだけで、すっきり'),('living','リビング','出しっぱなしは、ボックスにぽん'),
       ('desk','デスク周り','配線と本を、見せずに整える'),('small','コスメ・小物','毎日使うものこそ、定位置を'),('entry','玄関・壁面','壁を使えば、床が広がる')]
NOTE='※2026.12.9時点の価格です。代表オプション基準で、変動する場合があります。'
W,H=1080,1920
dots=''.join(f'<circle cx="{x}" cy="{y}" r="2.2"/>' for x in range(30,W,48) for y in range(30,H,48))
BGS=f'<rect width="{W}" height="{H}" fill="{BG}"/><g fill="#DCE6EC">{dots}</g>'
def note(): return T(W/2,1890,NOTE,19,500,'#8D959B','middle')
def chk(x,y,s,on,col=BLU):
    b=f'<rect x="{x}" y="{y}" width="{s}" height="{s}" rx="{s*0.24:.1f}" fill="{col if on else "#FFFFFF"}" stroke="{col if on else "#C9D3DA"}" stroke-width="{s*0.08:.1f}"/>'
    if on: b+=f'<polyline points="{x+s*0.24:.1f},{y+s*0.52:.1f} {x+s*0.43:.1f},{y+s*0.7:.1f} {x+s*0.77:.1f},{y+s*0.32:.1f}" fill="none" stroke="#FFFFFF" stroke-width="{s*0.12:.1f}" stroke-linecap="round" stroke-linejoin="round"/>'
    return b
def bmk(x,y,k=1.0,filled=False):
    d=f'M{x},{y+4*k} Q{x},{y} {x+4*k},{y} H{x+40*k} Q{x+44*k},{y} {x+44*k},{y+4*k} V{y+54*k} L{x+22*k},{y+41*k} L{x},{y+54*k} Z'
    return f'<path d="{d}" fill="{BLU if filled else "#FFFFFF"}" stroke="{BLU if filled else INK}" stroke-width="{3.4*k:.1f}" stroke-linejoin="round"/>'
def price_row(x,y,p,fs):
    b=''; xx=x
    if p['disc']>0: b+=T(xx,y,f"{p['disc']}%",fs,900,BLU); xx+=tw(f"{p['disc']}%",fs,900)+fs*0.3
    b+=T(xx,y,f"{p['price']:,}",fs*1.05,900,INK); xx+=tw(f"{p['price']:,}",fs*1.05,900)+3; b+=T(xx,y,'円',fs*0.62,700,INK); return b
def star(x,y,p,fs): return T(x,y,'★',fs,700,BLU)+T(x+fs*1.15,y,f"{p['rev']}",fs,800,TX)+T(x+fs*1.15+tw(f"{p['rev']}",fs,800)+fs*0.35,y,f"レビュー {p['revn']:,}",fs*0.92,500,GR)
def rowcard(p,X,Y,CW,CH,cid,filled=False):
    PH=CH-56; px,py=X+28,Y+28; ix=px+PH+40; iw=CW-(ix-X)-40
    b=f'<g filter="url(#sh)"><rect x="{X}" y="{Y}" width="{CW}" height="{CH}" rx="34" fill="#FFFFFF"/></g>'
    b+=f'<clipPath id="{cid}"><rect x="{px}" y="{py}" width="{PH}" height="{PH}" rx="24"/></clipPath><image x="{px}" y="{py}" width="{PH}" height="{PH}" preserveAspectRatio="xMidYMid slice" clip-path="url(#{cid})" xlink:href="{b64(cover(p["path"],PH,PH))}"/>'
    b+=T(ix,Y+86,p['brand'],27,700,GR)
    nfs=40; nl=wrap(p['nm'],nfs,800,iw-70)
    if len(nl)>3: nfs=35; nl=wrap(p['nm'],nfs,800,iw-30)
    for j,l in enumerate(nl[:3]): b+=T(ix,Y+148+j*nfs*1.3,l,nfs,800,INK)
    b+=star(ix,Y+CH-118,p,27)+price_row(ix,Y+CH-44,p,46)+bmk(X+CW-80,Y+44,1.0,filled)
    return b
def header(): return logo(70,92,58)+T(W-70,128,'年末大掃除',30,800,BLD,'end')
def progress(n,y=300):
    b=''; x0=70
    for i,(k,zn,_) in enumerate(ZONES):
        on=i<n; cw=tw(zn,24,700)+64; b+=f'<rect x="{x0}" y="{y-36}" width="{cw:.0f}" height="52" rx="26" fill="{BLU if on else "#FFFFFF"}" stroke="{BLU if on else "#D5DEE4"}" stroke-width="2"/>'
        b+=T(x0+cw/2,y-2,('✓ ' if on else '')+zn,24,700,'#FFFFFF' if on else '#8D959B','middle'); x0+=cw+10
    return b
F={}
# F1 hook
b=BGS+header()
b+=T(70,330,'年末大掃除、',112,900,INK,'start','letter-spacing="-3"')+T(70,470,'どこから始める？',112,900,INK,'start','letter-spacing="-3"')
b+=T(70,560,'Ohouseの人気収納で、"しまう場所"づくり。',38,700,TX)
pos=[(70,660,420,-5),(560,700,440,4),(150,1130,380,3),(600,1170,400,-4),(330,1460,360,-2)]
for i,(x,y,s,r) in enumerate(pos):
    p=PS[[0,2,4,6,8][i]]
    b+=f'<g transform="rotate({r} {x+s/2} {y+s/2})"><g filter="url(#sh)"><rect x="{x-12}" y="{y-12}" width="{s+24}" height="{s+24}" rx="30" fill="#FFFFFF"/></g><clipPath id="h{i}"><rect x="{x}" y="{y}" width="{s}" height="{s}" rx="22"/></clipPath><image x="{x}" y="{y}" width="{s}" height="{s}" preserveAspectRatio="xMidYMid slice" clip-path="url(#h{i})" xlink:href="{b64(cover(p["path"],s,s))}"/></g>'
F['01_hook']=b+note()
# F2 checklist
b=BGS+header()+T(70,330,'まずはここから',44,800,BLD)+T(70,450,'大掃除チェックリスト',96,900,INK,'start','letter-spacing="-2"')
b+=f'<g filter="url(#sh)"><rect x="70" y="540" width="940" height="1130" rx="40" fill="#FFFFFF"/></g>'
for i,(k,zn,cp) in enumerate(ZONES):
    y=600+i*212; sub=[p for p in PS if p['zone']==k][0]['sub']
    b+=chk(130,y+30,92,False)+T(260,y+86,zn,60,900,INK)+T(260,y+140,sub,30,500,GR)
    if i<4: b+=f'<line x1="130" y1="{y+192}" x2="950" y2="{y+192}" stroke="#EEF2F5" stroke-width="3"/>'
F['02_checklist']=b+note()
# F3-7 zones
for i,(k,zn,cp) in enumerate(ZONES):
    ps=[p for p in PS if p['zone']==k]
    b=BGS+header()+progress(i+1)
    b+=chk(70,410,118,True)+T(220,510,zn,104,900,INK,'start','letter-spacing="-2"')+T(70,640,cp,50,800,TX)
    for j,p in enumerate(ps): b+=rowcard(p,70,730+j*500,940,450,f'z{i}{j}',filled=(j==0))
    b+=T(W/2,1760,f'{i+1} / 5',30,800,'#8D959B','middle')
    F[f'{i+3:02d}_{k}']=b+note()
# F8 outro
b=BGS+logo(W/2-33*LR,150,66)
b+=T(W/2,420,'すっきり片づけて、',92,900,INK,'middle','letter-spacing="-2"')+T(W/2,540,'新しい年へ。',92,900,INK,'middle','letter-spacing="-2"')
b+=f'<g filter="url(#sh)"><rect x="140" y="640" width="800" height="640" rx="40" fill="#FFFFFF"/></g>'
for i,(k,zn,cp) in enumerate(ZONES):
    y=690+i*112; b+=chk(200,y+8,64,True)+T(300,y+60,zn,46,800,INK)
    ths=[p for p in PS if p['zone']==k]
    for j,p in enumerate(ths): x=720+j*92; b+=f'<clipPath id="o{i}{j}"><rect x="{x}" y="{y}" width="80" height="80" rx="14"/></clipPath><image x="{x}" y="{y}" width="80" height="80" preserveAspectRatio="xMidYMid slice" clip-path="url(#o{i}{j})" xlink:href="{b64(cover(p["path"],80,80))}"/>'
h=124; w=640; fs=h*0.38; x=W/2-w/2; y=1400
b+=f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{h/2}" fill="{BLU}"/>'+T(W/2-20,y+h/2+fs*0.36,'人気の収納をチェック',fs,900,'#FFFFFF','middle')
ax=x+w-70; ay=y+h/2; b+=f'<polyline points="{ax},{ay-16} {ax+16},{ay} {ax},{ay+16}" fill="none" stroke="#FFFFFF" stroke-width="8" stroke-linecap="round" stroke-linejoin="round"/>'
F['08_outro']=b+note()
for n,body in F.items(): svg(body,'frames/'+n,W,H)
json.dump(JOBS,open(O+'jobs.json','w')); subprocess.run(['node',B+'nr/batch.js',O+'jobs.json'],check=True); print('frames',len(F))

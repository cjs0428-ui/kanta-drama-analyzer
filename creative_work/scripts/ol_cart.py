import sys
sys.path.insert(0,'/tmp/claude-0/s/916618789697/scratchpad/scripts')
from ol_svg import *
WHITE=(255,255,255)
# highest-discount item: 2093235 Low Sleep, in-stock option SS 8.5cm cream ivory ¥45,000 -> ¥14,390 (68%OFF) as of 12/14
IT=dict(img=D+'img/2093235_o3.png',brand='VASPHOR',name='【アウトレット】Low Sleep ローベッドフレーム',opt='SS(横120x縦200) - 高さ8.5cm / クリームアイボリー',
        orig=45000,price=14390,off=68)
# PROPOSED season-off copy (needs approval)
HERO=D+'img/2093235_o3.png'
CC=dict(p1='年末シーズンオフ',p2a='人気ローベッドが',p2b='最大68%OFF')
def cart(x,y,w,s=1.0):
    S=lambda v: v*s; b=[]; h=S(428)
    b.append(f'<g id="cart_card"><rect x="{x}" y="{y}" width="{w}" height="{h:.0f}" rx="{S(22):.0f}" fill="#FFFFFF" filter="url(#sh)"/>')
    pd=S(30)
    b.append(T(x+pd,y+S(48),'カート',S(26),800,INK,id_='cart_title'))
    b.append(T(x+w-pd,y+S(48),'1点',S(20),600,GREY,'end'))
    b.append(f'<rect x="{x+pd}" y="{y+S(68):.1f}" width="{w-2*pd}" height="{max(1,S(2)):.1f}" fill="{rgb(LINE)}"/>')
    iy=y+S(88); cb=S(28)
    b.append(f'<rect x="{x+pd}" y="{iy:.1f}" width="{cb:.1f}" height="{cb:.1f}" rx="{S(6):.1f}" fill="{rgb(BLUE)}"/><path d="M{x+pd+S(7):.1f} {iy+S(14):.1f} l{S(5):.1f} {S(5):.1f} l{S(9):.1f} {-S(10):.1f}" fill="none" stroke="#fff" stroke-width="{S(3.2):.1f}" stroke-linecap="round" stroke-linejoin="round"/>')
    th=S(150); tx=x+pd+cb+S(16)
    b.append(image(IT['img'],round(tx),round(iy),round(th),round(th),0.5,0.55,rx=round(S(12)),id_='cart_thumb',cid='ct'))
    qx=tx+th+S(20); mw=x+w-pd-qx
    b.append(T(qx,iy+S(22),IT['brand'],S(18),600,GREY))
    nm=IT['name']; fs=S(23)
    while tw(nm,fs,700)>mw and fs>S(17): fs-=0.5
    b.append(T(qx,iy+S(54),nm,round(fs,1),700,INK,id_='cart_name'))
    of=S(17.5)
    while tw(IT['opt'],of,400)>mw and of>S(13): of-=0.5
    b.append(T(qx,iy+S(82),IT['opt'],round(of,1),400,GREY,id_='cart_option'))
    b.append(T(qx,iy+S(108),'送料無料 ・ 2〜4営業日でお届け',S(17),600,BLUE,id_='cart_delivery'))
    # price row
    py=iy+S(146); o=yen(IT['orig']); ow=tw(o,S(20),500)
    b.append(T(qx,py,o,S(20),500,(160,160,160),id_='cart_orig')+f'<rect x="{qx:.1f}" y="{py-S(7):.1f}" width="{ow:.1f}" height="{max(1,S(1.6)):.1f}" fill="#A0A0A0"/>')
    b.append(T(qx+ow+S(12),py+S(1),f"{IT['off']}%",S(30),800,RED,id_='cart_off'))
    b.append(T(qx+ow+S(12)+tw(f"{IT['off']}%",S(30),800)+S(10),py+S(1),yen(IT['price']),S(32),800,INK,id_='cart_price'))
    ty=y+S(292)
    b.append(f'<rect x="{x+pd}" y="{ty-S(26):.1f}" width="{w-2*pd}" height="{max(1,S(2)):.1f}" fill="{rgb(LINE)}"/>')
    b.append(T(x+pd,ty+S(10),'支払い金額',S(22),600,INK2)+T(x+w-pd,ty+S(12),yen(IT['price']),S(34),800,INK,'end',id_='cart_total'))
    by=y+S(330); bh=S(72)
    b.append(f'<g id="cart_button"><rect x="{x+pd}" y="{by:.1f}" width="{w-2*pd}" height="{bh:.1f}" rx="{S(12):.1f}" fill="{rgb(BLUE)}"/>'+T(x+w/2,by+bh*0.66,'決済に進む（1点）',S(28),800,WHITE,'middle')+'</g>')
    # tap cue on the button
    cx,cy=x+w*0.72,by+bh*0.55
    b.append(f'<g id="tap"><circle cx="{cx:.1f}" cy="{cy:.1f}" r="{S(34):.1f}" fill="none" stroke="#FFFFFF" stroke-opacity="0.85" stroke-width="{S(3):.1f}"/><circle cx="{cx:.1f}" cy="{cy:.1f}" r="{S(20):.1f}" fill="#FFFFFF" fill-opacity="0.7"/></g>')
    b.append('</g>'); return '\n'.join(b),h
def build(fmt):
    b=[]
    if fmt=='11':
        W,H=1080,1080; b.append(f'<rect width="{W}" height="{H}" fill="{rgb(GRY)}"/>')
        g,_,h=plate(W/2,56,[(CC['p1'],WHITE)],60,id_='headline1'); b.append(g)
        g,_,h2=plate(W/2,56+h+14,[(CC['p2a'],WHITE),(CC['p2b'],BLUE)],56,id_='headline2'); b.append(g)
        py=56+h+14+h2+34; b.append(image(HERO,40,round(py),1000,440,0.5,0.55,rx=16,id_='photo',cid='ph'))
        g,ch=cart(110,570,860,1.0); b.append(g)
        b.append(f'<g id="bar"><rect x="0" y="{H-56}" width="{W}" height="56" fill="{rgb(INK)}"/>'+T(W/2,H-18,'アウトレット ｜ '+C['period']+' ｜ '+C['limit'],22,500,WHITE,'middle')+'</g>')
    elif fmt=='916':
        W,H=1080,1920; b.append(f'<rect width="{W}" height="{H}" fill="{rgb(GRY)}"/>')
        g,_,h=plate(W/2,250,[(CC['p1'],WHITE)],76,id_='headline1'); b.append(g)
        g,_,h2=plate(W/2,250+h+16,[(CC['p2a'],WHITE),(CC['p2b'],BLUE)],66,id_='headline2'); b.append(g)
        py=250+h+16+h2+44; b.append(image(HERO,56,round(py),968,700,0.5,0.55,rx=20,id_='photo',cid='ph'))
        g,ch=cart(84,round(py+560),912,1.06); b.append(g)
        b.append(T(W/2,round(py+560+ch+70),'アウトレット ｜ '+C['period'],32,800,INK,'middle',id_='period'))
        b.append(T(W/2,round(py+560+ch+116),C['limit'],26,600,INK2,'middle',id_='limit'))
    else:
        W,H=1920,1080; b.append(f'<rect width="{W}" height="{H}" fill="{rgb(GRY)}"/>')
        b.append(image(HERO,1000,60,860,960,0.5,0.55,rx=20,id_='photo',cid='ph'))
        g,_,h=plate(96,150,[(CC['p1'],WHITE)],68,anchor='start',id_='headline1'); b.append(g)
        g,_,h2=plate(96,150+h+16,[(CC['p2a'],WHITE),(CC['p2b'],BLUE)],60,anchor='start',id_='headline2'); b.append(g)
        g,ch=cart(96,410,1040,1.08); b.append(g)
        b.append(T(96,430+ch+80,'アウトレット ｜ '+C['period']+' ｜ '+C['limit'],30,700,INK,id_='period'))
    return W,H,svg(W,H,'\n'.join(b))
out=sys.argv[1]
for f in sys.argv[2:]:
    W,H,s=build(f); open(f'{out}/ohouse_outlet_seasonoff_cart_{f}.svg','w').write(s); print(f,W,H)

import sys
sys.path.insert(0,'/tmp/claude-0/s/916618789697/scratchpad/scripts')
from ol_svg import *
W=H=1080; WHITE=(255,255,255); BAR=44
def bar(txt,id_='bar'):
    return f'<g id="{id_}"><rect x="0" y="{H-BAR-12}" width="{W}" height="{BAR+12}" fill="{rgb(INK)}"/>'+T(W/2,H-BAR-12+38,txt,22,500,WHITE,'middle')+'</g>'
def bluebox(cx,y,parts,fs,padx=18,id_='offbox'):
    w=sum(tw(t,f,800) for t,f in parts)+2*padx; h=max(f for _,f in parts)*1.18
    x=cx-w/2; s=f'<g id="{id_}"><rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" fill="{rgb(BLUE)}"/>'
    sp=''.join(f'<tspan font-size="{f}">{t}</tspan>' for t,f in parts)
    s+=f'<text x="{x+padx:.1f}" y="{y+h*0.82:.1f}" font-family="Noto Sans JP" font-weight="800" fill="{rgb(INK)}">{sp}</text></g>'
    return s,w,h
def cover():
    b=[f'<rect width="{W}" height="{H}" fill="{rgb(GRY)}"/>']
    g,_,h=plate(W/2,70,[(C['h1'],WHITE)],56,id_='headline1'); b.append(g)
    g,_,h2=plate(W/2,70+h+14,[('届けてほしい日',BLUE),('に。',WHITE)],56,id_='headline2'); b.append(g)
    gy=70+h+14+h2+34; cw=(W-80-2*12)/3; ch=262
    for k,p in enumerate(P):
        x=40+(k%3)*(cw+12); y=gy+(k//3)*(ch+12)
        b.append(image(D+'img/'+p['img'],round(x),round(y),round(cw),ch,p['fx'],p['fy'],id_=f'photo_{p["id"]}'))
    y0=gy+2*ch+12+50
    b.append(T(W/2,y0,'アウトレット ｜ '+C['period'],34,800,INK,'middle',id_='period'))
    g,_,_=bluebox(W/2,y0+18,[('最大',44),('68%OFF',86)],86); b.append(g)
    b.append(bar('スワイプしてアイテムをチェック →'))
    return svg(W,H,'\n'.join(b))
def product(k,p):
    b=[f'<rect width="{W}" height="{H}" fill="{rgb(GRY)}"/>',image(D+'img/'+p['img'],0,0,W,H-BAR-12,p['fx'],p['fy'],id_='photo')]
    # index plate
    g,_,_=plate(40,40,[(f'{k+1:02d} / {len(P):02d}',WHITE)],26,padx=16,anchor='start',id_='index'); b.append(g)
    cw,chh=600,0; multi=p['id']!=2226438
    opts=OPTS[p['id']]
    rows=len(opts); ch=232+rows*46
    wb=sum(tw(t,f,800) for t,f in [(('最大' if multi else ''),24),(f"{p['off']}%OFF",40)])+24+16+tw(yen(p['price'])+('〜' if multi else ''),46,800)
    cw=int(max(420,tw(p['name'],36,800),wb,max(tw(o,22,600)+36 for o in opts))+64)
    pos=CPOS[p['id']]; x=40 if pos[1]=='l' else W-40-cw; y=110 if pos[0]=='t' else H-BAR-12-40-ch
    b.append(f'<g id="callout" filter="url(#sh)"><rect x="{x}" y="{y}" width="{cw}" height="{ch}" rx="6" fill="#FFFFFF"/></g>')
    b.append(T(x+32,y+48,p['brand'],22,600,GREY,id_='brand'))
    b.append(T(x+32,y+92,p['name'],36,800,INK,id_='name'))
    g,bw,bh=bluebox(0,0,[(('最大' if multi else ''),24),(f"{p['off']}%OFF",40)],40,padx=12)
    # place bluebox at left (re-generate with offset)
    w_=sum(tw(t,f,800) for t,f in [(('最大' if multi else ''),24),(f"{p['off']}%OFF",40)])+24
    g,bw,bh=bluebox(x+32+w_/2,y+118,[(('最大' if multi else ''),24),(f"{p['off']}%OFF",40)],40,padx=12); b.append(g)
    b.append(T(x+32+bw+16,y+118+bh*0.82,yen(p['price'])+('〜' if multi else ''),46,800,INK,id_='price'))
    oy=y+200
    b.append(T(x+32,oy,'在庫ありのオプション',18,600,GREY,id_='opt_label'))
    for j,o in enumerate(opts):
        yy=oy+16+j*46; w2=tw(o,22,600)+36
        b.append(f'<g id="opt_{j}"><rect x="{x+32}" y="{yy}" width="{w2:.1f}" height="36" rx="18" fill="#FFFFFF" stroke="{rgb(LINE)}" stroke-width="2"/>'+T(x+32+w2/2,yy+25,o,22,600,INK2,'middle')+'</g>')
    b.append(bar('お届け日指定OK ｜ 国内発送・送料無料'))
    return svg(W,H,'\n'.join(b))
def end():
    b=[f'<rect width="{W}" height="{H}" fill="{rgb(GRY)}"/>']
    g,_,h=plate(W/2,90,[(C['h1'],WHITE)],56,id_='headline1'); b.append(g)
    g,_,h2=plate(W/2,90+h+14,[('届けてほしい日',BLUE),('に。',WHITE)],56,id_='headline2'); b.append(g)
    # calendar card
    cx0,cy0,cw,ch=230,330,620,400
    b.append(f'<g id="calendar"><rect x="{cx0}" y="{cy0}" width="{cw}" height="{ch}" rx="20" fill="#FFFFFF" filter="url(#sh)"/>')
    b.append(T(W/2,cy0+52,'2026年12月',28,800,INK,'middle'))
    gx=cx0+30; gw=(cw-60)/7
    for i,c in enumerate('日月火水木金土'): b.append(T(gx+gw*i+gw/2,cy0+96,c,18,600,RED if i==0 else (BLUE if i==6 else GREY),'middle'))
    for d in range(1,32):
        r,c=divmod(d+1,7); xx=gx+gw*c+gw/2; yy=cy0+140+r*52
        if d==30: b.append(f'<circle cx="{xx:.1f}" cy="{yy-7:.1f}" r="22" fill="{rgb(BLUE)}"/>')
        col=WHITE if d==30 else (INK if d>=16 else (190,186,180)); b.append(T(xx,yy,str(d),20,700 if d>=16 else 400,col,'middle'))
    b.append('</g>')
    b.append(T(W/2,cy0+ch+70,C['sub'],44,800,INK,'middle',id_='sub'))
    x=W/2-(sum(tw(c,24,600)+40 for c in C['chips'])+12)/2
    for c in C['chips']:
        w2=tw(c,24,600)+40; b.append(f'<rect x="{x:.1f}" y="{cy0+ch+96}" width="{w2:.1f}" height="42" rx="21" fill="#FFFFFF" stroke="{rgb(LINE)}" stroke-width="2"/>'+T(x+w2/2,cy0+ch+96+29,c,24,600,INK2,'middle')); x+=w2+12
    # CTA
    by=cy0+ch+170; bw_=620; bh=84
    tx=tw(C['cta'],34,800)
    b.append(f'<g id="cta"><rect x="{W/2-bw_/2}" y="{by}" width="{bw_}" height="{bh}" rx="{bh/2}" fill="{rgb(BLUE)}"/>'+T(W/2-12,by+bh*0.66,C['cta'],34,800,WHITE,'middle')+
             f'<path d="M{W/2-12+tx/2+12} {by+bh/2-12} l12 12 l-12 12" fill="none" stroke="#fff" stroke-width="5" stroke-linecap="round" stroke-linejoin="round"/></g>')
    b.append(bar(C['period']+' ｜ '+C['limit']))
    return svg(W,H,'\n'.join(b))
out=sys.argv[1]
cards=[('01_cover',cover())]+[(f'{k+2:02d}_{p["id"]}',product(k,p)) for k,p in enumerate(P)]+[('08_end',end())]
for n,s in cards: open(f'{out}/ohouse_outlet_carousel_{n}.svg','w').write(s); print(n)

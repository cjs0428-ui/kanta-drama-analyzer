import sys,json,re,hashlib,os
from PIL import Image,ImageDraw,ImageFont
b=sys.argv[1]; FONT=sys.argv[2]
n=json.load(open(f'{b}/native_media.json'))
def F(sz,wt=500):
    f=ImageFont.truetype(FONT,sz)
    try: f.set_variation_by_axes([wt])
    except Exception: pass
    return f
order=[]; groups={}
seen=set()
for x in n:
    k=hashlib.md5(x['img'].encode()).hexdigest()[:10]
    p=f'{b}/dl_native/{k}.img'
    key=(x['gid'],x['img'])
    if key in seen: continue
    seen.add(key)
    if x['gid'] not in groups: groups[x['gid']]=[]; order.append(x['gid'])
    groups[x['gid']].append((x,p if os.path.exists(p) else None))
TW,TH,COLS,PAD=220,280,8,10
sel=json.load(open(f'{b}/inap_goods.json')); SEL={str(g['id']):g.get('isSelling') for g in sel}
rowsH=0; layout=[]
for gid in order:
    items=groups[gid]; nr=(len(items)+COLS-1)//COLS
    layout.append((gid,items,nr)); rowsH+=50+nr*(TH+PAD)+10
W=COLS*(TW+PAD)+PAD; H=70+rowsH
im=Image.new('RGB',(W,H),(245,245,245)); d=ImageDraw.Draw(im)
d.text((PAD,18),'INAP SQUARE — JP native media on Ohouse JP (review photo / JP styling shot / house tour)',font=F(24,700),fill=(17,17,17))
y=70
COL={'review':(214,48,49),'styling_jp':(53,197,240),'styling_jp_video':(120,60,200),'housetour_blog':(40,150,90)}
LBL={'review':'JP購入レビュー','styling_jp':'JPスタイリング','styling_jp_video':'JP動画','housetour_blog':'ハウスツアー'}
for gid,items,nr in layout:
    nm=items[0][0]['name']
    d.text((PAD,y+10),f'{gid}  {nm}   [{"販売中" if SEL.get(gid) else "販売終了"}]  {len(items)}点',font=F(20,700),fill=(17,17,17))
    y+=50
    for i,(x,p) in enumerate(items):
        cx=PAD+(i%COLS)*(TW+PAD); cy=y+(i//COLS)*(TH+PAD)
        d.rectangle([cx,cy,cx+TW,cy+TH],fill=(255,255,255))
        if p:
            t=Image.open(p).convert('RGB'); s=max(TW/t.width,(TH-30)/t.height)
            t=t.resize((int(t.width*s)+1,int(t.height*s)+1)); l=(t.width-TW)//2; tp=(t.height-(TH-30))//2
            im.paste(t.crop((l,tp,l+TW,tp+TH-30)),(cx,cy))
        else:
            d.text((cx+10,cy+100),'host blocked\n(not downloaded)',font=F(16),fill=(120,120,120))
        c=COL[x['kind']]; d.rectangle([cx,cy+TH-30,cx+TW,cy+TH],fill=c)
        lab=LBL[x['kind']]+('' if x['kind']=='review' else (' tag' if x.get('tag') else ' notag'))
        d.text((cx+8,cy+TH-27),lab,font=F(16,700),fill=(255,255,255))
    y+=nr*(TH+PAD)+10
im.save(sys.argv[3],quality=85); print(im.size)

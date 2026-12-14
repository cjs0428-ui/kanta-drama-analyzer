# 1P outlet 12/16-12/31 — product data (ohouse.com JP product pages, 2026-12-14 snapshot; in-stock options only)
D='/tmp/claude-0/s/916618789697/scratchpad/outlet/'
P=[  # id, short name (from product name), brand, image, focus(x,y 0-1), max%OFF(in-stock), min price(in-stock)
 dict(id=2093235,name='ローベッドフレーム',full='【アウトレット】Low Sleep ローベッドフレーム［2色・3サイズ］',brand='VASPHOR',img='2093235_o3.png',fx=0.5,fy=0.55,off=68,price=13590),
 dict(id=2226438,name='ブックシェルフ 40cm',full='MUTTE ブックシェルフ 40cm［3色］',brand='VASPHOR',img='2226438_o0.png',fx=0.55,fy=0.62,off=62,price=6800),
 dict(id=1845638,name='ハンガーラック',full='ROOMING ハンガーラック 1段 80cm［2色］',brand='SOFSYS',img='1845638_o0.jpg',fx=0.44,fy=0.40,off=55,price=13490),
 dict(id=744052,name='全身鏡',full='全身鏡［3色・2サイズ］',brand='woodray',img='744052_o3.jpg',fx=0.70,fy=0.42,off=42,price=8190),
 dict(id=873743,name='マガジンラック',full='ボールド マガジンラック［3色・2サイズ］',brand='woodray',img='873743_o0.jpg',fx=0.45,fy=0.5,off=35,price=12390),
 dict(id=1100458,name='スタンドパーテーション',full='ラウンド スタンド パーテーション［2色・2種・2サイズ］',brand='woodray',img='1100458_o0.jpg',fx=0.6,fy=0.5,off=14,price=10290),
]
# ---- PROPOSED copy (needs approval; not from a user copy table) ----
C=dict(
 tag='アウトレット',
 h1='年末年始も、', h2='届けてほしい日に。',
 sub='お届け日指定OK', chips=['国内発送','送料無料'],
 period='12/16(水)〜12/31(木)', limit='なくなり次第終了',
 cta='アウトレットをチェック',
 note='※一部地域・天候等により、ご希望日にお届けできない場合があります。',
)
BLUE=(53,197,240); INK=(17,17,17); INK2=(68,68,68); GREY=(120,120,120); BG=(247,244,239); LINE=(228,222,214); RED=(214,48,49)
FP='/tmp/claude-0/s/916618789697/scratchpad/fonts/NotoSansJP-VF.ttf'
def yen(v): return '¥{:,}'.format(v)

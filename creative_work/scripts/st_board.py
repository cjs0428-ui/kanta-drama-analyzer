exec(open('/tmp/claude-0/s/916618789697/scratchpad/scripts/st_plan.py').read().split("F={}")[0])
JOBS.clear()
import glob
FR=sorted(glob.glob(O+'frames/*.png'))
# ---------- Board 1: concept + lineup
BW,BH=2400,1500
b=f'<rect width="{BW}" height="{BH}" fill="#FFFFFF"/><rect width="{BW}" height="150" fill="{INK}"/>'
b+=K(80,95,'오하우스 수납 카테고리 · 연말 대청소 소재 기획안',50,800,'#FFFFFF')+K(BW-80,95,'2026.12.9 · 01 컨셉 / 상품',28,500,'#B8C2C9','end')
def sec(y,title,lines,x=80,w=1060):
    o=K(x,y,title,30,800,BLD); yy=y+50
    for ln in lines:
        jp=ln.startswith('JP:'); t=ln[3:] if jp else ln
        for l in (wrap(t,30,700,w) if jp else wrap(t,27,500,w,kr=True)):
            o+=(T(x,yy,l,30,800,INK) if jp else K(x,yy,l,27,500,TX)); yy+=44 if jp else 40
    return o,yy+34
y=230; parts=[
 ('컨셉',['「年末大掃除チェックリスト」 — 대청소 체크리스트를 하나씩 체크하면서 공간별 인기 수납템을 2개씩 소개합니다.']),
 ('인사이트',['연말 대청소 시즌에는 "어디서부터 치워야 하지?"가 가장 큰 고민. 공간을 5개로 나눠 \'수납 자리\'부터 정해주는 제안형 소재입니다.']),
 ('카피 (일본어, 안)',['JP:훅: 年末大掃除、どこから始める？','JP:서브: Ohouseの人気収納で、"しまう場所"づくり。','JP:클로징: すっきり片づけて、新しい年へ。','JP:CTA: 人気の収納をチェック']),
 ('구성',['세로 영상 8컷 · 약 17초 (9:16 기준, 1:1 / 16:9 확장). 같은 8컷을 캐러셀 8장으로도 활용 가능.']),
 ('모션',['커서가 체크박스를 탭하면 블루 체크 + 상단 진행 칩이 하나씩 채워짐 → 상품 카드 2장이 톡 떨어지고 북마크 탭. 인기 테이블 TOP12 영상과 같은 오하우스 KV 톤 (연회색 배경 · 흰 카드 · 오하우스 블루).']),
 ('상품 선정 기준',['오하우스 「収納・整理用品」 하위 5개 카테고리 인기순 상위에서 공간별 2개씩, 리뷰 수가 많은 상품 우선 (2026.12.9 기준). 가격·리뷰 수는 변동될 수 있어 하단 주석 표기.']),
]
for t,l in parts: o,y=sec(y,t,l); b+=o
# lineup table
X0=1240; b+=f'<rect x="{X0-40}" y="190" width="{BW-X0}" height="{BH-230}" rx="28" fill="{BG}"/>'+K(X0,250,'공간별 상품 (10개)',30,800,BLD)
rh=112; y0=285
for i,p in enumerate(PS):
    y=y0+i*rh; zn=[z[1] for z in ZONES if z[0]==p['zone']][0]
    if i%2==0: b+=T(X0,y+68,zn,24,800,INK)
    b+=f'<clipPath id="lt{i}"><rect x="{X0+190}" y="{y+8}" width="100" height="100" rx="16"/></clipPath><image x="{X0+190}" y="{y+8}" width="100" height="100" preserveAspectRatio="xMidYMid slice" clip-path="url(#lt{i})" xlink:href="{b64(cover(p["path"],100,100))}"/>'
    b+=T(X0+315,y+40,p['brand'],20,700,GR)+T(X0+315,y+76,(p['nm'] if tw(p['nm'],26,800)<540 else wrap(p['nm'],26,800,520)[0]+'…'),26,800,INK)
    b+=T(X0+315,y+106,f"★{p['rev']}  レビュー {p['revn']:,}",19,600,GR)
    b+=T(BW-80,y+76,f"{p['price']:,}円",30,900,INK,'end')+(T(BW-80,y+40,f"{p['disc']}%OFF",22,900,BLU,'end') if p['disc'] else '')
    if i%2==1 and i<9: b+=f'<line x1="{X0}" y1="{y+rh-2}" x2="{BW-80}" y2="{y+rh-2}" stroke="#DCE4EA" stroke-width="2"/>'
b+=K(80,BH-62,'※ 로고는 임시 이미지 — 공식 로고 파일을 받으면 교체합니다.',22,500,GR)
svg(b,'board_01_concept',BW,BH)
# ---------- Board 2: storyboard
BW,BH=2400,2140; fw,fh=405,720; gx=(BW-4*fw)/5
CAP=[('#1 훅','0.0–2.2s','「年末大掃除、どこから始める？」 헤드라인 등장 → 공간별 대표 상품 사진 5장이 흩어지듯 톡톡 떨어져 쌓임 (어수선한 대청소 전 느낌)'),
     ('#2 체크리스트','2.2–4.0s','체크리스트 카드가 올라오고 5개 공간이 순서대로 등장. 체크박스는 아직 빈칸'),
     ('#3 クローゼット','4.0–6.0s','커서가 체크박스 탭 → 블루 체크 + 상단 칩 채움. 공간 카피 후 상품 카드 2장이 톡 떨어지고 첫 카드 북마크 탭'),
     ('#4 リビング','6.0–8.0s','같은 패턴 반복 (체크 → 카드 2장 → 북마크). 진행 칩 2/5'),
     ('#5 デスク周り','8.0–10.0s','진행 칩 3/5'),
     ('#6 コスメ・小物','10.0–12.0s','진행 칩 4/5'),
     ('#7 玄関・壁面','12.0–14.0s','진행 칩 5/5 — 마지막 체크 때 반짝 효과'),
     ('#8 엔딩','14.0–17.0s','5개 모두 체크된 리스트 + 썸네일 → 「すっきり片づけて、新しい年へ。」 → CTA 버튼 커서 탭')]
b=f'<rect width="{BW}" height="{BH}" fill="#FFFFFF"/><rect width="{BW}" height="150" fill="{INK}"/>'
b+=K(80,95,'스토리보드 · 9:16 · 약 17초 (8컷)',50,800,'#FFFFFF')+K(BW-80,95,'02 컷 구성 · 캐러셀 8장으로도 사용 가능',28,500,'#B8C2C9','end')
for i,f in enumerate(FR):
    r,c=divmod(i,4); x=gx+c*(fw+gx); y=200+r*(fh+300)
    im=Image.open(f).convert('RGB').resize((fw*2,fh*2),Image.LANCZOS)
    b+=f'<g filter="url(#sh)"><rect x="{x}" y="{y}" width="{fw}" height="{fh}" rx="18" fill="#FFFFFF"/></g><clipPath id="fr{i}"><rect x="{x}" y="{y}" width="{fw}" height="{fh}" rx="18"/></clipPath><image x="{x}" y="{y}" width="{fw}" height="{fh}" clip-path="url(#fr{i})" xlink:href="{b64(im)}"/>'
    t,tm,d=CAP[i]; yy=y+fh+52
    b+=(K(x,yy,t,28,800,INK) if t.startswith('#1') or t.startswith('#2') or t.startswith('#8') else T(x,yy,t,28,800,INK))+K(x+fw,yy,tm,22,700,BLD,'end')
    for j,l in enumerate(wrap(d,22,500,fw,kr=True)[:5]): b+=K(x,yy+40+j*34,l,22,500,TX)
svg(b,'board_02_storyboard',BW,BH)
json.dump(JOBS,open(O+'jobs2.json','w')); subprocess.run(['node',B+'nr/batch.js',O+'jobs2.json'],check=True); print('boards ok')

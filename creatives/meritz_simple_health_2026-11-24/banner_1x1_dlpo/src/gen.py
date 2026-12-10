COMMON='''
.brand{position:absolute;left:0;right:0;top:24px;z-index:3}
.cp{position:absolute;left:0;right:0;text-align:center;z-index:3}
.pill{display:inline-block;background:#E5262A;color:#fff;font-size:24px;font-weight:800;padding:7px 22px;border-radius:30px;letter-spacing:-0.04em}
.h1{margin-top:12px;font-size:62px;font-weight:900;letter-spacing:-0.06em;line-height:1.1;color:#1B1D22}
.h2{display:inline-block;margin-top:10px;background:#E5262A;color:#fff;font-size:62px;font-weight:900;letter-spacing:-0.06em;line-height:1;padding:10px 22px 14px}
.h2 em{font-style:normal;color:#FFE14D}
.cond{margin-top:12px;font-size:21px;font-weight:600;color:#3E4351;letter-spacing:-0.045em}
.sb{position:absolute;left:90px;right:90px;height:86px;display:flex;border-radius:16px;overflow:hidden;background:#F23A2F;padding:6px;z-index:3;box-shadow:0 10px 26px rgba(120,20,30,.28)}
.sb .in{flex:1;background:#fff;border-radius:11px;display:flex;align-items:center;justify-content:center;padding:0 10px;font-size:34px;font-weight:700;color:#1B1D22;letter-spacing:-0.05em}
.sb .in i{display:inline-block;width:3px;height:38px;background:#1B1D22;margin-left:6px}
.sb .bt{width:96px;display:flex;align-items:center;justify-content:center}
.ft{position:absolute;left:0;right:0;bottom:0;height:66px;background:rgba(255,255,255,.92);padding:9px 26px 0;z-index:3;text-align:center}
.ft p{font-size:15px;line-height:1.4;color:#4A4F58;font-weight:600;letter-spacing:-0.04em}
.ft .s{color:#7A808B;font-size:13px}
'''
SB='<div class="sb" style="top:%dpx"><div class="in">내 보험료 확인하기<i></i></div><div class="bt"><svg width="50" height="50" viewBox="0 0 24 24" fill="none" stroke="#fff" stroke-width="2.8" stroke-linecap="round"><circle cx="10.5" cy="10.5" r="6.5"/><path d="M15.5 15.5L21 21"/></svg></div></div>'
FT='<div class="ft"><p>※ 간편보험은 일반심사 상품보다 보험료가 높을 수 있으며, 심사 결과에 따라 가입이 제한될 수 있습니다.</p><p class="s">손해보험협회 심의필 제○○○○-○○○○호(20○○.○○.○○~20○○.○○.○○)</p></div>'
def page(bg,img,cp_top,cp,sb_top=None):
    return f'''<!doctype html><html><head><meta charset="utf-8"><link rel="stylesheet" href="sq.css"><style>{COMMON}{bg}</style></head><body>
{img}
<div class="brand"><b>meritz</b>메리츠화재 | 올바른 맞춤간편건강보험</div>
<div class="cp" style="top:{cp_top}px">{cp}</div>
{SB%sb_top if sb_top else ''}
{FT}
</body></html>'''
A_CP='''<div class="pill">간편심사 보험</div>
<div class="h1">아파도 가입이 될까?</div>
<div class="h2">간편심사로 <em>확인</em>하세요</div>
<div class="cond">(인수지침에 따라 가입이 제한될 수 있음)</div>'''
B_CP='''<div class="pill">일반심사? 간편심사?</div>
<div class="h1">병력 있어도 가입 될까?</div>
<div class="h2"><em>3가지 질문</em>으로 간편하게</div>
<div class="cond">(간편심사 통과 시 가입 가능 · 인수지침에 따라 가입이 제한될 수 있음)</div>'''
A_BG='body{background:#F9CED7}.hi{position:absolute;left:%dpx;top:%dpx;width:%dpx;-webkit-mask-image:linear-gradient(90deg,transparent 0,#000 10%%)}'
B_BG='body{background:#BFE3F5}.hi{position:absolute;left:%dpx;top:%dpx;width:%dpx}'
open('A_배너.html','w').write(page(A_BG%(190,322,640),'<img class="hi" src="heroA.jpg">',70,A_CP))
open('A_배너_검색창.html','w').write(page(A_BG%(234,424,520),'<img class="hi" src="heroA.jpg">',70,A_CP,348))
open('B_배너.html','w').write(page(B_BG%(-60,-150,920),'<img class="hi" src="heroB.jpg">',70,B_CP))
open('B_배너_검색창.html','w').write(page(B_BG%(-40,-30,880),'<img class="hi" src="heroB.jpg">',70,B_CP,348))

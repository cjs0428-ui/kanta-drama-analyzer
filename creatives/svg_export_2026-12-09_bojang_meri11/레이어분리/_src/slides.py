import sys; sys.path.insert(0,'/tmp/claude-0/s/942863869570/scratchpad/m11/py')
from build import *
OUTER_HEX='#EAF5FE'; CIRC_HEX='#D2E6FE'
def bgl(s,circle=True,frame=None,fc='#6E747B',fw=4):
    svg=f'<rect width="{s.w}" height="{s.h}" fill="{OUTER_HEX}"/>'
    if circle and s.tag in CIR:
        cx,cy,r=CIR[s.tag]; svg+=f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{CIRC_HEX}"/>'
    s.raw('background',svg)
def frame(s,inset,fc,fw):
    s.raw('frame',f'<rect x="{inset}" y="{inset}" width="{s.w-2*inset}" height="{s.h-2*inset}" fill="none" stroke="{fc}" stroke-width="{fw}"/>')
def mode_color(s,box,exclude_dark=True):
    a=np.asarray(s.src.crop(box).convert('RGB')).reshape(-1,3)
    if exclude_dark: a=a[a.mean(1)>150]
    v,c=np.unique(a//4,axis=0,return_counts=True); m=v[np.argmax(c)]*4+2; return '#%02X%02X%02X'%tuple(m)
def red_bounds(s,reg):
    a=np.asarray(s.src.crop(reg).convert('RGB')).astype(int); red=(a[...,0]>190)&(a[...,1]<90)&(a[...,2]<90)
    ys,xs=np.nonzero(red); return [reg[0]+xs.min(),reg[1]+ys.min(),reg[0]+xs.max()+1,reg[1]+ys.max()+1]
TXT='#1E1E1E'

def s01():
    s=Slide('s01',S+'3.png',(846,846))
    s.raw('background',f'<rect width="846" height="846" fill="#EAF6FF"/><circle cx="650" cy="481" r="178" fill="#D3E5FC"/>')
    s.flat('header_logo',[40,45,430,90],'key')
    s.text('text_심의필',[40,92,620,124],['손해보험협회 심의필 제0000호(2026.00.00~2027.00.00)'],'M','#555',thr=170,anchor='start')
    s.flat('headline_handwriting',[50,175,480,590],'key')
    s.flat('exclaim',[765,235,810,300],'key')
    s.hf('meri',[440,200])
    s.raw('badge_1','<circle cx="106" cy="733" r="38" fill="#1A1A1A"/><text x="106" y="749" text-anchor="middle" font-family="Pretendard, sans-serif" font-weight="700" font-size="46" fill="#fff">1</text>')
    frame(s,10.5,'#717478',3); return s.save()

def s02():
    s=Slide('s02',S+'9.webp'); bgl(s)
    s.hf('meri_desk',[205,590])
    s.flat('bubble_월급날',[80,160,866,602]); s.flat('card_A사',[856,66,1427,452]); s.flat('card_B사',[1453,270,1947,627]); s.flat('card_C사',[1393,990,1892,1352])
    s.hf('passbook',[1005,640])
    s.raw('caption_box','<rect x="24" y="1627" width="1952" height="1349" fill="#FFFFFF"/><line x1="24" y1="1627" x2="1976" y2="1627" stroke="#3A3630" stroke-width="6"/>')
    s.text('caption_text',[200,1660,1800,1940],['보험 3개, 매달 15만 원씩 나가는데','뭘 보장받는지는 하나도 모름 ㅋㅋ'],'SB',TXT)
    frame(s,24.5,'#6E747B',5); return s.save()

def s03():
    s=Slide('s03',S+'8.webp'); bgl(s)
    s.flat('phone_chat',[52,52,592,912]); s.flat('thought_bubble',[696,40,1020,434])
    s.hf('meri',[585,385])
    s.raw('caption_box','<rect x="14" y="991" width="1191" height="214" fill="#FFFFFF"/><line x1="14" y1="991" x2="1205" y2="991" stroke="#3A3A3A" stroke-width="3"/>')
    s.text('caption_text',[200,1015,1020,1185],['동기가 "1분이면 끝남" 하길래','속는 셈 치고 눌러봤는데...'],'SB',TXT)
    frame(s,14.5,'#989EA3',3); return s.save()

def s04():
    s=Slide('s04',S+'7.webp'); bgl(s)
    s.flat('phone_app_11점',[641,43,1164,892]); s.hf('meri',[12,385]); s.flat('exclaim',[505,450,592,568],'key')
    s.flat('bubble_100점만점에',[38,58,439,274]); s.flat('bubble_암보장',[116,274,639,392])
    s.raw('caption_box','<rect x="48" y="931" width="1112" height="207" fill="#FFFFFF" stroke="#1E1E1E" stroke-width="6"/>')
    s.text('caption_text',[200,950,1010,1120],['15만 원씩 꼬박꼬박 냈는데','암보장은 0%였던 거 실화...?'],'SB',TXT)
    frame(s,14.5,'#7A8288',3); return s.save()

def s05():
    s=Slide('s05',S+'6.webp'); bgl(s)
    s.flat('card_보험점수',[60,338,767,982]); s.flat('card_또래비교',[793,338,1507,982])
    s.flat('note_질병별',[1003,258,1547,348],'key'); s.flat('note_또래랑',[468,993,1232,1088],'key')
    s.hf('meri',[50,995])
    hdr=mode_color(s,[300,70,800,90])
    s.raw('header_box',f'<rect x="61" y="61" width="969" height="219" fill="{hdr}" stroke="#1A1A1A" stroke-width="6"/>')
    s.text('header_text',[85,80,1010,265],['전화번호 인증만 하면','흩어진 내 보험을 한 번에 모아 보여주고'],'SB',TXT,anchor='start')
    s.raw('caption_box','<rect x="440" y="1131" width="1070" height="249" fill="#FFFFFF" stroke="#1E1E1E" stroke-width="6"/>')
    hl=mode_color(s,[625,1255,1010,1340])
    s.text('caption_text',[470,1150,1490,1360],['그래프로 딱 보여주니까',[('보험 1도 몰라도',TXT,hl),(' 바로 이해됨',TXT,None)]],'SB',TXT)
    s.text('disclaimer',[100,1480,1470,1550],['보험회사 상품별, 성별, 연령, 직업에 따라 가입 가능한 담보와 가입금액, 보험료 등은 달라질 수 있습니다.'],'M','#3C3C3C',thr=150)
    frame(s,18.5,'#8C9294',3); return s.save()

def s06():
    s=Slide('s06',S+'5.webp'); bgl(s)
    s.flat('header_logo',[70,75,790,172],'key'); s.flat('headline_handwriting',[85,250,850,780],'key')
    for i,(y0,y1) in enumerate([(825,900),(915,995),(1005,1085)],1): s.flat(f'check_{i}',[95,y0,172,y1],'key')
    s.text('checklist',[175,820,720,1090],['흩어진 내 보험 한 번에','질병별 부족 보장 체크','또래 대비 보험점수'],'SB','#2B2B2B',thr=130,anchor='start')
    s.hf('meri',[915,420])
    rb=red_bounds(s,[80,1140,940,1360]); x0,y0,x1,y1=rb; h=y1-y0; r=h/2
    s.raw('cta_button',f'<rect x="{x0}" y="{y0+14}" width="{x1-x0}" height="{h+10}" rx="{r+5}" fill="#1C1C1C"/><rect x="{x0}" y="{y0}" width="{x1-x0}" height="{h}" rx="{r}" fill="#E5332A" stroke="#1C1C1C" stroke-width="5"/>')
    s.text('cta_text',[x0+30,y0+15,x1-30,y1-10],['1분 만에 내 보험 진단하기 ›'],'B','#FFFFFF',color=(255,255,255))
    s.text('disclaimer',[100,1420,1470,1540],['보험회사 상품별, 성별, 연령, 직업에 따라 가입 가능한 담보와 가입금액, 보험료 등은 달라질 수 있습니다.','손해보험협회 심의필 제OOOO호(2026.00.00~2027.00.00)'],'M','#555555',thr=170)
    frame(s,18.5,'#7C8387',3); return s.save()

def s07():
    s=Slide('s07',S+'4.webp')
    s.raw('background',f'<defs><linearGradient id="g7" x1="0" y1="0" x2="0" y2="1"><stop offset="0.93" stop-color="#F8F6F7"/><stop offset="1" stop-color="#D6D6D6"/></linearGradient></defs><rect width="{s.w}" height="{s.h}" fill="url(#g7)"/>')
    s.flat('logo_meritz',[300,220,970,350],'key')
    rb=red_bounds(s,[150,360,1110,540]); x0,y0,x1,y1=rb; h=y1-y0
    s.raw('cta_button',f'<rect x="{x0}" y="{y0}" width="{x1-x0}" height="{h}" rx="{h/2}" fill="#E03B31"/>')
    s.text('cta_text',[x0+30,y0+10,x1-30,y1-10],['1분만에 보험 진단 받기 >'],'SB','#FFFFFF',color=(255,255,255))
    L=['보험계약자가 기존 보험계약을 해약하고 새로운 보험계약을','체결하는 과정에서','① 질병이력, 연령증가 등으로 가입이 거절되거나 보험료가','인상될 수 있습니다.','② 가입 상품에 따라 새로운 보험금 지급제한기간 적용 및','보장 제한 등 기타 불이익이 발생할 수 있습니다.','지급한도, 면책사항 등에 따라 보험금 지급이 제한될 수 있습','니다. 보험계약 전, 자세한 상품내용과 제한사항은 약관 및','상품설명서를 참고하시기 바랍니다. 메리츠화재는 해당 상품에','대해 충분히 설명할 의무가 있으며, 가입자는 가입하기 전','이에 대한 충분한 설명을 받으시기 바랍니다.',':본 광고는 손해보험협회 광고 심의 기준을 준수하였으며','유효기간은 심의일로부터 1년입니다.','손해보험협회 심의필 제00000호','(2026.00.00~2027.00.00)']
    s.text('disclaimer',[15,660,1268,1890],L,'M','#2A2A2A',thr=140,anchor='start')
    return s.save()

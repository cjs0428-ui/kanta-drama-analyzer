import copy,sys
from pptx import Presentation
from pptx.util import Emu
SRC,OUT,CAP=sys.argv[1:4]
p=Presentation(SRC)
def set_para(para,text):
    runs=para.runs; rpr=copy.deepcopy(runs[0]._r.find('{http://schemas.openxmlformats.org/drawingml/2006/main}rPr')) if runs else None
    for r in list(para._p):
        if r.tag.split('}')[1] in ('r','br','fld'): para._p.remove(r)
    para.text=text
    if rpr is not None:
        for r in para.runs:
            old=r._r.find('{http://schemas.openxmlformats.org/drawingml/2006/main}rPr')
            if old is not None: r._r.remove(old)
            r._r.insert(0,copy.deepcopy(rpr))
def set_text(sh,text):
    tf=sh.text_frame; ps=tf.paragraphs
    set_para(ps[0],text)
    for extra in ps[1:]: extra._p.getparent().remove(extra._p)
from pptx.util import Pt
def shrink(slide,side,pt):
    for sh in slide.shapes:
        if sh.has_text_frame and col(sh)==side and sh.name.endswith('993;g31935db2f39_1_1505'):
            for pp in sh.text_frame.paragraphs:
                for r in pp.runs: r.font.size=Pt(pt)
def col(sh): return 'L' if sh.left<Emu(914400*5) else 'R'
def scene(slide,side,txt=None,nar=None,mot=None):
    for sh in slide.shapes:
        if not sh.has_text_frame or col(sh)!=side: continue
        if sh.name.endswith('993;g31935db2f39_1_1505') and txt is not None: set_text(sh,txt)
        if sh.name.endswith('997;g31935db2f39_1_1505') and nar is not None: set_text(sh,nar)
        if sh.name.endswith('995;g31935db2f39_1_1505') and mot is not None: set_text(sh,mot)
def cap(slide,side,n):
    pics=[s for s in slide.shapes if s.shape_type==13 and col(s)==side]
    assert len(pics)==1,(side,[s.name for s in pics])
    pic=pics[0]; _,rId=slide.part.get_or_add_image_part(f'{CAP}/s{n}.jpg')
    pic._element.blipFill.blip.rEmbed=rId
S=p.slides
NOTE='※ 질병으로 인한 치료는 91일부터 보장 / ※ 보존치료: 계약일부터 1년 이내 50% 감액 / ※ 보철치료(특약): 계약일부터 2년 이내 50% 감액 / 보철치료는 특약 가입 시 보장 · 보장 한도 등 세부 내용은 약관·상품설명서를 반드시 확인하세요.'
# 기획의도 script
tbl=[s for s in S[5].shapes if s.has_table][0].table
NAR=['여러분, 저 치과비 폭탄 맞았어요!','사고 났냐고요? 아니요.','큰 수술 했냐고요? 아니요!','그냥 이가 좀 시려서, 치과 갔을 뿐인데…','충치 치료에, 신경치료, 크라운까지!','치아는 괜찮겠지~ 하고, 대비 안 했다가,','결국 다 제 돈으로 냈어요.','그래서 찾아보니까,','메리츠 올케어 꽉채운 치아보험이면','충치 같은 보존치료부터,','임플란트 같은 보철치료까지 보장된대요!','치료비 한도는 꽉 채우고,','보험료는 덜어서 더 든든하게!','진작 준비할걸… 너무 억울하더라고요.','치과 가기 전, 내 치아 보장부터 체크하고!','지금 바로, 내 보험료 확인해 보세요!']
set_para(tbl.cell(1,2).text_frame.paragraphs[0],'\v'.join(NAR))
# S#1, S#2
scene(S[6],'L',txt='영수증 보고 기절각… / 「AI 제작 영상」(좌측 상단 자막)',nar='여러분, 저 치과비 폭탄 맞았어요!',
      mot='치과 카운터에서 영수증을 든 햄스터가 뒤로 벌러덩 기절, 툭 소리와 어색한 웃음 효과음 / 영수증 내 금액·원화·달러 기호 미노출 / AI 활용 제작 영상으로 「AI 제작 영상」 자막 노출')
cap(S[6],'L',1); cap(S[6],'R',2)
cap(S[7],'L',3); cap(S[7],'R',4)
# S#5, S#6
scene(S[8],'L',txt='진료비 계산서·영수증 / OO치과의원 / 충치치료(레진) 3개 / 신경치료 2개 / 크라운(지르코니아) 2개 / 본인부담 합계 ??? / ※ 이해를 돕기 위한 예시입니다',
      mot='영수증이 아래에서 올라오며 항목이 하나씩 추가되고, 합계 자리에 물음표(???)가 빨간 형광펜과 함께 표시됨 / 영수증 내 치료비 금액 미노출')
scene(S[8],'R',mot='대성통곡하는 이모지가 튀어나와 눈물이 양쪽으로 뿜어짐(우는 효과음)')
cap(S[8],'L',5); cap(S[8],'R',6)
# S#7, S#8
scene(S[9],'L',mot='카페 테이블 위 휴대폰을 손으로 집어 듦')
scene(S[9],'R',txt='메리츠 올케어 꽉채운 치아보험 / 보존통합치료비 (충치 등 · [기본계약]) / 보철통합치료비 (임플란트 등 · 특약) / 가입나이 2세 ~ 70세 / '+NOTE,
      mot='흐린 배경 위로 상품명과 정보 바 3개가 차례로 올라옴 / 정보 바 내 보존통합치료비 [기본계약], 보철통합치료비 특약 구분 표기 / 하단에 면책·감액 및 보장 관련 고지 병기')
shrink(S[9],'R',8)
cap(S[9],'L',7); cap(S[9],'R',8)
# S#9, S#10
scene(S[10],'L',txt='보존치료 [기본계약] / 충치 등 치료 · 보철치료 [특약] / 임플란트 등 치료 / '+NOTE,
      mot='치아 아이콘 카드와 임플란트 아이콘 카드가 나레이션에 맞춰 하나씩 튀어나옴(틱 효과음) / 카드 상단에 [기본계약]·[특약] 배지 표기 / 하단에 면책·감액 및 보장 관련 고지 병기')
scene(S[10],'R',mot='배터리가 가득 찬 치아 캐릭터가 반짝이며 등장')
shrink(S[10],'L',9)
cap(S[10],'L',9); cap(S[10],'R',10)
# S#11, S#12
scene(S[11],'R',mot='어두운 책상 위 구겨진 영수증으로 천천히 다가감, 초록빛 우울한 톤 / 영수증은 흐림 처리하여 치료비 금액 미노출')
cap(S[11],'L',11); cap(S[11],'R',12)
# S#13, S#14
scene(S[12],'L',txt='지금 바로 내 보험료 확인!',nar='치과 가기 전, 내 치아 보장부터 체크하고! / 지금 바로, 내 보험료 확인해 보세요!',mot='반짝이는 치아 모형이 천천히 회전, 반짝이 효과')
end=[s for s in S[12].shapes if s.has_text_frame and col(s)=='R' and s.name.endswith('993;g31935db2f39_1_1505')][0]
ps=end.text_frame.paragraphs
set_para(ps[0],'예금보험공사 보호금융상품(1인당 최고 1억원) / meritz 메리츠화재')
set_para(ps[1],'올케어 꽉 채운 치아보험')
body=ps[3]
for r in body.runs:
    if r.text=='000000': r.text='0000000'
    if r.text=='(2025.00.00~2027.00.00)': r.text='(0000.00.00~0000.00.00)'
cap(S[12],'L',13); cap(S[12],'R',14)
p.save(OUT)

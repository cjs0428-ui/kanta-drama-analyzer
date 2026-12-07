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
NAR=['여러분, 저 영수증 보고 기절할 뻔했어요!','사고 났냐고요? 아니요.','큰 수술 했냐고요? 아니요!','그냥 이가 좀 시려서, 치과 갔을 뿐인데…','충치 치료에, 신경치료, 크라운까지!','치아는 괜찮겠지~ 하고, 대비 안 했다가,','결국 다 제 돈으로 냈어요.','그래서 찾아보니까,','메리츠 올케어 꽉채운 치아보험이면','충치 같은 보존치료부터,','임플란트 같은 보철치료까지 보장된대요!','치료비 한도는 꽉 채우고,','보험료는 덜어서 더 든든하게!','진작 준비할걸… 너무 억울하더라고요.','치과 가기 전, 내 치아 보장부터 체크하고!','지금 바로, 내 보험료 확인해 보세요!']
tbl=[s for s in S[5].shapes if s.has_table][0].table
set_para(tbl.cell(1,2).text_frame.paragraphs[0],'\v'.join(NAR))
scene(S[6],'L',txt='영수증 보고 기절각… / 저 영수증 보고 기절할 뻔했어요! / 「AI 제작 영상」(좌측 상단 자막)',nar='여러분, 저 영수증 보고 기절할 뻔했어요!')
cap(S[6],'L',1)
scene(S[11],'R',mot='포근한 담요 위에 오프닝과 같은 햄스터가 눈물 한 방울 맺힌 시무룩한 표정으로 앉아 있고, 화면이 천천히 다가감 / 영수증·치료비 금액 미노출')
cap(S[11],'R',12)
p.save(OUT)

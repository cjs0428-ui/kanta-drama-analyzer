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
# v26: "지금 바로" removed from S#13 (title rebuilt as one line, subtitle, narration)
tbl=[s for s in S[5].shapes if s.has_table][0].table
para=tbl.cell(1,2).text_frame.paragraphs[0]
full=para.text
assert full.endswith('지금 바로, 내 보험료 확인해 보세요!'), full[-40:]
set_para(para, full.replace('지금 바로, 내 보험료 확인해 보세요!','내 보험료 확인해 보세요!'))
scene(S[12],'L',txt='내 보험료 확인!',nar='치과 가기 전, 내 치아 보장부터 체크하고! / 내 보험료 확인해 보세요!')
cap(S[12],'L',13)
p.save(OUT)

import copy, sys
sys.path.insert(0,'/home/user/kanta-drama-analyzer/creatives/meritz_allcare_dental_2026-11-17/정규심의_이미지치료비보고놀랐다면_261215/src')
from orig import set_blob, delete_slide, reorder, slide_ids, replace_in_shape
from pptx import Presentation
from pptx.opc.constants import RELATIONSHIP_TYPE as RT
OUT='/home/user/kanta-drama-analyzer/creatives/meritz_allcare_dental_2026-11-17/변경심의_메타_4391_261218/'
import os; os.makedirs(OUT,exist_ok=True)
BASE='2026-4391_(에코)메리츠화재_올케어치아_메타(인스타그램·페이스북)_변경심의'
imgs=['img20.png','img21.png','img22.png','img19.png']
# 심의안
p=Presentation('prev_sim.pptx')
for s in list(p.slides)[4:]: delete_slide(p,s)
for s,f in zip(p.slides,imgs): set_blob(s,s.shapes[0],f)
p.slides[0].notes_slide.notes_text_frame.text=("<심의필 히스토리>\n문서번호 : 2026-4391\n원 심의 매체 : 네이버 GFA (NA 지면)\n변경 매체 : 메타(인스타그램·페이스북)\n"
 "부서장 승인일 : 2026.10.29\n준법심의필 : 준법감시인 심의필 제2026-광고-2845호(2026.10.29~2027.10.28)\n"
 "손해보험협회 심의필 : 손해보험협회 심의필 제196234호(2026.12.02~2027.12.01)\n\n(심의완료 소재의 매체 변경심의 건 · 소재 내용 변경 없음)")
for s in list(p.slides)[1:]: s.notes_slide.notes_text_frame.text=''
p.save(OUT+BASE+'_심의안_261218.pptx')
# 첨부
q=Presentation('src.pptx'); g=Presentation('prev_att.pptx')
def copy_in(dst, sl):
    lay=dst.slide_layouts[6] if len(dst.slide_layouts)>6 else dst.slide_layouts[-1]
    n=dst.slides.add_slide(lay)
    for sh in list(n.shapes): sh._element.getparent().remove(sh._element)
    for r in sl.part.rels.values():
        if r.reltype==RT.IMAGE:
            n.part.rels.get_or_add(RT.IMAGE, r.target_part) if False else None
    rmap={}
    for rid,r in sl.part.rels.items():
        if r.reltype==RT.IMAGE:
            import io; _,rmap[rid]=n.part.get_or_add_image_part(io.BytesIO(r.target_part.blob))
        elif r.reltype==RT.HYPERLINK:
            rmap[rid]=n.part.relate_to(r.target_ref,RT.HYPERLINK,is_external=True)
    for sh in sl.shapes:
        el=copy.deepcopy(sh._element)
        for node in el.iter():
            for k,v in list(node.attrib.items()):
                if k.endswith('}embed') or k.endswith('}link') or k.endswith('}id') and v in rmap:
                    if v in rmap: node.set(k,rmap[v])
        n.shapes._spTree.append(el)
    return n
gA=copy_in(q,g.slides[1]); gB=copy_in(q,g.slides[2])
S=list(q.slides)
def rep(s,a,b):
    for sh in s.shapes: replace_in_shape(sh,a,b)
rep(S[0],'정규심의 접수','변경심의 접수 (네이버GFA → 메타)')
rep(S[1],'네이버 GFA – NA 지면','메타 – 인스타그램·페이스북 지면')
for s,pg in ((S[4],'심의안 p.1~2'),(S[7],'심의안 p.3~4')):
    for sh in s.shapes:
        if sh.has_text_frame and sh.text_frame.text.startswith('p.'): 
            r=sh.text_frame.paragraphs[0].runs; r[0].text=pg; [x._r.getparent().remove(x._r) for x in r[1:]]
        if sh.has_table:
            for row in sh.table.rows:
                for c in row.cells:
                    if '네이버' in c.text:
                        for para in c.text_frame.paragraphs:
                            for rn in para.runs:
                                rn.text=rn.text.replace('네이버 밴드피드/홈피드 지면','메타(인스타그램·페이스북) 피드·스토리·릴스 지면').replace('네이버','메타')
for s in S[5:]:
    for sh in s.shapes:
        if sh.has_text_frame and sh.text_frame.text.strip()=='심의 원안':
            sh.text_frame.paragraphs[0].runs[0].text='심의 원안(네이버GFA 심의완료)'
            for x in sh.text_frame.paragraphs[0].runs[1:]: x.text=''
delete_slide(q,S[2]); delete_slide(q,S[3])
L=list(q.slides)
# current: cover,sec,기획A,원1,원2,기획B,원3,원4,gA,gB
o=[0,1,8,9,2,5,3,4,6,7]
reorder(q,[L[i] for i in o])
q.save(OUT+BASE+'_첨부(기획의도·가이드·원안)_261218.pptx')

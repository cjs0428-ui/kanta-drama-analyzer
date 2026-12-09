# 4716 v11f PPT: narration ends at "10초면 확인 끝!" — trailing "확인해 보세요!" line removed (S#10 narration + full script table)
import sys
from pptx import Presentation
NS = '{http://schemas.openxmlformats.org/drawingml/2006/main}'
def paras(p):
    for s in p.slides:
        for sh in s.shapes:
            if sh.has_text_frame: yield from sh.text_frame.paragraphs
            if sh.has_table:
                for r in sh.table.rows:
                    for c in r.cells: yield from c.text_frame.paragraphs
for f in sys.argv[1:]:
    p = Presentation(f); n = 0
    for para in paras(p):
        if not para.text.endswith('10초면 확인 끝!\x0b확인해 보세요!'): continue
        kids = list(para._p); br = [k for k in kids if k.tag == NS + 'br'][-1]
        tail = kids[kids.index(br) + 1:]
        assert ''.join(t.text or '' for k in tail for t in k.iter(NS + 't')) == '확인해 보세요!'
        for k in [br] + [k for k in tail if k.tag in (NS + 'r', NS + 'fld')]: para._p.remove(k)
        assert para.text.endswith('10초면 확인 끝!'); n += 1
    p.save(f); print(n, f)

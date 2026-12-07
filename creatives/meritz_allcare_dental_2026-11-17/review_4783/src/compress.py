import sys,io
from pptx import Presentation
from pptx.opc.packuri import PackURI
from PIL import Image
RT='http://schemas.openxmlformats.org/officeDocument/2006/relationships/image'
p=Presentation(sys.argv[1])
# drop image rels not referenced in slide xml
for s in p.slides:
    xml=s._element.xml
    for rId,rel in list(s.part.rels.items()):
        if rel.reltype==RT and f'"{rId}"' not in xml: s.part.drop_rel(rId) if hasattr(s.part,'drop_rel') else s.part.rels.pop(rId)
seen=set(); k=0
for s in p.slides:
    for rel in s.part.rels.values():
        if rel.reltype!=RT: continue
        part=rel.target_part
        if id(part) in seen: continue
        seen.add(id(part)); b=part.blob
        if len(b)<250_000: continue
        im=Image.open(io.BytesIO(b))
        if im.mode in('RGBA','LA','P') and im.convert('RGBA').getchannel('A').getextrema()[0]<255: continue
        im=im.convert('RGB'); m=max(im.size)
        if m>1800: im=im.resize((round(im.size[0]*1800/m),round(im.size[1]*1800/m)),Image.LANCZOS)
        o=io.BytesIO(); im.save(o,'JPEG',quality=85,optimize=True)
        part._blob=o.getvalue(); part._content_type='image/jpeg'
        part.partname=PackURI(str(part.partname).rsplit('.',1)[0]+'_c.jpeg'); k+=1
p.save(sys.argv[2]); print('compressed',k)

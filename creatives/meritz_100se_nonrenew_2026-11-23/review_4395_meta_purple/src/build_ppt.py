import copy
from pptx import Presentation
from pptx.util import Emu,Pt
from pptx.oxml.ns import qn
from pptx.dml.color import RGBColor
from PIL import Image
W='/tmp/claude-0/-home-user-kanta-drama-analyzer/841a2249-e19b-55c1-8188-ca8037a85c33/scratchpad/r4395/'
def jpg(name,maxw):
    im=Image.open(W+'out/'+name+'.png').convert('RGB');im.thumbnail((maxw,maxw*2));p=W+'out/'+name+'_ppt.jpg';im.save(p,quality=88,optimize=True);return p
p=Presentation(W+'ref.pptx');s=p.slides[5]
def swap(slide,pic,path):
    _,rId=slide.part.get_or_add_image_part(path);pic._element.blipFill.find(qn('a:blip')).set(qn('r:embed'),rId)
m={'그림 8':jpg('A_세컨보험_1x1',800),'그림 10':jpg('A_세컨보험_9x16',800),'그림 7':jpg('B_100세까지_1x1',800),'그림 11':jpg('B_100세까지_9x16',800)}
for sh in s.shapes:
    if sh.shape_type==13 and sh.name in m: swap(s,sh,m[sh.name])
xml=s.part._element.xml
for rId,rel in list(s.part.rels.items()):
    if 'image' in rel.reltype and f'"{rId}"' not in xml: s.part.drop_rel(rId)
ns=p.slides.add_slide(s.slide_layout)
for ph in list(ns.placeholders): ph._element.getparent().remove(ph._element)
keep=['직사각형 2','직사각형 5','Google Shape;100;p27','TextBox 30','TextBox 3']
badge=[sh for sh in s.shapes if sh.name.startswith('Google Shape;115') and sh.has_text_frame and sh.text_frame.text.strip()=='1'][0]
for sh in s.shapes:
    if sh.name in keep: ns.shapes._spTree.append(copy.deepcopy(sh._element))
def add_badge(n,x,y):
    e=copy.deepcopy(badge._element);ns.shapes._spTree.append(e);b=ns.shapes[-1];b.left,b.top=Emu(x),Emu(y)
    for r in b.text_frame.paragraphs[0].runs: r.text=''
    b.text_frame.paragraphs[0].runs[0].text=str(n)
def add_pic(path,x,y,w):
    im=Image.open(path);h=int(w*im.height/im.width);pic=ns.shapes.add_picture(path,Emu(x),Emu(y),Emu(w),Emu(h));pic.line.color.rgb=RGBColor(0xCC,0xCC,0xCC);pic.line.width=Pt(0.75);return h
def add_text(t,x,y,w):
    tb=ns.shapes.add_textbox(Emu(x),Emu(y),Emu(w),Emu(400000));r=tb.text_frame.paragraphs[0].add_run();r.text=t;r.font.size=Pt(12);r.font.bold=True
L1=jpg('A_세컨보험_1200x628',1200);L2=jpg('B_100세까지_1200x628',1200)
x1,x2,y,w=400000,6250000,2150000,5550000
add_badge(5,x1,y-300000);add_badge(6,x2,y-300000)
h=add_pic(L1,x1,y,w);add_pic(L2,x2,y,w)
add_text('5. 1번 소재 가로형 (1200x628)',x1,y+h+120000,w);add_text('6. 3번 소재 가로형 (1200x628)',x2,y+h+120000,w)
p.save(W+'out_4395.pptx');print('ok')

# 4783 v27 PPT: 「AI 제작 영상」 moved to a bottom footnote line in S#1 (slide 7 L), capture + slide-5 mockup refreshed
import sys, importlib.util
from pptx import Presentation
SRC, OUT, CAP, MOCK = sys.argv[1:5]
spec = importlib.util.spec_from_file_location('h', sys.argv[5]); 
src = open(sys.argv[5], encoding='utf-8').read().split('S=p.slides')[0]   # reuse helpers from fix26.py
g = {'__name__': 'h'}; exec(src.replace('SRC,OUT,CAP=sys.argv[1:4]', '').replace('p=Presentation(SRC)', ''), g)
p = Presentation(SRC); S = p.slides; g['CAP'] = CAP
g['scene'](S[6], 'L', txt='영수증 보고 기절각… / 저 영수증 보고 기절할 뻔했어요! / ※ AI 제작 영상(하단 고지문구)',
           mot='치과 카운터에서 영수증을 든 햄스터가 뒤로 벌러덩 기절, 툭 소리와 어색한 웃음 효과음 / 영수증 내 금액·원화·달러 기호 미노출 / AI 활용 제작 영상으로 「※ AI 제작 영상」 하단 고지문구 노출')
g['cap'](S[6], 'L', 1)
n = 0
for sh in S[4].shapes:
    if sh.shape_type == 13:
        _, rId = S[4].part.get_or_add_image_part(MOCK); sh._element.blipFill.blip.rEmbed = rId; n += 1
p.save(OUT); print('mock replaced', n)

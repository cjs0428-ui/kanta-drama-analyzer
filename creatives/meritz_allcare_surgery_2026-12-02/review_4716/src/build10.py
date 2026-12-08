# 4716 v10 PPT: replace scene captures and the slide-5 feed mockup with frames from v10 (MAGI-2),
# and add the opening 「※ AI 제작 영상」 footnote to the S#1 on-screen text
import io, sys, numpy as np, cv2
from pptx import Presentation
from PIL import Image
SRC, OUT, V8CAP, V9CAP, MOCK = sys.argv[1:6]
p = Presentation(SRC)
caps8 = {n: cv2.resize(cv2.imread(f'{V8CAP}/s{n}.jpg'), (90, 160)).astype(np.float32) for n in range(1, 12)}
k = 0
for i, s in enumerate(p.slides):
    for sh in s.shapes:
        if sh.shape_type != 13: continue
        if i == 4:
            _, rId = s.part.get_or_add_image_part(MOCK); sh._element.blipFill.blip.rEmbed = rId; k += 1; continue
        im = np.array(Image.open(io.BytesIO(sh.image.blob)).convert('RGB'))[..., ::-1]
        if abs(im.shape[0] / im.shape[1] - 16 / 9) > 0.05: continue
        d, n = sorted((np.abs(cv2.resize(im, (90, 160)).astype(np.float32) - c).mean(), n) for n, c in caps8.items())[0]
        assert d < 1.0, (i, sh.name, d)
        _, rId = s.part.get_or_add_image_part(f'{V9CAP}/s{n}.jpg'); sh._element.blipFill.blip.rEmbed = rId; k += 1
import copy
txt = [sh for sh in p.slides[6].shapes if sh.has_text_frame and sh.name.endswith('993;g31935db2f39_1_1505') and sh.left < 5000000][0]
para = txt.text_frame.paragraphs[-1]; assert 'AI' not in txt.text_frame.text
rpr = para.runs[-1]._r.find('{http://schemas.openxmlformats.org/drawingml/2006/main}rPr')
para.add_line_break(); r = para.add_run(); r.text = '※ AI 제작 영상(하단 고지문구)'
if rpr is not None: r._r.insert(0, copy.deepcopy(rpr))
p.save(OUT); print('replaced', k)

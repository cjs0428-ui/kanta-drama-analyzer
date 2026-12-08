# 4716 v9 PPT: replace scene captures (same frames as v8) and the slide-5 feed mockup with frames from v9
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
p.save(OUT); print('replaced', k)

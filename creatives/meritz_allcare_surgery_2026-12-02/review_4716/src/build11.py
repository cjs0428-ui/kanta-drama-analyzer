# 4716 v11 PPT: S#6 ①, S#8 ③, S#10 (Meri) captures replaced with v11 frames (badge circles intact, Meri legs grounded)
import sys, hashlib
from pptx import Presentation
SRC, OUT, CAPDIR = sys.argv[1:4]
MAP = {'ac27d66d': 484, '5ee33498': 691, '7b1aabf5': 924,     # md5 prefix of v10 capture -> v11 frame (정규심의 심의안)
       'd8505e47': 484, '759bb4a2': 691, '3f02f8e5': 924}     # same captures in the _수정.pptx
p = Presentation(SRC); done = []
for s in p.slides:
    for sh in s.shapes:
        if sh.shape_type != 13: continue
        h = hashlib.md5(sh.image.blob).hexdigest()[:8]
        if h in MAP:
            _, rId = s.part.get_or_add_image_part(f'{CAPDIR}/f{MAP[h]}.jpg'); sh._element.blipFill.blip.rEmbed = rId; done.append(h)
assert len(done) == 3, done
p.save(OUT); print('replaced', done)

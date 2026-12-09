# 4783 v28 PPT: S#13 capture swapped (title "내 보험료 확인!" re-drawn as clean text in the video)
import sys, hashlib
from pptx import Presentation
SRC, OUT, CAP, OLD = sys.argv[1:5]       # OLD = md5 prefix of the v27 S#13 capture
p = Presentation(SRC); n = 0
for s in p.slides:
    for sh in s.shapes:
        if sh.shape_type == 13 and hashlib.md5(sh.image.blob).hexdigest().startswith(OLD):
            _, rId = s.part.get_or_add_image_part(CAP); sh._element.blipFill.blip.rEmbed = rId; n += 1
assert n == 1, n
p.save(OUT); print('replaced', n)

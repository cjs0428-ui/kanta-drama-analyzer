import sys
from pptx import Presentation
src, img, out = sys.argv[1:4]
p = Presentation(src); s = p.slides[4]; n = 0
for sh in s.shapes:
    if sh.shape_type == 13:
        _, rId = s.part.get_or_add_image_part(img); sh._element.blipFill.blip.rEmbed = rId; n += 1
p.save(out); print('replaced', n)

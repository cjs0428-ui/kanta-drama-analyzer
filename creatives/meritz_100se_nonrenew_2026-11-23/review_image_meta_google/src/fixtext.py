import numpy as np
from PIL import Image, ImageDraw, ImageFont

FP = '/tmp/claude-0/-home-user-kanta-drama-analyzer/841a2249-e19b-55c1-8188-ca8037a85c33/scratchpad/bw/fontp/Pretendard-%s.otf'


def ink_bbox(arr, region, is_ink):
    x0, y0, x1, y1 = region
    sub = arr[y0:y1, x0:x1]
    m = is_ink(sub)
    ys, xs = np.where(m)
    return (x0 + xs.min(), y0 + ys.min(), x0 + xs.max() + 1, y0 + ys.max() + 1)


def text_ink(font, text):
    im = Image.new('L', (4000, 600), 0)
    d = ImageDraw.Draw(im)
    d.text((100, 100), text, font=font, fill=255)
    a = np.array(im)
    ys, xs = np.where(a > 40)
    return xs.min() - 100, ys.min() - 100, xs.max() + 1 - 100, ys.max() + 1 - 100


def fit_size(weight, text, target_w, lo=8, hi=200):
    best = lo
    for s in range(lo, hi):
        f = ImageFont.truetype(FP % weight, s)
        x0, y0, x1, y1 = text_ink(f, text)
        if x1 - x0 <= target_w:
            best = s
        else:
            break
    return best


def vfill(arr, box, pad=3):
    """Fill box by interpolating vertically between the rows just above and below."""
    x0, y0, x1, y1 = box
    top = arr[y0 - pad, x0:x1].astype(float)
    bot = arr[y1 + pad - 1, x0:x1].astype(float)
    h = y1 - y0
    for i in range(h):
        t = (i + 0.5) / h
        arr[y0 + i, x0:x1] = (top * (1 - t) + bot * t).astype(arr.dtype)


def replace(img, region, is_ink, old, new, weight, color, align='left', grow=2, size=None, dy=0):
    arr = np.array(img.convert('RGB'))
    bx = ink_bbox(arr, region, is_ink)
    s = size or fit_size(weight, old, bx[2] - bx[0])
    f = ImageFont.truetype(FP % weight, s)
    fb = (bx[0] - grow, bx[1] - grow, bx[2] + grow, bx[3] + grow)
    vfill(arr, fb)
    out = Image.fromarray(arr)
    d = ImageDraw.Draw(out)
    nx0, ny0, nx1, ny1 = text_ink(f, new)
    ox0, oy0, ox1, oy1 = text_ink(f, old)
    if align == 'left':
        x = bx[0] - nx0
    else:
        cx = (bx[0] + bx[2]) / 2
        x = cx - (nx0 + nx1) / 2
    y = bx[1] - oy0 + dy
    d.text((x, y), new, font=f, fill=color)
    return out, bx, s


def add_line(img, cx, top, text, weight, size, color):
    out = img.convert('RGB').copy()
    d = ImageDraw.Draw(out)
    f = ImageFont.truetype(FP % weight, size)
    x0, y0, x1, y1 = text_ink(f, text)
    d.text((cx - (x0 + x1) / 2, top - y0), text, font=f, fill=color)
    return out

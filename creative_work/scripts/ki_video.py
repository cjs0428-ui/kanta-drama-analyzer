# K-interior styling-shot video template (INAP SQUARE x Ohouse)
# usage: python3 ki_video.py RATIO(9x16|1x1|16x9) OUTDIR [preview_frames_csv]
import sys, os, json, math, subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

R = sys.argv[1]; OUT = sys.argv[2]
PREV = [int(x) for x in sys.argv[3].split(',')] if len(sys.argv) > 3 else None
K = '/tmp/claude-0/s/916618789697/scratchpad/kint'
FONT = '/tmp/claude-0/s/916618789697/scratchpad/fonts/NotoSansJP-VF.ttf'
W, H = {'9x16': (1080, 1920), '1x1': (1080, 1080), '16x9': (1920, 1080)}[R]
S = {'9x16': 1.0, '1x1': 0.80, '16x9': 0.80}[R]
FPS = 30
INK = (17, 17, 17); BLUE = (53, 197, 240); BG = (243, 243, 243)

# ---------------- copy (제안안 — needs approval) ----------------
COPY = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'ki_copy.json'), encoding='utf-8'))

SLIDES = [
    dict(gid='4217088', img='4217088.jpg', anchor=(0.66, 0.585), foc=(0.58, 0.60), Z=1.32, prod='4217088.jpg'),
    dict(gid='4219006', img='4219006_b.jpg', anchor=(0.50, 0.665), foc=(0.52, 0.62), Z=1.15, prod='4219006.jpg', clear=0.722),
    dict(gid='4219044', img='4219044.jpg', anchor=(0.75, 0.47), foc=(0.68, 0.47), Z=1.55, prod='4219044.jpg'),
    dict(gid='3896806', img='3896806.jpg', anchor=(0.342, 0.685), foc=(0.38, 0.62), Z=1.80, prod='3896806.jpg', ptrim=0.10),
]
for s, c in zip(SLIDES, COPY['slides']): s.update(c)

T_SLIDE = 150; T_END = 75; TR = 28
SEG = []
t = 0
for i in range(4): SEG.append(('s%d' % i, t, t + T_SLIDE)); t += T_SLIDE
SEG.append(('end', t, t + T_END)); NF = t + T_END

_fc = {}
def F(sz, wt=700):
    k = (int(round(sz)), wt)
    if k not in _fc:
        f = ImageFont.truetype(FONT, k[0])
        try: f.set_variation_by_axes([wt])
        except Exception: pass
        _fc[k] = f
    return _fc[k]

def tw(txt, f, sp=0):
    if not txt: return 0
    return sum(f.getlength(c) for c in txt) + sp * (len(txt) - 1) if sp else f.getlength(txt)

def text(d, xy, txt, f, fill, sp=0, anchor='ls'):
    x, y = xy
    if sp:
        if anchor[0] == 'm': x -= tw(txt, f, sp) / 2
        for c in txt:
            d.text((x, y), c, font=f, fill=fill, anchor='l' + anchor[1]); x += f.getlength(c) + sp
    else:
        d.text((x, y), txt, font=f, fill=fill, anchor=anchor)

def ease(x):
    x = min(1, max(0, x)); return 0.5 - 0.5 * math.cos(math.pi * x)

def ramp(k, a, b): return ease((k - a) / max(1, b - a))

def rgba(w, h): return Image.new('RGBA', (int(w), int(h)), (0, 0, 0, 0))

def paste_a(base, im, xy, alpha=1.0):
    if alpha <= 0: return
    if alpha < 1:
        im = im.copy(); a = im.getchannel('A').point(lambda v: int(v * alpha)); im.putalpha(a)
    base.alpha_composite(im, (int(round(xy[0])), int(round(xy[1]))))

# ---------------- ohouse PICK badge ----------------
def badge(scale=1.0, corner='tr'):
    f = F(34 * scale, 600); h = int(64 * scale)
    w1 = int(tw('ohouse', f) + 36 * scale); w2 = int(tw('PICK', f) + 30 * scale)
    pad = int(14 * scale)
    im = rgba(w1 + w2 + pad * 2, h + pad * 2); d = ImageDraw.Draw(im)
    r = int(18 * scale)
    d.rounded_rectangle([0, 0, im.width, im.height], r, fill=(255, 255, 255, 255))
    if corner == 'tr':
        d.rectangle([im.width - r, 0, im.width, im.height], fill=(255, 255, 255, 255)); d.rectangle([0, 0, im.width, r], fill=(255, 255, 255, 255))
    d.rectangle([pad, pad, pad + w1, pad + h], fill=INK)
    d.text((pad + w1 / 2, pad + h / 2), 'ohouse', font=f, fill='white', anchor='mm')
    d.text((pad + w1 + w2 / 2, pad + h / 2), 'PICK', font=f, fill=INK, anchor='mm')
    return im

# ---------------- photo cover-fit with zoom ----------------
def load_photo(fn):
    return Image.open(os.path.join(K, 'src', fn)).convert('RGB')

def photo_frame(img, anchor, z, focus):
    # crop of img covering W x H, zoom z around focus (fraction coords)
    iw, ih = img.size
    base = max(W / iw, H / ih)
    sc = base * z
    cw, ch = W / sc, H / sc
    cx = min(max(focus[0] * iw, cw / 2), iw - cw / 2)
    cy = min(max(focus[1] * ih, ch / 2), ih - ch / 2)
    box = (cx - cw / 2, cy - ch / 2, cx + cw / 2, cy + ch / 2)
    fr = img.transform((W, H), Image.EXTENT, box, Image.BICUBIC)
    ax = (anchor[0] * iw - box[0]) * sc; ay = (anchor[1] * ih - box[1]) * sc
    return fr, (ax, ay)

# ---------------- gradients ----------------
def vgrad(h, a0, a1, color=(0, 0, 0)):
    g = np.linspace(a0, a1, int(h))[:, None] * np.ones((1, W))
    arr = np.zeros((int(h), W, 4), np.uint8); arr[..., :3] = color; arr[..., 3] = (g * 255).astype(np.uint8)
    return Image.fromarray(arr, 'RGBA')

TOPG = vgrad(int({'9x16': 640, '1x1': 420, '16x9': 430}[R]), 0.55, 0.0)
BOTG = vgrad(int(150 * S + 40), 0.0, 0.45)

# ---------------- slide overlay layers ----------------
MX = int(56 * S) if R != '16x9' else 64
TOP = int(130 * S) if R != '1x1' else 40

def slide_layers(i, s):
    L = {}
    # label
    f = F(26 * S, 700)
    im = rgba(W, 40 * S + 10); d = ImageDraw.Draw(im)
    text(d, (0, 30 * S), COPY['label'] % (i + 1), f, (255, 255, 255, 235), sp=4 * S)
    L['label'] = im
    # chip
    f = F(30 * S, 800); cw = tw(s['space'], f) + 36 * S; chh = 52 * S
    im = rgba(cw, chh); d = ImageDraw.Draw(im); d.rectangle([0, 0, cw, chh], fill=(255, 255, 255, 255))
    d.text((cw / 2, chh / 2), s['space'], font=f, fill=INK, anchor='mm'); L['chip'] = im
    # headline lines (with soft shadow)
    hs = 70 * S if R != '16x9' else 62
    f = F(hs, 800); L['hl'] = []
    for ln in s['hl']:
        w = tw(ln, f) + 20; im = rgba(w, hs * 1.4); d = ImageDraw.Draw(im)
        d.text((4, hs * 1.05 + 3), ln, font=f, fill=(0, 0, 0, 110), anchor='ls')
        im = im.filter(ImageFilter.GaussianBlur(4)); d = ImageDraw.Draw(im)
        d.text((2, hs * 1.05), ln, font=f, fill=(255, 255, 255, 255), anchor='ls')
        L['hl'].append(im)
    L['lh'] = hs * 1.32
    # callout card
    cs = 1.25 if R == '9x16' else 1.0
    th = int(116 * cs); pad = int(16 * cs)
    f1 = F(19 * cs, 500); f2 = F(28 * cs, 700); f3 = F(22 * cs, 800)
    nw = max(tw(s['name'], f2), tw('INAP X OHOUSE', f1))
    cw = int(pad + th + 22 * cs + nw + 34 * cs); chh = th + pad * 2
    im = rgba(cw + 12, chh + 12); d = ImageDraw.Draw(im)
    d.rectangle([6, 6, cw + 6, chh + 6], fill=(0, 0, 0, 40)); im = im.filter(ImageFilter.GaussianBlur(5)); d = ImageDraw.Draw(im)
    d.rectangle([0, 0, cw, chh], fill=(250, 250, 250, 232), outline=(255, 255, 255, 255), width=2)
    p = Image.open(os.path.join(K, 'prod', s['prod'])).convert('RGB')
    if s.get('ptrim') is not None:
        # trim plain background so the product fills the thumbnail box
        g = np.asarray(p.convert('L')).astype(int); bg = int(np.median(g[:8, :8]))
        ys, xs = np.where(np.abs(g - bg) > 18)
        x0, x1, y0, y1 = xs.min(), xs.max(), ys.min(), ys.max()
        side = int(max(x1 - x0, y1 - y0) * (1 + 2 * s['ptrim'])); cxp, cyp = (x0 + x1) // 2, (y0 + y1) // 2
        p = p.crop((cxp - side // 2, cyp - side // 2, cxp - side // 2 + side, cyp - side // 2 + side))
    sc = max(th / p.width, th / p.height); p = p.resize((int(p.width * sc) + 1, int(p.height * sc) + 1), Image.LANCZOS)
    p = p.crop(((p.width - th) // 2, (p.height - th) // 2, (p.width - th) // 2 + th, (p.height - th) // 2 + th))
    im.paste(p, (pad, pad))
    x0 = pad + th + 22 * cs
    d.text((x0, pad + 26 * cs), 'INAP X OHOUSE', font=f1, fill=(110, 110, 110, 255), anchor='ls')
    d.text((x0, pad + 66 * cs), s['name'], font=f2, fill=INK, anchor='ls')
    pw = tw(COPY['pill'], f3) + 26 * cs; py = pad + 80 * cs
    d.rectangle([x0, py, x0 + pw, py + 34 * cs], fill=INK)
    d.text((x0 + pw / 2, py + 17 * cs), COPY['pill'], font=f3, fill='white', anchor='mm')
    L['card'] = im; L['cardwh'] = (cw, chh)
    return L

def disclaimer_layer(dark=True):
    f = F(21 * S if R != '16x9' else 18, 500)
    im = rgba(W, 90 * S + 20); d = ImageDraw.Draw(im)
    col = (255, 255, 255, 230) if dark else (90, 90, 90, 255)
    lh = 34 * S if R != '16x9' else 28
    yb = im.height - 14
    d.text((W / 2, yb - lh), COPY['disc1'], font=f, fill=col, anchor='ms')
    d.text((W / 2, yb), COPY['disc2'], font=f, fill=col, anchor='ms')
    return im

BADGE = badge(S if R == '9x16' else 0.8)
DISC_D = disclaimer_layer(True); DISC_L = disclaimer_layer(False)
PH = [load_photo(s['img']) for s in SLIDES]
LAY = [slide_layers(i, s) for i, s in enumerate(SLIDES)]

def focus_for(s):
    ax, ay = s['anchor']
    if R == '16x9': return (ax, ay - 0.06)
    if R == '1x1': return (ax, ay - 0.05)
    return (ax, 0.5)

def eio(x):
    x = min(1, max(0, x)); return 0.5 - 0.5 * math.cos(math.pi * x)

def render_slide(i, k, zt=None):
    s = SLIDES[i]; L = LAY[i]
    zs = {'9x16': 1.0, '1x1': 0.85, '16x9': 0.7}[R]
    Zm = 1 + (s['Z'] - 1) * zs
    q = eio((k + TR) / 100.0)
    drift = 0.03 * max(0, k + TR) / (T_SLIDE + TR)
    z = 1.0 + (Zm - 1) * q + drift
    f0 = (0.5, 0.5); f1 = s['anchor'] if R == '16x9' else s['foc']
    if R != '16x9':
        iw, ih = PH[i].size; base = max(W / iw, H / ih)
        chf = (H / (base * Zm)) / ih
        ty = 0.42 if R == '9x16' else 0.46
        f1 = (f1[0], s['anchor'][1] + (0.5 - ty) * chf)
    foc = (f0[0] + (f1[0] - f0[0]) * q, f0[1] + (f1[1] - f0[1]) * q)
    fr, (ax, ay) = photo_frame(PH[i], s['anchor'], z, foc)
    base = fr.convert('RGBA')
    base.alpha_composite(TOPG, (0, 0)); base.alpha_composite(BOTG, (0, H - BOTG.height))
    paste_a(base, BADGE, (W - BADGE.width, 0))
    # text block
    y = TOP if R != '1x1' else 64
    a = ramp(k, 4, 30); paste_a(base, L['label'], (MX, y + 16 * (1 - a)), a)
    y += 46 * S + 8
    a = ramp(k, 8, 34); paste_a(base, L['chip'], (MX, y + 16 * (1 - a)), a)
    y += L['chip'].height + 22 * S
    for j, im in enumerate(L['hl']):
        a = ramp(k, 12 + 6 * j, 42 + 6 * j)
        paste_a(base, im, (MX - 2, y + j * L['lh'] - 0.32 * L['lh'] + 22 * (1 - a)), a)
    text_bottom = y + len(L['hl']) * L['lh']
    # callout
    cw, chh = L['cardwh']; gap = 150 * S if R == '9x16' else 110 * S
    # place card around the vertical middle of the frame
    tgt = H * (0.54 if R == '9x16' else 0.56) - chh / 2
    m = 70 * S
    if ay < tgt - m:
        below = True; cy = tgt
    elif ay > tgt + chh + m:
        below = False; cy = tgt
    else:
        below = ay + m + chh < H - DISC_D.height - 10
        if R == '9x16' and below and (ay + m + chh / 2) > H * 0.62 and (ay - m - chh) > text_bottom + 20:
            below = False
        cy = ay + m if below else ay - m - chh
    if s.get('clear') is not None:
        # keep the card clear of the product: place it below the product's bottom edge
        iw_, ih_ = PH[i].size; sc_ = max(W / iw_, H / ih_) * z
        yclr = ay + (s['clear'] - s['anchor'][1]) * ih_ * sc_
        below = True; cy = yclr + 26 * S
        cy = min(cy, H - DISC_D.height - chh - 6)
    cy = max(cy, text_bottom + 20)
    cx = W / 2 - cw / 2
    cx = min(max(cx, ax - cw + 40 * S), ax - 40 * S)
    cx = min(max(cx, MX), W - MX - cw)
    d = ImageDraw.Draw(base)
    ap = ramp(k, 48, 62)
    if ap > 0:
        r = 15 * S * (0.6 + 0.4 * ap); al = int(255 * ap)
        d.ellipse([ax - r - 4, ay - r - 4, ax + r + 4, ay + r + 4], fill=(255, 255, 255, int(70 * ap)))
        d.ellipse([ax - r, ay - r, ax + r, ay + r], outline=(255, 255, 255, al), width=max(2, int(3 * S)))
        d.ellipse([ax - 5 * S, ay - 5 * S, ax + 5 * S, ay + 5 * S], fill=(255, 255, 255, al))
    lp = ramp(k, 56, 74)
    if lp > 0:
        y0 = ay + (17 * S if below else -17 * S); y1 = cy if below else cy + chh
        d.line([ax, y0, ax, y0 + (y1 - y0) * lp], fill=(255, 255, 255, 235), width=max(2, int(3 * S)))
    ac = ramp(k, 64, 88)
    paste_a(base, L['card'], (cx, cy + 18 * (1 - ac)), ac)
    paste_a(base, DISC_D, (0, H - DISC_D.height))
    return base

# ---------------- cover ----------------
def polaroid(img, focus, pw, ph, cap):
    bw = int(pw * 0.045); capH = int(ph * 0.13)
    im = Image.new('RGBA', (pw + 2 * bw, ph + bw + capH), (255, 255, 255, 255))
    iw, ih = img.size; sc = max(pw / iw, ph / ih); cw, ch = pw / sc, ph / sc
    cx = min(max(focus[0] * iw, cw / 2), iw - cw / 2); cy = min(max(focus[1] * ih, ch / 2), ih - ch / 2)
    im.paste(img.transform((pw, ph), Image.EXTENT, (cx - cw / 2, cy - ch / 2, cx + cw / 2, cy + ch / 2), Image.BICUBIC), (bw, bw))
    d = ImageDraw.Draw(im); f = F(capH * 0.42, 700)
    d.text((bw + 4, ph + bw + capH * 0.62), cap, font=f, fill=INK, anchor='ls')
    f2 = F(capH * 0.30, 600)
    d.text((im.width - bw - 4, ph + bw + capH * 0.62), 'K-INTERIOR', font=f2, fill=(150, 150, 150), anchor='rs')
    return im

def shadowed(im, ang):
    pad = 40; sh = rgba(im.width + pad * 2, im.height + pad * 2); d = ImageDraw.Draw(sh)
    d.rectangle([pad + 6, pad + 12, pad + im.width + 6, pad + im.height + 12], fill=(0, 0, 0, 70))
    sh = sh.filter(ImageFilter.GaussianBlur(14)); sh.alpha_composite(im, (pad, pad))
    return sh.rotate(ang, Image.BICUBIC, expand=True)

def stamp(r):
    sz = int(r * 2 + 8); im = rgba(sz, sz); d = ImageDraw.Draw(im); c = sz / 2
    d.ellipse([c - r, c - r, c + r, c + r], fill=INK)
    d.ellipse([c - r * 0.66, c - r * 0.66, c + r * 0.66, c + r * 0.66], outline=(255, 255, 255, 255), width=2)
    f = F(r * 0.62, 900); d.text((c, c + r * 0.02), 'K', font=f, fill=BLUE, anchor='mm')
    ring = COPY['stamp']; f2 = F(r * 0.15, 700)
    n = len(ring)
    for j, ch in enumerate(ring):
        a = 2 * math.pi * j / n - math.pi / 2
        x = c + r * 0.83 * math.cos(a); y = c + r * 0.83 * math.sin(a)
        g = rgba(r * 0.3, r * 0.3); gd = ImageDraw.Draw(g)
        gd.text((g.width / 2, g.height / 2), ch, font=f2, fill='white', anchor='mm')
        g = g.rotate(-math.degrees(a) - 90, Image.BICUBIC)
        im.alpha_composite(g, (int(x - g.width / 2), int(y - g.height / 2)))
    return im

FOC = [(0.5, 0.45), (0.5, 0.55), (0.55, 0.55), (0.45, 0.5)]
def cover_static():
    base = Image.new('RGBA', (W, H), BG + (255,))
    d = ImageDraw.Draw(base)
    C = COPY['cover']
    if R == '16x9':
        x0, y0, hs = 80, 400, 78
    elif R == '1x1':
        x0, y0, hs = 48, 175, 62
    else:
        x0, y0, hs = 60, 250, 86
    bs = 0.8 if R != '9x16' else 1.0
    b = badge(bs, 'tl'); bb = Image.new('RGBA', b.size, (0, 0, 0, 0)); bb.alpha_composite(b)
    base.alpha_composite(bb, (x0 - int(14 * bs), int(30 * bs) if R != '9x16' else 40))
    text(d, (x0, y0 - hs * 0.75), C['eyebrow'], F(hs * 0.36, 700), INK)
    f = F(hs, 900)
    text(d, (x0, y0 + hs * 0.55), C['h1'], f, INK)
    y2 = y0 + hs * 1.75
    hw = tw(C['h2a'], f); padx = hs * 0.12
    d.rectangle([x0 - padx, y2 - hs * 0.95, x0 + hw + padx, y2 + hs * 0.22], fill=INK)
    text(d, (x0, y2), C['h2a'], f, 'white')
    text(d, (x0 + hw + padx * 2, y2), C['h2b'], f, INK)
    # info bar
    ib_y = y2 + hs * 0.75; ib_h = hs * 0.62
    ib_w = (W - 2 * x0) if R != '16x9' else 820
    d.line([x0 - 10, ib_y, x0 - 10 + ib_w + 20, ib_y], fill=INK, width=3)
    d.line([x0 - 10, ib_y + ib_h, x0 - 10 + ib_w + 20, ib_y + ib_h], fill=(190, 190, 190), width=2)
    fi = F(hs * 0.29, 700); cells = C['info']; cwid = (ib_w + 20) / 3
    for j, (tx, col) in enumerate(cells):
        cx = x0 - 10 + cwid * (j + 0.5)
        d.text((cx, ib_y + ib_h / 2), tx, font=fi, fill=BLUE if col == 'blue' else INK, anchor='mm')
        if j: d.line([x0 - 10 + cwid * j, ib_y + ib_h * 0.28, x0 - 10 + cwid * j, ib_y + ib_h * 0.72], fill=(170, 170, 170), width=2)
    return base, ib_y + ib_h

COVER_BASE, COVER_TXT_BOTTOM = cover_static()
caps = [s['space'] for s in SLIDES]
if R == '9x16':
    pw, ph = 400, 470
    POS = [(70, 600, -3.0), (580, 615, 2.5), (85, 1195, 2.0), (575, 1210, -2.5)]
    ST = (955, 1150, 100)
elif R == '1x1':
    pw, ph = 228, 296
    POS = [(34, 450, -3), (292, 470, 2.5), (550, 450, -2), (808, 470, 3)]
    ST = (985, 800, 70)
else:
    pw, ph = 330, 385
    POS = [(1040, 50, -3.0), (1450, 70, 2.5), (1055, 545, 2.0), (1460, 560, -2.5)]
    ST = (1025, 515, 80)
POLA = [shadowed(polaroid(PH[i], FOC[i], pw, ph, caps[i]), POS[i][2]) for i in range(4)]
STAMP = stamp(ST[2])

def render_cover(k):
    base = COVER_BASE.copy()
    for i in range(4):
        x, y, a = POS[i]
        bob = math.sin((k + i * 11) / 18.0) * 4
        pop = ramp(k, i * 3, i * 3 + 12) if k >= 0 else 1
        sc = 0.97 + 0.03 * pop
        im = POLA[i]
        if sc < 0.999: im = im.resize((int(im.width * sc), int(im.height * sc)), Image.BICUBIC)
        paste_a(base, im, (x - 40 + (POLA[i].width - im.width) / 2, y - 40 + bob + (POLA[i].height - im.height) / 2), 1.0)
    st = STAMP.rotate(-k * 1.2, Image.BICUBIC)
    a = 1.0
    paste_a(base, st, (ST[0] - st.width / 2, ST[1] - st.height / 2), a)
    paste_a(base, DISC_L, ((-W / 2 + 470) if R == '16x9' else 0, H - DISC_L.height))
    return base

END = Image.open(os.path.join(K, 'src', 'end_%s.png' % R)).convert('RGBA').resize((W, H))

def seg_frame(name, k, length):
    if name == 'cover': return render_cover(k)
    if name == 'end': return END.copy()
    i = int(name[1]); return render_slide(i, k, (k + TR) / (length + TR))

def frame(n):
    for j, (name, a, b) in enumerate(SEG):
        if a <= n < b:
            k = n - a
            if j + 1 < len(SEG) and n >= b - TR:
                p = eio((n - (b - TR) + 1) / TR)
                A = seg_frame(name, k, b - a).convert('RGB')
                nn, na, nb = SEG[j + 1]
                kb = n - b  # negative during transition
                B = render_slide(int(nn[1]), kb).convert('RGB') if nn.startswith('s') else END.convert('RGB')
                # outgoing: recedes (scale down, slide a little, dim)
                sa = 1 - 0.05 * p
                Aw, Ah = int(W * sa), int(H * sa)
                As = A.resize((Aw, Ah), Image.BICUBIC)
                As = Image.blend(As, Image.new('RGB', (Aw, Ah), (0, 0, 0)), 0.5 * p)
                out = Image.new('RGB', (W, H), (0, 0, 0))
                out.paste(As, (int(round((W - Aw) / 2 - W * 0.12 * p)), int((H - Ah) / 2)))
                # incoming: slides over with soft shadow edge and slight settle scale
                sb = 1.04 - 0.04 * p
                Bw, Bh = int(W * sb), int(H * sb)
                Bs = B.resize((Bw, Bh), Image.BICUBIC).crop(((Bw - W) // 2, (Bh - H) // 2, (Bw - W) // 2 + W, (Bh - H) // 2 + H))
                xb = int(round(W * (1 - p)))
                if xb > 0:
                    sh = np.zeros((H, 60), np.float32); sh[:] = np.linspace(0, 0.45, 60)[None, :]
                    reg = np.asarray(out.crop((max(0, xb - 60), 0, xb, H))).astype(np.float32)
                    if reg.shape[1] > 0:
                        reg *= (1 - sh[:, -reg.shape[1]:, None]); out.paste(Image.fromarray(reg.astype(np.uint8)), (max(0, xb - 60), 0))
                out.paste(Bs, (xb, 0))
                return out.convert('RGBA')
            return seg_frame(name, k, b - a)
    return END.copy()

os.makedirs(OUT, exist_ok=True)
if PREV:
    for n in PREV: frame(n).convert('RGB').save(os.path.join(OUT, '_p%03d.png' % n))
    sys.exit()
p = subprocess.Popen(['ffmpeg', '-loglevel', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', '%dx%d' % (W, H), '-r', str(FPS), '-i', '-',
                      '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', '17', '-preset', 'medium', os.path.join(OUT, '_v_%s.mp4' % R)], stdin=subprocess.PIPE)
for n in range(NF):
    p.stdin.write(frame(n).convert('RGB').tobytes())
p.stdin.close(); p.wait()
json.dump(dict(NF=NF, FPS=FPS, SEG=SEG, TR=TR), open(os.path.join(OUT, 'timeline.json'), 'w'))
print('done', NF)

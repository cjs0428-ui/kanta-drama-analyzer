# K-interior template audio: lo-fi BGM + SFX synced to timeline.json
# usage: python3 ki_audio.py timeline.json OUTPREFIX
import numpy as np, wave, sys, json
SR = 48000
j = json.load(open(sys.argv[1])); OUT = sys.argv[2]
FPS = j['FPS']; DUR = j['NF'] / FPS; N = int(SR * (DUR + 0.05))
bgm = np.zeros(N); sfx = np.zeros(N)
def tt(d): return np.arange(int(SR * d)) / SR
def add(buf, sig, t, g=1.0):
    i = int(t * SR)
    if i >= len(buf) or i < 0: return
    n = min(len(sig), len(buf) - i); buf[i:i + n] += sig[:n] * g
def nt(m): return 440 * 2 ** ((m - 69) / 12)
def epiano(f, d):
    t = tt(d); e = np.exp(-t * 2.2) * np.minimum(1, t / 0.004)
    trem = 1 + 0.15 * np.sin(2 * np.pi * 4.5 * t)
    return (np.sin(2 * np.pi * f * t) + 0.25 * np.sin(2 * np.pi * 2 * f * t) * np.exp(-t * 6) + 0.08 * np.sin(2 * np.pi * 3.01 * f * t) * np.exp(-t * 9)) * e * trem
def kick(d=0.3):
    t = tt(d); f = 48 + 70 * np.exp(-t * 28); return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 11)
def snap(seed, d=0.12):
    r = np.random.RandomState(seed); n = r.randn(int(SR * d)); n = np.diff(np.concatenate([[0], n]))
    return n * np.exp(-tt(d) * 38)
def hat(seed, d=0.04):
    r = np.random.RandomState(seed); n = r.randn(int(SR * d)); n = np.diff(np.diff(np.concatenate([[0, 0], n])))
    return n * np.exp(-tt(d) * 110)
bpm = 96; b = 60 / bpm
CH = [[53, 57, 60, 64], [52, 55, 59, 62], [50, 53, 57, 60], [48, 52, 55, 59]]  # Fmaj7 Em7 Dm7 Cmaj7
t0 = 0.0; bar = 0
while t0 < DUR:
    c = CH[bar % 4]
    for k, off in enumerate((0, 1.5 * b, 2.5 * b)):
        for m in c: add(bgm, epiano(nt(m), 1.6), t0 + off + 0.008 * c.index(m), 0.045 if k == 0 else 0.03)
    add(bgm, np.sin(2 * np.pi * nt(c[0] - 12) * tt(2 * b)) * np.exp(-tt(2 * b) * 1.2) * np.minimum(1, tt(2 * b) / 0.01), t0, 0.16)
    add(bgm, np.sin(2 * np.pi * nt(c[0] - 12) * tt(2 * b)) * np.exp(-tt(2 * b) * 1.2) * np.minimum(1, tt(2 * b) / 0.01), t0 + 2 * b, 0.12)
    for k in (0, 2.5): add(bgm, kick(), t0 + k * b, 0.34)
    for k in (1, 3): add(bgm, snap(bar * 4 + k), t0 + k * b, 0.10)
    for k in range(8): add(bgm, hat(bar * 8 + k), t0 + k * b / 2 + (0.02 if k % 2 else 0), 0.035 if k % 2 else 0.05)
    t0 += 4 * b; bar += 1
r = np.random.RandomState(7); vin = r.randn(N) * 0.004; pops = r.rand(N) > 0.99993; vin[pops] += r.randn(pops.sum()) * 0.15
bgm += np.convolve(vin, np.ones(6) / 6, 'same')
fi = int(0.25 * SR); bgm[:fi] *= np.linspace(0, 1, fi)
def whoosh(d=0.3, seed=1):
    r = np.random.RandomState(seed); n = r.randn(int(SR * d)); t = tt(d); e = np.sin(np.pi * t / d) ** 2
    return np.convolve(n, np.ones(22) / 22, 'same') * e
def pop(f0=600, f1=1300, d=0.09): t = tt(d); f = f0 + (f1 - f0) * t / d; return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 34)
def tick(f=3000, d=0.025): t = tt(d); return np.sin(2 * np.pi * f * t) * np.exp(-t * 180)
def chime(fs, d=1.2): return sum(np.sin(2 * np.pi * f * tt(d)) * np.exp(-tt(d) * 3.0) for f in fs) / len(fs)
TR = j['TR']; SEG = j['SEG']
add(sfx, chime([nt(81), nt(88)], 1.0), 0.12, 0.08)
for k in range(4): add(sfx, tick(2600 + 200 * k), 0.05 + 0.1 * k, 0.12)
for idx, (name, a, bb) in enumerate(SEG):
    if idx + 1 < len(SEG): add(sfx, whoosh(d=0.5, seed=idx + 3), (bb - TR) / FPS - 0.02, 0.13)
    if name.startswith('s'):
        add(sfx, pop(), (a + 30) / FPS, 0.22)
        add(sfx, tick(), (a + 40) / FPS, 0.18)
    if name == 'end':
        add(sfx, chime([nt(84), nt(88), nt(91)], 1.4), a / FPS + 0.05, 0.12)
mix = bgm * 0.85 + sfx
fade = np.ones(N); fl = int(0.7 * SR); fade[-fl:] = np.linspace(1, 0, fl)
mix *= fade
pk = np.abs(mix).max() + 1e-9
for name, x in ((OUT + '_mix.wav', mix), (OUT + '_bgm.wav', bgm * 0.85 * fade), (OUT + '_sfx.wav', sfx * fade)):
    y = np.clip(x / pk * 0.8, -1, 1); y = (y * 32767).astype(np.int16)
    w = wave.open(name, 'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(y.tobytes()); w.close()
print('audio ok', DUR)

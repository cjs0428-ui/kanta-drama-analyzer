# 4716 v11: replace the last narration "10초면 확인 끝! 확인해 보세요!" with a fresh take (seed_audio, this video's narrator as reference)
# background from 29.05s on = second-pass instrumental (inst2) so no trace of the old "보세요" remains
import soundfile as sf, numpy as np, sys
TAKE = sys.argv[1]; OUT = sys.argv[2]
x, sr = sf.read('full.wav'); v, _ = sf.read('voc.wav'); i2, _ = sf.read('inst2.wav'); vn = sf.read('patched.wav')[0] - (x - v)
n, _ = sf.read(TAKE); n = n if n.ndim > 1 else np.stack([n, n], 1)
if _ != sr: raise SystemExit('sr')
hop = int(0.01 * sr)
def env(s): m = s.mean(1); return np.array([np.sqrt((m[a:a + hop] ** 2).mean()) for a in range(0, len(m) - hop, hop)])
e = 20 * np.log10(env(n) + 1e-9); on = e > -38
idx = np.where(on)[0]
# split phrases at the longest silent gap
gaps = [(idx[k + 1] - idx[k], k) for k in range(len(idx) - 1)]; g, k = max(gaps)
p1 = (idx[0] * hop - int(.03 * sr), idx[k] * hop + int(.12 * sr)); p2 = (idx[k + 1] * hop - int(.03 * sr), idx[-1] * hop + int(.20 * sr))
print('take phrases', [round(a / sr, 2) for a in p1], [round(a / sr, 2) for a in p2])
T1, T2 = 29.12, None
orig1 = v[int(29.10 * sr):int(30.15 * sr)]
def rms_active(s):
    m = s.mean(1); fr = [m[a:a + hop] for a in range(0, len(m) - hop, hop)]
    r = np.array([np.sqrt((f ** 2).mean()) for f in fr]); r = r[r > r.max() * 0.1]; return np.sqrt((r ** 2).mean())
gain = rms_active(orig1) / rms_active(n[p1[0]:p1[1]])
seg1 = n[p1[0]:p1[1]] * gain; seg2 = n[p2[0]:p2[1]] * gain
pk_o = np.abs(v[int(26 * sr):int(31.9 * sr)]).max()
def limit(s, ceil):
    # soft knee: tanh above 70% of the original narration peak
    k = 0.7 * ceil; a = np.abs(s); o = np.where(a > k, k + (ceil - k) * np.tanh((a - k) / (ceil - k)), a); return np.sign(s) * o
seg1, seg2 = limit(seg1, pk_o), limit(seg2, pk_o)
print('orig narr peak', round(pk_o, 3))
def fade(s, a=0.01, b=0.05):
    s = s.copy(); fa, fb = int(a * sr), int(b * sr); s[:fa] *= np.linspace(0, 1, fa)[:, None]; s[-fb:] *= np.linspace(1, 0, fb)[:, None]; return s
seg1, seg2 = fade(seg1), fade(seg2)
a1 = int(T1 * sr); a2 = a1 + len(seg1) + int(0.30 * sr)
print('phrase1', T1, round((a1 + len(seg1)) / sr, 2), 'phrase2', round(a2 / sr, 2), round((a2 + len(seg2)) / sr, 2), 'gain', round(20 * np.log10(gain), 1))
cut = int(29.05 * sr); xf = int(0.03 * sr)
voc_new = vn.copy(); voc_new[cut:] = 0
r = np.linspace(1, 0, xf)[:, None]; voc_new[cut - xf:cut] = vn[cut - xf:cut] * r
voc_new[a1:a1 + len(seg1)] += seg1; voc_new[a2:a2 + len(seg2)] += seg2
bg = x - v; bgn = bg.copy(); bgn[cut:] = i2[cut:]; bgn[cut - xf:cut] = bg[cut - xf:cut] * r + i2[cut - xf:cut] * (1 - r)
out = bgn + voc_new
pk = np.abs(out).max(); print('peak before', round(pk, 3))
seg = out[cut:]; out[cut:] = limit(seg, 0.97); print('peak after', round(np.abs(out).max(), 3))
sf.write(OUT, out, sr)

# 4716 v11 audio (rev8: narration ends at "10초면 확인 끝!", music continues without sfx, level-matched + gentle fade-in): fresh take of "10초면 확인 끝! 확인해 보세요!" over the second-pass instrumental
#  - phrase ends: the take stops dead after "끝!" (model inserts digital silence) -> 60 ms fade + faint 150 ms room tail
#  - no limiter on the voice (the soft-clip of rev1 smeared "보세요"); voice level matched to the original line, BGM ducked
#    -9 dB under the sfx hit at 31.0-31.3 s that landed right after "보세요" and sounded like an echo
import soundfile as sf, numpy as np, sys
TAKE, OUT = sys.argv[1:3]
x, sr = sf.read('full.wav'); v, _ = sf.read('voc.wav'); i2, _ = sf.read('inst2.wav'); vn = sf.read('patched.wav')[0] - (x - v)
n, _ = sf.read(TAKE); n = n if n.ndim > 1 else np.stack([n, n], 1)
hop = int(0.01 * sr)
e = 20 * np.log10(np.array([np.sqrt((n[a:a + hop] ** 2).mean()) for a in range(0, len(n) - hop, hop)]) + 1e-9)
idx = np.where(e > -40)[0]
g, k = max((idx[j + 1] - idx[j], j) for j in range(len(idx) - 1))
p1 = (idx[0] * hop - int(.03 * sr), (idx[k] + 1) * hop); p2 = (idx[k + 1] * hop - int(.03 * sr), (idx[-1] + 1) * hop)
def act_rms(s):
    m = s.mean(1); r = np.array([np.sqrt((m[a:a + hop] ** 2).mean()) for a in range(0, len(m) - hop, hop)]); r = r[r > r.max() * 0.1]
    return np.sqrt((r ** 2).mean())
gain = act_rms(v[int(29.10 * sr):int(30.15 * sr)]) / act_rms(n[p1[0]:p1[1]]) * float(sys.argv[3] if len(sys.argv) > 3 else 1)
rng = np.random.default_rng(0)
L = int(0.15 * sr); ir = rng.standard_normal(L) * np.exp(-np.arange(L) / (0.035 * sr)); ir /= np.sqrt((ir ** 2).sum()); ir *= 0.06
def phrase(a, b):
    s = n[a:b].copy() * gain
    fi, fo = int(0.01 * sr), int(0.06 * sr)
    s[:fi] *= np.linspace(0, 1, fi)[:, None]; s[-fo:] *= (np.cos(np.linspace(0, np.pi, fo)) * .5 + .5)[:, None]
    s = np.concatenate([s, np.zeros((L, 2))])
    for c in range(2): s[:, c] += np.convolve(s[:, c], ir)[:len(s)]
    return s
s1 = phrase(*p1)
# rev4: "확인해 보세요!" from a separate take recorded on its own (r5): at the end of a sentence the model rushed it
#   into ~0.5 s (sounded clipped/odd); alone it is a full ~1.0 s with a natural decay. Level matched to phrase 1.
r5, _ = sf.read('r5.wav'); r5 = r5 if r5.ndim > 1 else np.stack([r5, r5], 1)
q = r5[int(0.30 * sr):int(1.40 * sr)].copy()
q *= act_rms(n[p1[0]:p1[1]] * gain) / act_rms(q) * 0.82   # -1.7 dB keeps the mix under 0 dBFS
fi = int(0.01 * sr); q[:fi] *= np.linspace(0, 1, fi)[:, None]
fo = int(0.04 * sr); q[-fo:] *= (np.cos(np.linspace(0, np.pi, fo)) * .5 + .5)[:, None]
q = np.concatenate([q, np.zeros((L, 2))])
for c in range(2): q[:, c] += np.convolve(q[:, c], ir)[:len(q)]
s2 = q
a1 = int(29.12 * sr); a2 = a1 + (p1[1] - p1[0]) + int(0.30 * sr)
cut = int(29.05 * sr); xf = int(0.03 * sr); r = np.linspace(1, 0, xf)[:, None]
voc = vn.copy(); voc[cut:] = 0; voc[cut - xf:cut] = vn[cut - xf:cut] * r
voc[a1:a1 + len(s1)] += s1   # rev5: '확인해 보세요!' removed — the line ends at '10초면 확인 끝!'
bg = x - v; b2 = bg.copy(); b2[cut:] = i2[cut:]; b2[cut - xf:cut] = bg[cut - xf:cut] * r + i2[cut - xf:cut] * (1 - r)
# rev3: the bed itself stops dead at 30.37 s (a low thump at 30.315-30.36 that drops to silence within 5 ms,
#   then ~140 ms of silence) -> heard as a "뚝" cut. Thump -6 dB with a 15 ms cosine tail; the silent hole
#   30.36-30.51 filled with the bed from 30.14 s (-3 dB, 25 ms ramps) so nothing stops dead.
t0, t1, t2 = int(30.315 * sr), int(30.36 * sr), int(30.51 * sr)
b2[t0:t1] *= 10 ** (-6 / 20)
fo = int(0.015 * sr); b2[t1 - fo:t1] *= (np.cos(np.linspace(0, np.pi, fo)) * .5 + .5)[:, None]
fill = b2[int(30.14 * sr):int(30.14 * sr) + (t2 - t1)].copy() * 10 ** (-3 / 20)
w = np.ones(t2 - t1); cf = int(0.025 * sr); w[:cf] = np.linspace(0, 1, cf); w[-cf:] = np.linspace(1, 0, cf)
b2[t1:t2] = b2[t1:t2] + fill * w[:, None]
duck = np.ones(len(b2)); d0, d1, rp = int(30.95 * sr), int(31.30 * sr), int(0.08 * sr); lv = 10 ** (-9 / 20)
pass   # rev5: no ducking (it only served the removed '보세요')
# rev6: everything in the bed after "10초면 확인 끝!" (sfx hits at 30.3 / 31.05 / 32.2 s etc.) removed —
#   bed fades out 30.08-30.28 s (before the first hit), silence to the end; the voice's own room tail is kept
# rev7: keep the music. After "끝!" the original bed is only drum beat + sfx hits (bass/melody drop out, per htdemucs
#   4-stem split), so the bed from 30.08 s is replaced by a clean music section of the same track (inst2 20.27-24.70 s),
#   beat-aligned (source beat 20.309 s -> target beat 30.122 s, period ~0.52 s), 60 ms crossfade, -2 dB, 0.8 s fade-out at the end.
j = int(30.08 * sr); off = int((30.122 - 20.309) * sr); xf = int(0.06 * sr)
src = i2[j - off - xf:j - off + (len(b2) - j)].copy()
# rev8: level-match to the bed just before the junction (the S#10 bed is quiet; the borrowed section is ~10 dB hotter,
#   which made the music jump up right after "끝!"), then a 1.2 s fade-in on top -> no sudden swell
def rms(a): return np.sqrt((a ** 2).mean())
pre = rms(b2[int(28.6 * sr):j]); post = rms(src[xf:xf + int(3.0 * sr)])
src *= pre / post
fi = int(1.2 * sr); g = np.concatenate([np.full(xf, 0.35), 0.35 + 0.65 * np.linspace(0, 1, fi) ** 2]); src[:xf + fi] *= g[:, None]   # starts -9 dB, rises over 1.2 s
print('bed pre dB', round(20 * np.log10(pre), 1), 'borrowed dB', round(20 * np.log10(post), 1))
new = b2.copy(); rr = np.linspace(0, 1, xf)[:, None]
new[j - xf:j] = b2[j - xf:j] * (1 - rr) + src[:xf] * rr
new[j:] = src[xf:xf + len(b2) - j]
fo = int(0.8 * sr); new[-fo:] *= np.linspace(1, 0, fo)[:, None] ** 2
out = new + voc
print('p1', round(p1[0] / sr, 2), round(p1[1] / sr, 2), 'p2', round(p2[0] / sr, 2), round(p2[1] / sr, 2), 'gain dB', round(20 * np.log10(gain), 1))
print('placed', 29.12, round((a1 + len(s1) - L) / sr, 2), round(a2 / sr, 2), round((a2 + len(s2) - L) / sr, 2), 'peak', round(np.abs(out).max(), 3))
sf.write(OUT, np.clip(out, -0.999, 0.999), sr)

# Remove "지금 바로," from the S#13 narration (UVR MDX Voc_FT vocal separation, see mdx.py)
# full.wav = v25 audio, voc.wav = separated vocal. "지금 바로," = 30.64-31.48s; "내 보험료 확인해 보세요!" moved to start at 30.76s.
import soundfile as sf, numpy as np
x, sr = sf.read('full.wav'); v, _ = sf.read('voc.wav')
a, c, e, d = (int(t * sr) for t in (30.63, 31.48, 32.80, 30.76))
vn = v.copy(); vn[a:e] = 0
seg = v[c:e].copy(); f = int(0.01 * sr); seg[:f] *= np.linspace(0, 1, f)[:, None]
vn[d:d + len(seg)] += seg
sf.write('patched.wav', np.clip(x - v + vn, -1, 1), sr)

# Remove "지금 바로" from the last narration line (vocal separated with UVR MDX Voc_FT, see 4783 src/mdx.py)
# full.wav = v5 audio, voc.wav = separated vocal. "지금 바로" = 30.50-31.04s; "확인해 보세요!" moved to start at 30.52s.
import soundfile as sf, numpy as np
x, sr = sf.read('full.wav'); v, _ = sf.read('voc.wav')
a, c, e, d = (int(t * sr) for t in (30.50, 31.04, 31.90, 30.52))
vn = v.copy(); vn[a:e] = 0
seg = v[c:e].copy(); f = int(0.01 * sr); seg[:f] *= np.linspace(0, 1, f)[:, None]
vn[d:d + len(seg)] += seg
sf.write('patched.wav', x - v + vn, sr)

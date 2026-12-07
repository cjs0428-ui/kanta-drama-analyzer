import numpy as np, onnxruntime as ort, sys, soundfile as sf
NFFT, HOP, DF, DT = 6144, 1024, 3072, 256
NB = NFFT // 2 + 1
CH = HOP * (DT - 1)
win = 0.5 - 0.5 * np.cos(2 * np.pi * np.arange(NFFT) / NFFT)

def stft(x):  # x: (n,) length CH -> (NB, DT) complex, torch center=True reflect
    p = np.pad(x, NFFT // 2, mode='reflect')
    fr = np.stack([p[i * HOP:i * HOP + NFFT] * win for i in range(DT)], 1)
    return np.fft.rfft(fr, axis=0)

def istft(S, n):
    fr = np.fft.irfft(S, n=NFFT, axis=0) * win[:, None]
    L = NFFT + HOP * (DT - 1)
    y = np.zeros(L); ws = np.zeros(L)
    for i in range(DT):
        y[i * HOP:i * HOP + NFFT] += fr[:, i]; ws[i * HOP:i * HOP + NFFT] += win ** 2
    y = y / np.maximum(ws, 1e-8)
    return y[NFFT // 2:NFFT // 2 + n]

sess = ort.InferenceSession(sys.argv[1])
x, sr = sf.read(sys.argv[2], always_2d=True); x = x.T  # (2, n)
n = x.shape[1]
trim = NFFT // 2; gen = CH - 2 * trim
pad = gen - n % gen
mix = np.concatenate([np.zeros((2, trim)), x, np.zeros((2, pad)), np.zeros((2, trim))], 1)
out = []
for i in range(0, mix.shape[1] - NFFT, gen):
    seg = mix[:, i:i + CH]
    if seg.shape[1] < CH: seg = np.pad(seg, ((0, 0), (0, CH - seg.shape[1])))
    S = [stft(seg[c]) for c in range(2)]
    inp = np.stack([S[0].real, S[0].imag, S[1].real, S[1].imag])[:, :DF][None].astype(np.float32)
    o = sess.run(None, {'input': inp})[0][0]
    res = []
    for c in range(2):
        Z = np.zeros((NB, DT), complex); Z[:DF] = o[2 * c] + 1j * o[2 * c + 1]
        res.append(istft(Z, CH))
    out.append(np.stack(res)[:, trim:-trim])
voc = np.concatenate(out, 1)[:, :n] * 1.021
sf.write(sys.argv[3], voc.T, sr)
sf.write(sys.argv[4], (x - voc).T, sr)
print('done', n / sr)

# 4716 v12 audio: narration kept as is (narr12.wav = original narration + "10초면 확인 끝!" take), original music bed removed,
# new instrumental BGM (ElevenLabs Music v2.5, job 1b316d75) underneath: ~-13 dB under the voice while it talks,
# constant level throughout (no lift in pauses), 0.2 s fade-in, 0.8 s fade-out at the end.
import numpy as np, soundfile as sf, sys
NARR, BGM, OUT = sys.argv[1:4]
v, sr = sf.read(NARR); b, _ = sf.read(BGM)
b = b[:len(v)]; b = np.pad(b, ((0, len(v) - len(b)), (0, 0)))
hop = int(0.01 * sr)
def frames(a): m = a.mean(1); return np.array([np.sqrt((m[i:i + hop] ** 2).mean()) for i in range(0, len(m), hop)])
ev, eb = frames(v), frames(b)
act = ev > ev.max() * 10 ** (-35 / 20)                       # voice active (10 ms frames)
va = np.sqrt((ev[act] ** 2).mean()); ba = np.sqrt((eb ** 2).mean())
g0 = va / ba * 10 ** (-13 / 20)                              # bgm under voice
# pauses: >0.4 s without voice -> +4 dB
on = act.copy(); k = int(0.2 / 0.01)
on = np.convolve(on.astype(float), np.ones(2 * k + 1), 'same') > 0   # hold voice state 0.2 s each side
lift = np.ones(len(on))   # constant level: no lift in pauses (a rise after '확인 끝!' was flagged)
rp = int(0.3 / 0.01); lift = np.convolve(np.pad(lift, rp, mode='edge'), np.ones(rp) / rp, 'same')[rp:-rp]
g = np.repeat(lift, hop)[:len(v)] * g0
fi, fo = int(0.2 * sr), int(0.8 * sr)
g[:fi] *= np.linspace(0, 1, fi); g[-fo:] *= np.linspace(1, 0, fo) ** 2
out = v + b * g[:, None]
print('bgm gain dB', round(20 * np.log10(g0), 1), 'peak', round(np.abs(out).max(), 3))
sf.write(OUT, np.clip(out, -0.999, 0.999), sr)

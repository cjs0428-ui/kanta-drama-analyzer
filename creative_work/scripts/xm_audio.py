import numpy as np, wave, sys, os
SR=44100; DUR=10.1; NS=int(SR*DUR); rs=np.random.RandomState(3)
T_ON=float(sys.argv[4]) if len(sys.argv)>4 else 1.95; T_DOT=T_ON+1.0; T_CARD=T_ON+1.25; T_CTA=float(sys.argv[5]) if len(sys.argv)>5 else 5.3; T_PRESS=T_CTA+1.3
def z(): return np.zeros(NS)
def add(buf,sig,t,g=1.0):
    i=int(t*SR)
    if i>=NS: return
    j=min(NS,i+len(sig)); buf[i:j]+=sig[:j-i]*g
def tt(d): return np.arange(int(SR*d))/SR
def lp(x,a): # one-pole lowpass
    y=np.zeros_like(x); s=0.0
    for k in range(len(x)): s+=a*(x[k]-s); y[k]=s
    return y
def lpf(x,n): return np.convolve(x,np.ones(n)/n,'same')
# ---------- SFX ----------
sfx=z()
# room tone before light (quiet, cold): low rumble + airy hiss swell
n=rs.randn(int(SR*2.3)); amb=lpf(n,180)*3.0+lpf(n,12)*0.05
env=np.minimum(1,tt(2.3)/0.5)*np.clip((2.3-tt(2.3))/0.4,0,1); add(sfx,amb*env,0.0,0.16)
def click(seed,f=3200,d=0.035):
    t=tt(d); n=np.random.RandomState(seed).randn(len(t))
    return (n*0.6+np.sin(2*np.pi*f*t))*np.exp(-t*170)
add(sfx,click(1,2600),T_ON-0.012,0.55); add(sfx,click(2,1700,0.05),T_ON+0.018,0.75)
# lamp hum/bloom: soft warm swell
t=tt(1.6); sw=(np.sin(2*np.pi*110*t)*0.5+np.sin(2*np.pi*220*t)*0.3+np.sin(2*np.pi*329.6*t)*0.2)*(1-np.exp(-t*9))*np.exp(-t*1.6)
add(sfx,sw,T_ON+0.03,0.30)
n=rs.randn(int(SR*0.9)); wh=lpf(n,25)*np.sin(np.pi*tt(0.9)/0.9)**2; add(sfx,wh,T_ON,0.10)
def bell(f,d=1.4,g=1.0):
    t=tt(d); return g*sum(a*np.sin(2*np.pi*f*m*t)*np.exp(-t*(3.5+m*1.2)) for m,a in ((1,1),(2.76,0.35),(5.4,0.12)))
for k,f in enumerate((1046.5,1318.5,1568.0,2093.0)): add(sfx,bell(f,1.2),T_ON+0.10+k*0.07,0.10)
def pop(f0,f1,d=0.12):
    t=tt(d); f=f0+(f1-f0)*(t/d)**0.6; return np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-t*30)
add(sfx,pop(500,1150),T_DOT,0.28); add(sfx,pop(620,1400,0.1),T_CARD+0.02,0.22)
n=rs.randn(int(SR*0.4)); add(sfx,lpf(n,30)*np.sin(np.pi*tt(0.4)/0.4)**2,T_CTA-0.05,0.14)
add(sfx,click(5,2400,0.04),T_PRESS,0.55); add(sfx,bell(1568,0.8),T_PRESS+0.04,0.12)
# ---------- BGM (starts with the light) ----------
bgm=z(); bpm=84; b=60/bpm; t0=T_ON+0.05
def mbox(f,d=1.1):
    t=tt(d); return sum(a*np.sin(2*np.pi*f*m*t+0.3*m)*np.exp(-t*(2.6+1.8*m)) for m,a in ((1,1),(2,0.25),(3,0.12),(4.2,0.06)))
def pad(fs,d):
    t=tt(d); env=np.minimum(1,t/0.6)*np.minimum(1,(d-t)/0.6)
    return env*sum(np.sin(2*np.pi*f*t)+0.5*np.sin(2*np.pi*f*1.003*t) for f in fs)/len(fs)
chords=[(261.63,329.63,392.0,493.88),(220.0,261.63,329.63,392.0),(174.61,220.0,261.63,329.63),(196.0,246.94,293.66,392.0)]
bass=[65.41,55.0,43.65,49.0]
mel=[(0,783.99),(1,659.25),(1.5,698.46),(2,783.99),(3,1046.5),
     (4,880.0),(5,783.99),(5.5,659.25),(6,698.46),(7,587.33),
     (8,698.46),(9,659.25),(9.5,587.33),(10,523.25),(11,659.25),
     (12,587.33),(13,493.88),(13.5,523.25),(14,587.33),(15,783.99)]
for bar in range(4):
    st=t0+bar*4*b
    add(bgm,pad(chords[bar%4],4*b+0.3),st,0.10)
    tb=tt(4*b); add(bgm,np.sin(2*np.pi*bass[bar%4]*tb)*np.exp(-tb*0.9)*np.minimum(1,tb/0.02),st,0.22)
for beat,f in mel:
    add(bgm,mbox(f),t0+beat*b,0.16)
    add(bgm,mbox(f*2,0.6),t0+beat*b+0.004,0.03)
# sleigh bells (jingle) on 8ths, accented on beats 2 & 4
def jingle(seed,d=0.16,n=7):
    r=np.random.RandomState(seed); t=tt(d); out=np.zeros(len(t))
    for j in range(n):
        f=r.uniform(4200,9800); off=int(r.uniform(0,0.018)*SR); dec=r.uniform(28,60)
        x=np.sin(2*np.pi*f*t+r.rand()*6)*np.exp(-t*dec)*r.uniform(0.4,1)
        out[off:]+=x[:len(t)-off]
    nn=r.randn(len(t)); hp=np.diff(np.concatenate([[0],nn]))
    return out*0.6+hp*np.exp(-t*45)*0.35
k=0
while t0+k*b/2<DUR-0.3:
    acc=1.0 if k%4==2 else (0.7 if k%2==0 else 0.45)
    add(bgm,jingle(100+k),t0+k*b/2,0.045*acc*float(os.environ.get("JINGLE","1"))); k+=1
# glockenspiel doubling the melody an octave up (festive sparkle)
def glock(f,d=1.0):
    t=tt(d); return sum(a*np.sin(2*np.pi*f*m*t)*np.exp(-t*(3.0+m*1.5)) for m,a in ((1,1),(2.76,0.3),(5.4,0.1)))
for beat,f in mel:
    add(bgm,glock(f*2),t0+beat*b+0.006,0.045)
fade=np.ones(NS); a=int(SR*9.2); fade[a:]=np.linspace(1,0,NS-a); bgm*=fade; sfx*=np.where(np.arange(NS)>a,fade,1)
mix=bgm+sfx; g=0.89/np.max(np.abs(mix))
def wr(p,x):
    st=np.stack([x,x],1); w=wave.open(p,'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(st*g,-1,1)*32767).astype(np.int16).tobytes()); w.close()
wr(sys.argv[1],mix); wr(sys.argv[2],bgm); wr(sys.argv[3],sfx)

import numpy as np, wave, sys, json
SR=48000; j=json.load(open(sys.argv[1])); OUT=sys.argv[2]
DUR=j['DUR']+0.5; N=int(SR*DUR); bgm=np.zeros(N); sfx=np.zeros(N)
def tt(d): return np.arange(int(SR*d))/SR
def add(buf,sig,t,g=1.0):
    i=int(t*SR); 
    if i>=len(buf): return
    n=min(len(sig),len(buf)-i); buf[i:i+n]+=sig[:n]*g
def env(d,a=0.005,r=None):
    t=tt(d); e=np.minimum(1,t/a); return e*np.exp(-t/(r or d/4))
def pluck(f,d=0.6):
    t=tt(d); return (np.sin(2*np.pi*f*t)+0.35*np.sin(4*np.pi*f*t)+0.12*np.sin(6*np.pi*f*t))*env(d,0.003,0.16)
def padn(fs,d):
    t=tt(d); s=sum(np.sin(2*np.pi*f*t)+0.3*np.sin(2*np.pi*f*1.003*t) for f in fs)/len(fs); e=np.minimum(1,t/0.25)*np.minimum(1,(d-t)/0.3); return s*e
def kick(d=0.25):
    t=tt(d); f=50+90*np.exp(-t*30); return np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-t*14)
def hat(seed,d=0.05):
    r=np.random.RandomState(seed); n=r.randn(int(SR*d)); n=np.diff(np.concatenate([[0],n])); return n*np.exp(-tt(d)*90)
def nt(m): return 440*2**((m-69)/12)
bpm=112; b=60/bpm
CH=[[53,57,60,64],[55,59,62,65],[52,55,59,62],[57,60,64,67]]  # Fmaj7 G7 Em7 Am7
bar=0; t0=0.0
while t0<DUR:
    c=CH[bar%4]; add(bgm,padn([nt(m) for m in c],4*b+0.2),t0,0.10)
    add(bgm,np.sin(2*np.pi*nt(c[0]-12)*tt(4*b))*np.minimum(1,tt(4*b)/0.02)*np.exp(-tt(4*b)/1.5),t0,0.16)
    arp=[c[0]+12,c[2]+12,c[1]+12,c[3]+12,c[2]+12,c[1]+12,c[3]+12,c[2]+12]
    for k,m in enumerate(arp): add(bgm,pluck(nt(m)),t0+k*b/2,0.075)
    for k in range(4): add(bgm,kick(),t0+k*b,0.32)
    for k in range(8): add(bgm,hat(bar*8+k),t0+k*b/2+(0 if k%2==0 else 0.0),0.05 if k%2 else 0.025)
    t0+=4*b; bar+=1
def whoosh(d=0.28,seed=1):
    r=np.random.RandomState(seed); n=r.randn(int(SR*d)); t=tt(d); e=np.sin(np.pi*t/d)**2
    k=np.ones(18)/18; n=np.convolve(n,k,'same'); return n*e
def click(f=2600,d=0.03): t=tt(d); return np.sin(2*np.pi*f*t)*np.exp(-t*160)
def chime(fs,d=1.2): return sum(np.sin(2*np.pi*f*tt(d))*np.exp(-tt(d)*3.2) for f in fs)/len(fs)
def pop(f0=500,f1=1100,d=0.1): t=tt(d); f=f0+(f1-f0)*t/d; return np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-t*30)
add(sfx,chime([nt(84),nt(88)],1.0),0.35,0.10)
for k in range(1,6): add(sfx,whoosh(seed=k),j['T1']+k*j['TP']-0.06,0.16)
add(sfx,whoosh(seed=9),j['T1']-0.08,0.16); add(sfx,whoosh(seed=11),j['T2']-0.05,0.14)
add(sfx,click(),j['TAP'],0.5); add(sfx,chime([nt(81),nt(85),nt(88)],1.2),j['TAP']+0.12,0.14); add(sfx,pop(),j['TAP']+0.2,0.25)
add(sfx,whoosh(seed=13),j['T3']-0.05,0.12)
add(sfx,click(2200),j['PRESS'],0.5); add(sfx,chime([nt(84),nt(88),nt(91)],1.4),j['PRESS']+0.05,0.14)
mix=bgm*0.9+sfx; fade=np.ones(N); fl=int(0.8*SR); fade[-fl:]=np.linspace(1,0,fl); mix*=fade
for name,x in ((OUT+'_mix.wav',mix),(OUT+'_bgm.wav',bgm*fade),(OUT+'_sfx.wav',sfx)):
    y=x/ (np.abs(mix).max()+1e-9)*0.8; y=(np.clip(y,-1,1)*32767).astype(np.int16)
    w=wave.open(name,'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(y.tobytes()); w.close()
print('ok')

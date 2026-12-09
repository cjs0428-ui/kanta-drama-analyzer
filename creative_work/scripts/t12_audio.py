import numpy as np, wave, sys
SR=44100; INTRO=1.4; SEG=3.2; N=4; OUT0=INTRO+N*SEG; DUR=OUT0+3.6; NS=int(SR*DUR); out=np.zeros(NS)
def add(sig,t,g=1.0):
    if t<0: sig=sig[int(-t*SR):]; t=0
    i=int(t*SR); j=min(NS,i+len(sig)); out[i:j]+=sig[:j-i]*g
def pop(f0=520,f1=1250,d=0.13):
    t=np.arange(int(SR*d))/SR; f=f0+(f1-f0)*(t/d)**0.6; return np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-t*28)
def thud():
    t=np.arange(int(SR*0.12))/SR; return np.sin(2*np.pi*(150-60*t/0.12)*t)*np.exp(-t*35)
def whoosh(d=0.3,seed=3):
    t=np.arange(int(SR*d))/SR; n=np.random.RandomState(seed).randn(len(t)); env=np.sin(np.pi*t/d)**2
    n=np.convolve(n,np.ones(40)/40,'same'); return n*env*3
def click():
    t=np.arange(int(SR*0.06))/SR; n=np.random.RandomState(1).randn(len(t)); return n*np.exp(-t*120)*0.5+np.sin(2*np.pi*2200*t)*np.exp(-t*90)*0.6
def chime():
    t=np.arange(int(SR*0.9))/SR; return sum(np.sin(2*np.pi*f*t)*np.exp(-t*(5+k*2))/(k+1) for k,f in enumerate([1318.5,1760,2637]))*0.5
def pluck(f,d=0.32):
    t=np.arange(int(SR*d))/SR; return sum(np.sin(2*np.pi*f*h*t)/h**1.6 for h in (1,2,3,4))*np.exp(-t*9)
bg=np.zeros(NS); beat=60/112; mel=[523.25,659.25,783.99,659.25,587.33,783.99,880,783.99]; bass=[130.81,130.81,174.61,196.0]
t=0.0; k=0
while t<DUR-0.3:
    i=int(t*SR); s=pluck(mel[k%8])*0.15; j=min(NS,i+len(s)); bg[i:j]+=s[:j-i]
    if k%2==0: s=pluck(bass[(k//4)%4],0.5)*0.22; j=min(NS,i+len(s)); bg[i:j]+=s[:j-i]
    t+=beat/2; k+=1
fd=np.ones(NS); fl=int(SR*0.8); fd[-fl:]=np.linspace(1,0,fl); BGM=bg*fd
add(pop(400,1100,0.16),0.05,0.5); add(chime(),0.3,0.35)
TAP=[1.15,1.53,1.91]
for s in range(N):
    s0=INTRO+s*SEG; add(whoosh(seed=s),s0-0.1,0.16)
    for k2 in range(3):
        tl=s0+0.06+k2*0.13+0.4; add(thud(),tl,0.32); add(pop(460+k2*70,1100+k2*90),tl,0.4)
        add(click(),s0+TAP[k2],0.55); add(pop(900+k2*60,1700+k2*60,0.1),s0+TAP[k2]+0.03,0.38)
    add(whoosh(0.35,seed=10+s),s0+SEG-0.42,0.2)
for i in range(0,12,2): add(pop(500+i*40,1200+i*50,0.09),OUT0+0.25+i*0.05+0.15,0.28)
add(pop(600,1300),OUT0+1.25,0.4); add(click(),OUT0+2.22,0.8); add(chime(),OUT0+2.27,0.4)
SFX=out; MIX=SFX+BGM; g=0.85/np.max(np.abs(MIX))
def wr(path,x):
    st=np.stack([x,x],1); w=wave.open(path,'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(st*g,-1,1)*32767).astype(np.int16).tobytes()); w.close()
wr(sys.argv[1],MIX)
if len(sys.argv)>3: wr(sys.argv[2],BGM); wr(sys.argv[3],SFX)
print('dur',DUR)

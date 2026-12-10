import cv2,numpy as np,sys
p,S0=sys.argv[1],int(sys.argv[2])
cap=cv2.VideoCapture(p); fr=[]
while True:
    ok,f=cap.read()
    if not ok: break
    fr.append(f)
fr=fr[S0:]; H,W=fr[0].shape[:2]
g=lambda f: cv2.cvtColor(cv2.resize(f,None,fx=0.5,fy=0.5,interpolation=cv2.INTER_AREA),cv2.COLOR_BGR2GRAY).astype(np.float32)
R=g(fr[0]); c=np.eye(2,3,dtype=np.float32); T=[]
P=np.array([[W*.25,H*.25],[W*.75,H*.25],[W*.25,H*.75],[W*.75,H*.75],[W*.5,H*.5]])
for f in fr:
    _,c=cv2.findTransformECC(R,g(f),c.copy(),cv2.MOTION_AFFINE,(3,80,1e-6),None,5); M=c.copy(); M[:,2]*=2
    T.append(P@M[:,:2].T+M[:,2])
T=np.array(T)  # frames x probes x 2
k=9; pad=np.pad(T,((k,k),(0,0),(0,0)),mode='edge'); sm=np.stack([pad[i:i+len(T)] for i in range(2*k+1)]).mean(0)
hf=np.linalg.norm(T-sm,axis=2)[k:-k]
print(p,'high-freq shake px: mean',round(float(hf.mean()),2),'p95',round(float(np.percentile(hf,95)),2),'max',round(float(hf.max()),2))

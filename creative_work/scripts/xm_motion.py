import cv2,numpy as np,sys
def shifts(p):
    cap=cv2.VideoCapture(p); fps=cap.get(5); prev=None; out=[]
    while True:
        ok,f=cap.read()
        if not ok: break
        g=cv2.cvtColor(cv2.resize(f,None,fx=0.5,fy=0.5),cv2.COLOR_BGR2GRAY).astype(np.float32); g=g/(g.mean()+1e-3)
        if prev is not None:
            (dx,dy),_=cv2.phaseCorrelate(prev,g); out.append((dx*2,dy*2))
        prev=g
    return fps,np.array(out)
if __name__=='__main__':
    for p in sys.argv[1:]:
        fps,o=shifts(p); m=np.hypot(o[:,0],o[:,1])
        big=[(i+1,round((i+1)/fps,2),round(o[i,0],1),round(o[i,1],1)) for i in np.where(m>3)[0]]
        print(p,'frames',len(o)+1,'median|d|',round(float(np.median(m)),2),'first-12 mean',round(float(m[:12].mean()),2),'jumps',big)

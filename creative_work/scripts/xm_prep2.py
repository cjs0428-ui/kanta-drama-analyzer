import numpy as np,cv2
D='/tmp/claude-0/s/916618789697/scratchpad/xmas/'
den=cv2.imread(D+'work/after_m.png'); f=den.astype(np.float32)/255; lin=f**2.2
B,G,R=lin[...,0],lin[...,1],lin[...,2]; H,W=B.shape
LX,LY=0.701*W,0.483*H
yy,xx=np.mgrid[0:H,0:W].astype(np.float32); dist=np.sqrt(((xx-LX)/W)**2+((yy-LY)/H)**2)
win=np.zeros((H,W),np.float32); cv2.rectangle(win,(0,0),(int(0.405*W),int(0.495*H)),1,-1); win=cv2.GaussianBlur(win,(0,0),12)
lum0=lin.mean(2)
# soft lamp zone, refill luminance from surroundings
ell=np.sqrt(((xx-LX)/(0.15*W))**2+((yy-LY-0.02*H)/(0.22*H))**2)
M=np.clip((1.25-ell)/0.35,0,1)
small=cv2.resize(lum0,(W//16,H//16),interpolation=cv2.INTER_AREA); ms=(cv2.resize(M,(W//16,H//16))>0.02)
sc=max(float(np.percentile(small,99)),1e-6)
s8=np.clip(small/sc*255,0,255).astype(np.uint8)
fill=cv2.inpaint(s8,ms.astype(np.uint8),12,cv2.INPAINT_TELEA).astype(np.float32)/255*sc
fill=cv2.GaussianBlur(cv2.resize(fill,(W,H),interpolation=cv2.INTER_CUBIC),(0,0),30)
det=np.clip(lum0/(cv2.GaussianBlur(lum0,(0,0),12)+1e-4),0.35,1.5)**0.8
lf=lum0*(1-M)+np.minimum(lum0,fill*det)*M
cool=np.array([1.35,0.95,0.55],np.float32)
room=lf[...,None]*cool*0.30
shade=((R>0.45)&(G>0.10)&(dist<0.07)).astype(np.float32)
shade=cv2.GaussianBlur(cv2.dilate(shade,np.ones((3,3),np.uint8)),(0,0),2)[...,None]
room=room*(1-shade)+(fill[...,None]*cool*0.22*0.5)*shade
# window: keep city lights, switch off warm desk lamp
wwarm=np.clip((R-1.5*B)/(R+1e-4),0,1)*np.clip(R/0.05,0,1)
wwarm=cv2.GaussianBlur(cv2.dilate(wwarm,np.ones((15,15),np.uint8)),(0,0),8)[...,None]
wl=lin*(1-wwarm)+room*wwarm
out=room*(1-win[...,None])+wl*0.85*win[...,None]*np.array([1.05,1.0,0.92],np.float32)
o=np.clip(out,0,1)**(1/2.2)
cv2.imwrite(D+'work/dark_m.png',(o*255).astype(np.uint8))
cv2.imwrite(D+'work/dark_prev.jpg',cv2.resize(np.hstack([(o*255).astype(np.uint8),den]),(1600,600)))
z=np.clip((o*255).astype(float)*2.5,0,255).astype(np.uint8); cv2.imwrite(D+'work/dz.jpg',cv2.resize(z[600:1500,1500:2800],(1040,720)))

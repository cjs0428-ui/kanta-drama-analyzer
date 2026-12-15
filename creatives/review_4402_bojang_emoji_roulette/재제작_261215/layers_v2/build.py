import cv2,numpy as np,subprocess,math
W,H=1080,1920
def ld(n,f=cv2.IMREAD_UNCHANGED): return cv2.resize(cv2.imread(n,f),(W,H),interpolation=cv2.INTER_AREA).astype(np.float32)
U=ld('up4k.png',cv2.IMREAD_COLOR); P=ld('plate.png',cv2.IMREAD_COLOR)
def la(n):
    a=ld(n); return a[...,:3],a[...,3]/255
def fill(al):
    m=(al>0.5).astype(np.uint8); ff=m.copy(); h,w=m.shape
    mk=np.zeros((h+2,w+2),np.uint8); cv2.floodFill(ff,mk,(0,0),1); holes=(ff==0)
    al=al.copy(); al[holes]=1; return al
pr,pa=la('L_phone.png'); er,ea=la('L_emo.png'); br,ba=la('L_bub.png'); hr,ha=la('L_hand.png')
ea=fill(ea); ba=fill(ba); pa=fill(pa)
# rgb from upscale where frontmost
def comb(gen,al,cover):
    k=np.clip(al-cover,0,1)[...,None]; c=cv2.GaussianBlur(cover,(0,0),2)[...,None]
    return U*(1-c)+gen*c
eR=U.copy(); bR=U.copy(); hR=U.copy()
pR=comb(pr,pa,np.clip(ea+ba,0,1))
allA=np.clip(pa+ea+ba+ha,0,1)
dil=cv2.GaussianBlur(cv2.dilate(allA,np.ones((61,61))),(0,0),12)[...,None]
BG=U*(1-dil)+P*dil
# shadow multipliers around objects
ratio=np.clip((U.mean(2)+1)/(P.mean(2)+1),0.4,1.0)
def shad(al,others):
    ring=cv2.dilate(al,np.ones((71,71)))*(1-cv2.dilate(others,np.ones((5,5))))*(1-al)
    s=1-(1-ratio)*ring; return cv2.GaussianBlur(s,(0,0),2)
sE=shad(ea,pa+ba+ha); sB=shad(ba,pa+ea+ha); sP=shad(pa,ea+ba+ha)
L={'phone':(pR,pa,sP),'emo':(eR,ea,sE),'bub':(bR,ba,sB),'hand':(hR,ha,None)}
for k,(r,a,s) in L.items():
    out=np.dstack([r,a*255]).clip(0,255).astype(np.uint8); cv2.imwrite(f'lay_{k}.png',out)
cv2.imwrite('lay_bg.png',BG.clip(0,255).astype(np.uint8))
def cen(a):
    ys,xs=np.nonzero(a>0.5); return xs.mean(),ys.mean(),xs.min(),xs.max(),ys.min(),ys.max()
for k in L: print(k,[round(v) for v in cen(L[k][1])])
np.save('cent.npy',{k:cen(L[k][1]) for k in L},allow_pickle=True)

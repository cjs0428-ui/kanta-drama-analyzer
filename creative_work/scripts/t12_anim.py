import sys,math,json,subprocess
from PIL import Image,ImageDraw
B='/tmp/claude-0/s/916618789697/scratchpad/'
FMT=sys.argv[1]; L=B+f'table12/layers/{FMT}/'
J=json.load(open(L+'layout.json')); C=J['C']; LAY=J['LAY']; W,H=C['W'],C['H']; FPS=30
INTRO=1.4; SEG=3.2; N=4; OUT0=INTRO+N*SEG; DUR=OUT0+3.6
def clamp(x): return max(0.0,min(1.0,x))
def sm(t): t=clamp(t); return t*t*(3-2*t)
def eob(t,s=1.7): t=clamp(t)-1; return t*t*((s+1)*t+s)+1
def eio(t): t=clamp(t); return 4*t**3 if t<.5 else 1-(-2*t+2)**3/2
lay=lambda n: Image.open(L+n+'.png').convert('RGBA')
bg=lay('bg'); hdr=lay('header'); note=lay('note'); intro=lay('intro'); outro=lay('outro'); cur=lay('cursor')
chips=[lay(f'chip{s}') for s in range(4)]; cards=[lay(f'card{i:02d}') for i in range(1,13)]; ths=[lay(f'th{i:02d}') for i in range(1,13)]
bm=[lay('bm_0'),lay('bm_1')]; cta=[lay('cta_0'),lay('cta_1')]
BLU=(53,197,240)
def alpha(im,a):
    if a>=0.999: return im
    t=im.copy(); t.putalpha(t.getchannel('A').point(lambda v:int(v*a))); return t
def put(base,im,x,y,sx=1,sy=1,a=1,rot=0):
    """x,y = top-left of unscaled image; scaling about bottom-center"""
    if a<=0.01 or sx<=0.01 or sy<=0.01: return
    if abs(sx-1)>1e-3 or abs(sy-1)>1e-3: t=im.resize((max(1,int(im.width*sx)),max(1,int(im.height*sy))),Image.BILINEAR)
    else: t=im
    if rot: t=t.rotate(rot,resample=Image.BICUBIC,expand=True)
    cx=x+im.width/2; by=y+im.height
    t=alpha(t,a); base.alpha_composite(t,(int(cx-t.width/2),int(by-t.height+(t.height-im.height*sy)/2 if rot else by-t.height)))
def putc(base,im,cx,cy,s=1,a=1):
    if a<=0.01 or s<=0.01: return
    t=im.resize((max(1,int(im.width*s)),max(1,int(im.height*s))),Image.BILINEAR) if abs(s-1)>1e-3 else im
    base.alpha_composite(alpha(t,a),(int(cx-t.width/2),int(cy-t.height/2)))
def burst(dr,x,y,p,r0):
    for k in range(8):
        ang=math.radians(k*45-90); d=r0*(0.7+1.6*p); rr=r0*0.22*(1-p)
        if rr>0.8: dr.ellipse((x+d*math.cos(ang)-rr,y+d*math.sin(ang)-rr,x+d*math.cos(ang)+rr,y+d*math.sin(ang)+rr),fill=BLU if k%2==0 else (27,29,31))
TAP=[1.15,1.53,1.91]
def bmpos(i): d=LAY[i]; return d['x']+d['bm'][0], d['y']+d['bm'][1]
def seg(f,s,u):
    f.alpha_composite(hdr)
    ca=sm(u/0.25); ctop=C['chip'][1]
    f.alpha_composite(alpha(chips[s],ca),(0,int(18*(1-eob(u/0.35)))))
    dr=ImageDraw.Draw(f); ex0=SEG-0.42
    for k in range(3):
        i=s*3+k; d=LAY[i]; im=cards[i]
        t0=0.06+k*0.13; p=(u-t0)/0.4
        if p<0: continue
        ox=0; a=1; sx=sy=1; rot=0
        if p<1: y=d['y']-(1-p*p)*(d['y']+d['h']+40); rot=(1-p)*6*(1 if k%2 else -1)
        else:
            du=u-t0-0.4; q=math.exp(-du*9)*math.cos(du*24); y=d['y']; sx=1+0.035*q; sy=1-0.05*q
        e=(u-ex0-k*0.05)/0.3
        if e>0: ox=-eio(e)*(W*0.7); a=1-sm(e); rot=eio(e)*4
        put(f,im,d['x']+ox,y,sx,sy,a,rot)
        bx,by=bmpos(i); st=1 if u>=TAP[k] else 0; ps=1+0.4*math.sin((u-TAP[k])/0.3*math.pi) if TAP[k]<=u<TAP[k]+0.3 else 1
        if p>=1: putc(f,bm[st],bx+ox,by,ps,a)
        elif p>0.6: putc(f,bm[0],bx,by-(1-p*p)*(d['y']+d['h']+40),1,1)
        if TAP[k]<=u<TAP[k]+0.4: burst(dr,bx,by,(u-TAP[k])/0.4,34*J['BK']+10)
    # cursor
    ca=sm((u-0.75)/0.25)*(1-sm((u-TAP[2]-0.3)/0.25))
    if ca>0:
        pts=[bmpos(s*3+k) for k in range(3)]; x0,y0=pts[0][0]+260,pts[0][1]+420
        if u<TAP[0]: e=eio((u-0.75)/(TAP[0]-0.75)); a0,b0=(x0,y0),pts[0]
        elif u<TAP[1]: e=eio((u-TAP[0]-0.08)/(TAP[1]-TAP[0]-0.12)); a0,b0=pts[0],pts[1]
        elif u<TAP[2]: e=eio((u-TAP[1]-0.08)/(TAP[2]-TAP[1]-0.12)); a0,b0=pts[1],pts[2]
        else: e=1; a0,b0=pts[2],pts[2]
        cx=a0[0]+(b0[0]-a0[0])*e; cy=a0[1]+(b0[1]-a0[1])*e
        pr=max([math.sin((u-tp+0.06)/0.22*math.pi) for tp in TAP if tp-0.06<=u<tp+0.16]+[0])
        sc=1-0.14*pr; c2=cur.resize((int(cur.width*sc),int(cur.height*sc))); f.alpha_composite(alpha(c2,ca),(int(cx-cur.width*0.15),int(cy-cur.height*0.06)))
    # progress dots
    dy=C['dots']; R=7 if FMT=='916' else 6; gap=R*4.4; x0=W/2-1.5*gap
    for k in range(4):
        x=x0+k*gap
        if k==s: dr.rounded_rectangle((x-R*2.2,dy-R,x+R*2.2,dy+R),radius=R,fill=BLU)
        else: dr.ellipse((x-R,dy-R,x+R,dy+R),fill=(205,214,220))
def frame(t):
    f=bg.copy()
    if t<INTRO:
        a=sm(t/0.3)*(1-sm((t-INTRO+0.3)/0.3)); s=0.92+0.08*eob(t/0.45)
        putc(f,intro,W/2,H/2-40*sm((t-INTRO+0.3)/0.3),s,a)
    elif t<OUT0:
        s=int((t-INTRO)//SEG); seg(f,s,(t-INTRO)-s*SEG)
    else:
        v=t-OUT0; O=C['out']
        f.alpha_composite(alpha(outro,sm(v/0.35)),(0,int(24*(1-sm(v/0.35)))))
        th=O['th']; g=O['gap']; cols=O['cols']; gw=cols*th+(cols-1)*g; gx=W/2-gw/2
        for i,im in enumerate(ths):
            p=(v-0.25-i*0.05)/0.35
            if p<=0: continue
            r,c=divmod(i,cols); cx=gx+c*(th+g)+th/2; cy=O['gy']+r*(th+g)+th/2
            hop=8*abs(math.sin((v-1.4-i*0.08)*3.0)) if v>1.4 else 0
            putc(f,im,cx,cy-hop,eob(p,2.0),sm(p*2))
        cp=(v-1.2)/0.4; CX,CY=O['cta']
        if cp>0:
            pr=math.sin((v-2.25)/0.28*math.pi) if 2.25<=v<2.53 else 0
            putc(f,cta[1] if 2.25<=v<2.6 else cta[0],CX,CY,eob(cp)*(1-0.06*pr)*(1+0.03*math.sin(max(0,v-2.7)*5) if v>2.7 else eob(cp)*(1-0.06*pr)))
            if 2.25<=v<2.85:
                rp=(v-2.25)/0.6; ov=Image.new('RGBA',f.size,(0,0,0,0)); hw=cta[0].width/2*(1+0.12*rp); hh=cta[0].height/2*(1+0.5*rp)
                ImageDraw.Draw(ov).rounded_rectangle((CX-hw,CY-hh,CX+hw,CY+hh),radius=int(hh),outline=BLU+(int(200*(1-rp)),),width=5); f.alpha_composite(ov)
        ca=sm((v-1.6)/0.3)*(1-sm((v-3.0)/0.3))
        if ca>0:
            e=eio((v-1.6)/0.62); x0,y0=CX+cta[0].width*0.55,CY+300; x1,y1=CX+cta[0].width*0.28,CY+4
            pr=math.sin((v-2.2)/0.25*math.pi) if 2.2<=v<2.45 else 0; sc=1-0.14*pr
            c2=cur.resize((int(cur.width*sc),int(cur.height*sc))); f.alpha_composite(alpha(c2,ca),(int(x0+(x1-x0)*e),int(y0+(y1-y0)*e)))
    f.alpha_composite(note)
    return f
if __name__=='__main__':
    out=sys.argv[2]; st=[float(x) for x in sys.argv[3:]]
    if st:
        fr=[frame(s).convert('RGB') for s in st]; k=360/H if H>W else 480/W
        tw_,th_=int(W*k),int(H*k); sh=Image.new('RGB',(tw_*min(6,len(fr)),th_*((len(fr)+5)//6)),'white')
        for i,im in enumerate(fr): sh.paste(im.resize((tw_,th_)),((i%6)*tw_,(i//6)*th_))
        sh.save(out)
    else:
        p=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-c:v','libx264','-pix_fmt','yuv420p','-crf','17','-preset','medium',out],stdin=subprocess.PIPE)
        for i in range(int(round(DUR*FPS))): p.stdin.write(frame(i/FPS).convert('RGB').tobytes())
        p.stdin.close(); p.wait(); print('dur',DUR)

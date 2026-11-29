import sys, math, subprocess, numpy as np
from PIL import Image, ImageDraw, ImageFilter
import web2 as w
from web2 import W,H,B,M,SB,EX,PCT,S
FPS=30
# ---- timeline (seconds). LINES: (start, end, text, highlight words). Re-timed to the voiceover later.
LINES=[(0.0,2.2,"Your website only needs three colours.",()),(2.2,5.4,"Charcoal and white. Clean, but nothing to click.",()),
 (5.4,9.0,"Add ten percent orange. Now every button stands out.",("orange.",)),(9.0,11.4,"Ice blue and navy. Looks calm.",()),
 (11.4,14.8,"Add electric blue. Now your eye lands on call.",("electric","blue.")),(14.8,17.2,"Linen and black. Looks finished.",()),
 (17.2,21.4,"Add one green. Now the free estimate is the first thing you see.",("green.",)),
 (21.4,27.0,"Sixty percent main colour. Thirty percent second. Ten percent loud, and only on what you want clicked.",()),
 (27.0,30.5,"",())]
SC=[(0.0,9.0,0,[0.25,2.5,5.8]),(9.0,14.8,1,[None,9.5,11.8]),(14.8,21.4,2,[None,15.3,17.6])]  # scene start,end,example,card times (None = already there)
RC=(21.4,27.0,[21.7,23.4,25.0]); END=27.0; DUR=30.5
def eo(t): t=min(1,max(0,t)); return 1-(1-t)**3
def back(t): t=min(1,max(0,t)); c=1.70158; return 1+(c+1)*(t-1)**3+c*(t-1)**2
def sprite(w_,h_,r,draw,blur=26,a=120,dy=14,pad=60):
    im=Image.new("RGBA",(w_+2*pad,h_+2*pad),(0,0,0,0)); s=Image.new("L",im.size,0)
    ImageDraw.Draw(s).rounded_rectangle((pad,pad+dy,pad+w_,pad+h_+dy),r,fill=a); s=s.filter(ImageFilter.GaussianBlur(blur))
    im.putalpha(s); top=Image.new("RGBA",im.size,(0,0,0,0)); draw(top,pad); return Image.alpha_composite(im,top)
def card_sprite(name,col,pct,full):
    h=226 if full else 84
    def dr(im,p):
        t=Image.new("RGB",(W,H),(0,0,0)); 
        # draw with the plan's card() onto a temp canvas, then lift it out with a rounded mask
        t2=Image.new("RGB",(W,H),col); w.card(t2,400,name,col,pct,full); c=t2.crop((120,400,960,400+h)); im.paste(c,(p,p),w.rr_mask((840,h),36))
    return sprite(840,h,36,dr)
def tile_sprite(t): return sprite(258,380,26,lambda im,p: im.paste(t,(p,p),w.rr_mask((258,380),26)),22,110)
def put(base,sp,cx,cy,sc=1.0,al=1.0):
    if al<=0.004: return
    if abs(sc-1)>0.002: sp=sp.resize((max(2,int(sp.width*sc)),max(2,int(sp.height*sc))),Image.BILINEAR)
    if al<0.996: sp=sp.copy(); sp.putalpha(sp.getchannel("A").point(lambda v:int(v*al)))
    base.paste(sp,(int(cx-sp.width/2),int(cy-sp.height/2)),sp)
A={}
for e in EX:
    cols=[w.hx(c) if c else w.accent(e["k"]) for _,c in e["cols"]]; ts=w.tiles(e)
    A[e["k"]]=dict(cols=cols,bg=[w.bg(c) for c in cols],full=[card_sprite(e["cols"][i][0],cols[i],PCT[i],True) for i in range(3)],
       small=[card_sprite(e["cols"][i][0],cols[i],PCT[i],False) for i in range(3)],on=[tile_sprite(t) for t in ts],off=[tile_sprite(w.mute(t,cols[2],1)) for t in ts])
RBG=w.bg((46,46,54)); ENDC=w.end()
def caption(im,now):
    for a,b,txt,hi in LINES:
        if a<=now<b and txt:
            ws=txt.split(" "); ch=[]; cur=[]
            for x in ws:
                cur.append(x)
                if len(cur)>=4 or x[-1] in ".,": ch.append(cur); cur=[]
            if cur: ch.append(cur)
            tot=sum(len(" ".join(c)) for c in ch); t0=a
            for c in ch:
                d_=(b-a)*len(" ".join(c))/tot
                if t0<=now<t0+d_+1e-6:
                    return " ".join(c),hi
                t0+=d_
    return None,()
def scene(now,a,b,ei,ct):
    e=EX[ei]; R=A[e["k"]]; ct=[a-9 if c is None else c for c in ct]
    n=sum(1 for c in ct if now>=c); f=eo((now-ct[n-1])/0.5) if n>1 else 1
    im=R["bg"][n-1].copy() if f>=1 else Image.blend(R["bg"][n-2],R["bg"][n-1],f)
    fl=eo((now-ct[2])/0.55)   # accent flood into the tiles
    for j in range(6):
        t0=a+0.10+j*0.07; p=(now-t0)/0.4
        if p<=0: continue
        x=120+129+(j%3)*280; y=806+190+(j//3)*396+4*math.sin(now*1.3+j*1.1)
        sc=0.86+0.14*back(p); bump=1+0.035*math.sin(math.pi*min(1,max(0,(now-ct[2]-j*0.04)/0.4))) if now>=ct[2] else 1
        if fl<1: put(im,R["off"][j],x,y,sc*bump,eo(p))
        if fl>0: put(im,R["on"][j],x,y,sc*bump,eo(p)*fl)
    for i in range(3):
        p=(now-ct[i])/0.42
        if p<=0: continue
        y=280+i*86; nxt=(now-ct[i+1])/0.3 if i<2 else -1; k=eo(nxt)   # k: 0 full -> 1 collapsed
        off=(1-back(p))*-70; al=eo(p*1.4)
        if k<1: put(im,R["full"][i],540,y+113+off,1,al*(1 if k<=0 else 1-k))
        if k>0: put(im,R["small"][i],540,y+42,1,k)
    return im,R["cols"][2]
def recap(now):
    a,b,ct=RC; im=RBG.copy(); d=ImageDraw.Draw(im)
    for k,(l,x) in enumerate(zip(["60%","30%","10%"],[560,760,905])):
        p=eo((now-ct[k])/0.35)
        if p>0: d.text((x,330-(1-p)*20),l,font=B(54),fill=(255,255,255))if False else d.text((x,330-(1-p)*20),l,font=B(54),fill=tuple(int(46+(255-46)*p) for _ in range(3)),anchor="mm")
    for i,e in enumerate(EX):
        R=A[e["k"]]; y=420+i*290
        for j in range(2):
            p=(now-a-0.05-i*0.08-j*0.05)/0.4
            if p>0: put(im,R["on"][j],120+j*150+68,y+100,0.527*(0.86+0.14*back(p)),eo(p))
        x=440
        for k,wd in enumerate([240,150,70]):
            p=eo((now-ct[k]-i*0.08)/0.45)
            if p>0:
                ww=max(44,int(wd*back(min(1,(now-ct[k]-i*0.08)/0.45)))); sp=sprite(ww,80,22,lambda im_,pd,ww=ww,c=R["cols"][k]: ImageDraw.Draw(im_).rounded_rectangle((pd,pd,pd+ww,pd+80),22,fill=c+(255,),outline=(255,255,255,255),width=2),14,100,8,30)
                put(im,sp,x+ww/2,y+100,1,p)
            x+=wd+14
    return im
def frame(now):
    if now>=END:
        p=eo((now-END)/0.3); im=ENDC if p>=1 else Image.blend(recap(END-1e-3),ENDC,p); return im
    ac=(255,214,10)
    if now>=RC[0]: im=recap(now); y=1340
    else:
        for a,b,ei,ct in SC:
            if a<=now<b: im,ac=scene(now,a,b,ei,ct)
        y=708
    txt,hi=caption(im,now)
    if txt: w.cap(ImageDraw.Draw(im),txt,hi,ac if w.lum(ac)>90 else (120,180,255),y)
    return im
# ---- sound: soft tick when a card lands, pop when the accent hits, low ticks on the recap, soft chime on the end card
SR=48000
def tick(f=1150,d=0.07,g=0.35):
    t=np.arange(int(SR*d))/SR; return g*np.sin(2*np.pi*f*t)*np.exp(-t*70)
def pop(g=0.55):
    t=np.arange(int(SR*0.22))/SR; f=180+520*np.exp(-t*22); ph=2*np.pi*np.cumsum(f)/SR
    return g*(np.sin(ph)*np.exp(-t*16)+0.25*np.sin(2*np.pi*1900*t)*np.exp(-t*60))
def chime(g=0.4):
    t=np.arange(int(SR*1.2))/SR; return g*sum(np.sin(2*np.pi*f*t)*np.exp(-t*4)/(i+1) for i,f in enumerate([784,1175,1568]))
def audio():
    a=np.zeros(int(SR*DUR)+SR,np.float32)
    def add(t,s): i=int(t*SR); a[i:i+len(s)]+=s[:len(a)-i]
    for sa,sb,ei,ct in SC:
        for j in range(6): add(sa+0.10+j*0.07,tick(700+j*60,0.04,0.10))
        for i,c in enumerate(ct):
            if c is None: continue
            add(c+0.12,pop() if i==2 else tick(1000+150*i))
    for k,c in enumerate(RC[2]): add(c+0.1,tick(820+k*180,0.09,0.4))
    add(END+0.15,chime()); return a[:int(SR*DUR)]
if __name__=="__main__":
    if sys.argv[1]=="stills":
        for t in sys.argv[3:]: frame(float(t)).save(f"{sys.argv[2]}_{t}.jpg",quality=90)
    else:
        out=sys.argv[2]; wav=out+".wav"; subprocess.run(["ffmpeg","-v","error","-y","-f","f32le","-ar",str(SR),"-ac","1","-i","-",wav],input=audio().tobytes(),check=True)
        enc=subprocess.Popen(["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r",str(FPS),"-i","-","-i",wav,"-map","0:v","-map","1:a","-c:v","libx264","-preset","veryfast","-qp","0","-pix_fmt","yuv444p","-c:a","pcm_s16le",out],stdin=subprocess.PIPE)
        for i in range(int(DUR*FPS)): enc.stdin.write(frame(i/FPS).convert("RGB").tobytes())
        enc.stdin.close(); enc.wait()

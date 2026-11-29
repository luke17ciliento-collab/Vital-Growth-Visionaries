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
SC=[(0.0,9.0,0,[0.25,2.5,5.8]),(9.0,14.8,1,[None,9.6,11.8]),(14.8,21.4,2,[None,15.4,17.6])]  # scene start,end,example,card times (None = already there)
RC=(21.4,27.0,[21.7,23.4,25.0]); END=27.0; DUR=30.5

def eo(t): t=min(1,max(0,t)); return 1-(1-t)**4
def io(t): t=min(1,max(0,t)); return t*t*(3-2*t)
def spring(t,z=5.5,f=7.0):
    if t<=0: return 0.0
    return 1-math.exp(-z*t)*math.cos(f*t)
def lerp(a,b,t): return tuple(x+(y-x)*t for x,y in zip(a,b))
def sprite(w_,h_,r,draw,blur=30,a=105,dy=18,pad=70):
    im=Image.new("RGBA",(w_+2*pad,h_+2*pad),(0,0,0,0)); s=Image.new("L",im.size,0)
    ImageDraw.Draw(s).rounded_rectangle((pad+6,pad+dy,pad+w_-6,pad+h_+dy),r,fill=a); s=s.filter(ImageFilter.GaussianBlur(blur))
    im.putalpha(s); top=Image.new("RGBA",im.size,(0,0,0,0)); draw(top,pad); return Image.alpha_composite(im,top)
def sheen(sz,r,top=46,bot=26):
    g=np.zeros((sz[1],sz[0],4),np.uint8); y=np.linspace(0,1,sz[1])[:,None]
    g[...,:3]=np.where(y<0.5,255,0)[...,None]; g[...,3]=np.where(y<0.5,top*(1-y/0.5)**2,bot*((y-0.5)/0.5)**2)
    im=Image.fromarray(g,"RGBA"); m=w.rr_mask(sz,r); im.putalpha(Image.composite(im.getchannel("A"),Image.new("L",sz,0),m)); return im
def card_sprite(name,col,pct,full):
    h=226 if full else 84
    def dr(im,p):
        t2=Image.new("RGB",(W,H),col); w.card(t2,400,name,col,pct,full); c=t2.crop((120,400,960,400+h)).convert("RGBA")
        c=Image.alpha_composite(c,sheen((840,h),36)); m=w.rr_mask((840,h),36); im.paste(c,(p,p),m)
        ImageDraw.Draw(im).rounded_rectangle((p,p,p+839,p+h-1),36,outline=(255,255,255,70),width=2)
    return sprite(840,h,36,dr)
def tile_sprite(t):
    def dr(im,p):
        c=Image.alpha_composite(t.convert("RGBA"),sheen((258,380),26,30,40)); im.paste(c,(p,p),w.rr_mask((258,380),26))
        ImageDraw.Draw(im).rounded_rectangle((p,p,p+257,p+379),26,outline=(255,255,255,46),width=2)
    return sprite(258,380,26,dr,24,115,16)
def put(base,sp,cx,cy,sc=1.0,al=1.0):
    """Sub-pixel placement (affine, bicubic) so slow drifts and settles never step."""
    if al<=0.004 or sc<=0.01: return
    w2=sp.width*sc; h2=sp.height*sc; x0=cx-w2/2; y0=cy-h2/2; ix=math.floor(x0); iy=math.floor(y0); fx=x0-ix; fy=y0-iy
    o=sp.transform((int(math.ceil(w2+fx))+1,int(math.ceil(h2+fy))+1),Image.AFFINE,(1/sc,0,-fx/sc,0,1/sc,-fy/sc),resample=Image.BICUBIC)
    if al<0.996: o.putalpha(o.getchannel("A").point(lambda v:int(v*al)))
    base.paste(o,(ix,iy),o)
A={}
for e in EX:
    cols=[w.hx(c) if c else w.accent(e["k"]) for _,c in e["cols"]]; ts=w.tiles(e)
    A[e["k"]]=dict(cols=cols,full=[card_sprite(e["cols"][i][0],cols[i],PCT[i],True) for i in range(3)],
       small=[card_sprite(e["cols"][i][0],cols[i],PCT[i],False) for i in range(3)],on=[tile_sprite(t) for t in ts],off=[tile_sprite(w.mute(t,cols[2],1)) for t in ts])
for sc_ in SC:
    if sc_[3][0] is None: sc_[3][0]=sc_[0]+0.05
GREY=(46,46,54); XOUT=0.34
KEYS=[]                     # background colour keyframes: (time, colour, duration)
for a,b,ei,ct in SC:
    cs=A[EX[ei]["k"]]["cols"]; KEYS+= [(a-0.2 if a>0 else -9,cs[0],0.6),(ct[1],cs[1],0.8),(ct[2],cs[2],0.8)]
KEYS+=[(RC[0]-0.2,GREY,0.6)]
def bgcol(now):
    c=KEYS[0][1]
    for t,col,d in KEYS:
        if now>t: c=lerp(c,col,io((now-t)/d))
    return c
gy,gx=np.mgrid[0:120,0:68].astype(np.float32); U=gx/67; V=gy/119
GRAIN=[np.random.default_rng(i).normal(0,3.2,(H,W,1)).astype(np.float32) for i in range(5)]
def bgframe(now,glow=0.0,gc=(0,0,0)):
    col=np.array(bgcol(now),np.float32); l=(col*[.299,.587,.114]).sum()
    base=col*0.13+5; tint=col*0.93 if l>60 else np.minimum(255,col*2.2+30)
    def blob(cx,cy,s): return np.exp(-(((U-cx)*0.5625)**2+(V-cy)**2)/(2*s*s))
    b1=blob(0.5+0.22*math.sin(0.21*now),0.10+0.05*math.cos(0.29*now),0.34)
    b2=blob(0.92+0.10*math.sin(0.17*now+1),0.96+0.04*math.cos(0.2*now),0.22)
    satin=0.10*np.sin(7*U+2.2*np.sin(3.1*V+0.45*now)+0.35*now)*b1+0.05*np.sin(11*V-5*U+0.5*now)*b1
    f=np.clip(b1*1.02+b2*0.32+satin,0,1)[...,None]; out=base+(tint-base)*f
    if glow>0: out=out+np.array(gc,np.float32)*(glow*0.55*blob(0.5,0.62,0.20))[...,None]
    return Image.fromarray(np.clip(out,0,255).astype(np.uint8)).resize((W,H),Image.BICUBIC)
def finish(im,now):
    a=np.asarray(im.convert("RGB")).astype(np.float32)+GRAIN[int(now*FPS)%5]
    return Image.fromarray(np.clip(a,0,255).astype(np.uint8))
CAPF=0.16
def cap_layer(txt,hi,col):
    im=Image.new("RGBA",(W,130),(0,0,0,0)); w.cap(ImageDraw.Draw(im),txt,hi,col,y=24); return im
def chunks():
    out=[]
    for a,b,txt,hi in LINES:
        if not txt: continue
        ws=txt.split(" "); ch=[]; cur=[]
        for x in ws:
            cur.append(x)
            if len(cur)>=4 or x[-1] in ".,": ch.append(" ".join(cur)); cur=[]
        if cur: ch.append(" ".join(cur))
        m=[]
        for c in ch:
            if m and len(c.split())==1 and m[-1][-1] not in '.,': m[-1]+=' '+c
            else: m.append(c)
        ch=m
        tot=sum(len(c) for c in ch); t0=a
        for c in ch: d_=(b-a)*len(c)/tot; out.append((t0,t0+d_,c,hi)); t0+=d_
    return out
CH=chunks(); _cl={}
def caption(im,now,col,y,gal=1.0):
    for a,b,txt,hi in CH:
        if a<=now<b:
            k=(txt,col)
            if k not in _cl: _cl[k]=cap_layer(txt,hi,col)
            p=eo((now-a)/CAPF); put(im,_cl[k],540,y+41+(1-p)*14,1,p*gal)
def ramp_mask(sz,x_screen,front,soft=220):
    xs=np.arange(sz[0],dtype=np.float32)[None,:]+x_screen; ys=np.arange(sz[1],dtype=np.float32)[:,None]
    return Image.fromarray((np.clip((front-(xs+ys*0.35))/soft,0,1)*255).astype(np.uint8))
def scene(now,a,b,ei,ct):
    e=EX[ei]; R=A[e["k"]]; ac=R["cols"][2]
    x=io((now-(b-XOUT))/XOUT) if b<RC[0]+1 else 0; gal=1-x; gs=1-0.035*x; gdy=-26*x     # exit: everything lifts and fades together
    fp=(now-ct[2])/0.9; glow=math.sin(math.pi*min(1,max(0,(now-ct[2])/1.6)))**1.5 if now>ct[2] else 0
    im=bgframe(now,glow*gal,ac).convert("RGB")
    front=-200+1500*io(fp)
    for j in range(6):
        t0=a+0.12+j*0.075; p=now-t0
        if p<=0: continue
        s=spring(p,6.5,6.0); al=eo(p/0.35)
        x_=249+(j%3)*280; y_=996+(j//3)*396+3.5*math.sin(now*0.9+j*1.3)+(1-eo(p/0.7))*70
        bump=1+0.03*math.sin(math.pi*min(1,max(0,(now-ct[2]-0.08-(j%3)*0.07)/0.55))) if now>ct[2] else 1
        sc=(0.90+0.10*s)*bump*gs
        if fp<=0: sp=R["off"][j]
        elif fp>=1: sp=R["on"][j]
        else:
            m=ramp_mask(R["on"][j].size,x_-R["on"][j].width/2,front); sp=Image.composite(R["on"][j],R["off"][j],m)
        put(im,sp,540+(x_-540)*gs,996+(y_-996)*gs+gdy,sc,al*gal)
    for i in range(3):
        p=now-ct[i]
        if p<=0: continue
        y=280+i*86; k=io((now-ct[i+1])/0.4) if i<2 else 0
        s=spring(p,6.0,5.5); off=(1-s)*-56; al=eo(p/0.3); sc=(0.94+0.06*s)*gs
        if k<1: put(im,R["full"][i],540,y+113+off+gdy,sc,al*(1-k)*gal)
        if k>0: put(im,R["small"][i],540,y+42+gdy,gs,k*gal)
    return im,ac,gal
def bar(ww,c):
    return sprite(ww,80,22,lambda im_,pd: (ImageDraw.Draw(im_).rounded_rectangle((pd,pd,pd+ww,pd+80),22,fill=c+(255,)),im_.alpha_composite(sheen((ww,80),22),(pd,pd)),ImageDraw.Draw(im_).rounded_rectangle((pd,pd,pd+ww-1,pd+79),22,outline=(255,255,255,90),width=2)),16,100,10,36)
def recap(now):
    a,b,ct=RC; im=bgframe(now).convert("RGB"); d=ImageDraw.Draw(im)
    for k,(l,x) in enumerate(zip(["60%","30%","10%"],[560,760,905])):
        p=eo((now-ct[k])/0.45)
        if p>0:
            ly=Image.new("RGBA",(200,90),(0,0,0,0)); ImageDraw.Draw(ly).text((100,45),l,font=B(54),fill=(255,255,255,255),anchor="mm"); put(im,ly,x,330+(1-p)*18,1,p)
    for i,e in enumerate(EX):
        R=A[e["k"]]; y=420+i*290
        for j in range(2):
            p=now-a-0.10-i*0.09-j*0.06
            if p>0: put(im,R["on"][j],188+j*150,y+100+(1-eo(p/0.6))*50,0.527*(0.9+0.1*spring(p,6.5,6)),eo(p/0.35))
        x=440
        for k,wd in enumerate([240,150,70]):
            p=now-ct[k]-i*0.09
            if p>0:
                ww=max(40,wd*(0.25+0.75*spring(p,6,5.5))); put(im,bar(int(round(ww)),R["cols"][k]),x+ww/2,y+100,1,eo(p/0.3))
            x+=wd+14
    return im
def frame(now):
    if now>=END:
        p=io((now-END)/0.45)
        if p>=1: return ENDC
        z=Image.new("RGBA",(W,H),(255,255,255,255)); put(z,ENDC.convert("RGBA"),540,960+(1-eo((now-END)/0.6))*30,1.0,1)
        return finish(Image.blend(recap(now),z.convert("RGB"),p),now) if p<1 else ENDC
    if now>=RC[0]:
        im=recap(now); caption(im,now,(255,255,255),1340); return finish(im,now)
    for a,b,ei,ct in SC:
        if a<=now<b: im,ac,gal=scene(now,a,b,ei,ct)
    caption(im,now,ac if w.lum(ac)>90 else (120,180,255),708,gal)
    return finish(im,now)
ENDC=w.end()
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

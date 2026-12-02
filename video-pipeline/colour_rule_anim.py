import sys, math, subprocess, numpy as np
from PIL import Image, ImageDraw, ImageFilter
import colour_rule as w
from colour_rule import W,H,B,M,SB,EX,PCT,S
FPS=30
import os
# ---- trial-reel variants (env): BGMODE=full|top|paper, ORDER=example order, HOOK=opening line
BGMODE=os.environ.get("BGMODE","full"); ORDER=[int(x) for x in os.environ.get("ORDER","0,1,2").split(",")]
HOOK=os.environ.get("HOOK","Your website only needs three colours.")
# ---- timeline (seconds), built from the order and, when VO=<folder> is set, from the length of each voiced line.
import json
VO=os.environ.get("VO",""); VD=json.load(open(VO+"/dur.json")) if VO else {}
PAUSE=float(os.environ.get("PAUSE","0.30"))
ONE=bool(VD.get("single"))            # one continuous read: line times come straight from the recording
def slot(key,default,minimum=0.0): return VD[key] if ONE else (round(max(minimum,VD[key]+PAUSE),3) if VD else default)
TXT=[(("Charcoal and white. Clean, but nothing to click.",()),("Add ten percent orange. Now every button stands out.",("orange.",))),
     (("Ice blue and navy. Looks calm.",()),("Add electric blue. Now your eye lands on call.",("electric","blue."))),
     (("Linen and black. Looks finished.",()),("Add one green. Now the free estimate is the first thing you see.",("green.",)))]
DEF=[(3.2,3.6),(2.4,3.4),(2.4,4.2)]
VOCUE=[]                                   # (time, clip key) for the audio mix
h_=slot("hook",2.2,2.0); LINES=[(0.0,h_,HOOK,())]; VOCUE.append((0.12,"hook")); SC=[]; t_=h_
for n_,ei_ in enumerate(ORDER):
    d1=slot(f"p{ei_}a",DEF[ei_][0],2.2); d2=slot(f"p{ei_}b",DEF[ei_][1],3.0); a_=0.0 if n_==0 else t_
    LINES+=[(t_,round(t_+d1,3),TXT[ei_][0][0],TXT[ei_][0][1]),(round(t_+d1,3),round(t_+d1+d2,3),TXT[ei_][1][0],TXT[ei_][1][1])]
    VOCUE+=[(t_+0.12,f"p{ei_}a"),(t_+d1+0.12,f"p{ei_}b")]
    SC.append((round(a_,3),round(t_+d1+d2,3),ei_,[0.25 if n_==0 else a_+0.05,(t_+0.3) if n_==0 else a_+0.6,t_+d1+0.4])); t_=round(t_+d1+d2,3)
r1_,r2_,r3_=slot("r1",1.9,1.6),slot("r2",1.6,1.4),slot("r3",2.1,2.0); rs_=t_+(0.0 if ONE else 0.35)
LINES+=[(t_,rs_+r1_,"Sixty percent main colour.",()),(rs_+r1_,rs_+r1_+r2_,"Thirty percent second.",()),(rs_+r1_+r2_,rs_+r1_+r2_+r3_,"Ten percent loud, and only on what you want clicked.",())]
VOCUE+=[(rs_+0.05,"r1"),(rs_+r1_+0.05,"r2"),(rs_+r1_+r2_+0.05,"r3")]
RC=(t_,round(rs_+r1_+r2_+r3_,3),[rs_,rs_+r1_,rs_+r1_+r2_]); END=RC[1]; VOCUE.append((END+0.35,"cta"))
DUR=round(END+((0.12 if ONE else 0.35)+VD["cta"]+0.45 if VD else 4.0),2)
if ONE: VOCUE=[(0.12,"full")]   # with a voice, cut within half a second of the last word; LINES.append((END,DUR,"",()))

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
CH_,CSTEP=104,110
def card_sprite(name,col,pct,full=True):
    """Compact card: name and percentage on top, HEX and RGB underneath. Every card keeps its codes on screen."""
    h=CH_; t=w.ink(col); sub=tuple(int(v*0.55+c*0.45) for v,c in zip(t,col)); role=["main colour","second colour","accent · buttons only"][PCT.index(pct)]
    def dr(im,p):
        c=Image.new("RGBA",(840,h),col+(255,)); d=ImageDraw.Draw(c)
        d.text((44,8),name,font=B(38),fill=t); d.text((796,5),f"{pct}%",font=B(42),fill=t,anchor="ra")
        x=44
        for lab,val in (("HEX",'#%02X%02X%02X'%col),("RGB",f"{col[0]} {col[1]} {col[2]}")):
            d.text((x,62),lab,font=M(23),fill=sub); x+=d.textlength(lab+" ",font=M(23)); d.text((x,62),val,font=M(23),fill=t); x+=d.textlength(val,font=M(23))+34
        d.text((796,65),role,font=M(20),fill=sub,anchor="ra")
        c=Image.alpha_composite(c,sheen((840,h),34)); im.paste(c,(p,p),w.rr_mask((840,h),34))
        ImageDraw.Draw(im).rounded_rectangle((p,p,p+839,p+h-1),34,outline=(255,255,255,70),width=2)
    return sprite(840,h,34,dr,22,95,12)
def tile_sprite(t):
    def dr(im,p):
        c=Image.alpha_composite(t.convert("RGBA"),sheen(t.size,40,30,40)); im.paste(c,(p,p),w.rr_mask(t.size,40))
        ImageDraw.Draw(im).rounded_rectangle((p,p,p+t.width-1,p+t.height-1),40,outline=(255,255,255,60),width=3)
    return sprite(t.width,t.height,40,dr,36,130,22,90)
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
    A[e["k"]]=dict(cols=cols,full=[card_sprite(e["cols"][i][0],cols[i],PCT[i]) for i in range(3)],on=[tile_sprite(t) for t in ts],off=[tile_sprite(w.mute(t,cols[2],1)) for t in ts])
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
BW,BH=540,960
gy,gx=np.mgrid[0:BH,0:BW].astype(np.float32); U=gx/(BW-1); V=gy/(BH-1)
def fbm(seed,sizes=(3,6,12,24,48)):
    r=np.random.default_rng(seed); out=np.zeros((BH,BW),np.float32); wt=1.0
    for n in sizes:
        g=Image.fromarray((r.random((int(n*1.78)+1,n+1))*255).astype(np.uint8)).resize((BW,BH),Image.BICUBIC)
        out+=wt*(np.asarray(g,np.float32)/255-0.5); wt*=0.5
    return out
N1,N2,N3=fbm(11,(2,4,8)),fbm(23,(2,4,8)),fbm(37,(3,6,12,24))
GRAIN=[np.random.default_rng(i).normal(0,3.0,(H,W,1)).astype(np.float32) for i in range(5)]
def epoxy(col):
    """Poured-epoxy backdrop: slow marbled swirls with thin veins and a glossy highlight, tinted to the current colour."""
    col=np.array(col,np.float32); now=0.0; glow=0; l=float((col*[.299,.587,.114]).sum())
    base=col*0.13+5; tint=col*0.93 if l>60 else np.minimum(255,col*2.2+30)
    def blob(cx,cy,s): return np.exp(-(((U-cx)*0.5625)**2+(V-cy)**2)/(2*s*s))
    b1=blob(0.5+0.22*math.sin(0.21*now),0.10+0.05*math.cos(0.29*now),0.36); b2=blob(0.92+0.10*math.sin(0.17*now+1),0.96,0.24)
    flow=4.2*N1+1.6*N2*math.sin(0.11*now+1)+0.9*U+0.7*V
    m=np.sin(2.6*flow+0.30*now)                               # broad marble bands that creep along the swirl
    m2=np.sin(4.4*flow+2.5*N3-0.22*now)                         # finer secondary ripples
    light=np.clip(b1*1.0+b2*0.34,0,1); amb=0.10+0.90*light
    f=np.clip(amb*(0.80+0.14*m+0.05*m2),0,1)[...,None]; out=base+(tint-base)*f
    vein=np.exp(-(m/0.055)**2)*(0.4+0.6*np.clip(m2,0,1)); spec=(np.clip(m*0.5+0.5,0,1)**10)*(0.25+0.75*light)
    if l>140: out=out*(1-0.13*vein[...,None])+255*0.05*spec[...,None]
    else: out=out+(22*vein*amb)[...,None]+tint*(0.10*spec)[...,None]
    if glow>0: out=out+np.array(gc,np.float32)*(glow*0.55*blob(0.5,0.62,0.20))[...,None]
    return out
NEUT=epoxy((34,36,42))
TOPM=np.clip((0.385-V)/0.10,0,1); TOPM=(TOPM*TOPM*(3-2*TOPM))[...,None]
def _up(x): return np.asarray(Image.fromarray(x.astype(np.float32),"F").resize((W,H),Image.BICUBIC),np.float32)
def _facets(n,seed,warp):
    """Crumple layer: Voronoi facets, each tilted its own way and lit from the top-left, with a sharp crease where facets meet."""
    r=np.random.default_rng(seed); hw,hh=W//2,H//2
    pts=np.stack([r.random(n)*hw*1.2-hw*0.1,r.random(n)*hh*1.1-hh*0.05],1); tilt=r.normal(0,1,(n,2))
    yy,xx=np.mgrid[0:hh,0:hw].astype(np.float32)
    wx=np.asarray(Image.fromarray(fbm(seed+1,(3,6,12)),"F").resize((hw,hh),Image.BICUBIC))*warp
    wy=np.asarray(Image.fromarray(fbm(seed+2,(3,6,12)),"F").resize((hw,hh),Image.BICUBIC))*warp
    q=np.stack([(xx+wx).ravel(),(yy+wy).ravel()],1); d=np.empty((len(q),2),np.float32); idx=np.empty((len(q),2),np.int64)
    for c in range(0,len(q),40000):
        dd=np.sqrt(((q[c:c+40000,None,:]-pts[None,:,:])**2).sum(2)); o2=np.argpartition(dd,1,axis=1)[:,:2]; v=np.take_along_axis(dd,o2,1); s=np.argsort(v,1)
        idx[c:c+40000]=np.take_along_axis(o2,s,1); d[c:c+40000]=np.take_along_axis(v,s,1)
    i0=idx[:,0]; rel=q-pts[i0]; size=math.sqrt(hw*hh/n)
    shade=(tilt[i0,0]*0.75+tilt[i0,1]*0.65)*0.55+(rel[:,0]*tilt[i0,0]+rel[:,1]*tilt[i0,1])/size*0.55   # facet brightness + slope across it
    e=d[:,1]-d[:,0]; ridge=np.exp(-(e/1.6)**2); lit=np.exp(-((e-3.5)/2.5)**2)*np.sign(tilt[i0,0]+tilt[i0,1])
    f=lambda v: np.asarray(Image.fromarray(v.reshape(hh,hw).astype(np.float32),"F").resize((W,H),Image.BICUBIC),np.float32)
    return f(shade),f(ridge),f(lit)
def _paper():
    """Crumpled paper with depth: big and small folded facets, hard creases with a lit edge, soft shadow in the valleys, fine paper tooth."""
    r=np.random.default_rng(7)
    def nz(hh,ww,blur=0.0):
        im=Image.fromarray((r.random((hh,ww))*255).astype(np.uint8)).resize((W,H),Image.BICUBIC)
        if blur: im=im.filter(ImageFilter.GaussianBlur(blur))
        return np.asarray(im,np.float32)/255-0.5
    s1,r1,l1=_facets(46,101,70); s2,r2,l2=_facets(260,202,26)
    relief=np.clip(s1,-1.6,1.6)*17+np.clip(s2,-1.6,1.6)*9
    ao=np.asarray(Image.fromarray(relief.astype(np.float32),"F").resize((W//48,H//48),Image.BOX).resize((W,H),Image.BICUBIC),np.float32)      # broad light and shade for depth
    crease=-(r1*20+r2*10)+(l1*9+l2*5)
    tooth=nz(H,W,0.7)*10+nz(H,W//14)*4
    yy,xx=np.mgrid[0:H,0:W].astype(np.float32); vg=1-0.16*(((xx/W-0.5)*1.15)**2+((yy/H-0.5)*1.15)**2)
    return np.array([236,229,215],np.float32)*vg[...,None]+(relief+ao*0.9+crease+tooth)[...,None]
if BGMODE=="paper": PAPER=_paper(); PRATIO=PAPER/np.array([236,229,215],np.float32); PGLOW=_up(np.exp(-(((U-0.5)*0.5625)**2*2.2+(V-0.585)**2*3.0)/(2*0.2**2)))[...,None]
FLAT=np.array([20,21,25],np.float32)
def bgframe(now,glow=0.0,gc=(0,0,0)):
    """full: epoxy tinted to the current colour everywhere. top: epoxy colour only in the upper third, flat charcoal below. paper: paper stock, colour as a soft halo behind the screenshot."""
    col=bgcol(now)
    if BGMODE=="paper":
        c=np.array(col,np.float32); l=float((c*[.299,.587,.114]).sum()); tgt=c*0.90+(22 if l<70 else 0)   # the crumpled sheet itself takes the current colour
        out=tgt*PRATIO+(PRATIO-1)*(46*(1-l/255))
        return Image.fromarray(np.clip(out,0,255).astype(np.uint8))
    out=FLAT+(epoxy(col)-FLAT)*TOPM if BGMODE=="top" else epoxy(col)
    return Image.fromarray(np.clip(out,0,255).astype(np.uint8)).resize((W,H),Image.BICUBIC)
LAB=(255,255,255)
NOCAP=os.environ.get("NOCAP","0")=="1"   # owner asked for no on-screen caption text
def finish(im,now):
    if BGMODE=='top':
        a=np.asarray(im.convert('RGB')).astype(np.float32); a[:int(H*0.40)]+=GRAIN[0][:int(H*0.40)]   # no grain on the flat part
    else: a=np.asarray(im.convert("RGB")).astype(np.float32)+(GRAIN[0]*(0.4 if BGMODE=='paper' else 1))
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
    if NOCAP: return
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
    front=40+1950*io(fp)
    for j in range(1):
        t0=a+0.12; p=now-t0
        if p<=0: continue
        s=spring(p,6.5,6.0); al=eo(p/0.35)
        x_=540; y_=1116+(1-eo(p/0.7))*80
        bump=1+0.025*math.sin(math.pi*min(1,max(0,(now-ct[2]-0.1)/0.7))) if now>ct[2] else 1
        sc=(0.90+0.10*s)*bump*gs
        if fp<=0: sp=R["off"][j]
        elif fp>=1: sp=R["on"][j]
        else:
            m=ramp_mask(R["on"][j].size,x_-R["on"][j].width/2,front); sp=Image.composite(R["on"][j],R["off"][j],m)
        put(im,sp,x_,y_+gdy,sc,al*gal)
    for i in range(3):
        p=now-ct[i]
        if p<=0: continue
        y=(318 if NOCAP else 264)+i*CSTEP; s=spring(p,6.0,5.5); off=(1-s)*-56; al=eo(p/0.3); sc=(0.94+0.06*s)*gs
        put(im,R["full"][i],540,y+CH_/2+off+gdy,sc,al*gal)
    return im,ac,gal
def bar(ww,c):
    return sprite(ww,80,22,lambda im_,pd: (ImageDraw.Draw(im_).rounded_rectangle((pd,pd,pd+ww,pd+80),22,fill=c+(255,)),im_.alpha_composite(sheen((ww,80),22),(pd,pd)),ImageDraw.Draw(im_).rounded_rectangle((pd,pd,pd+ww-1,pd+79),22,outline=(255,255,255,90),width=2)),16,100,10,36)
def recap(now):
    a,b,ct=RC; im=bgframe(now).convert("RGB"); d=ImageDraw.Draw(im)
    for k,(l,x) in enumerate(zip(["60%","30%","10%"],[560,760,905])):
        p=eo((now-ct[k])/0.45)
        if p>0:
            ly=Image.new("RGBA",(200,90),(0,0,0,0)); ImageDraw.Draw(ly).text((100,45),l,font=B(54),fill=LAB+(255,),anchor="mm"); put(im,ly,x,330+(1-p)*18,1,p)
    for i,e in enumerate(EX):
        R=A[e["k"]]; y=420+i*290
        p=now-a-0.10-i*0.09
        if p>0: put(im,R["on"][0],250,y+100+(1-eo(p/0.6))*50,0.22*(0.9+0.1*spring(p,6.5,6)),eo(p/0.35))
        x=440
        for k,wd in enumerate([240,150,70]):
            p=now-ct[k]-i*0.09
            if p>0:
                ww=max(40,wd*(0.25+0.75*spring(p,6,5.5))); put(im,bar(int(round(ww)),R["cols"][k]),x+ww/2,y+100,1,eo(p/0.3))
            x+=wd+14
    return im
CLICK=END+1.55; CTA=END+2.1; TEAL=(10,142,137)
def bubble(following):
    def dr(im,p):
        d=ImageDraw.Draw(im); d.rounded_rectangle((p,p,p+760,p+150),44,fill=(255,255,255,255))
        d.ellipse((p+24,p+25,p+124,p+125),fill=(255,255,255,255),outline=(214,218,224,255),width=3)
        lg=Image.open(f"{S}/brand/vgv_logo.png").convert("RGBA"); r=78/max(lg.size); lg=lg.resize((int(lg.width*r),int(lg.height*r)),Image.LANCZOS); im.alpha_composite(lg,(p+74-lg.width//2,p+75-lg.height//2))
        d.text((p+146,p+40),"Vital Growth Visionaries",font=B(31),fill=(18,18,22,255)); d.text((p+146,p+86),"Websites · Ads · AI automation",font=SB(23),fill=(110,114,122,255))
        if following:
            d.rounded_rectangle((p+548,p+45,p+736,p+105),30,fill=(240,242,245,255),outline=(206,210,216,255),width=2); d.text((p+642,p+75),"Following",font=B(27),fill=(40,40,46,255),anchor="mm")
        else:
            d.rounded_rectangle((p+566,p+45,p+736,p+105),30,fill=TEAL+(255,)); d.text((p+651,p+75),"Follow",font=B(28),fill=(255,255,255,255),anchor="mm")
    return sprite(760,150,44,dr,34,140,20,80)
BUB=[bubble(False),bubble(True)]
def cursor():
    im=Image.new("RGBA",(90,110),(0,0,0,0)); s=Image.new("L",im.size,0); pts=[(12,8),(12,78),(30,62),(43,92),(56,86),(43,57),(68,57)]
    ImageDraw.Draw(s).polygon([(x+4,y+8) for x,y in pts],fill=120); im.putalpha(s.filter(ImageFilter.GaussianBlur(5)))
    t=Image.new("RGBA",im.size,(0,0,0,0)); ImageDraw.Draw(t).polygon(pts,fill=(255,255,255,255),outline=(0,0,0,255),width=4); return Image.alpha_composite(im,t)
CUR=cursor()
def cta_layer():
    im=Image.new("RGBA",(W,130),(0,0,0,0)); d=ImageDraw.Draw(im); f=B(46); parts=[("Comment ",(255,255,255)),("\"DEMO\"",(255,214,10)),(" for a free demo",(255,255,255))]
    x=(W-60-sum(d.textlength(t,font=f) for t,_ in parts))/2
    for t,c in parts: d.text((x,30),t,font=f,fill=c,stroke_width=5,stroke_fill=(0,0,0)); x+=d.textlength(t,font=f)
    return im
CTAL=cta_layer()
def outro(im,now):
    p=now-END-0.2
    if p<=0: return
    dip=1-0.05*math.sin(math.pi*min(1,max(0,(now-CLICK)/0.22))) if now>CLICK else 1
    put(im,BUB[1 if now>=CLICK+0.06 else 0],510,1335+(1-eo(p/0.6))*70,(0.86+0.14*spring(p,6.5,6))*dip,eo(p/0.3))
    c=io((now-END-0.75)/0.7); cx=840+(668-840)*c; cy=1560+(1352-1560)*c; press=0.88 if CLICK<=now<CLICK+0.14 else 1
    ca=eo((now-END-0.7)/0.25)*(1-io((now-CLICK-0.7)/0.4)); put(im,CUR,cx+22,cy+34,press,ca)
    q=now-CTA
    if q>0: put(im,CTAL,540,1500+(1-eo(q/0.5))*26,0.9+0.1*spring(q,6.5,6),eo(q/0.3))
def frame(now):
    if now>=RC[0]:
        im=recap(now)
        if now<END: caption(im,now,(255,255,255),1340)
        else: outro(im,now)
        return finish(im,now)
    a,b,ei,ct=[s for s in SC if s[0]<=now+1e-6][-1]; im,ac,gal=scene(now,a,b,ei,ct)
    caption(im,now,ac if w.lum(ac)>90 else (120,180,255),600,gal)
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
    a=np.zeros(int(SR*DUR)+SR,np.float32); G=0.45 if VO else 1.0   # effects sit under the voice
    def add(t,s): i=int(t*SR); a[i:i+len(s)]+=s[:len(a)-i]
    for sa,sb,ei,ct in SC:
        add(sa+0.2,tick(760,0.05,0.14))
        for i,c in enumerate(ct):
            if c is None: continue
            add(c+0.12,pop() if i==2 else tick(1000+150*i))
    for k,c in enumerate(RC[2]): add(c+0.1,tick(820+k*180,0.09,0.4))
    add(END+0.25,pop(0.4)); add(CLICK,tick(1500,0.035,0.5)); add(CLICK+0.05,tick(900,0.05,0.25)); add(CTA+0.1,pop(0.45)); a*=G
    if VO:
        for t,k in VOCUE:
            raw=subprocess.run(["ffmpeg","-v","error","-i",f"{VO}/{k}.wav","-af","highpass=f=70,acompressor=threshold=-20dB:ratio=2.5:makeup=3","-f","f32le","-ar",str(SR),"-ac","1","-"],capture_output=True,check=True).stdout
            add(t,np.frombuffer(raw,np.float32)*0.9)
    return a[:int(SR*DUR)]
if __name__=="__main__":
    if sys.argv[1]=="stills":
        for t in sys.argv[3:]: frame(float(t)).save(f"{sys.argv[2]}_{t}.jpg",quality=90)
    else:
        out=sys.argv[2]; wav=out+".wav"; subprocess.run(["ffmpeg","-v","error","-y","-f","f32le","-ar",str(SR),"-ac","1","-i","-",wav],input=audio().tobytes(),check=True)
        enc=subprocess.Popen(["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r",str(FPS),"-i","-","-i",wav,"-map","0:v","-map","1:a","-c:v","libx264","-preset","veryfast","-qp","0","-pix_fmt","yuv444p","-c:a","pcm_s16le",out],stdin=subprocess.PIPE)
        for i in range(int(DUR*FPS)): enc.stdin.write(frame(i/FPS).convert("RGB").tobytes())
        enc.stdin.close(); enc.wait()

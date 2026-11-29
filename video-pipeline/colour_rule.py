import sys, colorsys, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
S="/tmp/claude-0/-home-user-Vital-Growth-Visionaries/406d8539-2a61-5ed6-b0d0-ca539ffc1f09/scratchpad"
W,H=1080,1920
def F(n,s): return ImageFont.truetype(f"{S}/fonts/{n}.ttf",s)
B=lambda s:F("Montserrat-700",s); M=lambda s:F("PlexMono",s); SB=lambda s:F("Montserrat-600",s)
def hx(h): h=h.lstrip('#'); return tuple(int(h[i:i+2],16) for i in (0,2,4))
EX=[dict(k="allmech",cols=[("Gunmetal Navy","#161C22"),("Clean White","#FFFFFF"),("Safety Orange",None)],tiles=[(0,150),(1,300),(2,100),(3,300),(5,500),(6,300)]),
    dict(k="pierce",cols=[("Ice Blue","#E5F1FA"),("Deep Navy","#14233F"),("Electric Blue",None)],tiles=[(0,0),(1,300),(2,200),(5,100),(6,0),(7,0)]),
    dict(k="turf",cols=[("Soft Linen","#F4F6F1"),("Forest Black","#101512"),("Turf Green",None)],tiles=[(0,0),(1,0),(2,200),(4,300),(5,300),(7,300)])]
PCT=[60,30,10]
def accent(k):
    a=np.asarray(Image.open(f"{S}/web/clean/{k}_m0.png").convert("RGB").resize((234,468))).reshape(-1,3)/255.
    mx=a.max(1); mn=a.min(1); sat=(mx-mn)/(mx+1e-6); m=(sat>0.7)&(mx>0.55)
    q=(a[m]*255//16).astype(int); keys,c=np.unique(q,axis=0,return_counts=True); best=keys[c.argmax()]
    sel=a[m][(q==best).all(1)]; return tuple(int(v*255) for v in sel.mean(0))
def lum(c): return (c[0]*299+c[1]*587+c[2]*114)/1000
def ink(c): return (18,18,22) if lum(c)>150 else (255,255,255)
def mute(im,ac,amt):
    if amt<=0: return im
    a=np.asarray(im).astype(np.float32)/255.; r,g,b=a[...,0],a[...,1],a[...,2]; mx=a.max(2); mn=a.min(2); d=mx-mn+1e-6
    h=np.where(mx==r,((g-b)/d)%6,np.where(mx==g,(b-r)/d+2,(r-g)/d+4))/6.
    ah=colorsys.rgb_to_hsv(*[v/255 for v in ac])[0]; dh=np.abs(h-ah); dh=np.minimum(dh,1-dh)
    m=np.clip((0.07-dh)/0.03,0,1)*np.clip(((d/(mx+1e-6))-0.35)/0.2,0,1)*np.clip((mx-0.3)/0.15,0,1)*amt
    gy=(0.3*r+0.59*g+0.11*b)[...,None]; out=a*(1-m[...,None])+gy*m[...,None]
    return Image.fromarray((out*255).astype(np.uint8))
_tc={}
def tiles(e):
    if e["k"] not in _tc:
        _tc[e["k"]]=[Image.open(f"{S}/web/clean/{e['k']}_m{i}.png").convert("RGB").crop((0,y,1170,y+1723)).resize((258,380),Image.LANCZOS) for i,y in e["tiles"]]
    return _tc[e["k"]]
def rr_mask(sz,r):
    m=Image.new("L",sz,0); ImageDraw.Draw(m).rounded_rectangle((0,0,sz[0]-1,sz[1]-1),r,fill=255); return m
def bg(col):
    base=tuple(int(c*0.16)+6 for c in col); im=Image.new("RGB",(W,H),base)
    g=Image.new("L",(W,H),0); d=ImageDraw.Draw(g); d.ellipse((-260,-420,1340,860),fill=235); d.ellipse((500,1300,1500,2300),fill=90)
    g=g.filter(ImageFilter.GaussianBlur(200)); tint=tuple(int(c*0.92) for c in col) if lum(col)>60 else tuple(min(255,int(c*2.2)+30) for c in col)
    im.paste(Image.new("RGB",(W,H),tint),(0,0),g); return im
def shadow(im,box,r,blur=28,a=120,dy=14):
    s=Image.new("L",(W,H),0); ImageDraw.Draw(s).rounded_rectangle((box[0],box[1]+dy,box[2],box[3]+dy),r,fill=a); s=s.filter(ImageFilter.GaussianBlur(blur))
    im.paste(Image.new("RGB",(W,H),(0,0,0)),(0,0),s)
def card(im,y,name,col,pct,full):
    box=(120,y,960,y+(226 if full else 84)); shadow(im,box,36); d=ImageDraw.Draw(im); t=ink(col)
    d.rounded_rectangle(box,36,fill=col); hl=tuple(min(255,int(v+(255-v)*0.35)) for v in col); d.rounded_rectangle(box,36,outline=hl,width=3)
    d.text((164,y+16),name,font=B(44),fill=t); d.text((916,y+12),f"{pct}%",font=B(50),fill=t,anchor="ra")
    if full:
        sub=tuple(int(v*0.55+c*0.45) for v,c in zip(t,col)); role=["main colour","second colour","accent · buttons only"][PCT.index(pct)]
        d.text((916,y+74),role,font=M(22),fill=sub,anchor="ra")
        hexs='#%02X%02X%02X'%col; rgb=f"{col[0]} {col[1]} {col[2]}"
        for i,(a,b) in enumerate([("HEX",hexs),("RGB",rgb)]):
            d.text((164,y+112+i*42),a,font=M(24),fill=sub); d.text((250,y+112+i*42),b,font=M(24),fill=t)
        pill=tuple(int(v*0.86) for v in col) if lum(col)>60 else tuple(min(255,v+26) for v in col)
        d.rounded_rectangle((716,y+160,916,y+202),21,fill=pill); d.text((816,y+181),"VGV build",font=M(18),fill=sub,anchor="mm")
def cap(d,txt,hi=(),col=(255,255,255),y=708):
    f=B(52); w=d.textlength(txt,font=f); x=(W-w)/2
    for word in txt.split(" "):
        c=col if word.strip(",.") in hi else (255,255,255)
        d.text((x,y),word,font=f,fill=c,stroke_width=5,stroke_fill=(0,0,0)); x+=d.textlength(word+" ",font=f)
def frame(ei,n,txt,hi=(),grid=True):
    e=EX[ei]; cols=[hx(c) if c else accent(e["k"]) for _,c in e["cols"]]; ac=cols[2]
    im=bg(cols[n-1]); 
    for i in range(n): card(im,280+i*86,e["cols"][i][0],cols[i],PCT[i],i==n-1)
    if grid:
        for j,t in enumerate(tiles(e)):
            x=120+(j%3)*280; y=806+(j//3)*396; shadow(im,(x,y,x+258,y+380),26,22,110)
            im.paste(mute(t,ac,1 if n<3 else 0),(x,y),rr_mask((258,380),26))
    d=ImageDraw.Draw(im); cap(d,txt,hi,ac if lum(ac)>90 else (255,255,255)); return im
def recap(n,txt):
    im=bg((46,46,54)); d=ImageDraw.Draw(im)
    for l,x in zip(["60%","30%","10%"][:n],[560,760,905]): d.text((x,330),l,font=B(54),fill=(255,255,255),anchor="mm")
    for i,e in enumerate(EX):
        cols=[hx(c) if c else accent(e["k"]) for _,c in e["cols"]]; y=420+i*290
        for j,t in enumerate(tiles(e)[:2]):
            x=120+j*150; s=t.resize((136,200)); shadow(im,(x,y,x+136,y+200),16,14,100,8); im.paste(s,(x,y),rr_mask((136,200),16))
        x=440
        for k,wd in enumerate([240,150,70][:n]):
            shadow(im,(x,y+60,x+wd,y+140),22,14,100,8); ImageDraw.Draw(im).rounded_rectangle((x,y+60,x+wd,y+140),22,fill=cols[k],outline=(255,255,255),width=2); x+=wd+14
    d=ImageDraw.Draw(im); cap(d,txt,y=1340); return im
def end():
    im=Image.new("RGB",(W,H),(255,255,255)); d=ImageDraw.Draw(im)
    lg=Image.open(f"{S}/brand/vgv_logo.png").convert("RGBA"); r=380/lg.width; lg=lg.resize((380,int(lg.height*r))); im.paste(lg,(350,440),lg)
    d.text((540,900),"Want to see yours rebuilt?",font=B(58),fill=(18,18,22),anchor="mm")
    shadow(im,(210,1000,870,1136),68,24,60); d=ImageDraw.Draw(im)
    d.rounded_rectangle((210,1000,870,1136),68,fill=(10,142,137)); d.text((540,1068),'Comment "DEMO"',font=B(62),fill=(255,255,255),anchor="mm")
    d.text((540,1206),"and I'll build you a free website demo",font=SB(36),fill=(70,70,76),anchor="mm"); return im
BEATS=[("0.0",lambda:frame(0,1,"Your website only needs",grid=True)),("1.8",lambda:frame(0,2,"Charcoal and white. Clean.")),("4.5",lambda:frame(0,3,"Add ten percent orange,",("orange,",))),
 ("7.5",lambda:frame(1,2,"Ice blue and navy. Calm.")),("10.0",lambda:frame(1,3,"Add electric blue,",("electric","blue,"))),("13.5",lambda:frame(2,2,"Linen and black. Finished.")),("16.0",lambda:frame(2,3,"Add one green,",("green,",))),
 ("19.5",lambda:recap(2,"Sixty main, thirty second,")),("22.0",lambda:recap(3,"ten percent loud.")),("25.5",end)]
if __name__=="__main__":
    n=len(BEATS); sh=Image.new("RGB",(5*370+10,2*640+120),(26,26,30)); d=ImageDraw.Draw(sh)
    for i,(t,fn) in enumerate(BEATS):
        im=fn(); im.save(f"{S}/web/out/c{i:02d}.jpg",quality=92)
        x=10+(i%5)*370; y=46+(i//5)*700; sh.paste(im.resize((360,640),Image.LANCZOS),(x,y)); d.text((x+4,y-38),f"{i+1} · {t}s",font=B(26),fill=(255,255,255))
    sh.save(f"{S}/web/out/plan_sheet_v2.jpg",quality=93); print([accent(e["k"]) for e in EX])

import random, math
from PIL import Image, ImageDraw, ImageFont, ImageFilter
I="/usr/share/fonts/opentype/inter/"
def F(w,s): return ImageFont.truetype(I+f"Inter-{w}.otf", s)
K=3; W,H=1026*K//2,676*K//2   # 1539x1014
im=Image.new("RGB",(W,H)); px=im.load()
for y in range(H):                      # dark navy backdrop with a faint diagonal sheen
    for x in range(W):
        t=(x/W*0.6+y/H*0.4); px[x,y]=(int(27+10*math.sin(t*3.1)),int(44+14*math.sin(t*3.1)),int(72+18*math.sin(t*3.1)))
d=ImageDraw.Draw(im); s=lambda v:int(v*K/2)
d.text((s(32),s(34)),"Campaigns",font=F("SemiBold",s(54)),fill=(240,243,247))
# search + table icons
cx,cy=s(826),s(62); d.ellipse([cx-s(17),cy-s(17),cx+s(17),cy+s(17)],outline=(225,230,236),width=s(4)); d.line([cx+s(13),cy+s(13),cx+s(24),cy+s(24)],fill=(225,230,236),width=s(4))
x0,y0=s(938),s(42); d.rounded_rectangle([x0,y0,x0+s(46),y0+s(40)],radius=s(4),outline=(225,230,236),width=s(4))
for i in (1,2): d.line([x0,y0+i*s(13.3),x0+s(46),y0+i*s(13.3)],fill=(225,230,236),width=s(3))
for i in (1,2): d.line([x0+i*s(15.3),y0+s(13),x0+i*s(15.3),y0+s(40)],fill=(225,230,236),width=s(3))
# card
d.rounded_rectangle([s(32),s(150),W-s(40),H-s(36)],radius=s(10),fill=(30,39,54))
d.rounded_rectangle([s(70),s(196),s(206),s(246)],radius=s(25),fill=(45,55,72))
d.ellipse([s(84),s(207),s(112),s(235)],fill=(240,243,247)); d.ellipse([s(92),s(215),s(104),s(227)],fill=(45,55,72))
d.text((s(124),s(203)),"New",font=F("SemiBold",s(32)),fill=(240,243,247))
for i in range(3): d.ellipse([s(908),s(204)+i*s(14),s(916),s(212)+i*s(14)],fill=(225,230,236))
d.text((s(196),s(346)),"Active",font=F("Medium",s(32)),fill=(74,201,120)); d.text((s(302),s(346)),"•  Leads",font=F("Medium",s(32)),fill=(170,180,194))
# metrics
def metric(x,val,l1,l2=None):
    d.text((x,s(416)),val,font=F("SemiBold",s(48)),fill=(240,243,247)); d.text((x,s(492)),l1,font=F("Regular",s(34)),fill=(170,180,194))
    if l2: d.text((x,s(546)),l2,font=F("Regular",s(34)),fill=(170,180,194))
metric(s(70),"2","Leads (Form)"); metric(s(362),"$2,059.12","Cost per Lead","(Form)"); metric(s(668),"$4,118.24","Spent")
for x in (s(336),s(642)): d.line([x,s(408),x,s(600)],fill=(52,62,80),width=s(2))
# hand-scribble over the campaign name (brand green), like a finger redaction
random.seed(7); sc=Image.new("RGBA",(W,H),(0,0,0,0)); sd=ImageDraw.Draw(sc)
for k in range(9):
    y=s(272)+k*s(7); pts=[(s(64)+i*s(12)+random.randint(-s(5),s(5)), y+random.randint(-s(7),s(7))+s(10)*math.sin(i/6+k)) for i in range(0,42-k)]
    sd.line(pts,fill=(232,38,38,255),width=s(20),joint="curve")
im.paste(sc,(0,0),sc)
im=im.resize((1026,676),Image.LANCZOS); im.save("VGV_bad_ads_results_mock.png")
# version on transparent rounded corners for overlaying in CapCut
m=Image.new("L",im.size,0); ImageDraw.Draw(m).rounded_rectangle([0,0,1025,675],radius=10,fill=255); im.putalpha(m); im.save("VGV_bad_ads_results_mock_overlay.png")

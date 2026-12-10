"""Two new emotional takes on the "Handled" reel, for trial reels.
MODE=stress : problems arrive as phone alerts, pile up and shake (overwhelm), one swipe flips them to Handled (relief).
MODE=phone  : a lock screen fills with good news (calls, quote requests, reviews), building excitement, then Handled.
Usage: python handled_variants.py stills <out_prefix> t1 t2 ... | render <out.mkv>"""
import os, sys, math, random, subprocess, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

R = "/tmp/claude-0/-home-user-Vital-Growth-Visionaries/406d8539-2a61-5ed6-b0d0-ca539ffc1f09/scratchpad"
W, H, FPS, SR = 1080, 1920, 30, 48000
MODE = os.environ.get("MODE", "stress")
def F(n, s): return ImageFont.truetype(f"{R}/fonts/{n}.ttf", s)
B = lambda s: F("Montserrat-700", s); SB = lambda s: F("Montserrat-600", s); ARCH = lambda s: F("Archivo", s)
TEAL = (10, 142, 137); BTEAL = (24, 187, 166); LEAF = (83, 168, 83); RED = (229, 56, 59); YEL = (255, 214, 10); WHITE = (255, 255, 255); INK = (22, 22, 26)
SERVICES = ["Google Business Profile", "SEO", "Custom-coded websites", "Meta ads", "Google ads"]

def eo(t): t = min(1, max(0, t)); return 1 - (1 - t) ** 3
def io(t): t = min(1, max(0, t)); return t * t * (3 - 2 * t)
def spring(t, z=7.0, f=9.0): return 0.0 if t <= 0 else 1 - math.exp(-z * t) * math.cos(f * t)
def lerp(a, b, t): return tuple(int(x + (y - x) * t) for x, y in zip(a, b))
def rr(sz, r): m = Image.new("L", sz, 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, sz[0] - 1, sz[1] - 1), r, fill=255); return m
def put(base, lay, cx, cy, sc=1.0, al=1.0, rot=0.0):
    if al <= 0.01 or sc <= 0.01: return
    if rot: lay = lay.rotate(rot, resample=Image.BICUBIC, expand=True)
    if abs(sc - 1) > 0.003: lay = lay.resize((max(1, int(lay.width * sc)), max(1, int(lay.height * sc))), Image.BICUBIC)
    if al < 0.995: lay = lay.copy(); lay.putalpha(lay.getchannel("A").point(lambda v: int(v * al)))
    base.alpha_composite(lay, (int(cx - lay.width / 2), int(cy - lay.height / 2)))
def shadowed(lay, r=30, blur=26, a=140, dy=16, pad=60):
    out = Image.new("RGBA", (lay.width + 2 * pad, lay.height + 2 * pad), (0, 0, 0, 0)); m = Image.new("L", out.size, 0)
    ImageDraw.Draw(m).rounded_rectangle((pad + 8, pad + dy, pad + lay.width - 8, pad + lay.height + dy), r, fill=a); out.putalpha(m.filter(ImageFilter.GaussianBlur(blur)))
    out.alpha_composite(lay, (pad, pad)); return out

# ---------- neon hook (standing hook style) ----------
def neon_text(text, size, col, glow=True, stroke=6, maxw=900):
    f = ARCH(size); d = ImageDraw.Draw(Image.new("RGBA", (1, 1)))
    while d.textlength(text, font=f) > maxw: size -= 2; f = ARCH(size)
    l, t_, r, b = d.textbbox((0, 0), text, font=f, stroke_width=stroke); pad = 60 if glow else 10
    im = Image.new("RGBA", (r - l + 2 * pad, b - t_ + 2 * pad), (0, 0, 0, 0))
    if glow:
        g = Image.new("RGBA", im.size, (0, 0, 0, 0)); ImageDraw.Draw(g).text((pad - l, pad - t_), text, font=f, fill=col + (255,))
        a = np.asarray(g.filter(ImageFilter.GaussianBlur(22))).copy(); a[..., 3] = np.clip(a[..., 3] * 1.3, 0, 255); im.alpha_composite(Image.fromarray(a)); im.alpha_composite(g.filter(ImageFilter.GaussianBlur(7)))
    face = tuple(min(255, int(c * 0.8 + 255 * 0.2)) for c in col) if glow else col
    ImageDraw.Draw(im).text((pad - l, pad - t_), text, font=f, fill=face + (255,), stroke_width=stroke, stroke_fill=(10, 14, 12, 255)); return im
def neon_block(kick, main, sub, col):
    a = neon_text(kick, 44, WHITE, False, 5); b = neon_text(main, 104, col, True, 6); c = neon_text(sub, 50, WHITE, False, 6)
    im = Image.new("RGBA", (W, a.height + b.height + c.height), (0, 0, 0, 0))
    im.alpha_composite(b, ((W - b.width) // 2, a.height - 70)); im.alpha_composite(a, ((W - a.width) // 2, 0)); im.alpha_composite(c, ((W - c.width) // 2, a.height + b.height - 140)); return im.crop(im.getbbox())

# ---------- shared pieces ----------
def glyph(d, kind, cx, cy, s, col):
    if kind == "pin": d.ellipse((cx - s * 0.32, cy - s * 0.42, cx + s * 0.32, cy + s * 0.2), fill=col); d.polygon([(cx - s * 0.26, cy), (cx + s * 0.26, cy), (cx, cy + s * 0.45)], fill=col); d.ellipse((cx - s * 0.12, cy - s * 0.22, cx + s * 0.12, cy + 0.02 * s), fill=(0, 0, 0, 0) if False else (255, 255, 255, 255) if col != WHITE else INK)
    elif kind == "search": d.ellipse((cx - s * 0.3, cy - s * 0.32, cx + s * 0.18, cy + s * 0.16), outline=col, width=max(3, int(s * 0.09))); d.line((cx + s * 0.1, cy + s * 0.1, cx + s * 0.34, cy + s * 0.34), fill=col, width=max(4, int(s * 0.11)))
    elif kind == "web": d.rounded_rectangle((cx - s * 0.36, cy - s * 0.28, cx + s * 0.36, cy + s * 0.28), 5, outline=col, width=max(3, int(s * 0.08))); d.line((cx - s * 0.36, cy - s * 0.1, cx + s * 0.36, cy - s * 0.1), fill=col, width=max(3, int(s * 0.07)))
    elif kind == "ads": d.polygon([(cx - s * 0.34, cy - s * 0.12), (cx + s * 0.2, cy - s * 0.34), (cx + s * 0.2, cy + s * 0.34), (cx - s * 0.34, cy + s * 0.12)], fill=col)
    elif kind == "phone": d.rounded_rectangle((cx - s * 0.2, cy - s * 0.34, cx + s * 0.2, cy + s * 0.34), 6, outline=col, width=max(3, int(s * 0.08)))
    elif kind == "star":
        pts = [(cx + s * 0.36 * math.cos(math.radians(-90 + k * 36)) * (1 if k % 2 == 0 else 0.45), cy + s * 0.36 * math.sin(math.radians(-90 + k * 36)) * (1 if k % 2 == 0 else 0.45)) for k in range(10)]; d.polygon(pts, fill=col)
    elif kind == "check": d.line([(cx - s * 0.26, cy + s * 0.02), (cx - s * 0.06, cy + s * 0.22), (cx + s * 0.3, cy - s * 0.22)], fill=col, width=max(5, int(s * 0.13)), joint="curve")
    elif kind == "chat": d.rounded_rectangle((cx - s * 0.34, cy - s * 0.26, cx + s * 0.34, cy + s * 0.16), 10, fill=col); d.polygon([(cx - s * 0.1, cy + s * 0.14), (cx - s * 0.24, cy + s * 0.34), (cx + s * 0.06, cy + s * 0.14)], fill=col)
def notif(title, sub, kind, icol, w=920, handled=False, scale=1.0, app=None):
    s = scale; h = int(150 * s); im = Image.new("RGBA", (int(w * s), h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    bg = (14, 120, 104, 250) if handled else (246, 246, 248, 245); d.rounded_rectangle((0, 0, im.width - 1, h - 1), int(34 * s), fill=bg)
    ic = int(84 * s); x0 = int(28 * s); y0 = (h - ic) // 2; d.rounded_rectangle((x0, y0, x0 + ic, y0 + ic), int(20 * s), fill=(LEAF if handled else icol) + (255,))
    glyph(d, "check" if handled else kind, x0 + ic / 2, y0 + ic / 2, ic, WHITE)
    tx = x0 + ic + int(26 * s); ink = WHITE if handled else INK; subc = (205, 240, 230) if handled else (110, 112, 120)
    d.text((tx, int(28 * s)), (app or "").upper(), font=SB(int(20 * s)), fill=subc); d.text((im.width - int(30 * s), int(28 * s)), "now", font=SB(int(20 * s)), fill=subc, anchor="ra")
    d.text((tx, int(56 * s)), title, font=B(int(36 * s)), fill=ink); d.text((tx, int(102 * s)), sub, font=SB(int(25 * s)), fill=subc)
    return shadowed(im, int(34 * s), int(22 * s), 120, int(12 * s), int(50 * s))
def pills(base, lit, y=1490, dark=True, glow=None):
    d = ImageDraw.Draw(base); f = SB(30); rows = [SERVICES[:3], SERVICES[3:]]
    for r, row in enumerate(rows):
        ws = [d.textlength(t, font=f) + 46 for t in row]; x = (W - sum(ws) - 14 * (len(row) - 1)) / 2; yy = y + r * 66
        for t, w in zip(row, ws):
            on = t in lit; d.rounded_rectangle((x, yy, x + w, yy + 54), 27, fill=(LEAF + (255,)) if on else None, outline=None if on else ((255, 255, 255, 70) if dark else (0, 0, 0, 60)), width=2)
            d.text((x + w / 2, yy + 27), t, font=f, fill=(INK if on else ((220, 230, 228) if dark else (60, 64, 70))), anchor="mm"); x += w + 14
_logo = None
def logo(w):
    global _logo
    if _logo is None:
        arr = np.asarray(Image.open(f"{R}/brand/vgv_logo.png").convert("RGBA")).astype(np.float32); mn = arr[..., :3].min(2)
        arr[..., 3] = np.clip((248 - mn) / 30, 0, 1) * 255 * (arr[..., 3] / 255)   # knock out the white background
        _logo = Image.fromarray(arr.astype(np.uint8)); _logo = _logo.crop(_logo.getbbox())
    return _logo.resize((w, int(_logo.height * w / _logo.width)), Image.LANCZOS)
def offer(base, t0, now, top=1080):
    d = ImageDraw.Draw(base); p1 = eo((now - t0) / 0.5); p2 = eo((now - t0 - 0.35) / 0.5); p3 = spring(now - t0 - 0.8)
    if p1 > 0: d.text((540, top + (1 - p1) * 20), "THE OFFER", font=B(28), fill=(LEAF[0], LEAF[1], LEAF[2], int(255 * p1)), anchor="mm")
    if p2 > 0:
        lay = Image.new("RGBA", (W, 200), (0, 0, 0, 0)); ld = ImageDraw.Draw(lay)
        ld.text((540, 50), "We build your website first.", font=ARCH(52), fill=WHITE, anchor="mm"); ld.text((540, 125), "You only pay if you love it.", font=SB(36), fill=(220, 232, 228), anchor="mm")
        put(base, lay, 540, top + 120 + (1 - p2) * 24, 1, p2)
    if now > t0 + 0.8:
        b = Image.new("RGBA", (380, 92), (0, 0, 0, 0)); bd = ImageDraw.Draw(b); bd.rounded_rectangle((0, 0, 379, 91), 46, fill=WHITE); bd.text((190, 46), 'DM "HANDLED"', font=B(38), fill=INK, anchor="mm")
        put(base, b, 540, top + 330, 0.7 + 0.3 * p3, min(1, (now - t0 - 0.8) / 0.2))

# ---------- MODE stress: overwhelm then relief ----------
ALERTS = [("Not showing up on Google Maps", "Customers can't find you", "pin", "Google Business Profile"),
          ("Stuck on page 2 of Google", "Nobody scrolls that far", "search", "SEO"),
          ("Website looks like a template", "Visitors leave in seconds", "web", "Custom-coded websites"),
          ("Meta ads burning cash", "Clicks, but no leads", "ads", "Meta ads"),
          ("Google ads, no calls", "The phone isn't ringing", "phone", "Google ads"),
          ("Missed calls again", "Leads going to competitors", "phone", "Phone"),
          ("Agency hasn't replied", "Still waiting on that report", "chat", "Messages"),
          ("Leads going cold", "Nobody followed up", "chat", "Messages")]
HANDLED = [("Google Maps: handled", "Your listing, fixed and active"), ("SEO: handled", "Working you up to page 1"),
           ("Website: handled", "Custom-built to turn visits into calls"), ("Meta ads: handled", "Tuned for leads, not clicks"),
           ("Google ads: handled", "Tracked so the calls come through"), ("Missed calls: handled", "Every missed call gets a text back"),
           ("Your agency: handled", "One team, and they answer"), ("Follow-up: handled", "Every lead gets followed up")]
DROP = [0.7, 1.9, 2.9, 3.7, 4.3, 4.8, 5.2, 5.5]; SWIPE = 6.7; FLIP0 = 7.2; FSTEP = 0.32; HANDLED_T = FLIP0 + FSTEP * 8 + 0.3; LOGO_T = HANDLED_T + 1.6; OFFER_T = LOGO_T + 1.1; END_S = OFFER_T + 3.6
_cache = {}
def C(key, fn):
    if key not in _cache: _cache[key] = fn()
    return _cache[key]
def bg_stress(now):
    rel = io((now - SWIPE - 0.2) / 1.6); stress = min(1, max(0, (now - 0.5) / 5.5)) * (1 - rel)
    base = lerp(lerp((24, 26, 31), (34, 14, 16), stress), (8, 52, 45), rel)
    im = Image.new("RGBA", (W, H), base + (255,)); g = Image.new("L", (W, H), 0); ImageDraw.Draw(g).ellipse((-200, 300, 1280, 1700), fill=110)
    glow = lerp(lerp((60, 64, 72), (150, 30, 34), stress), (16, 110, 92), rel)
    im.alpha_composite(Image.merge("RGBA", tuple(Image.new("L", (W, H), c) for c in glow) + (g.filter(ImageFilter.GaussianBlur(220)),))); return im
def frame_stress(now):
    im = bg_stress(now).copy()
    if now < 3.2:
        nb = C("hook", lambda: neon_block("SERVICE BUSINESS OWNERS:", "SOUND FAMILIAR?", "every single day", RED)); put(im, nb, 540, 320, 1, min(1, now / 0.25) * (1 - io((now - 2.7) / 0.5)))
    else:
        d = ImageDraw.Draw(im); a = io((now - 3.0) / 0.5) * (1 - io((now - LOGO_T + 0.4) / 0.4)); d.text((540, 300), "SOUND FAMILIAR?" if now < SWIPE else "NOW IT'S HANDLED", font=B(34), fill=(235, 235, 240, int(220 * a)), anchor="mm")
    n = sum(1 for t in DROP if now >= t); stress = min(1, max(0, (now - 3.5) / 3.0)) * (1 - io((now - SWIPE) / 0.3))
    rnd = random.Random(int(now * FPS)); sx = rnd.uniform(-1, 1) * 14 * stress; sy = rnd.uniform(-1, 1) * 10 * stress
    gather = io((now - (HANDLED_T - 0.15)) / 0.5)
    for i in range(n):
        k = n - 1 - i                                  # position in the stack, newest on top
        t0 = DROP[i]; p = spring(now - t0, 8, 10); y = 590 + k * 112 + (1 - p) * -260
        flipped = now >= FLIP0 + FSTEP * i; fp = (now - FLIP0 - FSTEP * i) / 0.22
        title, sub, kind, app = ALERTS[i]
        if flipped and fp >= 0.5: card = C(("h", i), lambda: notif(HANDLED[i][0], HANDLED[i][1], "check", LEAF, handled=True, app="Vital Growth Visionaries"))
        else: card = C(("a", i), lambda: notif(title, sub, kind, RED, app=app))
        squash = abs(math.cos(math.pi * min(1, max(0, fp)))) if 0 <= fp <= 1 else 1
        if squash < 0.999: card = card.resize((card.width, max(2, int(card.height * max(0.04, squash)))), Image.BICUBIC)
        yy = y + sy * (1 + k * 0.15); xx = 540 + sx * (1 - k * 0.05)
        if gather > 0: yy = yy + (1000 - yy) * gather; xx = 540
        put(im, card, xx, yy, 1 - 0.5 * gather, (1 - gather) * min(1, (now - t0) / 0.12))
    if SWIPE - 0.9 < now < FLIP0 + 0.5:   # the "clear all" press
        a = io((now - SWIPE + 0.9) / 0.3) * (1 - io((now - FLIP0) / 0.4)); press = 0.9 if SWIPE <= now < SWIPE + 0.15 else 1.0
        b = C("btn", lambda: shadowed(_btn("Hand it all off"), 45, 18, 120, 10, 40)); put(im, b, 540, 1640, press, a)
    if HANDLED_T + 0.3 < now < LOGO_T + 0.3:
        p = spring(now - HANDLED_T - 0.35, 7, 9); a = min(1, max(0, (now - HANDLED_T - 0.35) / 0.15)) * (1 - io((now - LOGO_T + 0.1) / 0.4))
        put(im, C("hw", lambda: neon_text("Handled.", 150, WHITE, False, 0)), 540, 1000, 0.6 + 0.4 * max(0, p), a)
    if now >= LOGO_T - 0.1:
        p = spring(now - LOGO_T, 7, 9); put(im, C("logo", lambda: logo(520)), 540, 760, 0.7 + 0.3 * p, min(1, (now - LOGO_T + 0.1) / 0.3))
        offer(im, OFFER_T, now, 1110)
    lit = SERVICES if now >= LOGO_T else [ALERTS[i][3] for i in range(8) if now >= FLIP0 + FSTEP * i + 0.1 and ALERTS[i][3] in SERVICES]
    if now < LOGO_T: pills(im, lit, 1470 if now < SWIPE - 0.9 else 1470, True)
    return im
def _btn(t):
    im = Image.new("RGBA", (520, 96), (0, 0, 0, 0)); d = ImageDraw.Draw(im); d.rounded_rectangle((0, 0, 519, 95), 48, fill=LEAF + (255,)); d.text((260, 48), t, font=B(38), fill=INK, anchor="mm"); return im

# ---------- MODE phone: excitement ----------
GOOD = [("New call from Maps", "Someone tapped 'Call' on your listing", "pin", (52, 168, 83), "Google Business Profile", "Google Maps"),
        ("You're on page 1", "for 'near me' searches", "search", (66, 133, 244), "SEO", "Google Search"),
        ("New quote request", "From your website", "web", TEAL, "Custom-coded websites", "Website"),
        ("New lead from your ad", "Wants a quote this week", "ads", (24, 119, 242), "Meta ads", "Meta"),
        ("Incoming call", "From your Google ad", "phone", (234, 67, 53), "Google ads", "Google Ads"),
        ("New 5-star review", "\"Showed up on time, did it right\"", "star", (251, 188, 5), None, "Google"),
        ("Job booked", "Thursday, 9:00 AM", "check", LEAF, None, "Calendar"),
        ("New quote request", "From your website", "web", TEAL, None, "Website"),
        ("Incoming call", "From your Maps listing", "phone", (52, 168, 83), None, "Phone")]
ARR = [1.1, 2.4, 3.5, 4.4, 5.1, 5.7, 6.2, 6.6, 6.95]; PH_T = 7.9; PLOGO_T = PH_T + 1.7; POFFER_T = PLOGO_T + 1.1; END_P = POFFER_T + 3.6
def phone_shell():
    w, h = 700, 1280; im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im); d.rounded_rectangle((0, 0, w - 1, h - 1), 96, fill=(12, 12, 14, 255))
    scr = Image.new("RGBA", (w - 36, h - 36)); a = np.linspace(0, 1, scr.height)[:, None]
    top = np.array([16, 98, 92]); bot = np.array([10, 30, 52]); g = (top * (1 - a) + bot * a); arr = np.repeat(g[:, None, :], scr.width, 1).astype(np.uint8)
    scr = Image.fromarray(arr).convert("RGBA"); sd = ImageDraw.Draw(scr); sd.rounded_rectangle((scr.width / 2 - 90, 22, scr.width / 2 + 90, 66), 22, fill=(0, 0, 0, 255))
    sd.text((scr.width / 2, 170), "7:02", font=ARCH(150), fill=(255, 255, 255, 235), anchor="mm"); sd.text((scr.width / 2, 268), "Tuesday, March 3", font=SB(30), fill=(220, 236, 232), anchor="mm")
    im.paste(scr, (18, 18), rr(scr.size, 80)); return shadowed(im, 96, 40, 170, 24, 90)
def bg_phone(now):
    heat = min(1, max(0, (now - 1.0) / 6.0)) * (1 - 0.85 * io((now - PLOGO_T + 0.4) / 0.7)); im = Image.new("RGBA", (W, H), lerp((12, 20, 34), (14, 36, 44), heat) + (255,))
    g = Image.new("L", (W, H), 0); ImageDraw.Draw(g).ellipse((40, 520, 1040, 1700), fill=int(90 + 110 * heat)); glow = lerp((30, 80, 90), (40, 190, 150), heat)
    im.alpha_composite(Image.merge("RGBA", tuple(Image.new("L", (W, H), c) for c in glow) + (g.filter(ImageFilter.GaussianBlur(200)),))); return im
def frame_phone(now):
    im = bg_phone(now).copy()
    if now < 3.0:
        nb = C("phook", lambda: neon_block("SERVICE BUSINESS OWNERS:", "THIS IS HANDLED", "what your phone should look like", (46, 232, 106))); put(im, nb, 540, 300, 1, min(1, now / 0.25) * (1 - io((now - 2.6) / 0.4)))
    else:
        d = ImageDraw.Draw(im); a = io((now - 2.9) / 0.4) * (1 - io((now - PH_T + 0.3) / 0.3)); d.text((540, 300), "WHAT HANDLED LOOKS LIKE", font=B(34), fill=(235, 240, 238, int(220 * a)), anchor="mm")
    out = io((now - PLOGO_T + 0.5) / 0.6); ph = C("shell", phone_shell)
    lift = io((now - PH_T + 0.1) / 0.4); pcx, pcy = 540, 1000 + 80 * lift; psc = 0.92 - 0.10 * lift - 0.3 * out; pal = 1 - out
    lay = ph.copy(); n = sum(1 for t in ARR if now >= t)
    for i in range(n):                                    # newest on top of the stack, older ones pushed down
        k = n - 1 - i; title, sub, kind, col, svc, app = GOOD[i]; p = spring(now - ARR[i], 8, 10)
        card = C(("g", i), lambda: notif(title, sub, kind, col, w=600, scale=1.0, app=app)); y = 520 + k * 150 + (1 - p) * -120
        if y < 1300: put(lay, card, lay.width / 2, y, 0.86 + 0.14 * p, min(1, (now - ARR[i]) / 0.12))
    if now > PH_T - 0.2:   # the screen lights up
        a = io((now - PH_T) / 0.4) * (1 - out); gl = Image.new("RGBA", lay.size, (0, 0, 0, 0)); ImageDraw.Draw(gl).rounded_rectangle((60, 60, lay.width - 60, lay.height - 60), 96, outline=(120, 255, 200, int(200 * a)), width=10)
        lay.alpha_composite(gl.filter(ImageFilter.GaussianBlur(14)))
    put(im, lay, pcx, pcy, psc, pal)
    if PH_T - 0.1 < now < PLOGO_T + 0.2:
        p = spring(now - PH_T, 7, 9); a = min(1, (now - PH_T) / 0.15) * (1 - io((now - PLOGO_T + 0.2) / 0.4))
        put(im, C("hw", lambda: neon_text("Handled.", 150, WHITE, False, 0)), 540, 380, 0.6 + 0.4 * p, a)
    if now >= PLOGO_T - 0.1:
        p = spring(now - PLOGO_T, 7, 9); put(im, C("logo", lambda: logo(520)), 540, 760, 0.7 + 0.3 * p, min(1, (now - PLOGO_T + 0.1) / 0.3)); offer(im, POFFER_T, now, 1110)
    lit = SERVICES if now >= PLOGO_T else [GOOD[i][4] for i in range(len(GOOD)) if now >= ARR[i] + 0.1 and GOOD[i][4]]
    if now < PLOGO_T: pills(im, lit, 1700, True)
    return im

# ---------- sound ----------
def tone(f, d, g, decay=8.0, harm=()):
    t = np.arange(int(SR * d)) / SR; s = np.sin(2 * np.pi * f * t)
    for k, a in harm: s += a * np.sin(2 * np.pi * f * k * t)
    return g * s * np.exp(-t * decay)
def buzz(g=0.5):     # phone vibrate: two short rough pulses
    t = np.arange(int(SR * 0.42)) / SR; env = ((t % 0.21) < 0.13).astype(float) * np.minimum(1, (t % 0.21) * 60)
    return g * env * (np.sign(np.sin(2 * np.pi * 165 * t)) * 0.5 + np.sin(2 * np.pi * 330 * t) * 0.5) * 0.6
def pop(f=520, g=0.5):
    t = np.arange(int(SR * 0.2)) / SR; fr = f * 0.5 + f * np.exp(-t * 25); return g * np.sin(2 * np.pi * np.cumsum(fr) / SR) * np.exp(-t * 18)
def chime(f, g=0.45):
    a = tone(f, 0.9, g, 5.0, ((2, 0.35), (3, 0.12))); b = np.pad(tone(f * 1.5, 0.7, g * 0.6, 6.0), (int(SR * 0.08), 0)); b = np.pad(b, (0, max(0, len(a) - len(b))))[: len(a)]
    return a + b
def whoosh(d=0.5, g=0.35):
    n = int(SR * d); x = np.random.default_rng(2).normal(0, 1, n); t = np.arange(n) / SR; out = np.zeros(n); y = 0
    for i in range(n): a = 0.02 + 0.3 * (i / n); y = y + a * (x[i] - y); out[i] = y
    return g * out * np.sin(np.pi * t / d) * 2
def boom(g=0.7): t = np.arange(int(SR * 0.9)) / SR; return g * np.sin(2 * np.pi * (48 + 40 * np.exp(-t * 9)) * t) * np.exp(-t * 4.5)
def audio():
    dur = END_S if MODE == "stress" else END_P; a = np.zeros(int(SR * (dur + 1)))
    def add(t, s): i = int(t * SR); a[i:i + len(s)] += s[: len(a) - i]
    if MODE == "stress":
        for i, t in enumerate(DROP): add(t, buzz(0.32 + 0.04 * i))
        add(SWIPE - 0.1, whoosh(0.5, 0.4));
        for i in range(8): add(FLIP0 + FSTEP * i + 0.08, pop(420 * 2 ** (i / 12 * 2), 0.42))
        add(HANDLED_T + 0.35, chime(660, 0.5)); add(LOGO_T, boom(0.55)); add(OFFER_T + 0.8, pop(700, 0.4))
    else:
        notes = [523, 587, 659, 698, 784, 880, 988, 1047, 1175]
        for i, t in enumerate(ARR): add(t, chime(notes[i], 0.34 + 0.02 * i))
        add(PH_T, chime(1319, 0.5)); add(PLOGO_T, boom(0.5)); add(POFFER_T + 0.8, pop(700, 0.4))
    a = a[: int(SR * dur)]; pk = np.abs(a).max(); return (a / pk * 0.7 if pk > 0 else a).astype(np.float32)
def frame(now): return frame_stress(now) if MODE == "stress" else frame_phone(now)
if __name__ == "__main__":
    if sys.argv[1] == "stills":
        for t in sys.argv[3:]: frame(float(t)).convert("RGB").save(f"{sys.argv[2]}_{t}.jpg", quality=90)
    else:
        out = sys.argv[2]; wav = out + ".wav"; dur = END_S if MODE == "stress" else END_P
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-", wav], input=audio().tobytes(), check=True)
        enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-i", wav, "-map", "0:v", "-map", "1:a", "-c:v", "libx264", "-preset", "veryfast", "-qp", "0", "-pix_fmt", "yuv444p", "-c:a", "pcm_s16le", out], stdin=subprocess.PIPE)
        for i in range(int(dur * FPS)): enc.stdin.write(frame(i / FPS).convert("RGB").tobytes())
        enc.stdin.close(); enc.wait()

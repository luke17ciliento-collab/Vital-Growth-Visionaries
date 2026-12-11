"""Handled reel, two emotional versions, built to look and sound real rather than generated.
MODE=stress : alerts buzz in over a blurred real room, the phone shakes on each buzz, then a tap hands it all off.
MODE=phone  : a real-looking lock screen (client job photo as wallpaper) fills with good news.
Usage: python handled_v2.py stills <prefix> t... | render <out.mkv>"""
import os, sys, math, random, subprocess, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

R = "/tmp/claude-0/-home-user-Vital-Growth-Visionaries/406d8539-2a61-5ed6-b0d0-ca539ffc1f09/scratchpad"
W, H, FPS, SR = 1080, 1920, 30, 48000
MODE = os.environ.get("MODE", "stress"); SUB = int(os.environ.get("SUB", "3"))
INTER = "/usr/share/fonts/opentype/inter"
_f = {}
def font(path, size, axes=None):
    k = (path, size, tuple(axes or ()))
    if k not in _f:
        f = ImageFont.truetype(path, size)
        if axes: f.set_variation_by_axes(list(axes))
        _f[k] = f
    return _f[k]
I = lambda w, s: font(f"{INTER}/Inter-{w}.otf", s); ID = lambda w, s: font(f"{INTER}/InterDisplay-{w}.otf", s)
BRICO = lambda s, w=780: font(f"{R}/fonts2/Bricolage.ttf", s, [w]); ARCHW = lambda s: font(f"{R}/fonts2/ArchivoW.ttf", s, [900, 125])
SYM = lambda s: font(f"{R}/fonts2/Symbols.ttf", s, [1, 0, 48, 500])
ICON = {"place": "", "search": "", "web": "", "campaign": "", "call": "", "star": "", "check": "",
        "event": "", "quote": "", "chat": "", "missed": ""}
LEAF = (83, 168, 83); TEAL = (10, 142, 137); WHITE = (255, 255, 255); INK = (20, 20, 22)
SERVICES = ["Google Business Profile", "SEO", "Custom-coded websites", "Meta ads", "Google ads"]

def ease(t): t = min(1, max(0, t)); return 1 - (1 - t) ** 3                 # fast out, no overshoot
def ease_io(t): t = min(1, max(0, t)); return t * t * (3 - 2 * t)
def settle(t, d=0.45):            # iOS-style: quick ease-out with at most ~2% overshoot
    if t <= 0: return 0.0
    x = min(1, t / d); return 1 - (1 - x) ** 3 + 0.02 * math.sin(math.pi * x) * (1 - x)
def noise1(t, seed):              # smooth value noise for handheld drift
    r = random.Random(seed); pts = [r.uniform(-1, 1) for _ in range(64)]; i = int(t * 0.9) % 63; f = t * 0.9 - int(t * 0.9); f = f * f * (3 - 2 * f)
    return pts[i] * (1 - f) + pts[i + 1] * f
def squircle(sz, n=5.0):
    w, h = sz; m = Image.new("L", (w * 2, h * 2), 0); pts = []
    for k in range(360):
        a = math.radians(k); c, s = math.cos(a), math.sin(a)
        pts.append((w + w * abs(c) ** (2 / n) * math.copysign(1, c), h + h * abs(s) ** (2 / n) * math.copysign(1, s)))
    ImageDraw.Draw(m).polygon(pts, fill=255); return m.resize(sz, Image.LANCZOS)
def rr(sz, r): m = Image.new("L", (sz[0] * 2, sz[1] * 2), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, sz[0] * 2 - 1, sz[1] * 2 - 1), r * 2, fill=255); return m.resize(sz, Image.LANCZOS)
def cover(im, w, h, fx=0.5, fy=0.5):
    s = max(w / im.width, h / im.height); im = im.resize((math.ceil(im.width * s), math.ceil(im.height * s)), Image.LANCZOS)
    x = int((im.width - w) * fx); y = int((im.height - h) * fy); return im.crop((x, y, x + w, y + h))

# ---------- the neon hook (standing hook style: Archivo Black at 125% width) ----------
def neon_text(text, size, col, glow=True, stroke=6, maxw=900, fnt=None):
    fnt = fnt or ARCHW; f = fnt(size); d = ImageDraw.Draw(Image.new("RGBA", (1, 1)))
    while d.textlength(text, font=f) > maxw: size -= 2; f = fnt(size)
    l, t_, r, b = d.textbbox((0, 0), text, font=f, stroke_width=stroke); pad = 60 if glow else 10
    im = Image.new("RGBA", (r - l + 2 * pad, b - t_ + 2 * pad), (0, 0, 0, 0))
    if glow:
        g = Image.new("RGBA", im.size, (0, 0, 0, 0)); ImageDraw.Draw(g).text((pad - l, pad - t_), text, font=f, fill=col + (255,))
        a = np.asarray(g.filter(ImageFilter.GaussianBlur(20))).copy(); a[..., 3] = np.clip(a[..., 3] * 1.1, 0, 255); im.alpha_composite(Image.fromarray(a))
    face = tuple(min(255, int(c * 0.85 + 255 * 0.15)) for c in col) if glow else col
    ImageDraw.Draw(im).text((pad - l, pad - t_), text, font=f, fill=face + (255,), stroke_width=stroke, stroke_fill=(10, 12, 12, 255)); return im
def neon_block(kick, main, sub, col):
    a = neon_text(kick, 40, WHITE, False, 5); b = neon_text(main, 96, col, True, 6); c = neon_text(sub, 46, WHITE, False, 5)
    im = Image.new("RGBA", (W, a.height + b.height + c.height), (0, 0, 0, 0))
    im.alpha_composite(b, ((W - b.width) // 2, a.height - 70)); im.alpha_composite(a, ((W - a.width) // 2, 0)); im.alpha_composite(c, ((W - c.width) // 2, a.height + b.height - 140)); return im.crop(im.getbbox())

# ---------- frosted notification ----------
CARD_W, CARD_H = 940, 128
def card_face(title, body, icon, icol, handled=False):
    """Text and icon layer only (transparent); the glass is drawn per frame from what's behind it."""
    im = Image.new("RGBA", (CARD_W, CARD_H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    ic = 76; x0, y0 = 24, (CARD_H - ic) // 2; sq = Image.new("RGBA", (ic, ic), (LEAF if handled else icol) + (255,)); im.paste(sq, (x0, y0), squircle((ic, ic)))
    d.text((x0 + ic / 2, y0 + ic / 2 + 1), ICON["check" if handled else icon], font=SYM(50), fill=WHITE, anchor="mm")
    tx = x0 + ic + 22; ink = (16, 18, 18); sub = (60, 64, 66)
    d.text((tx, 26), title, font=I("SemiBold", 31), fill=ink); d.text((CARD_W - 26, 28), "now", font=I("Regular", 24), fill=(90, 94, 98), anchor="ra")
    d.text((tx, 68), body, font=I("Regular", 28), fill=sub); return im
def glass(base, blurred, face, cx, cy, sc=1.0, al=1.0, tint=(250, 250, 252), tint_a=0.58, green=0.0):
    if al <= 0.01: return
    w, h = int(CARD_W * sc), int(CARD_H * sc); x0, y0 = int(cx - w / 2), int(cy - h / 2)
    box = (max(0, x0), max(0, y0), min(W, x0 + w), min(H, y0 + h))
    if box[2] <= box[0] or box[3] <= box[1]: return
    under = np.asarray(blurred.crop(box)).astype(np.float32)[..., :3]
    t = np.array(tint, np.float32); gfill = np.array((206, 236, 214), np.float32)
    if green > 0:   # handled: a green fill sweeps in from the left
        xs = np.arange(box[2] - box[0])[None, :, None] + (box[0] - x0); m = np.clip((green * (w + 80) - xs) / 80, 0, 1); t = t * (1 - m) + gfill * m
    pane = under * (1 - tint_a) + t * tint_a
    pane = Image.fromarray(np.clip(pane, 0, 255).astype(np.uint8)).convert("RGBA")
    full = Image.new("RGBA", (w, h), (0, 0, 0, 0)); full.paste(pane, (box[0] - x0, box[1] - y0))
    f2 = face if sc == 1 else face.resize((w, h), Image.LANCZOS); full.alpha_composite(f2)
    m = rr((w, h), int(30 * sc)); ImageDraw.Draw(full).rounded_rectangle((0, 0, w - 1, h - 1), int(30 * sc), outline=(255, 255, 255, 90), width=2)
    sh = Image.new("RGBA", (w + 80, h + 80), (0, 0, 0, 0)); ImageDraw.Draw(sh).rounded_rectangle((40, 52, w + 40, h + 52), int(30 * sc), fill=(0, 0, 0, int(70 * al)))
    base.alpha_composite(sh.filter(ImageFilter.GaussianBlur(16)), (x0 - 40, y0 - 40))
    full.putalpha(Image.fromarray((np.asarray(m).astype(np.float32) * al).astype(np.uint8))); base.alpha_composite(full, (x0, y0))

def pills(base, lit, y):
    d = ImageDraw.Draw(base); f = I("Medium", 27); rows = [SERVICES[:3], SERVICES[3:]]
    for r, row in enumerate(rows):
        ws = [d.textlength(t, font=f) + 42 for t in row]; x = (W - sum(ws) - 12 * (len(row) - 1)) / 2; yy = y + r * 62
        for t, w in zip(row, ws):
            on = t in lit; d.rounded_rectangle((x, yy, x + w, yy + 50), 25, fill=(LEAF + (255,)) if on else (0, 0, 0, 70), outline=None if on else (255, 255, 255, 90), width=2)
            d.text((x + w / 2, yy + 25), t, font=f, fill=INK if on else (235, 238, 236), anchor="mm"); x += w + 12
_logo = None
def logo(w):
    global _logo
    if _logo is None:
        a = np.asarray(Image.open(f"{R}/brand/vgv_logo.png").convert("RGBA")).astype(np.float32); mn = a[..., :3].min(2); a[..., 3] = np.clip((248 - mn) / 30, 0, 1) * a[..., 3]
        _logo = Image.fromarray(a.astype(np.uint8)); _logo = _logo.crop(_logo.getbbox())
    return _logo.resize((w, int(_logo.height * w / _logo.width)), Image.LANCZOS)
def end_card(base, t0, now):
    """Logo, then the offer. Brand dark green, matching the original reel."""
    a = ease_io((now - t0) / 0.5); g = Image.new("RGBA", (W, H), (9, 46, 40, int(255 * a))); base.alpha_composite(g)
    if a <= 0: return
    p = ease((now - t0 - 0.15) / 0.6); lg = logo(470); lg2 = lg.copy(); lg2.putalpha(lg.getchannel("A").point(lambda v: int(v * p)))
    base.alpha_composite(lg2, ((W - lg.width) // 2, int(560 + (1 - p) * 24)))
    d = ImageDraw.Draw(base); q = ease((now - t0 - 1.0) / 0.6); r_ = ease((now - t0 - 1.5) / 0.5)
    if q > 0:
        lay = Image.new("RGBA", (W, 260), (0, 0, 0, 0)); ld = ImageDraw.Draw(lay)
        ld.text((540, 30), "THE OFFER", font=I("SemiBold", 26), fill=LEAF); ld.text((540, 108), "We build your website first.", font=BRICO(66, 760), fill=WHITE, anchor="mm")
        ld.text((540, 180), "You only pay if you love it.", font=I("Medium", 36), fill=(214, 230, 224), anchor="mm")
        lay.putalpha(lay.getchannel("A").point(lambda v: int(v * q))); base.alpha_composite(lay, (0, int(1010 + (1 - q) * 16)))
    if r_ > 0:
        b = Image.new("RGBA", (360, 88), (0, 0, 0, 0)); bd = ImageDraw.Draw(b); bd.rounded_rectangle((0, 0, 359, 87), 44, fill=WHITE); bd.text((180, 44), 'DM "HANDLED"', font=I("Bold", 34), fill=INK, anchor="mm")
        b.putalpha(b.getchannel("A").point(lambda v: int(v * r_))); base.alpha_composite(b, ((W - 360) // 2, int(1310 + (1 - r_) * 14)))
def scrim(base, y0, y1, a):
    g = np.zeros((H, 1), np.float32); ys = np.arange(H)[:, None]; g = np.clip(1 - np.abs(ys - (y0 + y1) / 2) / ((y1 - y0) / 2), 0, 1) ** 0.7 * a
    base.alpha_composite(Image.fromarray(np.dstack([np.zeros((H, W, 3), np.uint8), np.repeat((g * 255).astype(np.uint8), W, 1)])))

# ================= MODE stress =================
ALERTS = [("Not showing up on Google Maps", "Customers can't find you", "place", (52, 168, 83)),
          ("Stuck on page 2 of Google", "Nobody scrolls that far", "search", (66, 133, 244)),
          ("Website looks like a template", "Visitors leave in seconds", "web", (120, 120, 130)),
          ("Meta ads burning cash", "Clicks, but no leads", "campaign", (24, 119, 242)),
          ("Google ads, no calls", "The phone isn't ringing", "call", (234, 67, 53)),
          ("3 missed calls", "Leads going to competitors", "missed", (226, 60, 58))]
HANDLED = [("Google Maps: handled", "Your listing, fixed and active"), ("SEO: handled", "Working you up to page 1"),
           ("Website: handled", "Custom-built to turn visits into calls"), ("Meta ads: handled", "Tuned for leads, not clicks"),
           ("Google ads: handled", "Tracked so the calls come through"), ("Missed calls: handled", "Every missed call gets a text back")]
SVC = ["Google Business Profile", "SEO", "Custom-coded websites", "Meta ads", "Google ads", None]
DROP = [0.75, 1.75, 2.55, 3.15, 3.6, 4.0]; BTN_IN = 5.0; TAP = 5.75; FLIP0 = 6.05; FSTEP = 0.28; CLEAR = FLIP0 + FSTEP * 6 + 0.35; HW = CLEAR + 0.35; LOGO_T = HW + 1.9; END_S = LOGO_T + 4.6
_bg = {}
def room():
    if "r" not in _bg:
        im = cover(Image.open(f"{R}/paint/img/interior-kitchen-gray-walls.webp").convert("RGB"), W, H, 0.5, 0.4).filter(ImageFilter.GaussianBlur(14))
        _bg["r"] = np.asarray(im).astype(np.float32); _bg["rb"] = np.asarray(im.filter(ImageFilter.GaussianBlur(34))).astype(np.float32)
    return _bg["r"], _bg["rb"]
def grade(a, stress, relief):
    """Night-time cold and dim under stress; warm, open and brighter once it's handled."""
    lum = a.mean(2, keepdims=True); s = 1 - 0.55 * stress; a = lum + (a - lum) * (0.8 + 0.2 * s)
    cold = np.array([0.86, 0.9, 1.0]); warm = np.array([1.06, 1.0, 0.9])
    mul = (1 - relief) * (0.62 - 0.18 * stress) * (cold * stress + np.array([0.95, 0.95, 0.97]) * (1 - stress)) + relief * 0.9 * warm
    return np.clip(a * mul, 0, 255)
def shake(now):
    """Each buzz shakes the phone: a short decaying jitter, not a constant wobble."""
    x = y = 0.0
    for t0 in DROP:
        dt = now - t0
        if 0 <= dt < 0.5: e = math.exp(-dt * 7) * 9; x += e * math.sin(dt * 2 * math.pi * 23); y += e * 0.6 * math.sin(dt * 2 * math.pi * 31 + 1)
    return x, y
def frame_stress(now):
    r, rb = room(); stress = min(1, max(0, (now - 0.4) / 4.0)) * (1 - ease_io((now - FLIP0) / 1.6)); relief = ease_io((now - FLIP0 - 0.3) / 1.8)
    base = Image.fromarray(grade(r, stress, relief).astype(np.uint8)).convert("RGBA"); blurred = Image.fromarray(grade(rb, stress, relief).astype(np.uint8))
    if now < 3.1:
        scrim(base, 120, 560, 0.55 * (1 - ease_io((now - 2.6) / 0.5)))
        nb = _bg.setdefault("hook", neon_block("SERVICE BUSINESS OWNERS:", "SOUND FAMILIAR?", "every single day", (236, 64, 60)))
        a = ease(now / 0.2) * (1 - ease_io((now - 2.6) / 0.5)); lay = nb.copy(); lay.putalpha(lay.getchannel("A").point(lambda v: int(v * a))); base.alpha_composite(lay, ((W - nb.width) // 2, 230))
    else:
        d = ImageDraw.Draw(base); a = ease_io((now - 3.0) / 0.4) * (1 - ease_io((now - LOGO_T + 0.4) / 0.3))
        t = "SOUND FAMILIAR?" if now < FLIP0 + 0.6 else "NOW IT'S HANDLED"
        d.text((540, 330), " ".join(t), font=I("SemiBold", 26), fill=(235, 238, 240, int(210 * a)), anchor="mm")
    sx, sy = shake(now); n = sum(1 for t in DROP if now >= t); clear = ease_io((now - CLEAR) / 0.45)
    for i in range(n):
        k = n - 1 - i; p = settle(now - DROP[i], 0.4); y = 560 + k * 142 - (1 - p) * 150
        cy = y + sy + clear * 260; al = min(1, (now - DROP[i]) / 0.1) * (1 - clear)
        gfill = ease_io((now - FLIP0 - FSTEP * (n - 1 - k) ) / 0.22) if now >= FLIP0 else 0     # top card first
        idx = i
        face_a = _bg.setdefault(("a", idx), card_face(*ALERTS[idx][:2], ALERTS[idx][2], ALERTS[idx][3]))
        face_h = _bg.setdefault(("h", idx), card_face(*HANDLED[idx], "check", LEAF, handled=True))
        face = face_a if gfill < 0.5 else face_h
        if 0.25 < gfill < 0.75: face = Image.blend(face_a, face_h, (gfill - 0.25) / 0.5)
        glass(base, blurred, face, 540 + sx, cy, 1.0, al, green=gfill)
    lit = [SVC[i] for i in range(6) if SVC[i] and now >= FLIP0 + FSTEP * (5 - i) + 0.15] if now >= FLIP0 else []
    pa = 1 - ease_io((now - CLEAR) / 0.4)
    if pa > 0 and now > 0.3:
        lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); pills(lay, lit, 1440); lay.putalpha(lay.getchannel("A").point(lambda v: int(v * pa))); base.alpha_composite(lay)
    if BTN_IN < now < FLIP0 + 0.6:   # "Hand it all off", tapped with a visible touch
        a = ease((now - BTN_IN) / 0.35) * (1 - ease_io((now - FLIP0 - 0.2) / 0.3)); press = 0.95 if TAP <= now < TAP + 0.12 else 1.0
        b = Image.new("RGBA", (500, 96), (0, 0, 0, 0)); bd = ImageDraw.Draw(b); bd.rounded_rectangle((0, 0, 499, 95), 48, fill=LEAF); bd.text((250, 48), "Hand it all off", font=I("SemiBold", 36), fill=INK, anchor="mm")
        if press != 1: b = b.resize((int(500 * press), int(96 * press)), Image.LANCZOS)
        b.putalpha(b.getchannel("A").point(lambda v: int(v * a))); base.alpha_composite(b, (int(540 - b.width / 2), int(1600 - b.height / 2 + (1 - a) * 20)))
        if TAP - 0.25 < now < TAP + 0.35:   # screen-recording style touch dot
            tp = (now - TAP + 0.25) / 0.6; rad = 46 * (1 - 0.3 * max(0, tp - 0.4)); al = int(120 * (1 - max(0, tp - 0.6) / 0.4)); dd = ImageDraw.Draw(base)
            dd.ellipse((620 - rad, 1610 - rad, 620 + rad, 1610 + rad), fill=(255, 255, 255, al), outline=(200, 200, 200, al), width=3)
    if HW - 0.1 < now < LOGO_T + 0.6:
        a = ease((now - HW) / 0.35); sc = 0.97 + 0.03 * a; t = Image.new("RGBA", (W, 260), (0, 0, 0, 0)); ImageDraw.Draw(t).text((540, 130), "Handled.", font=BRICO(170, 800), fill=WHITE, anchor="mm")
        if sc != 1: t = t.resize((int(W * sc), int(260 * sc)), Image.LANCZOS)
        t.putalpha(t.getchannel("A").point(lambda v: int(v * a))); base.alpha_composite(t, (int(540 - t.width / 2), int(900 - t.height / 2)))
    if now >= LOGO_T: end_card(base, LOGO_T, now)
    return base

# ================= MODE phone =================
GOOD = [("New call from your listing", "Google Maps", "place", (52, 168, 83)), ("You're on page 1", "for \"near me\" searches", "search", (66, 133, 244)),
        ("New quote request", "From your website", "quote", TEAL), ("New lead from your ad", "Wants a quote this week", "campaign", (24, 119, 242)),
        ("Incoming call", "From your Google ad", "call", (234, 67, 53)), ("New 5-star review", "\"Showed up on time and did it right\"", "star", (242, 170, 0)),
        ("Job booked", "Thursday, 9:00 AM", "event", LEAF), ("New quote request", "From your website", "quote", TEAL), ("Incoming call", "From your Maps listing", "call", (52, 168, 83))]
ARR = [1.2, 2.45, 3.5, 4.35, 5.0, 5.55, 6.0, 6.4, 6.75]; HWP = 7.7; PLOGO = HWP + 2.0; END_P = PLOGO + 4.6
def wall():
    if "w" not in _bg:
        im = cover(Image.open(f"{R}/paint/img/23yrnew1.webp").convert("RGB"), W, H, 0.45, 0.5)
        a = np.asarray(im).astype(np.float32); ys = np.linspace(0, 1, H)[:, None, None]; a = a * (0.62 + 0.25 * np.exp(-((ys - 0.35) / 0.3) ** 2))   # lock-screen dimming
        _bg["w"] = a; _bg["wb"] = np.asarray(Image.fromarray(a.astype(np.uint8)).filter(ImageFilter.GaussianBlur(36))).astype(np.float32)
    return _bg["w"], _bg["wb"]
def frame_phone(now):
    w, wb = wall(); dim = 0.55 * ease_io((now - HWP + 0.2) / 0.5)
    base = Image.fromarray((w * (1 - dim)).astype(np.uint8)).convert("RGBA"); blurred = Image.fromarray((wb * (1 - dim)).astype(np.uint8))
    d = ImageDraw.Draw(base)
    d.text((540, 560), "Tuesday, March 3", font=I("SemiBold", 40), fill=(255, 255, 255, 230), anchor="mm")
    d.text((540, 700), "7:02", font=ID("Bold", 230), fill=(255, 255, 255, 225), anchor="mm")
    if now < 3.0:
        scrim(base, 120, 560, 0.6 * (1 - ease_io((now - 2.6) / 0.4)))
        nb = _bg.setdefault("phook", neon_block("SERVICE BUSINESS OWNERS:", "THIS IS HANDLED", "what your phone should look like", (52, 226, 110)))
        a = ease(now / 0.2) * (1 - ease_io((now - 2.6) / 0.4)); lay = nb.copy(); lay.putalpha(lay.getchannel("A").point(lambda v: int(v * a))); base.alpha_composite(lay, ((W - nb.width) // 2, 230))
    n = sum(1 for t in ARR if now >= t); VIS = 4
    for i in range(n):
        k = n - 1 - i                         # newest on top; the list slides down as each one lands
        if k > VIS: continue
        p = settle(now - ARR[i], 0.38); kk = k - 1 + p if i == n - 1 else k - 1 + settle(now - ARR[i + 1], 0.38) if i + 1 < n else k
        kk = k if i == n - 1 else (k - 1) + settle(now - ARR[n - 1], 0.38)
        y = 930 + kk * 142 if i != n - 1 else 930 - (1 - p) * 70
        sc = 1.0 if kk < VIS else 1 - 0.05 * min(1, kk - VIS + 1); al = (min(1, (now - ARR[i]) / 0.12) if i == n - 1 else 1) * (1 - max(0, kk - (VIS - 1)))
        if y > 1560: continue
        face = _bg.setdefault(("g", i), card_face(*GOOD[i]))
        glass(base, blurred, face, 540, y, sc, al, tint=(244, 246, 248), tint_a=0.62)
    if HWP - 0.1 < now:
        a = ease((now - HWP) / 0.35) * (1 - ease_io((now - PLOGO + 0.2) / 0.3)); t = Image.new("RGBA", (W, 260), (0, 0, 0, 0)); ImageDraw.Draw(t).text((540, 130), "Handled.", font=BRICO(170, 800), fill=WHITE, anchor="mm")
        t.putalpha(t.getchannel("A").point(lambda v: int(v * a))); base.alpha_composite(t, (0, 320 - 130))
    if now >= PLOGO: end_card(base, PLOGO, now)
    return base

def compose(now):
    im = frame_stress(now) if MODE == "stress" else frame_phone(now)
    if MODE == "stress":   # filmed feel: slow handheld drift plus fine grain
        dx, dy, rot = noise1(now, 1) * 7, noise1(now, 2) * 6, noise1(now, 3) * 0.18
        im = im.transform((W, H), Image.AFFINE, (1, 0, dx, 0, 1, dy), resample=Image.BICUBIC).rotate(rot, resample=Image.BICUBIC).resize((int(W * 1.03), int(H * 1.03)), Image.BICUBIC)
        im = im.crop(((im.width - W) // 2, (im.height - H) // 2, (im.width - W) // 2 + W, (im.height - H) // 2 + H))
    return im.convert("RGB")
GR = [np.random.default_rng(i).normal(0, 3.2, (H, W, 1)).astype(np.float32) for i in range(4)]
def frame(now):
    """Motion blur: average SUB sub-frames across a 180-degree shutter."""
    if SUB > 1: acc = sum(np.asarray(compose(now + (k / (SUB - 1) - 0.5) / FPS * 0.5)).astype(np.float32) for k in range(SUB)) / SUB
    else: acc = np.asarray(compose(now)).astype(np.float32)
    if MODE == "stress": acc = acc + GR[int(now * FPS) % 4]
    return Image.fromarray(np.clip(acc, 0, 255).astype(np.uint8))

# ================= sound: modelled, not beeps =================
rng = np.random.default_rng(7)
def env(n, a, d): t = np.arange(n) / SR; return np.minimum(1, t / max(a, 1e-4)) * np.exp(-t * d)
def bandnoise(n, lo, hi):
    x = rng.normal(0, 1, n); X = np.fft.rfft(x); f = np.fft.rfftfreq(n, 1 / SR); X[(f < lo) | (f > hi)] = 0; y = np.fft.irfft(X, n); return y / (np.abs(y).max() + 1e-9)
def modal(f, ratios, amps, decays, dur, detune=0.0):
    n = int(SR * dur); t = np.arange(n) / SR; f = f * (1 + detune); return sum(a * np.sin(2 * np.pi * f * r * t) * np.exp(-t * d) for r, a, d in zip(ratios, amps, decays))
def vibrate(g=0.5, pulses=(0.3, 0.3)):
    """A phone buzzing on a table: motor hum with wobble, plus the rattle of the phone against the surface."""
    out = np.zeros(int(SR * 0.9)); pos = 0
    for on in pulses:
        n = int(SR * on); t = np.arange(n) / SR; f0 = 172 * (1 + rng.uniform(-0.03, 0.03)); ph = 2 * np.pi * np.cumsum(f0 * (1 + 0.012 * np.sin(2 * np.pi * 9 * t))) / SR
        hum = 0.6 * np.sin(ph) + 0.25 * np.sin(2 * ph) + 0.12 * np.sin(3 * ph); rat = bandnoise(n, 1400, 5200) * (np.abs(np.sin(ph / 2)) ** 10) * 0.9
        e = np.minimum(1, t / 0.02) * np.minimum(1, (on - t) / 0.04); out[pos:pos + n] += (hum + rat) * e; pos += n + int(SR * 0.12)
    return g * out
def tap(g=0.5): n = int(SR * 0.12); return g * (bandnoise(n, 2500, 9000) * env(n, 0.0005, 260) * 0.6 + modal(150, [1], [1], [55], 0.12) * 0.7 + modal(980, [1, 2.3], [0.3, 0.1], [70, 90], 0.12))
def tock(g=0.45): f = rng.uniform(780, 860); return g * (modal(f, [1, 2.57, 4.1, 6.0], [1, 0.4, 0.2, 0.1], [30, 42, 58, 75], 0.35) + bandnoise(int(SR * 0.35), 1500, 6000) * env(int(SR * 0.35), 0.0005, 300) * 0.2)
def ding(g=0.4):
    """Same notification sound every time, as a real phone would: two glassy notes with a tiny variation."""
    det = rng.uniform(-0.006, 0.006); a = modal(1568, [1, 2.32, 4.25], [1, 0.25, 0.08], [7, 10, 16], 1.1, det); b = modal(2093, [1, 2.32, 4.25], [0.8, 0.2, 0.06], [8, 12, 18], 1.0, det)
    out = a.copy(); o = int(SR * 0.085); out[o:o + len(b)] += b[: len(out) - o]; out += bandnoise(len(out), 3000, 10000) * env(len(out), 0.0003, 400) * 0.15
    return g * out * (1 + rng.uniform(-0.08, 0.08))
def marimba(g=0.5):
    out = np.zeros(int(SR * 1.6))
    for i, f in enumerate((392, 587)):
        s = modal(f, [1, 3.93, 9.2], [1, 0.3, 0.08], [4.5, 12, 28], 1.4); o = int(SR * 0.11 * i); out[o:o + len(s)] += s[: len(out) - o]
    return g * out
def swell(g=0.4, d=0.9):
    n = int(SR * d); t = np.arange(n) / SR; return g * (bandnoise(n, 120, 1800) * np.sin(np.pi * t / d) ** 2 * 0.5 + np.sin(2 * np.pi * 55 * t) * np.exp(-((t - d * 0.7) / 0.18) ** 2) * 0.8)
def reverb(x, wet=0.14):
    n = int(SR * 0.45); t = np.arange(n) / SR; ir = rng.normal(0, 1, n) * np.exp(-t * 11); ir[: int(SR * 0.008)] = 0; ir /= np.abs(ir).sum() / 6
    L = len(x) + n; y = np.fft.irfft(np.fft.rfft(x, L) * np.fft.rfft(ir, L), L)[: len(x)]; return x + wet * y / (np.abs(y).max() + 1e-9) * np.abs(x).max()
def audio():
    dur = END_S if MODE == "stress" else END_P; a = np.zeros(int(SR * (dur + 1)))
    def add(t, s): i = int(t * SR); a[i:i + len(s)] += s[: len(a) - i]
    if MODE == "stress":
        for i, t in enumerate(DROP): add(t, vibrate(0.42 + 0.03 * i))
        add(TAP, tap(0.55))
        for i in range(6): add(FLIP0 + FSTEP * i + 0.06, tock(0.36))
        add(HW, marimba(0.42)); add(LOGO_T, swell(0.35))
    else:
        for t in ARR: add(t, ding(0.34)); add(t + 0.02, vibrate(0.34, (0.34,)))   # every notification chimes and buzzes, like a real phone
        add(HWP, marimba(0.42)); add(PLOGO, swell(0.35))
    a = reverb(a[: int(SR * dur)]); a += np.random.default_rng(9).normal(0, 1, len(a)) * 10 ** (-58 / 20)   # room tone, so it's never digital silence
    pk = np.abs(a).max(); return (a / pk * 0.8).astype(np.float32)

if __name__ == "__main__":
    if sys.argv[1] == "stills":
        for t in sys.argv[3:]: frame(float(t)).save(f"{sys.argv[2]}_{t}.jpg", quality=90)
    else:
        out = sys.argv[2]; wav = out + ".wav"; dur = END_S if MODE == "stress" else END_P
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-", wav], input=audio().tobytes(), check=True)
        enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-i", wav, "-map", "0:v", "-map", "1:a", "-c:v", "libx264", "-preset", "veryfast", "-qp", "0", "-pix_fmt", "yuv444p", "-c:a", "pcm_s16le", out], stdin=subprocess.PIPE)
        for i in range(int(dur * FPS)): enc.stdin.write(frame(i / FPS).tobytes())
        enc.stdin.close(); enc.wait()

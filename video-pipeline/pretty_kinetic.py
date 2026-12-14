import json
"""The 'pretty websites' reel in its original kinetic-type style, re-scripted for different emotions.
MODE=sad  : frustration then relief. Slow, muted, sagging words; then snaps into brand colour.
MODE=hype : excitement. Fast, bright, bouncy words.
Same 'Like this.' phone section and the same end card as the original. Silent, like the original.
Usage: python kinetic.py stills <prefix> t... | render <out.mkv>"""
import os, sys, math, subprocess, random, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
R = "/tmp/claude-0/-home-user-Vital-Growth-Visionaries/406d8539-2a61-5ed6-b0d0-ca539ffc1f09/scratchpad"
sys.path.insert(0, f"{R}/pretty/code"); sys.path.insert(0, f"{R}/handled/code")
import pretty_v2 as pv
from handled_v2 import I, ID, BRICO, SYM, ease, ease_io, rr, logo
W, H, FPS = 1080, 1920, 30; MODE = os.environ.get("MODE", "sad"); SUB = int(os.environ.get("SUB", "3"))
_f = {}
def F(name, size):
    k = (name, size)
    if k not in _f: _f[k] = ImageFont.truetype(f"{R}/fonts3/{name}.ttf", size) if os.path.exists(f"{R}/fonts3/{name}.ttf") else ImageFont.truetype(f"{R}/fonts/{name}.ttf", size)
    return _f[k]
DG = (9, 57, 53); CREAM = (237, 231, 219); GREEN = (87, 168, 81); TEAL = (23, 160, 138); MINT = (111, 195, 184); CORAL = (251, 135, 121); INKD = (10, 37, 34); YEL = (255, 214, 10)
# muted palette for the 'slow week'
SLATE = (40, 45, 48); FOG = (206, 202, 194); OLIVE = (88, 98, 80); DUSK = (58, 66, 72)

def lerp(a, b, t): return a + (b - a) * t
def word_img(text, font, size, col, track=0):
    f = F(font, size); d = ImageDraw.Draw(Image.new("RGBA", (1, 1))); l, t, r, b = d.textbbox((0, 0), text, font=f)
    im = Image.new("RGBA", (r - l + 40 + track * len(text), b - t + 40), (0, 0, 0, 0)); ImageDraw.Draw(im).text((20 - l, 20 - t), text, font=f, fill=col); return im
def letters(text, font, size, col):
    """Each letter as its own image with its x offset, for letter-by-letter moves."""
    f = F(font, size); d = ImageDraw.Draw(Image.new("RGBA", (1, 1))); out = []; x = 0; full = d.textbbox((0, 0), text, font=f)
    for i, ch in enumerate(text):
        adv = d.textlength(text[: i + 1], font=f) - d.textlength(text[:i], font=f)
        if ch.strip():
            l, t, r, b = d.textbbox((0, 0), ch, font=f); im = Image.new("RGBA", (r - l + 30, full[3] - full[1] + 40), (0, 0, 0, 0))
            ImageDraw.Draw(im).text((15 - l, 20 - full[1]), ch, font=f, fill=col); out.append((x + l - 15, im))
        x += adv
    return out, x
def put(base, im, cx, cy, sc=1.0, rot=0.0, al=1.0, blurx=0):
    if al <= 0.01: return
    if blurx > 1:
        k = int(blurx); pad = Image.new("RGBA", (im.width + 2 * k, im.height), (0, 0, 0, 0)); pad.alpha_composite(im, (k, 0)); a = np.asarray(pad).astype(np.float32)
        ker = np.ones(2 * k + 1) / (2 * k + 1); a = np.stack([np.apply_along_axis(lambda r: np.convolve(r, ker, "same"), 1, a[..., c]) for c in range(4)], -1); im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
    if rot: im = im.rotate(rot, resample=Image.BICUBIC, expand=True)
    if abs(sc - 1) > 0.003: im = im.resize((max(1, int(im.width * sc)), max(1, int(im.height * sc))), Image.BICUBIC)
    if al < 0.995: im = im.copy(); im.putalpha(im.getchannel("A").point(lambda v: int(v * al)))
    base.alpha_composite(im, (int(cx - im.width / 2), int(cy - im.height / 2)))
def kicker(base, col):
    d = ImageDraw.Draw(base); d.text((540, 314), "F O R   L A N D S C A P E R S", font=I("SemiBold", 24), fill=col, anchor="mm")

# word: (text, font, size, background, ink, kicker colour, entrance, duration)
K_D = (150, 182, 172); K_C = (70, 96, 90); K_M = (120, 126, 128)
if MODE == "sad":
    WORDS = [("another", "PlayfairItalic", 150, SLATE, FOG, K_M, "sink", 0.72), ("slow", "OswaldBold", 210, FOG, SLATE, K_M, "sag", 0.72),
             ("week?", "DMSerifItalic", 190, DUSK, (190, 196, 200), K_M, "sink", 0.8), ("phone", "RubikMedium", 170, FOG, (70, 76, 80), K_M, "blur", 0.62),
             ("still", "PlayfairItalic", 170, SLATE, (170, 176, 178), K_M, "sink", 0.62), ("not", "OswaldBold", 220, OLIVE, (226, 222, 212), K_M, "sag", 0.62),
             ("ringing.", "Monoton", 150, SLATE, CORAL, K_M, "tremble", 1.0),
             ("your", "RubikBold", 190, CREAM, INKD, K_C, "pop", 0.46), ("website", "Unbounded", 118, DG, CREAM, K_D, "blur", 0.46),
             ("should", "PlayfairBlackItalic", 170, GREEN, INKD, K_D, "drop", 0.46), ("be", "Fredoka", 230, CREAM, (45, 124, 56), K_C, "pop", 0.4),
             ("RINGING", "Bungee", 150, DG, CORAL, K_D, "glitch", 0.55), ("it.", "PlayfairBold", 230, MINT, CREAM, K_D, "blur", 0.5)]
    WORDS2 = [("for", "DMSerifItalic", 200, CREAM, INKD, K_C, "blur", 0.5), ("landscapers", "Unbounded", 96, DG, GREEN, K_D, "blur", 0.6),
              ("tired", "Fredoka", 210, CREAM, INKD, K_C, "pop", 0.5), ("of", "PlayfairItalic", 220, TEAL, CREAM, K_D, "blur", 0.45),
              ("waiting.", "CaveatBrush", 210, CREAM, (27, 43, 39), K_C, "drop", 0.95)]
else:
    WORDS = [("booked", "PlayfairBold", 190, GREEN, INKD, K_D, "slam", 0.42), ("out", "Bungee", 230, CREAM, (45, 124, 56), K_C, "bounce", 0.38),
             ("all", "DMSerifItalic", 230, TEAL, CREAM, K_D, "slam", 0.36), ("SUMMER.", "Unbounded", 150, YEL, INKD, K_D, "glitch", 0.62),
             ("quotes", "PlayfairBlackItalic", 190, DG, GREEN, K_D, "bounce", 0.4), ("coming", "RubikBold", 170, CREAM, INKD, K_C, "slam", 0.36),
             ("in", "Fredoka", 260, GREEN, CREAM, K_D, "slam", 0.32), ("while", "CaveatBrush", 210, CREAM, (45, 124, 56), K_C, "bounce", 0.36),
             ("you", "OswaldBold", 240, MINT, INKD, K_D, "slam", 0.32), ("MOW.", "Bungee", 230, DG, YEL, K_D, "glitch", 0.62)]
    WORDS2 = [("for", "DMSerifItalic", 200, CREAM, INKD, K_C, "slam", 0.4), ("landscapers", "Unbounded", 96, DG, GREEN, K_D, "blur", 0.5),
              ("ready", "Fredoka", 210, YEL, INKD, K_D, "bounce", 0.42), ("for", "PlayfairItalic", 220, TEAL, CREAM, K_D, "slam", 0.36),
              ("MORE.", "Bungee", 240, CREAM, (45, 124, 56), K_C, "glitch", 0.9)]
DK = float(os.environ.get('DK', '0.68')); EK = float(os.environ.get('EK', '0.6'))   # word time and entrance time multipliers
BEAT = float(os.environ.get('BEAT', '0'))   # beat period in seconds: when set, every word starts on a beat and lasts whole beats
def qb(x, lo=1): return max(lo, round(x / BEAT)) * BEAT if BEAT else x
LEAD = float(os.environ.get("LEAD", str(2 / 30)))   # change the picture two frames before the hit, so the word has landed when the sound hits (as in the reference)
HITS = [h - LEAD for h in json.load(open(os.environ["HITS"]))] if os.environ.get("HITS") else None   # times of the song's audible hits: words change only on a hit, like the reference
def nexthit(t, mind): return next((h for h in HITS if h >= t + mind - 1e-6), t + mind)
def timeline(words, t0):
    out = []; t = t0
    for w in words:
        if HITS and w is words[-1] and words is WORDS2 and NOEND: d = round(max(0.8, min(1.1, HITS[-1] + 0.2 - t)), 4)   # the last word: hold it, then cut before the song runs out (ends on the line)
        elif HITS and CTA: d = round(nexthit(t, 0.25) - t, 4)   # every word takes the very next hit, so no hit goes by with nothing changing
        elif HITS: d = round(nexthit(t, max(0.25, 0.8 * w[7] * DK)) - t, 4)   # hold the word until the next hit, so slower where the song is slower
        else: d = round(qb(w[7] * DK), 4)
        w = w[:7] + (d,); out.append((t, w)); t += d
    return out, t
CTA = os.environ.get("CTA") == "1"   # end after the website tour on the Comment DEMO + offer slide
NOEND = os.environ.get("NOEND", "1") == "1"   # owner removed the offer end card: the video ends on its last word
if NOEND: WORDS2 = WORDS2[:-1] + [WORDS2[-1][:7] + (WORDS2[-1][7] + (1.4 if (BEAT or os.environ.get('HITS')) else 0.5),)]   # hold the last word a little longer
SEG1, T_PH = timeline(WORDS, 0.0)
if CTA: WORDS2 = []
PH_LEN = (min(HITS, key=lambda h: abs(h - (T_PH + (5.2 if CTA else 6.0)))) - T_PH) if HITS else qb(6.2);   # with the CTA ending the tour stops about a second after the quote lands
SEG2, T_END = timeline(WORDS2, T_PH + PH_LEN); END_LEN = 0.0 if NOEND else 4.6; DUR = T_END + END_LEN
if CTA:   # slide hard-cuts in on the hit that ends the tour; the offer and the small line land on the next hits; cut on a later hit
    T_CTA = T_PH + PH_LEN; T_OFF = nexthit(T_CTA, 0.7); T_SUB = nexthit(T_OFF, 0.9); DUR = min(nexthit(T_SUB, 1.4), HITS[-1] + LEAD + 0.2)
    sys.path.insert(0, f"{R}/sync/code"); import cta_end
def qph(x):   # a moment inside the phone scene, moved onto the nearest hit
    if not HITS: return qb(x)
    return min(HITS, key=lambda h: abs(h - (T_PH + x))) - T_PH
_cache = {}
def C(k, fn):
    if k not in _cache: _cache[k] = fn()
    return _cache[k]
def draw_word(base, w, dt, layer=None):
    text, font, size, bg, ink, kc, kind, dur = w; cy = 940; dt = dt / EK; dur = dur / EK
    if kind in ("drop", "bounce", "sag"):
        ls, total = C(("L", text, font, size, ink), lambda: letters(text, font, size, ink)); x0 = 540 - total / 2
        for i, (x, im) in enumerate(ls):
            if kind == "drop":     # letters fall in one after another
                p = ease((dt - i * 0.035) / 0.28); y = cy - (1 - p) * 260; rot = (1 - p) * (18 if i % 2 else -14); al = min(1, max(0, (dt - i * 0.035) / 0.06))
            elif kind == "bounce": # letters hop in, with a small overshoot
                u = max(0, dt - i * 0.03); p = 1 - math.exp(-u * 14) * math.cos(u * 22) if u > 0 else 0; y = cy + (1 - p) * 140; rot = 0; al = min(1, u / 0.05)
            else:                  # sag: the word arrives, then its letters droop
                p = ease(dt / 0.25); s = ease_io((dt - 0.25) / (dur - 0.25)); y = cy + s * (8 + 22 * ((i * 37) % 5) / 4); rot = s * (-6 + 12 * ((i * 53) % 7) / 6); al = p
            put(base, im, x0 + x + im.width / 2, y, 1.0, rot, al)
        return
    im = C(("W", text, font, size, ink), lambda: word_img(text, font, size, ink))
    if kind == "blur":  p = ease(dt / 0.2); put(base, im, 540 + (1 - p) * 220, cy, 1, 0, min(1, dt / 0.06), blurx=(1 - p) * 40)
    elif kind == "pop": p = ease(dt / 0.18); put(base, im, 540, cy, 0.86 + 0.14 * p, 0, min(1, dt / 0.05))
    elif kind == "slam":
        p = ease(dt / 0.14); sh = math.exp(-max(0, dt - 0.14) * 30) * 10 * math.sin(dt * 90) if dt > 0.14 else 0
        put(base, im, 540 + sh, cy, 1.35 - 0.35 * p, 0, min(1, dt / 0.04))
    elif kind == "sink":   # arrives slowly and keeps sinking a little
        p = ease_io(dt / 0.45); put(base, im, 540, cy - 30 + p * 30 + ease_io(dt / dur) * 26, 1.0, 0, p)
    elif kind == "tremble":
        p = ease(dt / 0.3); j = 3.5 * math.sin(dt * 70) + 2 * math.sin(dt * 113); put(base, im, 540 + j, cy + 0.6 * j, 1.0, 0, p)
    elif kind == "glitch":  # colour split that snaps together
        p = ease(dt / 0.22); off = int((1 - p) * 26 + (4 if (int(dt * 30) % 7 == 0 and dt < 0.5) else 0))
        a = np.asarray(im).astype(np.int16); r = np.roll(a, off, 1); b_ = np.roll(a, -off, 1); out = a.copy()
        out[..., 0] = np.maximum(a[..., 0], r[..., 0]) if off else a[..., 0]; out[..., 3] = np.clip(np.maximum.reduce([a[..., 3], r[..., 3] // 2, b_[..., 3] // 2]), 0, 255)
        tint = Image.fromarray(np.clip(out, 0, 255).astype(np.uint8)); put(base, tint, 540, cy, 1.0 + (1 - p) * 0.08, 0, min(1, dt / 0.04))

def word_frame(now, seg):
    cur = [s for s in seg if now >= s[0]][-1]; t0, w = cur; dt = now - t0
    base = Image.new("RGBA", (W, H), w[3] + (255,)); kicker(base, w[5])
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); draw_word(lay, w, dt)
    left = w[7] - dt; WH = 0.075                      # whip out: the word slides off with a blur just before the cut
    if left < WH and not (NOEND and cur is seg[-1] and seg is SEG2):   # the final word stays put
        p = ease_io(1 - left / WH); k = int(p * 46) + 1
        a = np.asarray(lay).astype(np.float32); ker = np.ones(2 * k + 1) / (2 * k + 1)
        a = np.stack([np.apply_along_axis(lambda r: np.convolve(r, ker, "same"), 1, a[::2, :, c]).repeat(2, 0)[:H] for c in range(4)], -1)
        lay = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)); lay = lay.transform((W, H), Image.AFFINE, (1, 0, p * 260, 0, 1, 0), resample=Image.BILINEAR)
        lay.putalpha(lay.getchannel("A").point(lambda v: int(v * (1 - 0.6 * p))))
    base.alpha_composite(lay); return base

# ---------- the 'Like this.' phone section, as in the original ----------
PW, PHH, SW, SH = 600, 1210, 576, 1186
def callout(text):
    def mk():
        f = I("Bold", 30); d = ImageDraw.Draw(Image.new("RGBA", (1, 1))); tw = d.textlength(text, font=f); w, h = int(tw + 74), 62
        im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); dd = ImageDraw.Draw(im); dd.rounded_rectangle((0, 0, w - 1, h - 1), 31, fill=(16, 20, 18, 245))
        dd.ellipse((22, 26, 34, 38), fill=GREEN); dd.text((46, h / 2), text, font=f, fill=(255, 255, 255), anchor="lm")
        sh = Image.new("RGBA", (w + 40, h + 40), (0, 0, 0, 0)); ImageDraw.Draw(sh).rounded_rectangle((20, 28, w + 20, h + 28), 31, fill=(0, 0, 0, 110))
        out = sh.filter(ImageFilter.GaussianBlur(10)); out.alpha_composite(im, (20, 20)); return out.rotate(3, resample=Image.BICUBIC, expand=True)
    return C(("co", text), mk)
def notif_card():
    def mk():
        w, h = 540, 96; im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im); d.rounded_rectangle((0, 0, w - 1, h - 1), 22, fill=(250, 250, 248, 250))
        ic = Image.new("RGBA", (56, 56), DG + (255,)); im.paste(ic, (18, 20), rr((56, 56), 14)); d.text((46, 48), ""[0:0] + "", font=I("Bold", 10), fill=(255, 255, 255))
        d.ellipse((38, 40, 54, 56), fill=GREEN); d.text((92, 28), "New quote request", font=I("Bold", 24), fill=(20, 22, 22)); d.text((92, 58), "Lawn care · from your website", font=I("Regular", 21), fill=(90, 94, 96))
        sh = Image.new("RGBA", (w + 40, h + 40), (0, 0, 0, 0)); ImageDraw.Draw(sh).rounded_rectangle((20, 30, w + 20, h + 30), 22, fill=(0, 0, 0, 90))
        out = sh.filter(ImageFilter.GaussianBlur(12)); out.alpha_composite(im, (20, 20)); return out
    return C("nc", mk)
def phone_frame(now):
    dt = now - T_PH; base = Image.new("RGBA", (W, H), DG + (255,)); d = ImageDraw.Draw(base)
    ta = ease(dt / 0.3); lt = C("lt", lambda: word_img("Like this.", "../fonts2/Bricolage" if False else "RubikBold", 76, (255, 255, 255)))
    put(base, lt, 540, 340, 1, 0, ta); d.text((540, 400), "C A R O L I N A   T U R F   &   L A W N", font=I("SemiBold", 22), fill=(150, 214, 140, int(255 * ta)), anchor="mm")
    p = ease(dt / 0.45); out_p = 0.0 if CTA else ease_io((dt - (PH_LEN - 0.35)) / 0.35)
    strip, bar = pv.site_strip(); sc = SW / strip.width; vis = int(SH / sc); maxs = strip.height - vis - 10
    s = ease_io((dt - 0.3) / 1.4) * 1450 + ease_io((dt - 1.9) / 3.6) * 1650   # a fast flick, then a slower read
    top = int(min(maxs, s)); scr = C(("cr", top), lambda: strip.crop((0, top, strip.width, top + vis)).resize((SW, SH), Image.BICUBIC)).convert("RGBA")
    if bar is not None: b = C("bar", lambda: bar.resize((SW, int(bar.height * sc)), Image.BICUBIC)); scr.paste(b, (0, SH - b.height - 22))
    ph = Image.new("RGBA", (PW, PHH), (0, 0, 0, 0)); pd = ImageDraw.Draw(ph); pd.rounded_rectangle((0, 0, PW - 1, PHH - 1), 64, fill=(12, 12, 12, 255)); ph.paste(scr, (12, 12), rr((SW, SH), 54))
    NT = qph(4.3)
    if dt > NT:   # quote request drops onto the screen
        q = ease((dt - NT) / 0.35); nc = notif_card(); ph.alpha_composite(nc if q >= 1 else Image.blend(Image.new("RGBA", nc.size, (0, 0, 0, 0)), nc, q), ((PW - nc.width) // 2, int(10 + (1 - q) * -60)))
    cy = 1040 + (1 - p) * 700 + out_p * 900; rot = (1 - p) * -8 + out_p * 10
    sh = Image.new("RGBA", (PW + 140, PHH + 140), (0, 0, 0, 0)); ImageDraw.Draw(sh).rounded_rectangle((70, 110, PW + 70, PHH + 110), 64, fill=(0, 0, 0, 120))
    put(base, sh.filter(ImageFilter.GaussianBlur(34)), 540, cy, 1, rot); put(base, ph, 540, cy, 1, rot)
    for t0, txt, side, y in ((qph(1.2), "Custom-coded", -1, 690), (qph(2.6), "Instant quotes", 1, 990), (qph(3.6), "Built to rank", -1, 1290)):
        if dt >= t0:
            c = callout(txt); a = ease((dt - t0) / 0.22) * (1 - out_p); x = 250 if side < 0 else 830
            put(base, c, x + (1 - a) * 40 * side, y + out_p * 900, 0.9 + 0.1 * a, 0, a)
    return base

# ---------- end card, as in the original ----------
def end_frame(now):
    dt = now - T_END; base = Image.new("RGBA", (W, H), DG + (255,))
    if dt < 0.45:   # green circle wipe, as in the original
        r = ease(dt / 0.45) * 1300; d = ImageDraw.Draw(base); d.ellipse((540 - r, 960 - r, 540 + r, 960 + r), fill=GREEN + (int(255 * (1 - ease(dt / 0.45))),))
    mark = C("mark", lambda: _mark()); a = ease((dt - 0.25) / 0.4); put(base, mark, 540, 745, 0.9 + 0.1 * a, 0, a)
    d = ImageDraw.Draw(base); b = ease((dt - 0.55) / 0.4)
    if b > 0:
        lay = Image.new("RGBA", (W, 420), (0, 0, 0, 0)); ld = ImageDraw.Draw(lay)
        ld.text((540, 30), "T H E   O F F E R", font=I("SemiBold", 22), fill=GREEN, anchor="mm")
        ld.text((540, 100), "See your new site", font=BRICO(74, 800), fill=(255, 255, 255), anchor="mm"); ld.text((540, 178), "before you pay a cent.", font=BRICO(74, 800), fill=(255, 255, 255), anchor="mm")
        ld.text((540, 250), "We'll build a custom demo for your business. Free.", font=I("SemiBold", 31), fill=(235, 240, 238), anchor="mm")
        put(base, lay, 540, 1010 + (1 - b) * 18, 1, 0, b)
    c = ease((dt - 0.9) / 0.3)
    if c > 0:
        pl = Image.new("RGBA", (300, 80), (0, 0, 0, 0)); pd = ImageDraw.Draw(pl); pd.rounded_rectangle((0, 0, 299, 79), 40, fill=(255, 255, 255)); pd.text((150, 40), 'DM “DEMO”', font=I("Bold", 32), fill=(12, 40, 36), anchor="mm")
        put(base, pl, 540, 1250, 0.9 + 0.1 * c, 0, c)
    return base
def _mark():
    lg = logo(600); a = np.asarray(lg); rows = np.where(a[..., 3].max(1) > 40)[0]
    gaps = np.where(np.diff(rows) > 8)[0]; top = lg.crop((0, 0, lg.width, rows[gaps[0]] + 2 if len(gaps) else lg.height // 2)); top = top.crop(top.getbbox())
    s = 104 / max(top.size); top = top.resize((int(top.width * s), int(top.height * s)), Image.LANCZOS)
    im = Image.new("RGBA", (150, 150), (0, 0, 0, 0)); ImageDraw.Draw(im).ellipse((0, 0, 149, 149), fill=(255, 255, 255)); im.alpha_composite(top, ((150 - top.width) // 2, (150 - top.height) // 2)); return im

def compose(now):
    now = max(0.0, now)
    if now < T_PH: im = word_frame(now, SEG1)
    elif now < T_PH + PH_LEN: im = phone_frame(now)
    elif CTA: return cta_end.slide(int(round(now * FPS)), int(round(T_CTA * FPS)), int(round(T_OFF * FPS)), int(round(T_SUB * FPS)))
    elif now < T_END: im = word_frame(now, SEG2)
    else: im = end_frame(now)
    return im.convert("RGB")
def frame(now):
    if SUB > 1: acc = sum(np.asarray(compose(now + (k / (SUB - 1) - 0.5) / FPS * 0.5)).astype(np.float32) for k in range(SUB)) / SUB
    else: acc = np.asarray(compose(now)).astype(np.float32)
    return Image.fromarray(np.clip(acc, 0, 255).astype(np.uint8))
if __name__ == "__main__":
    if sys.argv[1] == "stills":
        for t in sys.argv[3:]: frame(float(t)).save(f"{sys.argv[2]}_{t}.jpg", quality=90)
    elif sys.argv[1] == "info": print(MODE, "phone at", round(T_PH, 2), "end card at", round(T_END, 2), "duration", round(DUR, 2))
    else:
        out = sys.argv[2]; wav = out + ".wav"
        song = os.environ.get("SONG"); off = float(os.environ.get("SONGOFF", "0"))
        if song: subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{off:.4f}", "-i", song, "-t", f"{DUR:.4f}", "-vn", "-af", f"afade=t=out:st={DUR-0.15:.4f}:d=0.15", "-ar", "48000", "-ac", "2", wav], check=True)   # the song, starting on a beat
        else: subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "anullsrc=r=48000:cl=stereo", "-t", str(DUR), wav], check=True)   # silent, like the original
        enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-i", wav, "-map", "0:v", "-map", "1:a", "-c:v", "libx264", "-preset", "veryfast", "-qp", "0", "-pix_fmt", "yuv444p", "-c:a", "pcm_s16le", out], stdin=subprocess.PIPE)
        for i in range(int(DUR * FPS)): enc.stdin.write(frame(i / FPS).tobytes())
        enc.stdin.close(); enc.wait()

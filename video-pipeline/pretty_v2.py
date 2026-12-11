"""'We don't build pretty websites' (landscapers): two emotional versions, same real-looking engine as handled_v2.
MODE=wait  : anxiety then hope. A landscaper's lock screen stays empty day after day waiting on referrals, then the website starts doing the asking.
MODE=pride : pride. Real job photos ('your work is this good'), then their real site scrolling on a phone, then a quote request buzzes in.
Usage: python pretty_v2.py stills <prefix> t... | render <out.mkv>"""
import os, sys, math, subprocess, numpy as np
from PIL import Image, ImageDraw, ImageFilter
HERE = os.path.dirname(os.path.abspath(__file__)); R = "/tmp/claude-0/-home-user-Vital-Growth-Visionaries/406d8539-2a61-5ed6-b0d0-ca539ffc1f09/scratchpad"
sys.path.insert(0, f"{R}/handled/code"); import handled_v2 as hv
from handled_v2 import W, H, FPS, SR, I, ID, BRICO, SYM, ICON, ease, ease_io, settle, cover, rr, squircle, glass, card_face, neon_block, scrim, logo, LEAF, TEAL, WHITE, INK
MODE = os.environ.get("MODE", "wait"); SUB = int(os.environ.get("SUB", "3")); IMG = f"{R}/pretty/img"
_c = {}
def C(k, fn):
    if k not in _c: _c[k] = fn()
    return _c[k]
def photo(name, w=W, h=H, fx=0.5, fy=0.5): return C(("p", name, w, h, fx, fy), lambda: cover(Image.open(f"{IMG}/{name}").convert("RGB"), w, h, fx, fy))
def kenburns(name, t, dur, z0=1.0, z1=1.06, fx=0.5, fy=0.5):
    base = C(("kb", name, fx, fy), lambda: cover(Image.open(f"{IMG}/{name}").convert("RGB"), int(W * 1.08), int(H * 1.08), fx, fy))
    z = z0 + (z1 - z0) * ease_io(t / dur); w, h = int(W * 1.08 / z * (1 / 1.08) * 1.08 * (1.0 / 1.0)), 0
    cw, ch = base.width / z * (W / base.width) * (base.width / W), 0
    cw = base.width / (z * 1.08 / 1.08); cw = W * 1.08 / z * (1 / 1.08) * 1.0
    cw = base.width / z; ch = base.height / z; x0 = (base.width - cw) / 2; y0 = (base.height - ch) / 2
    return base.transform((W, H), Image.EXTENT, (x0, y0, x0 + cw, y0 + ch), Image.BICUBIC)
def text_layer(lines, size, col=WHITE, font=None, gap=1.12):
    f = (font or BRICO)(size); d = ImageDraw.Draw(Image.new("RGBA", (1, 1))); lh = int(size * gap)
    im = Image.new("RGBA", (W, lh * len(lines) + 40), (0, 0, 0, 0)); dd = ImageDraw.Draw(im)
    for i, l in enumerate(lines): dd.text((540, 20 + lh * i + lh / 2), l, font=f, fill=col, anchor="mm")
    return im
def fade(lay, a): l = lay.copy(); l.putalpha(l.getchannel("A").point(lambda v: int(v * a))); return l
def chip(text, icon=None, size=30, light=True):
    d = ImageDraw.Draw(Image.new("RGBA", (1, 1))); f = I("SemiBold", size); tw = d.textlength(text, font=f); iw = size + 14 if icon else 0
    w, h = int(tw + iw + 44), size + 30; im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); dd = ImageDraw.Draw(im)
    dd.rounded_rectangle((0, 0, w - 1, h - 1), h // 2, fill=(250, 250, 252, 235) if light else (18, 20, 22, 220))
    x = 22
    if icon: dd.text((x + size / 2, h / 2 + 1), ICON.get(icon, icon), font=SYM(size + 4), fill=TEAL if light else LEAF, anchor="mm"); x += iw
    dd.text((x, h / 2), text, font=f, fill=INK if light else WHITE, anchor="lm")
    sh = Image.new("RGBA", (w + 40, h + 40), (0, 0, 0, 0)); ImageDraw.Draw(sh).rounded_rectangle((20, 28, w + 20, h + 28), h // 2, fill=(0, 0, 0, 80))
    out = sh.filter(ImageFilter.GaussianBlur(10)); out.alpha_composite(im, (20, 20)); return out
def end_card(base, t0, now):
    a = ease_io((now - t0) / 0.5); base.alpha_composite(Image.new("RGBA", (W, H), (9, 46, 40, int(255 * a))))
    if a <= 0: return
    p = ease((now - t0 - 0.15) / 0.6); lg = logo(420); base.alpha_composite(fade(lg, p), ((W - lg.width) // 2, int(520 + (1 - p) * 24)))
    q = ease((now - t0 - 1.0) / 0.6); r_ = ease((now - t0 - 1.5) / 0.5)
    if q > 0:
        lay = Image.new("RGBA", (W, 330), (0, 0, 0, 0)); ld = ImageDraw.Draw(lay)
        ld.text((540, 30), "THE OFFER", font=I("SemiBold", 26), fill=LEAF, anchor="mm")
        ld.text((540, 105), "See your new site", font=BRICO(70, 760), fill=WHITE, anchor="mm"); ld.text((540, 185), "before you pay a cent.", font=BRICO(70, 760), fill=WHITE, anchor="mm")
        ld.text((540, 262), "We'll build a custom demo for your business. Free.", font=I("Medium", 32), fill=(214, 230, 224), anchor="mm")
        base.alpha_composite(fade(lay, q), (0, int(960 + (1 - q) * 16)))
    if r_ > 0:
        b = Image.new("RGBA", (320, 88), (0, 0, 0, 0)); bd = ImageDraw.Draw(b); bd.rounded_rectangle((0, 0, 319, 87), 44, fill=WHITE); bd.text((160, 44), 'DM "DEMO"', font=I("Bold", 34), fill=INK, anchor="mm")
        base.alpha_composite(fade(b, r_), ((W - 320) // 2, int(1330 + (1 - r_) * 14)))

# ================= MODE wait =================
DAYS = [(0.0, "Monday, April 7", "6:12"), (3.0, "Tuesday, April 8", "6:09"), (4.5, "Wednesday, April 9", "6:15"), (6.0, "Thursday, April 10", "6:11")]
TURN = 7.5; WAKE5 = 9.3; NOTE = [9.8, 10.6, 11.3, 11.9]; WEND = 13.4; END_W = WEND + 4.6
NOTES = [("New quote request", "Weekly mowing · from your website", "quote", TEAL), ("New quote request", "Land clearing estimate · from your website", "quote", TEAL),
         ("New 5-star review", "\"Lawn has never looked this good\"", "star", (242, 170, 0)), ("Job booked", "Saturday, 8:00 AM", "event", LEAF)]
def lock_bg(dim):
    w = C("wall", lambda: (np.asarray(cover(Image.open(f"{IMG}/hero.webp").convert("RGB"), W, H, 0.3, 0.5)).astype(np.float32) * 0.66))
    wb = C("wallb", lambda: np.asarray(Image.fromarray(w.astype(np.uint8)).filter(ImageFilter.GaussianBlur(36))).astype(np.float32))
    return Image.fromarray((w * dim).astype(np.uint8)).convert("RGBA"), Image.fromarray((wb * dim).astype(np.uint8))
def frame_wait(now):
    day = [d for d in DAYS if now >= d[0]][-1] if now < WAKE5 else (WAKE5, "Friday, April 11", "6:14")
    wake_t = day[0]; wake = ease((now - wake_t) / 0.35) if wake_t > 0 else 1.0
    sleep_ = ease_io((now - (wake_t + 1.15)) / 0.25) if (0 < wake_t < 6.5 or (wake_t == 0 and now > 2.6 and now < 3.0)) else 0
    if wake_t == 0: sleep_ = ease_io((now - 2.75) / 0.25)
    if wake_t == 6.0: sleep_ = ease_io((now - (TURN - 0.3)) / 0.3)
    dim = max(0.0, wake * (1 - sleep_)); dim = 1.0 * dim
    if TURN - 0.05 <= now < WAKE5: dim = 0.0
    base, blurred = lock_bg(max(dim, 0.001)); d = ImageDraw.Draw(base); ta = int(235 * dim)
    if dim > 0.01:
        d.text((540, 560), day[1], font=I("SemiBold", 40), fill=(255, 255, 255, ta), anchor="mm"); d.text((540, 700), day[2], font=ID("Bold", 230), fill=(255, 255, 255, int(225 * dim)), anchor="mm")
    if now < WAKE5 and dim > 0.01 and now > 0.8:
        d.text((540, 1180), "No new notifications", font=I("Medium", 32), fill=(255, 255, 255, int(150 * dim)), anchor="mm")
    if 0.9 < now < TURN - 0.2:     # how long it's been
        k = sum(1 for dd in DAYS if now >= dd[0]); lay = C(("day", k), lambda: chip(f"Day {k} waiting on a referral", "schedule" if False else None, 30, light=False))
        base.alpha_composite(fade(lay, dim * ease((now - max(0.9, DAYS[k - 1][0] + 0.2)) / 0.3)), ((W - lay.width) // 2, 1300))
    if now < 3.0:
        scrim(base, 120, 560, 0.6 * (1 - ease_io((now - 2.55) / 0.35)))
        nb = C("hook", lambda: neon_block("LANDSCAPERS:", "STILL WAITING ON REFERRALS?", "every slow week", (236, 64, 60)))
        base.alpha_composite(fade(nb, ease(now / 0.2) * (1 - ease_io((now - 2.55) / 0.35))), ((W - nb.width) // 2, 230))
    if TURN <= now < WAKE5 + 0.1:  # the turn, on a dark screen
        a = ease((now - TURN) / 0.4) * (1 - ease_io((now - WAKE5 + 0.35) / 0.3)); t = C("turn", lambda: text_layer(["What if your website", "did the asking?"], 76))
        base.alpha_composite(fade(t, a), (0, 820))
    n = sum(1 for t in NOTE if now >= t)
    for i in range(n):
        k = n - 1 - i; p = settle(now - NOTE[i], 0.38); kk = k if i == n - 1 else (k - 1) + settle(now - NOTE[n - 1], 0.38)
        y = 960 + kk * 142 if i != n - 1 else 960 - (1 - p) * 70
        face = C(("n", i), lambda: card_face(*NOTES[i])); glass(base, blurred, face, 540, y, 1.0, min(1, (now - NOTE[i]) / 0.12), tint=(244, 246, 248), tint_a=0.62)
    if now >= WEND: end_card(base, WEND, now)
    return base

# ================= MODE pride =================
SHOTS = [(0.0, "hero.webp", 0.32, 0.5, None), (3.0, "lawn-front.webp", 0.5, 0.5, ("Mowing & maintenance", "check")), (4.25, "beds-myrtle.webp", 0.55, 0.5, ("Landscaping", "check")),
         (5.5, "land-clearing.webp", 0.4, 0.5, ("Land clearing", "check"))]
PH_IN = 6.8; SCR0, SCR1 = 7.6, 11.0; CALL = [(8.2, "Custom-coded", "web", -1, 640), (9.2, "Instant quotes", "quote", 1, 980), (10.2, "Built to rank", "search", -1, 1240)]
PING = 11.5; PEND = 13.3; END_P = PEND + 4.6
def site_strip():
    """Their real mobile homepage, with the sticky call bar cut out so it can stay pinned at the bottom of the screen."""
    def mk():
        im = Image.open(f"{IMG}/turf_mobile_full.png").convert("RGB"); a = np.asarray(im)
        g = (a[:, 600, 1] > 150) & (a[:, 600, 0] < 120) & (a[:, 100, 1] < 80); rows = np.where(g)[0]; rows = rows[(rows > 1000) & (rows < 2600)]
        y0, y1 = (rows.min() - 2, rows.max() + 3) if len(rows) else (0, 0)
        bar = im.crop((0, y0, im.width, y1)) if y1 > y0 else None
        strip = Image.fromarray(np.concatenate([a[:y0], a[y1:]], 0)) if y1 > y0 else im
        return strip, bar
    return C("strip", mk)
PW, PHH = 620, 1300; SW, SH = 584, 1264
def phone_frame():
    def mk():
        im = Image.new("RGBA", (PW, PHH), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        d.rounded_rectangle((0, 0, PW - 1, PHH - 1), 92, fill=(58, 60, 64, 255)); d.rounded_rectangle((4, 4, PW - 5, PHH - 5), 89, fill=(14, 14, 16, 255))
        return im
    return C("pf", mk)
def screen(now, scroll):
    strip, bar = site_strip(); sc = SW / strip.width; vis = int(SH / sc)
    top = int(scroll); crop = C(("crop", top), lambda: strip.crop((0, top, strip.width, top + vis)).resize((SW, SH), Image.BICUBIC)).convert("RGBA")
    d = ImageDraw.Draw(crop); d.rectangle((0, 0, SW, 52), fill=(14, 18, 16, 255)); d.text((48, 28), "2:14", font=I("SemiBold", 24), fill=WHITE, anchor="lm")
    d.rounded_rectangle((SW - 92, 18, SW - 50, 38), 6, outline=WHITE, width=2); d.rectangle((SW - 88, 22, SW - 62, 34), fill=WHITE); d.rounded_rectangle((SW / 2 - 64, 12, SW / 2 + 64, 46), 17, fill=(0, 0, 0))
    if bar is not None: b = bar.resize((SW, int(bar.height * sc)), Image.BICUBIC); crop.paste(b, (0, SH - b.height - 26))
    return crop
def frame_pride(now):
    shot = [s for s in SHOTS if now >= s[0]][-1]; nxt = [s[0] for s in SHOTS if s[0] > shot[0]] + [PH_IN]
    t_in = now - shot[0]; base = kenburns(shot[1], t_in, nxt[0] - shot[0], 1.0, 1.05, shot[2], shot[3]).convert("RGBA")
    if now >= PH_IN:   # the phone rises over a blurred version of the last photo
        bg = C("pbg", lambda: Image.fromarray((np.asarray(photo("land-clearing.webp", fx=0.4).filter(ImageFilter.GaussianBlur(28))).astype(np.float32) * 0.5).astype(np.uint8)).convert("RGBA"))
        base = Image.blend(base, bg, ease_io((now - PH_IN) / 0.35))
    if now < 3.0:
        scrim(base, 120, 560, 0.6 * (1 - ease_io((now - 2.6) / 0.35)))
        nb = C("phook", lambda: neon_block("LANDSCAPERS:", "YOUR WORK IS THIS GOOD", "your website should be too", (52, 226, 110)))
        base.alpha_composite(fade(nb, ease(now / 0.2) * (1 - ease_io((now - 2.6) / 0.35))), ((W - nb.width) // 2, 230))
    if shot[4] and now < PH_IN:
        lay = C(("chip", shot[4][0]), lambda: chip(shot[4][0], shot[4][1], 32)); base.alpha_composite(fade(lay, ease(t_in / 0.25)), (90, 1420))
    if now >= PH_IN - 0.05:
        p = ease((now - PH_IN) / 0.55); cy = 1030 + (1 - p) * 900
        strip, _ = site_strip(); maxs = strip.height - SH / (SW / strip.width) - 10
        sp = ease_io((now - SCR0) / (SCR1 - SCR0)); scroll = min(maxs, sp * 2350)
        ph = phone_frame().copy(); sc = screen(now, scroll); ph.paste(sc, ((PW - SW) // 2, (PHH - SH) // 2), rr((SW, SH), 72))
        buzz = math.exp(-max(0, now - PING) * 9) * 7 * math.sin((now - PING) * 2 * math.pi * 24) if now >= PING else 0
        sh = Image.new("RGBA", (PW + 120, PHH + 120), (0, 0, 0, 0)); ImageDraw.Draw(sh).rounded_rectangle((60, 90, PW + 60, PHH + 90), 92, fill=(0, 0, 0, 120))
        base.alpha_composite(sh.filter(ImageFilter.GaussianBlur(30)), (int(540 - PW / 2 - 60), int(cy - PHH / 2 - 60)))
        px, py = int(540 - PW / 2 + buzz), int(cy - PHH / 2); base.alpha_composite(ph, (px, py))
        if SCR0 - 0.2 < now < SCR1 + 0.2:   # the finger doing the scrolling, as a screen recording shows it
            tp = ((now - SCR0) % 1.15) / 1.15; ty = 1240 - 420 * ease_io(tp); ta = int(110 * min(1, tp / 0.1) * min(1, (1 - tp) / 0.15))
            ImageDraw.Draw(base).ellipse((640 - 40, ty - 40, 640 + 40, ty + 40), fill=(255, 255, 255, ta), outline=(210, 210, 210, ta), width=3)
        for t0, txt, ic, side, y in CALL:
            if now >= t0:
                lay = C(("call", txt), lambda: chip(txt, ic, 30)); a = ease((now - t0) / 0.3) * (1 - ease_io((now - PEND + 0.4) / 0.3))
                x = 70 if side < 0 else W - 80 - lay.width + 20; x = min(x, 900 - lay.width + 20) if y > 1150 and side > 0 else x
                base.alpha_composite(fade(lay, a), (int(x + (1 - a) * 30 * side), int(y)))
        if now >= PING:   # quote request lands on the phone, buzzes and chimes
            blurred = Image.fromarray(np.asarray(base.convert("RGB").filter(ImageFilter.GaussianBlur(24))))
            face = C("pface", lambda: card_face("New quote request", "Landscaping · from your website", "quote", TEAL)); q = settle(now - PING, 0.38)
            glass(base, blurred, face, 540 + buzz, py + 150 + (1 - q) * -60, 0.6, min(1, (now - PING) / 0.12), tint=(244, 246, 248), tint_a=0.66)
    if now >= PEND: end_card(base, PEND, now)
    return base

def compose(now):
    now = max(0.0, now)   # motion-blur samples never reach before the first frame
    return (frame_wait(now) if MODE == "wait" else frame_pride(now)).convert("RGB")
def frame(now):
    if SUB > 1: acc = sum(np.asarray(compose(now + (k / (SUB - 1) - 0.5) / FPS * 0.5)).astype(np.float32) for k in range(SUB)) / SUB
    else: acc = np.asarray(compose(now)).astype(np.float32)
    return Image.fromarray(np.clip(acc, 0, 255).astype(np.uint8))

# ---------- sound (modelled, from handled_v2) ----------
def click(g=0.3): n = int(SR * 0.08); return g * (hv.bandnoise(n, 1800, 7000) * hv.env(n, 0.0004, 320) * 0.7 + hv.modal(2200, [1, 1.7], [0.4, 0.2], [120, 160], 0.08))
def shutter(g=0.3): n = int(SR * 0.16); a = click(g); b = click(g * 0.7); out = np.zeros(n); out[:len(a)] += a; o = int(SR * 0.055); out[o:o + len(b)] += b[: n - o]; return out
def swish(g=0.12, d=3.4): n = int(SR * d); t = np.arange(n) / SR; return g * hv.bandnoise(n, 300, 3000) * (0.4 + 0.6 * np.abs(np.sin(np.pi * t / 1.15))) * np.minimum(1, t / 0.2) * np.minimum(1, (d - t) / 0.3)
def audio():
    dur = END_W if MODE == "wait" else END_P; a = np.zeros(int(SR * (dur + 1)))
    def add(t, s): i = int(t * SR); a[i:i + len(s)] += s[: len(a) - i]
    if MODE == "wait":
        for t, *_ in DAYS[1:]: add(t, click(0.32))           # the screen waking, and nothing else
        add(TURN - 0.25, click(0.25)); add(TURN + 0.1, hv.swell(0.3, 1.4)); add(WAKE5, click(0.32))
        for t in NOTE: add(t, hv.ding(0.34)); add(t + 0.02, hv.vibrate(0.36, (0.34,)))
        add(WEND, hv.swell(0.32))
    else:
        for t, *_ in SHOTS[1:]: add(t, shutter(0.3))
        add(PH_IN, hv.swell(0.22, 0.7)); add(SCR0, swish(0.1, SCR1 - SCR0))
        for t0, *_ in CALL: add(t0, hv.tock(0.3))
        add(PING, hv.ding(0.36)); add(PING + 0.02, hv.vibrate(0.4, (0.34,))); add(PEND, hv.swell(0.32))
    a = hv.reverb(a[: int(SR * dur)]); a += np.random.default_rng(9).normal(0, 1, len(a)) * 10 ** (-58 / 20)
    pk = np.abs(a).max(); return (a / pk * 0.8).astype(np.float32)
if __name__ == "__main__":
    if sys.argv[1] == "stills":
        for t in sys.argv[3:]: frame(float(t)).save(f"{sys.argv[2]}_{t}.jpg", quality=90)
    else:
        out = sys.argv[2]; wav = out + ".wav"; dur = END_W if MODE == "wait" else END_P
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-", wav], input=audio().tobytes(), check=True)
        enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-i", wav, "-map", "0:v", "-map", "1:a", "-c:v", "libx264", "-preset", "veryfast", "-qp", "0", "-pix_fmt", "yuv444p", "-c:a", "pcm_s16le", out], stdin=subprocess.PIPE)
        for i in range(int(dur * FPS)): enc.stdin.write(frame(i / FPS).tobytes())
        enc.stdin.close(); enc.wait()

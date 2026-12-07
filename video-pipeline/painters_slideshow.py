"""Painters slideshow reel: "Why the cheap bid wins" (plan stills).
Graphics are drawn per beat over real job photos. Run: python paint.py stills <outdir>"""
import os, sys, math, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageOps

R = "/tmp/claude-0/-home-user-Vital-Growth-Visionaries/406d8539-2a61-5ed6-b0d0-ca539ffc1f09/scratchpad"
P = f"{R}/paint/img"; W, H = 1080, 1920
def F(n, s): return ImageFont.truetype(f"{R}/fonts/{n}.ttf", s)
B = lambda s: F("Montserrat-700", s); SB = lambda s: F("Montserrat-600", s); MONO = lambda s: F("PlexMono", s); ARCH = lambda s: F("Archivo", s)
TEAL = (10, 142, 137); YEL = (255, 214, 10); RED = (229, 56, 59); INK = (22, 22, 26); PAPER = (251, 248, 241); BLUE = (10, 132, 255)

# ---------- photos ----------
BLUR = {  # privacy: street numbers and the client's name/phone on shirts (fractions of the photo)
    "23yrnew1.webp": [(0.12, 0.27, 0.19, 0.38), (0.78, 0.45, 0.85, 0.50)],
    "23yrold2.webp": [(0.15, 0.17, 0.22, 0.25), (0.62, 0.62, 0.68, 0.66)],
    "pressure-washing-siding.webp": [(0.22, 0.38, 0.55, 0.60)],
    "crew-painting-exterior-mural.webp": [(0.33, 0.36, 0.50, 0.50), (0.57, 0.38, 0.70, 0.50)],
}
_ph = {}
def photo(name):
    if name not in _ph:
        im = Image.open(f"{P}/{name}").convert("RGB")
        if max(im.size) > 2400: im.thumbnail((2400, 2400), Image.LANCZOS)
        for (x0, y0, x1, y1) in BLUR.get(name, []):
            box = tuple(int(v) for v in (x0 * im.width, y0 * im.height, x1 * im.width, y1 * im.height))
            im.paste(im.crop(box).filter(ImageFilter.GaussianBlur(max(8, (box[2] - box[0]) // 8))), box)
        _ph[name] = im
    return _ph[name]
def cover(im, w, h, fx=0.5, fy=0.5):
    s = max(w / im.width, h / im.height); im2 = im.resize((math.ceil(im.width * s), math.ceil(im.height * s)), Image.LANCZOS)
    x = int((im2.width - w) * fx); y = int((im2.height - h) * fy); return im2.crop((x, y, x + w, y + h))
def backdrop(name, fx=0.5, fy=0.5, dark=0.45, blur=0):
    im = cover(photo(name), W, H, fx, fy)
    if blur: im = im.filter(ImageFilter.GaussianBlur(blur))
    a = np.asarray(im).astype(np.float32); y = np.linspace(0, 1, H)[:, None, None]
    shade = dark + 0.25 * np.clip((0.22 - y) / 0.22, 0, 1) + 0.30 * np.clip((y - 0.70) / 0.30, 0, 1)   # darker top band and caption area
    return Image.fromarray(np.clip(a * (1 - shade), 0, 255).astype(np.uint8)).convert("RGBA")

# ---------- drawing helpers ----------
def shadow(base, box, r, blur=26, a=130, dy=16):
    s = Image.new("L", base.size, 0); ImageDraw.Draw(s).rounded_rectangle((box[0], box[1] + dy, box[2], box[3] + dy), r, fill=a)
    base.alpha_composite(Image.merge("RGBA", (Image.new("L", base.size, 0),) * 3 + (s.filter(ImageFilter.GaussianBlur(blur)),)))
def place(base, layer, cx, cy, rot=0):
    if rot: layer = layer.rotate(rot, resample=Image.BICUBIC, expand=True)
    base.alpha_composite(layer, (int(cx - layer.width / 2), int(cy - layer.height / 2)))
def with_shadow(layer, r=24, blur=24, a=130, dy=16, pad=60):
    out = Image.new("RGBA", (layer.width + 2 * pad, layer.height + 2 * pad), (0, 0, 0, 0))
    m = Image.new("L", out.size, 0); ImageDraw.Draw(m).rounded_rectangle((pad + 6, pad + dy, pad + layer.width - 6, pad + layer.height + dy), r, fill=a)
    out.putalpha(m.filter(ImageFilter.GaussianBlur(blur))); out.alpha_composite(layer, (pad, pad)); return out
def rr_mask(sz, r):
    m = Image.new("L", sz, 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, sz[0] - 1, sz[1] - 1), r, fill=255); return m
def paper(w, h, tint=PAPER, r=14, seed=1):
    g = np.random.default_rng(seed).normal(0, 4.5, (h, w, 1)).astype(np.float32)
    a = np.clip(np.array(tint, np.float32) + g, 0, 255).astype(np.uint8); im = Image.fromarray(a).convert("RGBA"); im.putalpha(rr_mask((w, h), r)); return im
def text_w(d, t, f): return d.textlength(t, font=f)

# ---------- components ----------
def magnet(col):
    m = Image.new("RGBA", (56, 56), (0, 0, 0, 0)); d = ImageDraw.Draw(m)
    d.ellipse((4, 6, 52, 54), fill=(0, 0, 0, 90)); d.ellipse((4, 2, 52, 50), fill=col + (255,)); d.ellipse((14, 9, 30, 21), fill=(255, 255, 255, 120)); return m
def slip(name, price, mag, highlight=False, mine=False, dim=0.0, tag=None, xs=()):
    w, h = 290, 430; im = paper(w, h, seed=len(name)); d = ImageDraw.Draw(im)
    d.text((24, 40), "ESTIMATE", font=MONO(18), fill=(130, 126, 118)); d.text((24, 64), name, font=B(30), fill=INK)
    d.line((24, 112, w - 24, 112), fill=(205, 200, 190), width=2)
    rows = ["Exterior repaint", "2 coats", "Labor + paint"]
    for i, r in enumerate(rows):
        y = 132 + i * 44
        if highlight and r == "2 coats":
            hl = Image.new("RGBA", im.size, (0, 0, 0, 0)); ImageDraw.Draw(hl).rounded_rectangle((18, y - 6, 24 + text_w(d, r, MONO(22)) + 10, y + 32), 6, fill=YEL + (150,)); im.alpha_composite(hl); d = ImageDraw.Draw(im)
        d.text((24, y), r, font=MONO(22), fill=INK)
    d.line((24, 280, w - 24, 280), fill=(205, 200, 190), width=2); d.text((24, 300), "TOTAL", font=MONO(18), fill=(130, 126, 118))
    d.text((24, 326), price, font=B(52), fill=TEAL if mine else INK)
    if mine: d.rounded_rectangle((w - 96, 40, w - 22, 72), 16, fill=TEAL); d.text((w - 59, 56), "You", font=B(20), fill=(255, 255, 255), anchor="mm")
    if dim:
        g = ImageOps.grayscale(im.convert("RGB")).convert("RGBA"); g.putalpha(im.getchannel("A")); im = Image.blend(im, g, dim)
        sh = Image.new("RGBA", im.size, (0, 0, 0, int(110 * dim))); sh.putalpha(Image.eval(im.getchannel("A"), lambda v: int(v * 0.45 * dim))); im.alpha_composite(sh)
    out = Image.new("RGBA", (w, h + 26), (0, 0, 0, 0)); out.alpha_composite(im, (0, 26)); out.alpha_composite(magnet(mag), (w // 2 - 28, 0))
    if tag:
        d = ImageDraw.Draw(out); tw = text_w(d, tag, B(26)) + 40; d.rounded_rectangle(((w - tw) / 2, 230, (w + tw) / 2, 278), 24, fill=INK); d.text((w / 2, 254), tag, font=B(26), fill=(255, 255, 255), anchor="mm")
    return with_shadow(out, 14, 18, 120, 12, 40)
def stamp(word, col=RED, size=64, rot=-12):
    f = ARCH(size); d = ImageDraw.Draw(Image.new("RGBA", (1, 1))); tw = int(text_w(d, word, f)) + 56; th = size + 44
    im = Image.new("RGBA", (tw, th), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((4, 4, tw - 4, th - 4), 14, outline=col + (255,), width=7); d.text((tw / 2, th / 2 + 2), word, font=f, fill=col + (255,), anchor="mm")
    grit = (np.random.default_rng(3).random((th, tw)) > 0.18).astype(np.uint8) * 255; a = np.asarray(im.getchannel("A")).astype(np.uint16) * grit // 255
    im.putalpha(Image.fromarray(a.astype(np.uint8))); return im.rotate(rot, resample=Image.BICUBIC, expand=True)
def bubble(text, left=True, maxw=620, label=None):
    f = SB(38); d = ImageDraw.Draw(Image.new("RGBA", (1, 1))); words = text.split(); lines = [""]
    for wd in words:
        t = (lines[-1] + " " + wd).strip()
        if text_w(d, t, f) > maxw - 60 and lines[-1]: lines.append(wd)
        else: lines[-1] = t
    bw = int(max(text_w(d, l, f) for l in lines)) + 60; bh = 50 * len(lines) + 36; lab = 34 if label else 0
    im = Image.new("RGBA", (bw + 20, bh + 20 + lab), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    fill, ink = ((235, 235, 238), INK) if left else (BLUE, (255, 255, 255))
    if label: d.text((14 if left else bw + 6, 0), label, font=SB(24), fill=(235, 235, 238), anchor="la" if left else "ra")
    x0 = 0 if left else 20; d.rounded_rectangle((x0, lab, x0 + bw, lab + bh), 34, fill=fill)
    tx = x0 + 6 if left else x0 + bw - 6; d.polygon([(tx - 2, lab + bh - 34), (tx + (-16 if left else 16), lab + bh + 10), (tx + (22 if left else -22), lab + bh - 12)], fill=fill)
    for i, l in enumerate(lines): d.text((x0 + 30, lab + 18 + i * 50), l, font=f, fill=ink)
    return with_shadow(im, 34, 20, 100, 10, 40)
def white_card(lines, size=58, pad=(46, 30), maxw=900, accent=None):
    d = ImageDraw.Draw(Image.new("RGBA", (1, 1))); f = B(size); lh = int(size * 1.22)
    bw = int(max(text_w(d, l, f) for l in lines)) + 2 * pad[0]; bh = lh * len(lines) + 2 * pad[1] - int(size * 0.2)
    im = Image.new("RGBA", (bw, bh), (0, 0, 0, 0)); d = ImageDraw.Draw(im); d.rounded_rectangle((0, 0, bw - 1, bh - 1), 22, fill=(255, 255, 255, 255))
    for i, l in enumerate(lines):
        x = pad[0]; y = pad[1] + i * lh
        for part in l.split("|"):
            col = accent if (accent and part.startswith("*")) else INK; part = part.lstrip("*"); d.text((x, y), part, font=f, fill=col); x += text_w(d, part, f)
    return with_shadow(im, 22, 22, 120, 14, 50)
def title_band(text="Painters: why the cheap bid wins"):
    d = ImageDraw.Draw(Image.new("RGBA", (1, 1))); f = B(34); tw = int(text_w(d, text, f)) + 56
    im = Image.new("RGBA", (tw, 66), (0, 0, 0, 0)); d = ImageDraw.Draw(im); d.rounded_rectangle((0, 0, tw - 1, 65), 33, fill=(255, 255, 255, 240))
    d.text((tw / 2, 33), text, font=f, fill=INK, anchor="mm"); return with_shadow(im, 33, 14, 90, 6, 30)
def fix_card(n, locked=False, sub=None):
    w, h = 400, 150 if not sub else 196; im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, w - 1, h - 1), 26, fill=(TEAL if not locked else (38, 40, 46)) + (255,))
    d.text((w / 2, 75), f"Fix #{n}", font=B(64), fill=(255, 255, 255) if not locked else (150, 154, 160), anchor="mm")
    if locked:  # padlock
        x, y = w - 64, 30; d.rounded_rectangle((x, y + 22, x + 40, y + 56), 6, fill=(150, 154, 160)); d.arc((x + 6, y, x + 34, y + 40), 180, 360, fill=(150, 154, 160), width=6)
    if sub: d.rounded_rectangle((24, 136, w - 24, 180), 22, fill=YEL); d.text((w / 2, 158), sub, font=B(24), fill=INK, anchor="mm")
    return with_shadow(im, 26, 22, 120, 14, 50)
def play_icon(d, cx, cy, r=46):
    d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=(255, 255, 255, 235)); d.polygon([(cx - r * 0.32, cy - r * 0.45), (cx - r * 0.32, cy + r * 0.45), (cx + r * 0.5, cy)], fill=INK + (255,))
def phone(text, thumb_name, dur="2:04", sender="New booking"):
    w, h = 560, 900; im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, w - 1, h - 1), 70, fill=(18, 18, 20, 255)); d.rounded_rectangle((16, 16, w - 17, h - 17), 58, fill=(255, 255, 255, 255))
    d.rounded_rectangle((w / 2 - 70, 30, w / 2 + 70, 66), 18, fill=(18, 18, 20, 255))
    d.text((w / 2, 110), sender, font=B(28), fill=INK, anchor="mm"); d.text((w / 2, 146), "Text message · now", font=SB(20), fill=(140, 140, 146), anchor="mm")
    f = SB(28); words = text.split(); lines = [""]
    for wd in words:
        t = (lines[-1] + " " + wd).strip()
        if text_w(d, t, f) > 380 and lines[-1]: lines.append(wd)
        else: lines[-1] = t
    bh = 40 * len(lines) + 30; x1 = w - 40; x0 = x1 - 440
    d.rounded_rectangle((x0, 190, x1, 190 + bh), 28, fill=BLUE); [d.text((x0 + 26, 205 + i * 40), l, font=f, fill=(255, 255, 255)) for i, l in enumerate(lines)]
    ty = 190 + bh + 24; tw_, th_ = 440, 300; t = cover(photo(thumb_name), tw_, th_, 0.6, 0.4).convert("RGBA")
    dd = ImageDraw.Draw(t); play_icon(dd, tw_ / 2, th_ / 2); dd.rounded_rectangle((tw_ - 96, th_ - 52, tw_ - 16, th_ - 16), 12, fill=(0, 0, 0, 170)); dd.text((tw_ - 56, th_ - 34), dur, font=B(22), fill=(255, 255, 255), anchor="mm")
    im.paste(t, (x0, ty), rr_mask((tw_, th_), 22)); return with_shadow(im, 70, 30, 150, 20, 70)
def checklist(title, items, ticked=99, x_mode=False):
    w = 760; h = 110 + 78 * len(items); im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, w - 1, h - 1), 26, fill=(255, 255, 255, 255)); d.text((40, 34), title, font=B(38), fill=INK)
    for i, it in enumerate(items):
        y = 104 + i * 78; on = i < ticked; c = RED if x_mode else (46, 160, 67)
        d.rounded_rectangle((40, y, 88, y + 48), 12, fill=(c if on else (225, 225, 228)) + (255,))
        if on and not x_mode: d.line([(52, y + 25), (62, y + 36), (78, y + 14)], fill=(255, 255, 255), width=7, joint="curve")
        if on and x_mode: d.line([(54, y + 12), (74, y + 36)], fill=(255, 255, 255), width=7); d.line([(74, y + 12), (54, y + 36)], fill=(255, 255, 255), width=7)
        d.text((110, y + 4), it, font=SB(34), fill=INK if on else (160, 160, 166))
    return with_shadow(im, 26, 24, 130, 14, 50)
def scope_sheet(show_ba=False):
    w, h = 860, 1060; im = paper(w, h, seed=9, r=18); d = ImageDraw.Draw(im)
    d.text((44, 36), "ITEMIZED QUOTE", font=MONO(22), fill=(130, 126, 118)); d.text((44, 66), "Exterior repaint", font=B(44), fill=INK)
    d.rounded_rectangle((w - 230, 40, w - 40, 82), 21, fill=TEAL); d.text((w - 135, 61), "Your company", font=B(22), fill=(255, 255, 255), anchor="mm")
    if show_ba:
        bw, bh = w - 88, 330; old = cover(photo("23yrold2.webp"), bw, bh, 0.5, 0.55); new = cover(photo("23yrnew1.webp"), bw, bh, 0.5, 0.55)
        half = new.copy(); half.paste(old.crop((0, 0, bw // 2, bh)), (0, 0)); half = half.convert("RGBA"); dd = ImageDraw.Draw(half)
        dd.line((bw // 2, 0, bw // 2, bh), fill=(255, 255, 255), width=6); dd.ellipse((bw // 2 - 30, bh // 2 - 30, bw // 2 + 30, bh // 2 + 30), fill=(255, 255, 255)); dd.text((bw // 2, bh // 2), "<>", font=B(24), fill=INK, anchor="mm")
        for lab, x in (("BEFORE", 18), ("AFTER", bw - 18)): tw = text_w(dd, lab, B(22)) + 28; xx = x if lab == "BEFORE" else x - tw; dd.rounded_rectangle((xx, 18, xx + tw, 56), 19, fill=(0, 0, 0, 170)); dd.text((xx + tw / 2, 37), lab, font=B(22), fill=(255, 255, 255), anchor="mm")
        im.paste(half, (44, 120), rr_mask((bw, bh), 18)); d = ImageDraw.Draw(im)
    else:
        for k, (nm, lab, fx, fy) in enumerate((("pressure-washing-siding.webp", "Pressure wash", 0.4, 0.55), ("crew-painting-exterior-mural.webp", "Scrape + prime", 0.6, 0.45))):
            tw_, th_ = 375, 300; t = cover(photo(nm), tw_, th_, fx, fy).convert("RGBA"); dd = ImageDraw.Draw(t)
            lw = text_w(dd, lab, B(22)) + 28; dd.rounded_rectangle((14, th_ - 54, 14 + lw, th_ - 16), 19, fill=(0, 0, 0, 170)); dd.text((14 + lw / 2, th_ - 35), lab, font=B(22), fill=(255, 255, 255), anchor="mm")
            im.paste(t, (44 + k * 397, 130), rr_mask((tw_, th_), 18))
        d = ImageDraw.Draw(im)
    items = ["Pressure wash all siding", "Scrape, sand, prime bare wood", "2 coats, product named", "Written scope + warranty", "Licensed + insured (certificate)"]
    for i, it in enumerate(items):
        y = 478 + i * 64; d.rounded_rectangle((44, y, 84, y + 40), 10, fill=(46, 160, 67)); d.line([(54, y + 21), (62, y + 30), (76, y + 11)], fill=(255, 255, 255), width=6)
        d.text((104, y + 2), it, font=SB(31), fill=INK)
    vy = 806; d.rounded_rectangle((44, vy, w - 44, vy + 96), 22, fill=(238, 244, 243)); play_icon(d, 100, vy + 48, 30); d.text((150, vy + 26), "60-second walkthrough video", font=B(30), fill=INK)
    d.line((44, 930, w - 44, 930), fill=(205, 200, 190), width=2); d.text((44, 952), "TOTAL", font=MONO(20), fill=(130, 126, 118)); d.text((w - 44, 940), "$6,200", font=B(64), fill=TEAL, anchor="ra")
    return with_shadow(im, 18, 26, 140, 18, 60)
def neon_text(text, size, col, glow=True, stroke=6, maxw=900):
    f = ARCH(size); d = ImageDraw.Draw(Image.new("RGBA", (1, 1)))
    while d.textlength(text, font=f) > maxw: size -= 2; f = ARCH(size)
    l, t_, r, b = d.textbbox((0, 0), text, font=f, stroke_width=stroke); pad = 60 if glow else 10
    im = Image.new("RGBA", (r - l + 2 * pad, b - t_ + 2 * pad), (0, 0, 0, 0))
    if glow:
        g = Image.new("RGBA", im.size, (0, 0, 0, 0)); ImageDraw.Draw(g).text((pad - l, pad - t_), text, font=f, fill=col + (255,))
        halo = g.filter(ImageFilter.GaussianBlur(22)); a = np.asarray(halo).copy(); a[..., 3] = np.clip(a[..., 3] * 1.3, 0, 255); im.alpha_composite(Image.fromarray(a)); im.alpha_composite(g.filter(ImageFilter.GaussianBlur(7)))
    face = tuple(min(255, int(c * 0.8 + 255 * 0.2)) for c in col) if glow else col
    ImageDraw.Draw(im).text((pad - l, pad - t_), text, font=f, fill=face + (255,), stroke_width=stroke, stroke_fill=(10, 14, 12, 255)); return im
HOOKS = {"A": ("PAINTERS:", "YOU ALREADY LOST", "if your quote looks like this", RED),
         "B": ("PAINTERS:", "GET PICKED AT $2K MORE", "without dropping your price", (46, 232, 106)),
         "C": ("PAINTERS:", "WHY DID SHE PICK HIM?", "when you know he skips the prep", YEL)}
def neon_block(v):
    kick, main, sub, col = HOOKS[v]; a = neon_text(kick, 44, (255, 255, 255), False, 5); b = neon_text(main, 104, col, True, 6); c = neon_text(sub, 52, (255, 255, 255), False, 6)
    im = Image.new("RGBA", (W, a.height + b.height + c.height - 120), (0, 0, 0, 0))
    im.alpha_composite(b, ((W - b.width) // 2, a.height - 70)); im.alpha_composite(a, ((W - a.width) // 2, 0)); im.alpha_composite(c, ((W - c.width) // 2, a.height + b.height - 140)); return im.crop(im.getbbox())
def caption(base, words, hi, y=1452):
    """Trial-reel caption: one line, the spoken word in pop yellow and slightly larger; kept inside x 180-900."""
    sz = 56
    while True:
        f = B(sz); fh = B(sz + 6); d = ImageDraw.Draw(base); sp = text_w(d, " ", f)
        if sum(text_w(d, w_, f) for w_ in words) + sp * (len(words) - 1) + 12 <= 720 or sz <= 40: break
        sz -= 2
    ws = [(wd, fh if i == hi else f) for i, wd in enumerate(words)]; tot = sum(text_w(d, w_, f_) for w_, f_ in ws) + sp * (len(ws) - 1)
    x = 540 - tot / 2
    for i, (wd, f_) in enumerate(ws):
        d.text((x, y + (0 if i != hi else -4)), wd, font=f_, fill=YEL if i == hi else (255, 255, 255), stroke_width=6, stroke_fill=(0, 0, 0)); x += text_w(d, wd, f_) + sp

# ---------- the beats (final state of each) ----------
SLIPS = [("Painter A", "$4,200", (220, 60, 60)), ("Painter B", "$4,900", (60, 110, 220)), ("You", "$6,200", TEAL)]
def fridge(im, y=640, hl=False, picked=None, dim_you=0, you_tag=None, xs=False, rich=False):
    for i, (n, p, m) in enumerate(SLIPS):
        cx = 220 + i * 320; rot = (-3, 2, -1)[i]
        if i == 2 and rich:
            sm = scope_sheet(); sm = sm.resize((int(sm.width * 0.37), int(sm.height * 0.37)), Image.LANCZOS); place(im, sm, cx + 6, y + 30, rot); continue
        s = slip(n if i < 2 else "Your company", p, m, hl, mine=(i == 2), dim=(dim_you if i == 2 else (0.55 if (picked == 2 and i < 2) else 0)), tag=(you_tag if i == 2 else None))
        place(im, s, cx, y, rot)
        if xs and i < 2:
            st = stamp("X", RED, 150, 0); place(im, st, cx, y - 20)
    if picked is not None: place(im, stamp("PICKED", RED if picked == 0 else (46, 160, 67), 62, -12), 220 + picked * 320, y + 120)
def beat(n, v="A"):
    if n == 1:
        im = backdrop("23yrold1.webp", 0.5, 0.5, 0.35); place(im, neon_block(v), 540, 430)
        for i, (nm, p, m) in enumerate(SLIPS): place(im, slip(nm if i < 2 else "Your company", p, m, mine=i == 2), 260 + i * 280, 980 + (i == 1) * 30, (-9, 3, 10)[i])
        caption(im, {"A": (["if", "your", "quote", "looks", "like", "this"], 2), "B": (["get", "picked", "at", "two", "grand", "more"], 1), "C": (["why", "did", "she", "pick", "him?"], 3)}[v][0], {"A": 2, "B": 1, "C": 3}[v]); return im
    if n == 2:
        im = backdrop("interior-kitchen-gray-walls.webp", 0.5, 0.35, 0.40); place(im, title_band(), 540, 310); fridge(im)
        caption(im, ["three", "quotes", "on", "the", "fridge"], 1); return im
    if n == 3:
        im = backdrop("interior-kitchen-gray-walls.webp", 0.5, 0.35, 0.48); place(im, title_band(), 540, 310); fridge(im)
        place(im, bubble("Why is this one $2,000 more?", True, label="Wife"), 430, 1040); caption(im, ["two", "grand", "more?"], 1); return im
    if n == 4:
        im = backdrop("interior-kitchen-gray-walls.webp", 0.5, 0.35, 0.48); place(im, title_band(), 540, 310); fridge(im, hl=True)
        place(im, bubble("No idea. They all say 2 coats.", False, label="Husband"), 620, 1040); caption(im, ["they", "all", "say", "two", "coats"], 3); return im
    if n == 5:
        im = backdrop("interior-kitchen-gray-walls.webp", 0.5, 0.35, 0.50); place(im, title_band(), 540, 310); fridge(im, hl=True, picked=0, dim_you=0.8)
        caption(im, ["cheapest", "one", "wins"], 0); return im
    if n == 6:
        im = backdrop("23yrold2.webp", 0.5, 0.5, 0.55); place(im, title_band(), 540, 310)
        place(im, white_card(["You didn't lose", "on |*price."], 62, accent=RED), 540, 520)
        place(im, slip("Your company", "$6,200", TEAL, mine=True, tag="STRANGER", dim=0.3), 540, 950, -3)
        caption(im, ["you", "showed", "up", "as", "a", "stranger"], 5); return im
    if n == 7:
        im = backdrop("23yrold2.webp", 0.5, 0.5, 0.60); place(im, title_band(), 540, 310)
        place(im, fix_card(1), 330, 700); place(im, fix_card(2, True, "Where the money's made"), 750, 720)
        caption(im, ["where", "the", "money's", "made"], 2); return im
    if n == 8:
        im = backdrop("crew-painting-exterior-mural.webp", 0.6, 0.5, 0.45, 10); place(im, title_band(), 540, 310)
        place(im, fix_card(1), 540, 450); place(im, phone("Hi Sarah, it's Mike. Here's a 2-minute video before your walkthrough.", "crew-painting-exterior-mural.webp"), 540, 1000)
        caption(im, ["a", "two-minute", "video", "from", "you"], 1); return im
    if n == 9:
        im = backdrop("crew-painting-exterior-mural.webp", 0.6, 0.5, 0.55, 14); place(im, title_band(), 540, 310)
        ph = phone("Hi Sarah, it's Mike. Here's a 2-minute video before your walkthrough.", "crew-painting-exterior-mural.webp"); ph = ph.resize((int(ph.width * 0.62), int(ph.height * 0.62)), Image.LANCZOS); place(im, ph, 300, 760)
        place(im, checklist("In the video", ["Who we are", "What happens at the walkthrough", "Both decision-makers home"], 3), 560, 1060)
        caption(im, ["both", "decision-makers", "home"], 1); return im
    if n == 10:
        im = backdrop("interior-kitchen-gray-walls.webp", 0.5, 0.35, 0.55); place(im, title_band(), 540, 310)
        place(im, checklist("3 mistakes hiring a painter", ["Cheapest bid = skipped prep", "No written scope", "No proof of insurance"], 3, x_mode=True), 540, 610)
        for i in range(2): place(im, slip(SLIPS[i][0], SLIPS[i][1], SLIPS[i][2], dim=0.3), 320 + i * 380, 1060, (-4, 3)[i]); place(im, stamp("X", RED, 150, 0), 320 + i * 380, 1040)
        caption(im, ["graded", "against", "yours"], 0); return im
    if n == 11:
        im = backdrop("pressure-washing-siding.webp", 0.5, 0.35, 0.50, 12); place(im, title_band(), 540, 310)
        place(im, fix_card(2), 290, 440); sh = scope_sheet(); sh = sh.resize((int(sh.width * 0.86), int(sh.height * 0.86)), Image.LANCZOS); place(im, sh, 540, 940)
        caption(im, ["an", "itemized", "quote"], 1); return im
    if n == 12:
        im = backdrop("pressure-washing-siding.webp", 0.5, 0.35, 0.55, 12); place(im, title_band(), 540, 310)
        sh = scope_sheet(True); sh = sh.resize((int(sh.width * 0.86), int(sh.height * 0.86)), Image.LANCZOS); place(im, sh, 540, 880)
        caption(im, ["show", "the", "proof"], 2); return im
    if n == 13:
        im = backdrop("23yrnew1.webp", 0.5, 0.5, 0.35); place(im, title_band(), 540, 310); fridge(im, y=700, picked=2, rich=True)
        place(im, bubble("This one actually explains it.", True, label="Wife"), 440, 1110); caption(im, ["your", "quote", "answers", "for", "you"], 2); return im
    if n == 14:
        im = backdrop("23yrnew1.webp", 0.5, 0.5, 0.55, 6)
        place(im, white_card(['Comment |*"CLOSE"'], 76, accent=TEAL), 540, 760); place(im, white_card(["and I'll send you both", "scripts, word for word"], 44), 540, 960)
        caption(im, ["comment", "close"], 1); return im
BEATS = [(1, "0:00", "Hook (warning, red). Faded house; three quotes fan in", "Painters: if your quote looks like this, you already lost the job."),
         (2, "0:04", "Kitchen. Three estimates pinned with magnets, all say \"2 coats\"", "It's 8pm. Three painting quotes are on the fridge."),
         (3, "0:07", "Text bubble pops in", "His wife asks, \"why is this one two grand more?\""),
         (4, "0:10", "Husband's bubble; highlighter swipes \"2 coats\" on all three", "He shrugs. \"They all say two coats.\""),
         (5, "0:13", "PICKED stamp slams onto $4,200; yours goes grey", "Cheapest one wins."),
         (6, "0:15", "Faded house. Card; your quote gets a STRANGER tag", "You didn't lose on price. You lost because you showed up as a stranger."),
         (7, "0:20", "Fix #1 and a locked Fix #2 (open loop)", "Two fixes. And the second one is where the money's made."),
         (8, "0:23", "Crew photo. Phone gets an auto-text with a video", "Fix one: the second they book, they get a two-minute video from you. Automatically."),
         (9, "0:28", "Checklist ticks in beside the phone", "Who you are, what happens at the walkthrough, and to have both decision-makers home."),
         (10, "0:32", "3 mistakes card; the other quotes get red X's", "Then the three mistakes people make hiring a painter. Now every other quote gets graded against yours."),
         (11, "0:38", "Pressure-washing photo. Fix #2: itemized quote with prep photos", "Fix two: before you leave, record a sixty-second walkthrough and text it with an itemized quote."),
         (12, "0:43", "Before/after slider of the same house drops into the quote", "Show the prep. Show the proof."),
         (13, "0:46", "Repainted house. Back on the fridge; yours is now the full sheet; PICKED moves to yours", "Now when she asks why you're more, your quote answers for you."),
         (14, "0:50", "Comment CLOSE card; cut on the last word (about 0:53)", "Comment close, and I'll send you both scripts, word for word.")]
if __name__ == "__main__":
    out = sys.argv[2]; os.makedirs(out, exist_ok=True); v = os.environ.get("HOOK", "A")
    for n, *_ in BEATS: beat(n, v).convert("RGB").save(f"{out}/beat{n:02d}.jpg", quality=92)

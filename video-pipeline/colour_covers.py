"""Colour-rule reel: three trial-reel covers (warning red / result green / curiosity yellow).
House hook style: small white kicker, one big extra-wide line in the colour with a neon glow, white line under, Archivo at 125% width.
Text stays inside the 3:4 grid crop (y 240-1680) and x 80-1000. Usage: python colour_covers.py <out_dir>"""
import sys, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
S = "/tmp/claude-0/-home-user-Vital-Growth-Visionaries/406d8539-2a61-5ed6-b0d0-ca539ffc1f09/scratchpad"
W, H = 1080, 1920
def AW(size, wght):
    f = ImageFont.truetype(f"{S}/fonts2/ArchivoW.ttf", size); f.set_variation_by_axes([wght, 125]); return f
def IN(size, w="Bold"): return ImageFont.truetype(f"/usr/share/fonts/opentype/inter/Inter-{w}.otf", size)
RED, GREEN, YEL, WHITE = (255, 59, 48), (52, 199, 89), (255, 214, 10), (255, 255, 255)
GUN, ORANGE, ICE, NAVY, EBLUE, LINEN, FBLACK, TGREEN = (22, 28, 34), (254, 106, 0), (229, 241, 250), (20, 35, 63), (10, 98, 228), (244, 246, 241), (16, 21, 18), (54, 184, 75)

def fit(text, wght, size, maxw):
    while size > 20 and ImageDraw.Draw(Image.new("L", (1, 1))).textlength(text, font=AW(size, wght)) > maxw: size -= 2
    return AW(size, wght)
def text_layer(text, font, col, glow=None, stroke=0):
    d = ImageDraw.Draw(Image.new("L", (1, 1))); l, t, r, b = d.textbbox((0, 0), text, font=font, stroke_width=stroke)
    pad = 70; im = Image.new("RGBA", (r - l + 2 * pad, b - t + 2 * pad), (0, 0, 0, 0))
    if glow:   # neon: a wide soft halo and a tighter bright one under the letters
        for rad, a in ((34, 170), (12, 230)):
            g = Image.new("RGBA", im.size, (0, 0, 0, 0)); ImageDraw.Draw(g).text((pad - l, pad - t), text, font=font, fill=glow + (a,), stroke_width=stroke + 4)
            im.alpha_composite(g.filter(ImageFilter.GaussianBlur(rad)))
    ImageDraw.Draw(im).text((pad - l, pad - t), text, font=font, fill=col, stroke_width=stroke, stroke_fill=(0, 0, 0))
    return im
def put(base, im, cx, cy): base.alpha_composite(im, (int(cx - im.width / 2), int(cy - im.height / 2)))
def background(tint):
    a = np.zeros((H, W, 3), np.float32) + np.array([13, 14, 18], np.float32)
    yy, xx = np.mgrid[0:H, 0:W]; r = np.sqrt(((xx - 540) / 900) ** 2 + ((yy - 620) / 760) ** 2)
    a += np.clip(1 - r, 0, 1)[..., None] ** 2 * np.array(tint, np.float32) * 0.22
    a += np.random.default_rng(7).normal(0, 3.0, (H, W, 1))   # a little grain so it doesn't band on upload
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).convert("RGBA")
def hook_block(base, kicker, big, sub, col, y0=330):
    k = text_layer(kicker, fit(kicker, 800, 50, 840), WHITE, stroke=3); put(base, k, 540, y0)
    bf = fit(big, 900, 190, 840); b = text_layer(big, bf, col, glow=col, stroke=0); put(base, b, 540, y0 + 40 + bf.size * 0.62)
    s = text_layer(sub, fit(sub, 800, 60, 840), WHITE, stroke=3); put(base, s, 540, y0 + 110 + bf.size * 1.25)
def shadow(base, box, r, a=150, blur=26, dy=18):
    m = Image.new("L", (W, H), 0); ImageDraw.Draw(m).rounded_rectangle((box[0], box[1] + dy, box[2], box[3] + dy), r, fill=a)
    sh = Image.new("RGBA", (W, H), (0, 0, 0, 0)); sh.putalpha(m.filter(ImageFilter.GaussianBlur(blur))); base.alpha_composite(sh)
def site_card(base, y, bg, ink, button, btn_ink, label, glow=False, mess=None):
    """A plain website mock: headline bars, body lines and one button. No real business names or details."""
    box = (150, y, 930, y + 520); shadow(base, box, 40); d = ImageDraw.Draw(base); d.rounded_rectangle(box, 40, fill=bg)
    soft = tuple(int(i * 0.35 + b * 0.65) for i, b in zip(ink, bg))
    m = mess or [ink, ink, soft, soft, soft]
    d.rounded_rectangle((210, y + 70, 760, y + 120), 18, fill=m[0]); d.rounded_rectangle((210, y + 140, 640, y + 190), 18, fill=m[1])
    for i, wd in enumerate((620, 560, 600)): d.rounded_rectangle((210, y + 240 + i * 38, 210 + wd, y + 262 + i * 38), 11, fill=m[2 + i])
    bb = (210, y + 390, 610, y + 470)
    if glow:
        g = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(g).rounded_rectangle(bb, 40, fill=button + (200,)); base.alpha_composite(g.filter(ImageFilter.GaussianBlur(30)))
    d = ImageDraw.Draw(base); d.rounded_rectangle(bb, 40, fill=button); d.text(((bb[0] + bb[2]) / 2, (bb[1] + bb[3]) / 2), label, font=IN(36), fill=btn_ink, anchor="mm")

def cover_warning():
    im = background(RED); hook_block(im, "If your website uses", "4+ COLORS", "you're hiding your buttons", RED)
    # the problem: a rainbow of competing colours, every one fighting the button
    chips = [(232, 64, 87), (255, 159, 28), (46, 196, 182), (123, 97, 255), (255, 214, 10), (32, 164, 243), (240, 98, 146)]
    site_card(im, 800, (250, 250, 250), (40, 40, 46), (46, 196, 182), WHITE, "Book now", mess=[(232, 64, 87), (123, 97, 255), (255, 159, 28), (32, 164, 243), (240, 98, 146)])
    for i, c in enumerate(chips):
        x = 190 + i * 102; shadow(im, (x, 1420, x + 84, 1504), 42, 120, 14, 8); d = ImageDraw.Draw(im); d.ellipse((x, 1420, x + 84, 1504), fill=c, outline=WHITE, width=4)
    return im
def cover_result():
    im = background(GREEN); hook_block(im, "One color makes", "BUTTONS POP", "watch it on 3 sites", GREEN)
    site_card(im, 800, GUN, (226, 230, 235), ORANGE, WHITE, "Book now", glow=True)
    d = ImageDraw.Draw(im); y = 1420
    for i, (c, lab) in enumerate(((GUN, "60%"), (WHITE, "30%"), (ORANGE, "10%"))):
        x = 250 + i * 210; shadow(im, (x, y, x + 160, y + 84), 30, 120, 14, 8); d = ImageDraw.Draw(im)
        d.rounded_rectangle((x, y, x + 160, y + 84), 30, fill=c, outline=WHITE, width=3); d.text((x + 80, y + 42), lab, font=IN(34, "Black"), fill=(18, 18, 22) if c == WHITE else WHITE, anchor="mm")
    return im
def cover_curiosity():
    im = background(YEL); hook_block(im, "The rule every clean site follows", "60 · 30 · 10", "most owners never hear it", YEL)
    # the rule itself: one bar split 60/30/10, then the three sites' palettes underneath
    d = ImageDraw.Draw(im); x0, x1, y = 150, 930, 820; tot = x1 - x0; xs = [x0, x0 + tot * 0.6, x0 + tot * 0.9, x1]
    shadow(im, (x0, y, x1, y + 170), 40); d = ImageDraw.Draw(im)
    for i, (c, lab) in enumerate(((GUN, "60%"), (WHITE, "30%"), (ORANGE, "10%"))):
        d.rounded_rectangle((xs[i] + (0 if i == 0 else 6), y, xs[i + 1], y + 170), 40, fill=c)
        d.text(((xs[i] + xs[i + 1]) / 2 + 3, y + 85), lab, font=IN(46 if i < 2 else 24, "Black"), fill=(18, 18, 22) if c == WHITE else WHITE, anchor="mm")
    for j, pal in enumerate(((ICE, NAVY, EBLUE), (LINEN, FBLACK, TGREEN))):
        yy = 1060 + j * 170; xs2 = [x0, x0 + tot * 0.6, x0 + tot * 0.9, x1]; shadow(im, (x0, yy, x1, yy + 110), 34, 110, 18, 10); d = ImageDraw.Draw(im)
        for i, c in enumerate(pal): d.rounded_rectangle((xs2[i] + (0 if i == 0 else 6), yy, xs2[i + 1], yy + 110), 34, fill=c)
    return im

if __name__ == "__main__":
    out = sys.argv[1]
    for name, fn in (("A_warning_red", cover_warning), ("B_result_green", cover_result), ("C_curiosity_yellow", cover_curiosity)):
        im = fn().convert("RGB"); im.save(f"{out}/VGV_ColourRule_cover_{name}.jpg", quality=95)
    sheet = Image.new("RGB", (3 * 540 + 40, 960 + 20), (30, 30, 34))
    for i, name in enumerate(("A_warning_red", "B_result_green", "C_curiosity_yellow")):
        sheet.paste(Image.open(f"{out}/VGV_ColourRule_cover_{name}.jpg").resize((540, 960), Image.LANCZOS), (10 + i * 550, 10))
    sheet.save(f"{out}/covers_sheet.jpg", quality=92)

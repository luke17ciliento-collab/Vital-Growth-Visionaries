"""Painters carousel: "Why the cheap bid wins". 12 slides, 1080x1350 (4:5). Run: python carousel.py <outdir>"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import painters_slideshow as p
from PIL import Image, ImageDraw
p.H = 1350; W, H = 1080, 1350
B, SB = p.B, p.SB; TEAL, RED, YEL, INK = p.TEAL, p.RED, p.YEL, p.INK

def bg(name, fx=0.5, fy=0.5, dark=0.42, blur=0): return p.backdrop(name, fx, fy, dark, blur)
def head(im, lines, size=50, y=74, accent=RED):
    c = p.white_card(lines, size, accent=accent); im.alpha_composite(c, ((W - c.width) // 2, y - 50))
    return y - 50 + c.height - 50          # bottom edge of the card itself (without its shadow pad)
def scaled(layer, s): return layer.resize((int(layer.width * s), int(layer.height * s)), Image.LANCZOS)
def pill(text, fill=YEL, ink=INK, size=30):
    d = ImageDraw.Draw(Image.new("RGBA", (1, 1))); tw = int(p.text_w(d, text, B(size))) + 56; h = size + 30
    im = Image.new("RGBA", (tw, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im); d.rounded_rectangle((0, 0, tw - 1, h - 1), h // 2, fill=fill + (255,))
    d.text((tw / 2, h / 2), text, font=B(size), fill=ink, anchor="mm"); return p.with_shadow(im, h // 2, 14, 110, 8, 30)
def before_after(w, h):
    old = p.cover(p.photo("23yrold2.webp"), w, h, 0.5, 0.55); new = p.cover(p.photo("23yrnew1.webp"), w, h, 0.5, 0.55)
    im = new.copy(); im.paste(old.crop((0, 0, w // 2, h)), (0, 0)); im = im.convert("RGBA"); d = ImageDraw.Draw(im)
    d.line((w // 2, 0, w // 2, h), fill=(255, 255, 255), width=8); d.ellipse((w // 2 - 40, h // 2 - 40, w // 2 + 40, h // 2 + 40), fill=(255, 255, 255)); d.text((w // 2, h // 2), "<  >", font=B(26), fill=INK, anchor="mm")
    for lab, x in (("BEFORE", 24), ("AFTER", w - 24)):
        tw = p.text_w(d, lab, B(30)) + 36; xx = x if lab == "BEFORE" else x - tw; d.rounded_rectangle((xx, 24, xx + tw, 76), 26, fill=(0, 0, 0, 180)); d.text((xx + tw / 2, 50), lab, font=B(30), fill=(255, 255, 255), anchor="mm")
    out = Image.new("RGBA", (w, h), (0, 0, 0, 0)); out.paste(im, (0, 0), p.rr_mask((w, h), 28)); return p.with_shadow(out, 28, 30, 150, 18, 60)

SL = p.SLIPS
def slide(n):
    if n == 1:
        im = bg("23yrold1.webp", 0.5, 0.45, 0.38); nb = p.neon_block("A"); nb = scaled(nb, 1.0); im.alpha_composite(nb, ((W - nb.width) // 2, 150))
        for i, (nm, pr, m) in enumerate(SL): p.place(im, p.slip(nm if i < 2 else "Your company", pr, m, mine=i == 2), 250 + i * 290, 860 + (i == 1) * 30, (-9, 3, 10)[i])
        p.place(im, pill("Swipe  >", (255, 255, 255)), 880, 1240); return im
    if n == 2:
        im = bg("interior-kitchen-gray-walls.webp", 0.5, 0.3, 0.45); head(im, ["It's 8pm. Three painting", "quotes are on the fridge."])
        p.fridge(im, y=640); p.place(im, p.bubble("Why is this one $2,000 more?", True, label="Wife"), 420, 1110); return im
    if n == 3:
        im = bg("interior-kitchen-gray-walls.webp", 0.5, 0.3, 0.50); head(im, ["He can't tell them apart.", "They all say |*2 coats|."], accent=TEAL)
        p.fridge(im, y=640, hl=True); p.place(im, p.bubble("No idea. They all say 2 coats.", False, label="Husband"), 630, 1110); return im
    if n == 4:
        im = bg("interior-kitchen-gray-walls.webp", 0.5, 0.3, 0.52); head(im, ["So the |*cheapest| one wins."])
        p.fridge(im, y=680, hl=True, picked=0, dim_you=0.8); return im
    if n == 5:
        im = bg("23yrold2.webp", 0.5, 0.5, 0.55); head(im, ["You didn't lose on price.", "You showed up as a |*stranger|."])
        p.place(im, scaled(p.slip("Your company", "$6,200", TEAL, mine=True, tag="STRANGER", dim=0.3), 1.25), 540, 720, -3)
        p.place(im, pill("2 fixes. The second is where the money's made  >"), 540, 1200); return im
    if n == 6:
        im = bg("crew-painting-exterior-mural.webp", 0.6, 0.5, 0.45, 10); head(im, ["*Fix #1|: the second they book,", "they get a 2-minute video", "from you. Automatically."], accent=TEAL)
        p.place(im, scaled(p.phone("Hi Sarah, it's Mike. Here's a 2-minute video before your walkthrough.", "crew-painting-exterior-mural.webp"), 0.86), 540, 900); return im
    if n == 7:
        im = bg("crew-painting-exterior-mural.webp", 0.6, 0.5, 0.55, 14); head(im, ["What goes in the video"], accent=TEAL)
        ph = scaled(p.phone("Hi Sarah, it's Mike. Here's a 2-minute video before your walkthrough.", "crew-painting-exterior-mural.webp"), 0.5); p.place(im, ph, 250, 640)
        p.place(im, p.checklist("In the video", ["Who you are", "What happens at the walkthrough", "Both decision-makers home", "3 mistakes hiring a painter"], 4), 600, 980); return im
    if n == 8:
        im = bg("interior-kitchen-gray-walls.webp", 0.5, 0.3, 0.55); head(im, ["Now every other quote gets", "graded against |*yours|."], accent=TEAL)
        p.place(im, p.checklist("3 mistakes hiring a painter", ["Cheapest bid = skipped prep", "No written scope", "No proof of insurance"], 3, x_mode=True), 540, 520)
        for i in range(2):
            p.place(im, scaled(p.slip(SL[i][0], SL[i][1], SL[i][2], dim=0.3), 0.9), 330 + i * 420, 1030, (-4, 3)[i]); p.place(im, p.stamp("X", RED, 140, 0), 330 + i * 420, 1010)
        return im
    if n == 9:
        im = bg("pressure-washing-siding.webp", 0.5, 0.35, 0.50, 12); head(im, ["*Fix #2|: before you leave, text a", "60-second walkthrough and", "an itemized quote."], accent=TEAL)
        p.place(im, scaled(p.scope_sheet(), 0.80), 540, 880); return im
    if n == 10:
        im = bg("pressure-washing-siding.webp", 0.5, 0.35, 0.58, 14); head(im, ["Show the prep. Show the |*proof|."], accent=TEAL)
        p.place(im, before_after(940, 820), 540, 760); return im
    if n == 11:
        im = bg("23yrnew1.webp", 0.5, 0.5, 0.38); head(im, ["Now when she asks why you're", "more, your quote |*answers for you|."], accent=TEAL)
        p.fridge(im, y=700, picked=2, rich=True); p.place(im, p.bubble("This one actually explains it.", True, label="Wife"), 420, 1150); return im
    if n == 12:
        im = bg("23yrnew1.webp", 0.5, 0.5, 0.60, 8)
        p.place(im, p.white_card(['Comment |*"CLOSE"'], 84, accent=TEAL), 540, 520)
        p.place(im, p.white_card(["and I'll send you both scripts,", "word for word: the booking", "video and the walkthrough."], 42), 540, 790); return im
if __name__ == "__main__":
    out = sys.argv[1]; os.makedirs(out, exist_ok=True)
    for n in range(1, 13): slide(n).convert("RGB").save(f"{out}/VGV_Painters_Carousel_{n:02d}.jpg", quality=95, subsampling=0)

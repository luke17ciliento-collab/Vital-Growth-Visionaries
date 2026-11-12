"""Meme-format reel: caption box + contractor Venn diagram over filming B-roll.
usage: venn.py overlay <A|B|C> <out.png> | still <A|B|C> <t> <out.jpg> | render <A|B|C> <out.mp4>"""
import sys, os, math, subprocess
from PIL import Image, ImageDraw, ImageFont, ImageFilter

S = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
F = os.path.join(os.path.dirname(S), "fonts")
W, H, FPS = 1080, 1920, 30
TRADE = os.environ.get("TRADE", "contractor")      # contractor | powerwash
SRC, T0, DUR = {"contractor": (os.path.join(S, "src", "g1128.mov"), 4.3, 7.0),
                "powerwash": (os.path.join(os.path.dirname(S), "pw", "mega", "VGV", "2026-08-14 11.20.26.mov"), 14.5, 7.0),
                "agency": (os.path.join(os.path.dirname(S), "pw", "mega", "VGV", "2026-08-14 11.20.26.mov"), 14.5, 7.0)}[TRADE]
DENOISE = "1.6:1.6:6:6" if TRADE in ("powerwash", "agency") else "1.0:1.0:4:4"      # foliage-heavy footage gets light temporal denoise
GRADE = ("zscale=t=linear:npl=203,format=gbrpf32le,zscale=p=bt709,tonemap=tonemap=mobius:param=0.35:desat=0,"
         "zscale=t=bt709:m=bt709:r=tv,format=yuv420p,curves=master='0/0 0.25/0.235 0.5/0.5 0.75/0.765 1/1',"
         "hqdn3d={dn},{punch}scale=1080:1920:flags=lanczos,unsharp=5:5:0.45:5:5:0,fps=30")

PUNCH = float(os.environ.get("PUNCH", "0"))      # trial-variant punch-in on the footage only (text stays in the safe area)
GRADE = GRADE.replace("{dn}", DENOISE).replace("{punch}", f"crop=iw*{1 - PUNCH:.3f}:ih*{1 - PUNCH:.3f}," if PUNCH > 0 else "")

HOOKS = {   # caption box text (the hook) per trial reel
 "contractor": {"A": "If an agency promises you all 3, run",
                "B": "Every contractor wants all 3. Pick 2.",
                "C": "When a contractor wants cheap, fast and booked solid, send them this"},
 "powerwash":  {"A": "If an agency promises your power washing company all 3, run",
                "B": "Every power washing company wants all 3. Pick 2.",
                "C": "When a power washer wants cheap, fast and booked solid, send them this"},
 "agency":     {"A": "If an agency promises you all 3, run",
                "B": "Every service business owner wants all 3. Pick 2.",
                "C": "When a business owner wants cheap, fast and booked solid, send them this"},
}[TRADE]

def font(name, size): return ImageFont.truetype(os.path.join(F, name), size)

def caption_box(text):
    f = font("Oswald.ttf", 64); d = ImageDraw.Draw(Image.new("RGB", (1, 1)))
    def wrap(maxw):
        lines, cur = [], ""
        for w in text.split():
            t = (cur + " " + w).strip()
            if d.textlength(t, font=f) > maxw and cur: lines.append(cur); cur = w
            else: cur = t
        return lines + [cur]
    n = len(wrap(840)); mw = 840                      # balanced lines: narrowest width that keeps the same line count
    while mw > 300 and len(wrap(mw - 10)) == n: mw -= 10
    lines = wrap(mw)
    lh = 78; bw = int(max(d.textlength(l, font=f) for l in lines)) + 64; bh = lh * len(lines) + 44
    im = Image.new("RGBA", (bw, bh), (0, 0, 0, 0)); dd = ImageDraw.Draw(im)
    dd.rounded_rectangle([0, 0, bw - 1, bh - 1], radius=22, fill=(0, 0, 0, 255))
    for i, l in enumerate(lines):
        tw = dd.textlength(l, font=f); dd.text(((bw - tw) / 2, 16 + i * lh), l, font=f, fill=(255, 255, 255))
    return im

def dashed_circle(d, c, r, col, w, dash=14, gap=10):
    n = int(2 * math.pi * r / (dash + gap))
    for i in range(n):
        a0 = i * 2 * math.pi / n; a1 = a0 + dash / r
        d.arc([c[0] - r, c[1] - r, c[0] + r, c[1] + r], math.degrees(a0), math.degrees(a1), fill=col, width=w)

def venn():
    """Three circles: Cheap / Fast / Booked solid. All inside Instagram's safe area (x 90-900, y 780-1550)."""
    SS = 2; im = Image.new("RGBA", (W * SS, H * SS), (0, 0, 0, 0))
    R = 255
    C = {"cheap": (335, 1035), "fast": (645, 1035), "booked": (490, 1295)}
    fills = {"cheap": (10, 70, 62, 150), "fast": (12, 92, 78, 150), "booked": (8, 60, 52, 160)}
    for k in ("booked", "cheap", "fast"):
        lay = Image.new("RGBA", im.size, (0, 0, 0, 0)); ld = ImageDraw.Draw(lay); x, y = C[k]
        ld.ellipse([(x - R) * SS, (y - R) * SS, (x + R) * SS, (y + R) * SS], fill=fills[k]); im = Image.alpha_composite(im, lay)
    d = ImageDraw.Draw(im)
    x, y = C["cheap"]; d.ellipse([(x - R) * SS, (y - R) * SS, (x + R) * SS, (y + R) * SS], outline=(255, 255, 255, 235), width=3 * SS)
    x, y = C["fast"]; d.ellipse([(x - R) * SS, (y - R) * SS, (x + R) * SS, (y + R) * SS], outline=(83, 168, 83, 255), width=4 * SS)
    x, y = C["booked"]; dashed_circle(d, (x * SS, y * SS), R * SS, (255, 255, 255, 235), 3 * SS, 16 * SS, 11 * SS)
    im = im.resize((W, H), Image.LANCZOS); d = ImageDraw.Draw(im)
    serif = font("InstrumentSerif.ttf", 66); mono = font("PlexMono.ttf", 24)
    def ctext(xy, t, f, col=(255, 255, 255)):
        tw = d.textlength(t, font=f); d.text((xy[0] - tw / 2, xy[1]), t, font=f, fill=col)
    ctext((268, 905), "Cheap", serif); ctext((712, 905), "Fast", serif); ctext((490, 1400), "Booked solid", serif)
    for xy, t in (((490, 930), "TIRE"), ((490, 958), "KICKERS")): ctext(xy, t, mono)
    for xy, t in (((360, 1200), "SLOW"), ((360, 1228), "(SEO ONLY)")): ctext(xy, t, mono)
    for xy, t in (((620, 1200), "REAL AD"), ((620, 1228), "BUDGET")): ctext(xy, t, mono)
    chip = font("PlexMono.ttf", 22); cx, cy = 490, 1112
    lines = ["DOESN'T", "EXIST"]; cw = max(d.textlength(l, font=chip) for l in lines) + 26
    d.rounded_rectangle([cx - cw / 2, cy - 30, cx + cw / 2, cy + 30], radius=4, fill=(24, 187, 166))
    for i, l in enumerate(lines): ctext((cx, cy - 26 + i * 26), l, chip, (6, 30, 26))
    return im

def overlay(hk):
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ov.alpha_composite(venn())
    cb = caption_box(HOOKS[hk]); ov.alpha_composite(cb, ((W - cb.width) // 2, 720 - cb.height))   # box bottom sits just above the diagram
    return ov

def frame_at(t):
    p = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{T0 + t:.3f}", "-i", SRC, "-frames:v", "1", "-vf", GRADE,
                        "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True)
    return Image.frombytes("RGB", (W, H), p.stdout)

if __name__ == "__main__":
    mode, hk = sys.argv[1], sys.argv[2]
    if mode == "overlay": overlay(hk).save(sys.argv[3])
    elif mode == "still":
        im = frame_at(float(sys.argv[3])).convert("RGBA"); im.alpha_composite(overlay(hk)); im.convert("RGB").save(sys.argv[4], quality=92)
    elif mode == "render":
        out = sys.argv[3]; png = out + ".ov.png"; overlay(hk).save(png)
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{T0}", "-t", f"{DUR}", "-i", SRC, "-loop", "1", "-i", png,
                        "-f", "lavfi", "-t", f"{DUR}", "-i", "anullsrc=r=48000:cl=stereo",
                        "-filter_complex", f"[0:v]{GRADE}[b];[b][1:v]overlay=0:0:shortest=1,format=yuv420p[v]",
                        "-map", "[v]", "-map", "2:a", "-t", f"{DUR}", "-c:v", "libx264", "-preset", "slow", "-crf", "10",
                        "-c:a", "aac", "-b:a", "192k", out], check=True)
        print(out)

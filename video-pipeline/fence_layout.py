"""Layout test for the fence greenscreen cut: photo collage backdrop, cut-out speaker, tag and hook text.
usage: fence_layout.py <src.mov> <alpha.mkv> <t> <out.jpg>"""
import sys, os, glob, subprocess, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance
S = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); W, H = 1080, 1920
TONEMAP = "zscale=t=linear:npl=203,format=gbrpf32le,zscale=p=bt709,tonemap=tonemap=mobius:param=0.35:desat=0,zscale=t=bt709:m=bt709:r=tv,format=yuv420p"
F_BLACK = "/usr/share/fonts/opentype/inter/Inter-Black.otf"; F_ARCH = os.path.join(os.path.dirname(S), "fonts", "Archivo.ttf")
def cover(im, w, h):
    k = max(w / im.width, h / im.height); im = im.resize((int(im.width * k) + 1, int(im.height * k) + 1), Image.LANCZOS)
    x, y = (im.width - w) // 2, (im.height - h) // 2; return im.crop((x, y, x + w, y + h))
def backdrop():
    """2 x 3 grid of fence photos, no white space, slightly darkened so the speaker and text read."""
    fs = sorted(glob.glob(f"{S}/bg_ok/*.jpg")); bg = Image.new("RGB", (W, H)); tw, th = W // 2, H // 3
    for i, f in enumerate(fs[:6]): bg.paste(cover(Image.open(f).convert("RGB"), tw, th), ((i % 2) * tw, (i // 2) * th))
    return ImageEnhance.Brightness(bg).enhance(0.78)
def grab(src, t, vf, pix, ch):
    p = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{t}", "-i", src, "-frames:v", "1", "-vf", vf, "-f", "rawvideo", "-pix_fmt", pix, "-"], capture_output=True)
    return np.frombuffer(p.stdout, np.uint8).reshape(H, W, ch) if ch > 1 else np.frombuffer(p.stdout, np.uint8).reshape(H, W)
if __name__ == "__main__":
    src, alpha, t, out = sys.argv[1], sys.argv[2], float(sys.argv[3]), sys.argv[4]
    fg = Image.fromarray(grab(src, 2 + t, f"{TONEMAP},scale={W}:{H}:flags=lanczos,fps=30", "rgb24", 3))
    a = Image.fromarray(grab(alpha, t, "null", "gray", 1))
    im = backdrop(); im.paste(fg, (0, 0), a); d = ImageDraw.Draw(im)
    f = ImageFont.truetype(F_BLACK, 44); tag = "FENCE COMPANIES"; tw = d.textlength(tag, font=f)
    d.rounded_rectangle([(W - tw) / 2 - 22, 270, (W + tw) / 2 + 22, 340], radius=10, fill=(255, 255, 255)); d.text(((W - tw) / 2, 278), tag, font=f, fill=(12, 16, 18))
    f2 = ImageFont.truetype(F_ARCH, 62)
    for i, l in enumerate(["YOUR FENCE QUOTE IS LOSING", "AT THE KITCHEN TABLE"]):
        lw = d.textlength(l, font=f2); d.text(((W - lw) / 2, 362 + i * 76), l, font=f2, fill=(255, 60, 50) if i else (255, 255, 255), stroke_width=7, stroke_fill=(0, 0, 0))
    im.save(out, quality=92)

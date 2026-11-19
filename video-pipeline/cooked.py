"""Reaction meme: shocked face + bad ads results card + emotion hook text above the head.
usage: cooked.py still <A|B|C> <t> <out.jpg> | render <A|B|C> <out.mkv>     env PUNCH=0..0.05"""
import sys, os, subprocess, numpy as np
from PIL import Image, ImageDraw, ImageFont
S = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); R = os.path.dirname(S)
W, H, FPS = 1080, 1920, 30
SRC, T0, DUR = f"{S}/src/IMG_1691.mov", 0.0, 7.0
CARD = f"{R}/adsmock/VGV_bad_ads_results_mock_overlay.png"
PUNCH = float(os.environ.get("PUNCH", "0"))
VF = ("zscale=t=linear:npl=203,format=gbrpf32le,zscale=p=bt709,tonemap=tonemap=mobius:param=0.35:desat=0,zscale=t=bt709:m=bt709:r=tv,format=yuv420p,"
      + (f"crop=iw*{1 - PUNCH:.3f}:ih*{1 - PUNCH:.3f}," if PUNCH > 0 else "") + "scale=1080:1920:flags=lanczos,fps=30")
YEL = (255, 214, 10); RED = (255, 70, 60); WHT = (255, 255, 255)
# each line is a list of (text, colour); the emotion word is the coloured one
HOOKS = {
 "A": [[("BROOO.", WHT)], [("$4,226 spent.", WHT)], [("2 leads.", RED)], [("These ads are", WHT)], [("COOKED", YEL)]],                       # shock
 "B": [[("If your agency", WHT)], [("sends you", WHT)], [("THIS report,", YEL)], [("FIRE THEM", RED)]],                                      # anger / warning
 "C": [[("Would you pay", WHT)], [("$2,113", RED)], [("for ONE lead?", WHT)], [("Check your ads", YEL)], [("right now", YEL)]],             # fear / curiosity
}
F = "/usr/share/fonts/opentype/inter/Inter-Black.otf"
def hook_img(hk):
    lines = HOOKS[hk]; size = 78 if len(lines) >= 5 else 90; f = ImageFont.truetype(F, size); lh = int(size * 1.12); st = 9
    im = Image.new("RGBA", (W, lh * len(lines) + 40), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    for i, parts in enumerate(lines):
        txt = " ".join(p[0] for p in parts); x = (W - d.textlength(txt, font=f)) / 2
        for t, col in parts:
            d.text((x, 14 + i * lh), t, font=f, fill=col, stroke_width=st, stroke_fill=(0, 0, 0)); x += d.textlength(t + " ", font=f)
    return im
def overlay(hk, t=99):
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0)); h = hook_img(hk)
    ov.alpha_composite(h, (0, 270))                                  # above the head, under Instagram's top bar
    c = Image.open(CARD).convert("RGBA"); cw = 500; c = c.resize((cw, int(c.height * cw / c.width)), Image.LANCZOS)
    ov.alpha_composite(c, (80, 1590 - c.height))                     # lower left, over the shirt, inside the safe area
    return ov
def frame_at(t):
    p = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{T0 + t:.3f}", "-i", SRC, "-frames:v", "1", "-vf", VF, "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True)
    return Image.frombytes("RGB", (W, H), p.stdout)
if __name__ == "__main__":
    mode, hk = sys.argv[1], sys.argv[2]
    if mode == "still":
        im = frame_at(float(sys.argv[3])).convert("RGBA"); im.alpha_composite(overlay(hk)); im.convert("RGB").save(sys.argv[4], quality=92)
    elif mode == "render":
        out = sys.argv[3]; png = out + ".ov.png"; overlay(hk).save(png)
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{T0}", "-t", f"{DUR}", "-i", SRC, "-loop", "1", "-i", png, "-i", f"{S}/out/fahh_mix.wav",
                        "-filter_complex", f"[0:v]{VF}[b];[b][1:v]overlay=0:0:shortest=1,format=yuv444p[v]", "-map", "[v]", "-map", "2:a", "-t", f"{DUR}",
                        "-c:v", "libx264", "-preset", "veryfast", "-qp", "0", "-c:a", "pcm_s16le", out], check=True); print(out)

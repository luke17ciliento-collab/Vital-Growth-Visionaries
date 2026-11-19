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
 "A": [[("BROOO", WHT), ("\U0001F480\U0001F480", WHT)], [("$4,118 spent.", WHT)], [("2 leads.", RED)], [("These ads are", WHT)], [("COOKED", YEL), ("\U0001F62D", WHT)]],
 "B": [[("If your agency", WHT)], [("sends you", WHT)], [("THIS report,", YEL), ("\U0001FAE9", WHT)], [("FIRE THEM", RED), ("\u270C\uFE0F", WHT)]],
 "C": [[("Would you pay", WHT)], [("$2,059", RED), ("\U0001F480", WHT)], [("for ONE lead?", WHT)], [("Check your ads", YEL)], [("right now", YEL), ("\U0001FAE3", WHT)]],
 "D": [[("This epoxy company", WHT)], [("just sent me this", WHT), ("\U0001FAE9", WHT)], [("and asked if it was", WHT)], [("good", YEL), ("for his", WHT)], [("first ad", WHT), ("\U0001F62D\u270C\uFE0F", WHT)]],
 "F": [[("This epoxy company", WHT)], [("just sent me this", WHT), ("\U0001F480", WHT)], [("Is this", WHT), ("good", YEL)], [("or", WHT), ("nah?", RED), ("\U0001FAE3", WHT)]],
 "E": [[("Epoxy company", WHT)], [("just sent me this", WHT), ("\U0001F480", WHT)], [("Wrap it up bro", RED), ("\U0001F62D", WHT)], [("Just let me", YEL)], [("run them", YEL), ("\u270C\uFE0F", WHT)]],
}
EMO = "/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf"
def is_emoji(t): return any(ord(c) > 0x2000 for c in t)
def emoji_img(t, size):
    f = ImageFont.truetype(EMO, 109); out = []
    for ch in t:
        if ch == "\uFE0F": continue
        e = Image.new("RGBA", (136, 128), (0, 0, 0, 0)); ImageDraw.Draw(e).text((0, 0), ch, font=f, embedded_color=True)
        e = e.crop(e.getbbox()); k = size / e.height; out.append(e.resize((int(e.width * k), size), Image.LANCZOS))
    im = Image.new("RGBA", (sum(o.width for o in out) + 6 * (len(out) - 1), size), (0, 0, 0, 0)); x = 0
    for o in out: im.alpha_composite(o, (x, 0)); x += o.width + 6
    return im
F = "/usr/share/fonts/opentype/inter/Inter-SemiBold.otf"      # reference style: plain white, black outline, medium weight
def hook_img(hk):
    lines = HOOKS[hk]; size = 70 if len(lines) >= 5 else 78; f = ImageFont.truetype(F, size); lh = int(size * 1.2); st = 7
    im = Image.new("RGBA", (W, lh * len(lines) + 40), (0, 0, 0, 0)); d = ImageDraw.Draw(im); sp = d.textlength(" ", font=f)
    for i, parts in enumerate(lines):
        ws = [emoji_img(t, int(size * 0.95)).width if is_emoji(t) else d.textlength(t, font=f) for t, _ in parts]
        x = (W - (sum(ws) + sp * (len(parts) - 1))) / 2
        for (t, col), w in zip(parts, ws):
            if is_emoji(t): im.alpha_composite(emoji_img(t, int(size * 0.95)), (int(x), 14 + i * lh + int(size * 0.14)))
            else: d.text((x, 14 + i * lh), t, font=f, fill=WHT, stroke_width=st, stroke_fill=(0, 0, 0))
            x += w + sp
    return im
def overlay(hk, t=99):
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0)); h = hook_img(hk)
    ov.alpha_composite(h, (0, 270))                                  # above the head, under Instagram's top bar
    c = Image.open(CARD).convert("RGBA"); cw = 760; c = c.resize((cw, int(c.height * cw / c.width)), Image.LANCZOS)
    ov.alpha_composite(c, (1000 - cw, 1590 - c.height))               # big, right side, clear of Instagram's buttons and caption area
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

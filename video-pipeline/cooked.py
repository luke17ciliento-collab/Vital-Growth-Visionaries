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
WHT = (255, 255, 255)
SK, CRY, PEACE, PEEK, BAGS = "\U0001F480", "\U0001F62D", "\u270C", "\U0001FAE3", "\U0001FAE9"
# one flowing paragraph per version, like the reference (white, heavy black outline, emojis inline)
HOOKS = {
 "A": f"BROOO{SK}{SK} $4,118 spent. 2 leads. These ads are COOKED{CRY}",
 "B": f"If your agency sends you THIS report{BAGS} FIRE THEM{PEACE}",
 "C": f"Would you pay $2,059{SK} for ONE lead? Check your ads right now{PEEK}",
 "D": f"This epoxy company just sent me this{BAGS} and asked if it was good for his first ad{CRY}{PEACE}",
 "E": f"Epoxy company just sent me this{SK} Wrap it up bro{CRY} Just let me run them{PEACE}",
 "F": f"This epoxy company just sent me this{SK} Is this good or nah?{PEEK}",
}
F = f"{S}/assets/Montserrat-600.ttf"
EMO = {SK: "1f480", CRY: "1f62d", PEACE: "270c-fe0f", PEEK: "1fae3", BAGS: "1fae9"}
def emoji_img(ch, size): return Image.open(f"{S}/assets/emoji160/{EMO[ch]}.png").convert("RGBA").resize((size, size), Image.LANCZOS)
def tokens(word):            # split a word into text runs and single emojis
    out, cur = [], ""
    for ch in word:
        if ch in EMO:
            if cur: out.append(cur); cur = ""
            out.append(ch)
        else: cur += ch
    return out + ([cur] if cur else [])
def hook_img(hk, size=72, maxw=880, st=9, track=-0.5):
    f = ImageFont.truetype(F, size); d = ImageDraw.Draw(Image.new("RGBA", (1, 1))); es = int(size * 1.12)
    def tw(t): return sum(d.textlength(c, font=f) + track for c in t)
    def ww(word): return sum(es + 4 if t in EMO else tw(t) for t in tokens(word))
    sp = d.textlength(" ", font=f) + 5
    def wrap(mw):
        lines, cur, cw = [], [], 0
        for w in HOOKS[hk].split():
            x = ww(w)
            if cur and cw + sp + x > mw: lines.append(cur); cur, cw = [w], x
            else: cw += (sp if cur else 0) + x; cur.append(w)
        return lines + [cur]
    n = len(wrap(maxw)); mw = maxw
    while mw > 400 and len(wrap(mw - 10)) == n: mw -= 10         # balance the lines
    lines = wrap(mw); lh = int(size * 1.22); im = Image.new("RGBA", (W, lh * len(lines) + 40), (0, 0, 0, 0)); dd = ImageDraw.Draw(im)
    for i, ws in enumerate(lines):
        x = (W - (sum(ww(w) for w in ws) + sp * (len(ws) - 1))) / 2; y = 14 + i * lh
        for w in ws:
            for t in tokens(w):
                if t in EMO: im.alpha_composite(emoji_img(t, es), (int(x + 2), int(y + size * 0.12))); x += es + 4
                else:
                    for c in t: dd.text((x, y), c, font=f, fill=(0, 0, 0), stroke_width=st, stroke_fill=(0, 0, 0)); x += d.textlength(c, font=f) + track
            x += sp
    # second pass: white faces on top so outlines of neighbouring letters never cover a letter
    for i, ws in enumerate(lines):
        x = (W - (sum(ww(w) for w in ws) + sp * (len(ws) - 1))) / 2; y = 14 + i * lh
        for w in ws:
            for t in tokens(w):
                if t in EMO: x += es + 4
                else:
                    for c in t: dd.text((x, y), c, font=f, fill=WHT); x += d.textlength(c, font=f) + track
            x += sp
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

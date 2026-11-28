"""Bouncing-ball growth chart reel (moves like the firstprinciples 'paid vs organic' reference, our own content).
usage: bounce.py stills <t,...> <out.jpg> | render <out.mkv>"""
import sys, os, math, subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFont
R = os.environ.get("VGV_ASSETS") or os.path.dirname(os.path.dirname(os.path.abspath(__file__))); W, H, FPS, K = 1080, 1920, 30, 2
SERIF = f"{R}/fonts/" + os.environ.get("LFONT", "InstrumentSerif.ttf")      # LFONT: another label typeface for a trial variant; SANS = f"{R}/fonts/Montserrat-600.ttf"
THEMES = {  # background, ink, soft text, accent, flag
 "teal":  ((7, 74, 72), (255, 255, 255), (190, 226, 222), (255, 214, 10), (120, 214, 122)),
 "black": ((14, 17, 19), (255, 255, 255), (170, 180, 184), (24, 187, 166), (83, 168, 83)),
 "cream": ((247, 243, 234), (16, 46, 46), (86, 110, 108), (10, 142, 137), (83, 168, 83))}
BG, INKW, SOFT, POP, LEAF = THEMES[os.environ.get("THEME", "teal")]
# trial-reel variants must not read as duplicates: own title, title colour, speed (RUN), key of the bounce notes (F0) and direction (MIR)
TITLE = os.environ.get("TITLE", "Why ads alone don't grow a contractor"); TCOL = tuple(int(x) for x in os.environ["TCOL"].split(",")) if os.environ.get("TCOL") else SOFT
F0 = float(os.environ.get("F0", "260")); MIR = os.environ.get("MIR") == "1"
def PX(f): return (X1 - (X1 - X0) * f) if MIR else (X0 + (X1 - X0) * f)
X0, X1 = 80, 900            # ball travel, inside Instagram's safe area beside the buttons
VER = os.environ.get("VER", "loop")      # loop: resets to its first frame so it repeats seamlessly. cta: ends on a logo card with one action
RUN = float(os.environ.get("RUN", "11.0")); HOLD = 1.3; RESET = 0.9; END = 3.6; TOTAL = RUN + HOLD + (RESET + 0.1 if VER == "loop" else END)
LOGO = Image.open(f"{R}/brand/vgv_logo.png").convert("RGB"); DEEP = (10, 142, 137); PAPER = (253, 253, 251)
GOAL = 60                   # px above the baseline
ROWS = [  # label, sub, baseline y, bounce list builder
 ("Ads only", "consistent, but slow to scale", 640, 400),
 ("Word of mouth only", "feast or famine", 1000, 760),
 ("Ads + a follow-up system", "every lead gets chased", 1550, 1100)]
SPEND = [0.0, 0.36, 0.72]   # where "+ $" lands, as a share of the run
def arcs(row):
    """list of (u0, u1, height px) across u in 0..1"""
    out = []
    if row == 0:        # ads: consistent, and they scale up slowly as the budget does
        n = 12
        for i in range(n): out.append((i / n, (i + 1) / n, GOAL * (0.42 + 0.72 * i / (n - 1))))
    elif row == 1:      # word of mouth: feast or famine. Big spikes, then long stretches of nothing
        G_ = GOAL; u = 0
        for w, h in ((.07, 1.7 * G_), (.05, .5 * G_), (.04, .15 * G_), (.10, 0), (.05, .3 * G_), (.08, 0), (.09, 2.0 * G_), (.06, .9 * G_), (.04, .2 * G_), (.12, 0), (.04, .25 * G_), (.06, 0), (.08, 1.5 * G_), (.05, .4 * G_)):
            if h: out.append((u, u + w, h))
            u += w
    else:
        n = 17; ws = [0.75 + 0.9 * (i / (n - 1)) for i in range(n)]; tot = sum(ws); u = 0
        for i in range(n): w = ws[i] / tot; out.append((u, u + w, 13.3 * (1.0 + i * 0.16) ** 2.55)); u += w
    return out
ARCS = [arcs(i) for i in range(3)]
def ball(row, u):
    for a, b, h in ARCS[row]:
        if a <= u < b: p = (u - a) / (b - a); return h * 4 * p * (1 - p)
    return 0.0
def flag_u(row):          # first moment the ball touches the goal line
    for a, b, h in ARCS[row]:
        if h >= GOAL: p = 0.5 - 0.5 * math.sqrt(1 - GOAL / h); return a + p * (b - a), (a + b) / 2, h
    return None
FLAGS = [flag_u(0), None, flag_u(2)]      # only the row that reaches the goal and stays there gets the flag
def bounces():            # (time, row, strength) for the tick sound
    return [(a * RUN, r, min(1, h / 200)) for r in range(3) for a, b, h in ARCS[r] if a > 0] + []
def font(p, s): return ImageFont.truetype(p, s * K)
def eo(x): x = min(1, max(0, x)); return 1 - (1 - x) ** 3
def frame(t):
    im = Image.new("RGB", (W * K, H * K), BG); d = ImageDraw.Draw(im, "RGBA"); u = min(1.0, t / RUN)
    endp = eo((t - RUN - HOLD) / 0.5) if VER == "cta" else 0
    rs = eo((t - RUN - HOLD) / RESET) if VER == "loop" else 0; fa = 1 - rs        # loop: the drawing fades and the balls roll home
    def A(v): return int(v * fa)
    def C(col, a): return tuple(int(BG[i] + (col[i] - BG[i]) * a / 255) for i in range(3)) + (255,)      # text ignores alpha here, so blend toward the background
    if endp < 1:
        tf = 46
        while d.textlength(TITLE, font=font(SANS, tf)) > 900 * K: tf -= 1
        d.text((W * K / 2, 295 * K), TITLE, font=font(SANS, tf), fill=TCOL + (255,), anchor="mm")
        for r, (lab, sub, by, ly) in enumerate(ROWS):
            d.text((W * K / 2, ly * K), lab, font=font(SERIF, 78 if "Serif" in SERIF else 58), fill=INKW + (255,), anchor="mm")
            d.line([0, by * K, W * K, by * K], fill=INKW + (255,), width=3 * K // 2)
            gy = (by - GOAL) * K
            for x in range(0, W, 22): d.line([x * K, gy, (x + 11) * K, gy], fill=INKW + (120,), width=K)
            d.text((PX(0) * K, gy - 8 * K), "goal", font=font(SERIF, 26), fill=INKW + (200,), anchor="rs" if MIR else "ls")
            if r != 1:
                for s in SPEND:
                    if u >= s: d.text((PX(s) * K, (by + 30) * K), "+ $", font=font(SERIF, 30), fill=C(POP, 255 if s == 0 else A(255)), anchor="rm" if MIR else "lm")
            n = int(u * 900) + 1; pts = [(PX(i / 900) * K, (by - ball(r, i / 900)) * K) for i in range(n)]
            if len(pts) > 1 and fa > 0.01: d.line(pts, fill=INKW + (A(255),), width=3 * K, joint="curve")
            f = FLAGS[r]
            if f and u >= f[0]:
                fx = PX(f[1]) * K; fy = (by - max(GOAL, f[2] if r == 1 else GOAL)) * K; g = eo((u - f[0]) * RUN / 0.25); top = fy - 44 * K * g
                d.line([fx, fy, fx, top], fill=INKW + (A(255),), width=2 * K); d.polygon([(fx, top), (fx + (-30 if MIR else 30) * K * g, top + 9 * K), (fx, top + 18 * K)], fill=LEAF + (A(255),))
            bx = PX(u * (1 - rs)) * K; byy = (by - (ball(r, min(u, 0.9999)) if u < 1 else 0)) * K; rr = 13 * K
            d.ellipse([bx - rr, byy - rr - 2 * K, bx + rr, byy + rr - 2 * K], fill=INKW + (255,))
            if u >= 1 and r != 1 or (r == 1 and u >= 1):
                a1 = A(255 * eo((t - RUN) / 0.4)); d.text((W * K / 2, (ly + 62) * K), sub, font=font(SANS, 32), fill=C(POP if r == 2 else SOFT, a1), anchor="mm")
    if endp > 0:
        ov = Image.new("RGBA", im.size, PAPER + (int(255 * endp),)); dd = ImageDraw.Draw(ov); te = t - RUN - HOLD
        def a_(t0): return int(255 * eo((te - t0) / 0.45))
        lw = 760 * K; lg = LOGO.resize((lw, int(LOGO.height * lw / LOGO.width)), Image.LANCZOS).convert("RGBA"); lg.putalpha(a_(0.25)); ov.alpha_composite(lg, ((W * K - lw) // 2, 420 * K))
        dd.text((W * K / 2, 1010 * K), "Ads bring the leads.", font=font(SERIF, 80), fill=(12, 40, 40, a_(0.6)), anchor="mm"); dd.text((W * K / 2, 1110 * K), "Follow-up books the jobs.", font=font(SERIF, 80), fill=DEEP + (a_(0.8),), anchor="mm")
        p = eo((te - 1.3) / 0.3)
        if p > 0:
            f = font(SANS, 44); txt = 'Comment "SYSTEM"'; tw = dd.textlength(txt, font=f); bw = tw + 110 * K; bh = 118 * K; cy = 1310 * K; sc = 0.85 + 0.15 * p
            dd.rounded_rectangle([W * K / 2 - bw * sc / 2, cy - bh * sc / 2, W * K / 2 + bw * sc / 2, cy + bh * sc / 2], radius=int(59 * K * sc), fill=DEEP + (int(255 * p),)); dd.text((W * K / 2, cy), txt, font=f, fill=(255, 255, 255, int(255 * p)), anchor="mm")
            dd.text((W * K / 2, 1420 * K), "and I'll show you the follow-up system we build", font=font(SANS, 30), fill=(70, 90, 90, a_(1.6)), anchor="mm")
        im = Image.alpha_composite(im.convert("RGBA"), ov).convert("RGB")
    return im.resize((W, H), Image.LANCZOS)
MODE = sys.argv[1]
if MODE == "stills":
    ts = [float(x) for x in sys.argv[2].split(",")]; ims = [frame(t).resize((360, 640), Image.LANCZOS) for t in ts]
    sh = Image.new("RGB", (360 * len(ims), 690), (250, 250, 250)); d = ImageDraw.Draw(sh)
    for i, (im, t) in enumerate(zip(ims, ts)): sh.paste(im, (i * 360, 50)); d.text((i * 360 + 10, 8), f"{i + 1}  {t:.1f}s", font=ImageFont.truetype(SANS, 28), fill=(12, 16, 18))
    sh.save(sys.argv[3], quality=90)
if MODE == "cover": frame(RUN + 0.6).save(sys.argv[2], quality=95)
if MODE == "render":
    OUT = sys.argv[2]; sr = 48000; a = np.zeros(int(TOTAL * sr), np.float32); tt = np.arange(int(0.06 * sr)) / sr
    for r in range(3):       # one note per bounce at take-off: the higher the bounce, the higher and louder the note
        for a_, b_, h in ARCS[r]:
            f0 = F0 * 2 ** (min(h, 340) / 340 * 2.6); amp = 0.05 + 0.4 * (min(h, 340) / 340) ** 0.8; n = np.arange(int(0.22 * sr)) / sr
            tk = (np.sin(2 * np.pi * f0 * n) + 0.3 * np.sin(2 * np.pi * 2 * f0 * n)) * np.exp(-n / 0.05) * np.minimum(1, n / 0.003) * amp; i0 = int(a_ * RUN * sr); a[i0:i0 + len(tk)] += tk[:len(a) - i0]
    if VER == "cta": n = np.arange(int(0.5 * sr)) / sr; i0 = int((RUN + HOLD + 1.3) * sr); a[i0:i0 + len(n)] += (np.sin(2 * np.pi * 1318.5 * n) + 0.5 * np.sin(2 * np.pi * 1975.5 * n)) * np.exp(-n / 0.14) * 0.2
    a = np.clip(a, -0.95, 0.95)
    wav = OUT + ".wav"; subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(sr), "-ac", "1", "-i", "-", wav], input=a.tobytes(), check=True)
    enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-i", wav, "-map", "0:v", "-map", "1:a", "-c:v", "libx264", "-preset", "veryfast", "-qp", "0", "-pix_fmt", "yuv444p", "-c:a", "pcm_s16le", OUT], stdin=subprocess.PIPE)
    for i in range(int(TOTAL * FPS)): enc.stdin.write(frame(i / FPS).tobytes())
    enc.stdin.close(); enc.wait(); print("done", TOTAL)

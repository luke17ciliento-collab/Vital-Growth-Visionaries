"""A8 fence companies: greenscreen cut (speaker cut out over fence photos), like the painters video.
usage: fence.py stills <t,...> <out.jpg> | render <out.mkv> | cover <out.jpg>      env HOOK=A|B|C  PUNCH=0..0.05"""
import sys, os, json, math, glob, difflib, subprocess
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance

S = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); R = os.path.dirname(S)
MODE = sys.argv[1]; HOOK = os.environ.get("HOOK", "A"); PUNCH = float(os.environ.get("PUNCH", "0"))
W, H, FPS = 1080, 1920, 30
SRC = f"{S}/src/IMG_1725.MOV"
TONEMAP = "zscale=t=linear:npl=203,format=gbrpf32le,zscale=p=bt709,tonemap=tonemap=mobius:param=0.35:desat=0,zscale=t=bt709:m=bt709:r=tv,format=yuv420p"
F_BLACK = "/usr/share/fonts/opentype/inter/Inter-Black.otf"; F_ARCH = f"{R}/fonts/Archivo.ttf"
INK = (12, 16, 18); YEL = (255, 204, 0); POP = (255, 214, 10); GREEN = (26, 160, 70); RED = (215, 40, 40); GREY = (90, 90, 90); TEAL = (24, 187, 166)
SAFE_L, SAFE_R, SAFE_RB, SAFE_T = 80, 1000, 900, 260
CUT = {x["id"]: x for x in json.load(open(f"{S}/out/cut.json"))}

# spoken hook + neon text hook per trial version
VERS = {"A": ("H3", ("FENCE COMPANIES:", "YOUR QUOTE", "LOSES AT THE KITCHEN TABLE", (255, 36, 36))),      # warning
        "B": ("H1", ("FENCE COMPANIES:", "MORE FENCES", "SAME AD SPEND", (46, 232, 106))),               # result
        "C": ("H2", ("FENCE COMPANIES:", "18-INCH POSTS", "WHY DID THAT GUY WIN?", (255, 214, 10))),      # curiosity
        "D": ("H4", ("FENCE COMPANIES:", "2 THINGS", "TO NEVER LOSE TO THE CHEAPEST QUOTE", (24, 187, 166)))}      # owner's off-script opener
BODY = ["01", "02", "03", "04", "05", "06", "07", "08", "09", "10", "11", "12", "13", "14", "15", "16", "17", "18", "19", "20", "21", "22", "23"]
ORDER = [VERS[HOOK][0]] + BODY
CAP = {   # clean caption text per line (what's said, tidied)
 "H0": "These two things are what holds back 99% of fencing companies. If I owned a fencing company in 2026 going into 2027, this is exactly what I would do.",
 "H4": "These two things are what holds back fencing companies. If I owned a fencing company in 2026 going into 2027, this is exactly what I would do.",
 "H1": "You didn't lose that fence job to another fence company. You lost at the kitchen table that you weren't even sitting at.",
 "H2": "Why do homeowners pick the fence that's going to be leaning in two winters?",
 "H3": "Fence company owners: if your estimate ends with 'I'll shoot you over a quote', you already lost that job.",
 "01": "Picture it. Three fence quotes are all on the fridge. The wife asks, 'why is this one $1,800 more?'",
 "02": "He says, 'no idea, they're all six-foot cedar.'",
 "03": "Nobody at that table knows that they're setting posts 18 inches deep.",
 "04": "You didn't lose that on price. You lost it because you showed up as a stranger. And a stranger only has one thing to compare: the price.",
 "05": "To them it's all the same fence, just different prices.",
 "06": "I have two fixes, and the second one is the one that closes.",
 "07": "So, fix number one. The second that someone books, they get a two-minute video from you. Automatically.",
 "08": "Who you are, what you do at the visit, and what you do before you get there.",
 "09": "Make sure you know the property lines, check the HOA rules, and have both the decision-makers there.",
 "10": "Then go ahead and visually show them the three mistakes that most owners make when picking a fencing company.",
 "11": "For example, picking the cheapest company that doesn't even focus on post depth.",
 "12": "Never checking permits or property lines.",
 "13": "And the biggest telltale giveaway is they have no warranty.",
 "14": "Now every other quote that comes up gets graded against the standard that you just set, before you even show up.",
 "15": "But that only gets you through the door.",
 "16": "Fix two is where the money's made. So before you leave, take your phone out and record a 60-second walkthrough.",
 "17": "For example: here's where the gate goes and why. Here's the materials I would use if I had a dog. And here's exactly what is included in your price.",
 "18": "And make sure you text this all to them with the quote in an itemized PDF.",
 "19": "Now when the person that wasn't home asks, 'why are they more?', then you are answering. Not your price.",
 "20": "Listen, you guys are already paying for these leads.",
 "21": "So closing more of the estimates that you already ran is the cheapest growth there is.",
 "22": "It is literally just the same exact ad spend, but way more booked jobs.",
 "23": "Comment CLOSE and I'll send you both video scripts, word for word.",
}

# ---------- timeline: every chunk of every line, back to back ----------
SEGS = []; LINE_T = {}; t = 0.0      # SEGS: (line, k, a, b, t0, n)
for li, lid in enumerate(ORDER):
    LINE_T[lid] = [t, None]
    for k, (a, b) in enumerate(CUT[lid]["chunks"]):
        n = round((b - a) * FPS); SEGS.append((lid, k, a, b, t, n)); t += n / FPS
    LINE_T[lid][1] = t
TOTAL = t
def out_time(lid, raw):      # raw clip time -> output time
    segs = [s for s in SEGS if s[0] == lid]
    for (_, k, a, b, t0, n) in segs:
        if raw <= b: return t0 + min(max(raw - a, 0), n / FPS)
    return segs[-1][4] + segs[-1][5] / FPS
def font(p, s): return ImageFont.truetype(p, s)
def norm(w): return "".join(ch for ch in w.lower() if ch.isalnum())
def timed_words(lid):
    ws = CUT[lid]["words"]; toks = CAP[lid].split()
    sm = difflib.SequenceMatcher(None, [norm(x) for x in toks], [norm(w[0]) for w in ws], autojunk=False); times = [None] * len(toks)
    for i, j, n in sm.get_matching_blocks():
        for k in range(n): times[i + k] = (out_time(lid, ws[j + k][1]), out_time(lid, ws[j + k][2]))
    known = [i for i, x in enumerate(times) if x]; t0l, t1l = LINE_T[lid]
    for i in range(len(toks)):
        if times[i]: continue
        p = max([k for k in known if k < i], default=None); q = min([k for k in known if k > i], default=None)
        a = times[p][1] if p is not None else t0l; b = times[q][0] if q is not None else t1l
        gap = [k for k in range(len(toks)) if (p is None or k > p) and (q is None or k < q)]; ix = gap.index(i); sp = (b - a) / len(gap)
        times[i] = (a + ix * sp, a + (ix + 1) * sp)
    return [(tok, s, e) for tok, (s, e) in zip(toks, times)]
F_KCAP = font(F_BLACK, 60)
def chunks(words, maxw=800):
    d = ImageDraw.Draw(Image.new("RGBA", (1, 1))); out, cur = [], []
    for w in words:
        trial = " ".join(x[0] for x in cur + [w])
        if cur and (d.textlength(trial, font=F_KCAP) + 16 * len(cur) > maxw or cur[-1][0].rstrip("'")[-1] in ".?!:" or len(cur) >= 4): out.append(cur); cur = [w]
        else: cur.append(w)
    if cur: out.append(cur)
    return [(c[0][1], (out[i + 1][0][1] if i + 1 < len(out) else c[-1][2] + 0.3), c) for i, c in enumerate(out)]
CAPS = [c for lid in ORDER for c in chunks(timed_words(lid))]

def kcap(ov, now, y=1450):
    for s, e, lit in CAPS:
        if not (s <= now < e): continue
        f = F_KCAP; d = ImageDraw.Draw(Image.new("RGBA", (1, 1))); sp = d.textlength(" ", font=f) + 16
        ws = [d.textlength(t_, font=f) for t_, _, _ in lit]; x = (W - (sum(ws) + sp * (len(ws) - 1))) / 2; asc, desc = f.getmetrics()
        for (t_, a, b), w in zip(lit, ws):
            on = a <= now < b + 0.05; sc = 1.0 + (0.12 * max(0, 1 - (now - a) / 0.12) if on else 0)
            l_, _, r_, _ = f.getbbox(t_, stroke_width=7); lay = Image.new("RGBA", (r_ - l_ + 8, asc + desc + 16), (0, 0, 0, 0))
            ImageDraw.Draw(lay).text((4 - l_, 8 + asc), t_, font=f, fill=POP if on else (255, 255, 255), stroke_width=7, stroke_fill=(0, 0, 0), anchor="ls")
            cx = x + (l_ + r_) / 2
            if sc != 1: lay = lay.resize((int(lay.width * sc), int(lay.height * sc)), Image.LANCZOS)
            ov.alpha_composite(lay, (int(cx - lay.width / 2), int(y - lay.height / 2))); x += w + sp
        return

# ---------- neon hook block ----------
def neon_text(text, size, col, glow=True, stroke=6, maxw=None):
    f = font(F_ARCH, size); d = ImageDraw.Draw(Image.new("RGBA", (1, 1)))
    while maxw and d.textlength(text, font=f) > maxw: size -= 2; f = font(F_ARCH, size)
    l, t_, r, b = d.textbbox((0, 0), text, font=f, stroke_width=stroke); pad = 60 if glow else 10
    im = Image.new("RGBA", (r - l + 2 * pad, b - t_ + 2 * pad), (0, 0, 0, 0))
    if glow:
        g = Image.new("RGBA", im.size, (0, 0, 0, 0)); ImageDraw.Draw(g).text((pad - l, pad - t_), text, font=f, fill=col + (255,))
        halo = g.filter(ImageFilter.GaussianBlur(22)); a = np.asarray(halo).copy(); a[..., 3] = np.clip(a[..., 3] * 1.3, 0, 255); im.alpha_composite(Image.fromarray(a)); im.alpha_composite(g.filter(ImageFilter.GaussianBlur(7)))
    face = tuple(min(255, int(c * 0.8 + 255 * 0.2)) for c in col) if glow else col
    ImageDraw.Draw(im).text((pad - l, pad - t_), text, font=f, fill=face + (255,), stroke_width=stroke, stroke_fill=(10, 14, 12, 255)); return im
_nb = {}
def neon_block(big=False):
    if big in _nb: return _nb[big]
    kick, main, sub, col = VERS[HOOK][1]; s = 1.2 if big else 1.0; mw = SAFE_R - SAFE_L - 20
    a = neon_text(kick, int(40 * s), (255, 255, 255), False, 5, mw); b = neon_text(main, int(112 * s), col, True, 6, mw); c = neon_text(sub, int(54 * s), (255, 255, 255), False, 6, mw)
    def ink(im):
        a_ = np.asarray(im.getchannel("A")); rows = np.where(a_.max(1) > 200)[0]; return rows[0], rows[-1]
    (a0, a1), (b0, b1), (c0, c1) = ink(a), ink(b), ink(c); gap = 10; ya = 60; yb = ya + a1 + gap - b0; yc = yb + b1 + gap - c0
    im = Image.new("RGBA", (W, yc + c.height + 60), (0, 0, 0, 0))
    im.alpha_composite(b, ((W - b.width) // 2, yb)); im.alpha_composite(a, ((W - a.width) // 2, ya)); im.alpha_composite(c, ((W - c.width) // 2, yc)); bb = im.getbbox()
    _nb[big] = im.crop((0, bb[1], W, bb[3])); return _nb[big]

# ---------- small graphics ----------
def ease(x): x = min(1, max(0, x)); return 1 - (1 - x) ** 3
def soft_shadow(im, blur=12, alpha=110, off=(0, 6)):
    sh = Image.new("RGBA", (im.width + 4 * blur, im.height + 4 * blur), (0, 0, 0, 0)); m = Image.new("RGBA", im.size, (0, 0, 0, alpha)); m.putalpha(im.getchannel("A").point(lambda v: v * alpha // 255))
    sh.alpha_composite(m, (2 * blur + off[0], 2 * blur + off[1])); sh = sh.filter(ImageFilter.GaussianBlur(blur)); sh.alpha_composite(im, (2 * blur, 2 * blur)); return sh
def pop(ov, im, cx, cy, age, dur=0.2):
    if age < 0: return
    p = ease(age / dur); sc = 0.6 + 0.4 * p + 0.07 * math.sin(math.pi * min(1, age / dur))
    if abs(sc - 1) > 1e-3: im = im.resize((max(1, int(im.width * sc)), max(1, int(im.height * sc))), Image.LANCZOS)
    s_ = soft_shadow(im); ov.alpha_composite(s_, (int(cx - s_.width / 2), int(cy - s_.height / 2)))
def tag(text, col=YEL, fg=INK, size=40, pad=16):
    f = font(F_BLACK, size); d = ImageDraw.Draw(Image.new("RGBA", (1, 1))); w = d.textlength(text, font=f)
    im = Image.new("RGBA", (int(w + 2 * pad), size + 2 * pad - 4), (0, 0, 0, 0)); dd = ImageDraw.Draw(im)
    dd.rounded_rectangle([0, 0, im.width - 1, im.height - 1], radius=8, fill=col + (255,)); dd.text((pad, pad - size * 0.18), text, font=f, fill=fg); return im
def card(lines, w=300):
    fs = [(font(F_BLACK, s), t_, c) for t_, s, c in lines]; d = ImageDraw.Draw(Image.new("RGBA", (1, 1)))
    hh = sum(f.size + 8 for f, _, _ in fs) + 28; im = Image.new("RGBA", (w, hh), (0, 0, 0, 0)); dd = ImageDraw.Draw(im)
    dd.rounded_rectangle([0, 0, w - 1, hh - 1], radius=18, fill=(255, 255, 255, 250)); y = 14
    for f, t_, c in fs:
        tw = d.textlength(t_, font=f); dd.text(((w - tw) / 2, y), t_, font=f, fill=c); y += f.size + 8
    return im
def row(text, col, w=640):
    f = font(F_BLACK, 34); im = Image.new("RGBA", (w, 58), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, w - 1, 57], radius=12, fill=(255, 255, 255, 250)); d.ellipse([14, 13, 46, 45], fill=col); d.text((60, 8), text, font=f, fill=INK); return im
_c = {}
def G(key, fn):
    if key not in _c: _c[key] = fn()
    return _c[key]
CARD_Y = 640       # empty band between the hook block and the top of his head; one idea at a time
# (line id, offset into the line, builder, x, y, lives until the end of line id)
EVENTS = [
 ("01", 0.9, lambda: card([("QUOTE 1", 30, GREY), ("6 ft cedar", 34, INK)], 250), 265, CARD_Y + 30, "03"),
 ("01", 1.2, lambda: card([("QUOTE 2", 30, GREY), ("6 ft cedar", 34, INK)], 250), 540, CARD_Y + 30, "03"),
 ("01", 1.5, lambda: card([("QUOTE 3", 30, GREY), ("6 ft cedar", 34, INK)], 250), 815, CARD_Y + 30, "03"),
 ("01", 4.4, lambda: tag("+$1,800", RED, (255, 255, 255), 40, 14), 815, CARD_Y - 70, "03"),
 ("03", 1.3, lambda: tag('18" posts', INK, (255, 255, 255), 34, 12), 265, CARD_Y - 68, "03"),
 ("06", 0.2, lambda: tag("2 FIXES", (255, 255, 255), INK, 54, 22), 540, CARD_Y, "06"),
 ("07", 0.3, lambda: tag("FIX #1", TEAL, (255, 255, 255), 56, 22), 540, CARD_Y - 62, "09"),
 ("07", 2.2, lambda: card([("Auto pre-visit video", 36, INK), ("2 minutes, sent when they book", 26, GREY)], 600), 540, CARD_Y + 52, "09"),
 ("10", 2.2, lambda: tag("3 MISTAKES", (255, 255, 255), INK, 42, 16), 540, CARD_Y - 96, "13"),
 ("11", 1.2, lambda: row("Cheapest quote, shallow posts", RED), 540, CARD_Y - 30, "13"),
 ("12", 0.2, lambda: row("No permits or property lines", RED), 540, CARD_Y + 34, "13"),
 ("13", 1.6, lambda: row("No written warranty", RED), 540, CARD_Y + 98, "13"),
 ("16", 0.1, lambda: tag("FIX #2", TEAL, (255, 255, 255), 56, 22), 540, CARD_Y - 62, "18"),
 ("16", 3.0, lambda: card([("60-second walkthrough", 36, INK), ("recorded before you leave", 26, GREY)], 600), 540, CARD_Y + 52, "17"),
 ("18", 1.4, lambda: card([("Quote + itemized PDF", 36, INK), ("texted with the video", 26, GREY)], 600), 540, CARD_Y + 52, "18"),
 ("22", 0.9, lambda: card([("Same ad spend", 34, GREY), ("MORE BOOKED JOBS", 46, GREEN)], 560), 540, CARD_Y, "22"),
 ("23", 0.1, lambda: tag('Comment "CLOSE"', TEAL, (255, 255, 255), 62, 28), 540, CARD_Y, "23"),
]
def events_at(now):
    for i, (lid, off, fn, x, y, until) in enumerate(EVENTS):
        t0 = LINE_T[lid][0] + off
        if t0 <= now < LINE_T[until][1]: yield i, fn, x, y, now - t0
def sfx_times(): return [(LINE_T[lid][0] + off, -6) for lid, off, *_ in EVENTS]

# ---------- picture ----------
def cover(im, w, h):
    k = max(w / im.width, h / im.height); im = im.resize((int(im.width * k) + 1, int(im.height * k) + 1), Image.LANCZOS)
    x, y = (im.width - w) // 2, (im.height - h) // 2; return im.crop((x, y, x + w, y + h))
def backdrop():
    fs = sorted(glob.glob(f"{S}/bg_ok/*.jpg")); bg = Image.new("RGB", (W, H)); tw, th = W // 2, H // 3
    for i, f in enumerate(fs[:6]): bg.paste(cover(Image.open(f).convert("RGB"), tw, th), ((i % 2) * tw, (i // 2) * th))
    return np.asarray(ImageEnhance.Brightness(bg).enhance(0.72)).astype(np.float32)
BG = backdrop()
BASE = 0.85; FACE = (540, 1050)      # speaker scale, and his face centre after scaling
def read_fg(a, n):
    p = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{a:.3f}", "-i", SRC, "-frames:v", str(n), "-vf", f"{TONEMAP},scale={W}:{H}:flags=lanczos,fps=30", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True)
    x = np.frombuffer(p.stdout, np.uint8).reshape(-1, H, W, 3)
    return x if len(x) >= n else np.concatenate([x] + [x[-1:]] * (n - len(x)))
_sess = None
def matte_one(rgb):       # single-frame matte for stills, before the full matte files exist
    global _sess
    import onnxruntime as ort
    if _sess is None: _sess = ort.InferenceSession(f"{S}/models/rvm50.onnx", providers=["CPUExecutionProvider"])
    x = rgb.transpose(2, 0, 1)[None].astype(np.float32) / 255; rec = [np.zeros((1, 1, 1, 1), np.float32)] * 4
    for _ in range(3): fgr, pha, *rec = _sess.run(None, {"src": x, "r1i": rec[0], "r2i": rec[1], "r3i": rec[2], "r4i": rec[3], "downsample_ratio": np.array([0.4], np.float32)})
    return (np.clip(pha[0, 0], 0, 1) * 255).astype(np.uint8)
def read_alpha(lid, k, i0, n):
    f = f"{S}/out/alpha/{lid}_{k}.mkv"
    if not os.path.exists(f + ".done"): return None
    p = subprocess.run(["ffmpeg", "-v", "error", "-i", f, "-vf", f"select='gte(n\\,{i0})'", "-frames:v", str(n), "-vsync", "0", "-f", "rawvideo", "-pix_fmt", "gray", "-"], capture_output=True)
    x = np.frombuffer(p.stdout, np.uint8).reshape(-1, H, W)
    return x if len(x) >= n else np.concatenate([x] + [x[-1:]] * (n - len(x)))
def place(fg, al, lid):
    """cut-out speaker over the backdrop; alternate lines punch in 8% around the face (face-locked jump cuts)"""
    z = 1.08 if ORDER.index(lid) % 2 else 1.0; z *= 1 + PUNCH; s_ = BASE; k = s_ * z      # shrink toward the bottom centre, then punch in around the face
    M = np.float32([[k, 0, z * (W / 2) * (1 - s_) + FACE[0] * (1 - z)], [0, k, z * H * (1 - s_) + FACE[1] * (1 - z)]])
    fg = cv2.warpAffine(fg, M, (W, H), flags=cv2.INTER_AREA if k < 1 else cv2.INTER_LANCZOS4, borderMode=cv2.BORDER_REPLICATE); al = cv2.warpAffine(al, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=0)
    a = np.clip((al.astype(np.float32) / 255 - 0.08) / 0.84, 0, 1)[..., None]
    return (fg.astype(np.float32) * a + BG * (1 - a)).astype(np.uint8)

def compose(frame, now):
    im = Image.fromarray(frame).convert("RGBA"); ov = Image.new("RGBA", (W, H), (0, 0, 0, 0)); nb = neon_block()
    sh = Image.new("RGBA", (W, 560), (0, 0, 0, 0)); arr = (np.clip(1 - np.arange(560) / 560, 0, 1) ** 1.4 * 190).astype(np.uint8); sh.putalpha(Image.fromarray(np.repeat(arr[:, None], W, 1))); ov.alpha_composite(sh, (0, 0))
    ov.alpha_composite(nb, (0, SAFE_T))
    for i, fn, x, y, age in events_at(now): pop(ov, G(i, fn), x, y, age)
    kcap(ov, now); im.alpha_composite(ov); return im.convert("RGB")

def click(sr=48000):
    t_ = np.arange(int(0.05 * sr)) / sr; nz = np.random.default_rng(3).standard_normal(len(t_)); sp = np.fft.rfft(nz); fr = np.fft.rfftfreq(len(t_), 1 / sr); sp[(fr < 2500) | (fr > 9000)] = 0; nz = np.fft.irfft(sp, len(t_))
    s = nz / np.abs(nz).max() * np.exp(-t_ / 0.0025) + 0.5 * np.sin(2 * np.pi * 900 * t_) * np.exp(-t_ / 0.006); return s / np.abs(s).max()

def frame_at(now):
    lid, k, a, b, t0, n = max((s for s in SEGS if s[4] <= now + 1e-6), key=lambda s: s[4]); i = min(int(round((now - t0) * FPS)), n - 1)
    fg = read_fg(a + i / FPS, 1)[0]; al = read_alpha(lid, k, i, 1); al = al[0] if al is not None else matte_one(fg)
    return compose(place(fg, al, lid), now)

if MODE == "stills":
    ts = [float(x) for x in sys.argv[2].split(",")]; ims = [frame_at(t_).resize((360, 640), Image.LANCZOS) for t_ in ts]
    cols = min(6, len(ims)); rows = (len(ims) + cols - 1) // cols; shh = Image.new("RGB", (360 * cols, 690 * rows), (250, 250, 250)); d = ImageDraw.Draw(shh)
    for i, (im, t_) in enumerate(zip(ims, ts)):
        x, y = (i % cols) * 360, (i // cols) * 690; shh.paste(im, (x, y + 50)); d.text((x + 10, y + 8), f"{i + 1}  {t_:.1f}s", font=font(F_BLACK, 28), fill=INK)
    shh.save(sys.argv[3], quality=90); print("total", round(TOTAL, 2), {k: round(v[0], 1) for k, v in LINE_T.items()})
if MODE == "cover":
    fg = read_fg(CUT["04"]["chunks"][0][0] + 1.0, 1)[0]; im = Image.fromarray(place(fg, matte_one(fg), "01")).convert("RGBA"); ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ov.alpha_composite(Image.new("RGBA", (W, 760), (0, 0, 0, 120)), (0, 0)); ov.alpha_composite(neon_block(True), (0, 290))
    im.alpha_composite(ov); im.convert("RGB").save(sys.argv[2], quality=95)
if MODE == "render":
    OUT = sys.argv[2]; sr = 48000; voice = np.zeros(int(TOTAL * sr) + sr, np.float32)
    for lid, k, a, b, t0, n in SEGS:
        raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{a:.3f}", "-t", f"{n / FPS:.3f}", "-i", SRC, "-vn", "-ac", "1", "-ar", str(sr), "-f", "f32le", "-"], capture_output=True).stdout
        x = np.frombuffer(raw, np.float32).copy(); fl = int(0.012 * sr); x[:fl] *= np.linspace(0, 1, fl); x[-fl:] *= np.linspace(1, 0, fl); i0 = int(t0 * sr); voice[i0:i0 + len(x)] += x
    sfx = np.zeros_like(voice); ck = click()
    for t_, db in sfx_times(): i0 = int(t_ * sr); sfx[i0:i0 + len(ck)] += ck * 10 ** (db / 20) * 0.5
    mix = np.clip(voice + sfx, -1, 1)[:int(TOTAL * sr)]; wav = OUT + ".wav"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(sr), "-ac", "1", "-i", "-", wav], input=mix.astype(np.float32).tobytes(), check=True)
    enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-i", wav, "-map", "0:v", "-map", "1:a",
                            "-c:v", "libx264", "-preset", "veryfast", "-qp", "0", "-pix_fmt", "yuv444p", "-c:a", "pcm_s16le", "-shortest", OUT], stdin=subprocess.PIPE); m = 0
    for lid, k, a, b, t0, n in SEGS:
        fg = read_fg(a, n); al = read_alpha(lid, k, 0, n); assert al is not None, f"matte missing for {lid}_{k}"
        for i in range(n): enc.stdin.write(compose(place(fg[i], al[i], lid), m / FPS).tobytes()); m += 1
        print(lid, k, m, flush=True)
    enc.stdin.close(); enc.wait(); print("done", m, round(TOTAL, 2))

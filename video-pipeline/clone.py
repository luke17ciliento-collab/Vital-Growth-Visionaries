"""Two-roofer clone reel, rebuilt 2026-11-16 (the first editor was lost in a machine reset).
Changes vs the posted version: tighter two-shot (faces ~25% bigger), no denoise, no colour grade (HLG->BT.709 conversion only),
lossless master so the upload file is the only lossy encode.
usage: clone2.py <scratch> stills <t,...> <out.jpg> | render <out.mkv> | cover <out.jpg>      env HOOK=A|B|C  PUNCH=0..0.05"""
import sys, os, json, math, difflib, subprocess
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter

C = sys.argv[1]; MODE = sys.argv[2]
FONTS = os.path.join(os.path.dirname(C), "fonts")
W, H, FPS = 1080, 1920, 30
SRC = {k: f"{C}/src/IMG_{k}.MOV" for k in ("1637", "1638", "1639", "1640")}
WORDS = json.load(open(f"{C}/words.json"))
HOOK = os.environ.get("HOOK", "B"); PUNCH = float(os.environ.get("PUNCH", "0"))
TONEMAP = ("zscale=t=linear:npl=203,format=gbrpf32le,zscale=p=bt709,tonemap=tonemap=mobius:param=0.35:desat=0,"
           "zscale=t=bt709:m=bt709:r=tv,format=yuv420p")
INK = (12, 16, 18); YEL = (255, 204, 0); POP = (255, 214, 10)
SAFE_L, SAFE_R, SAFE_RB, SAFE_T = 80, 1000, 900, 260

# tighter two-shot window into the 4K frame (both roofers, head to mid-thigh); crop width 1620 >= 1080, so no upscale
X0, Y0, CW, CROPH = 175, 118, 1700, 3022
K = W / CW
SEAM_4K = 1080                                   # left half from Roofer A's take, right half from Roofer B's
SEAM = (SEAM_4K - X0) * K
FACE_4K = {"A": (482, 1241), "B": (1540, 1217)}
PAIR_X = {s: (x - X0) * K for s, (x, y) in FACE_4K.items()}
IDLE = {"A": ("1638", 121.6, 3.5), "B": ("1639", 181.0, 2.8)}       # silent, mouth shut, standing still

# kind, clip, in, out, speaker, caption, extra
BEATS = [
 ("int",  "1637", 58.85, 61.10, None, "So you're two roofers in the same exact town?", {}),
 ("int",  "1637", 74.85, 76.95, None, "Okay, so what's your ad spend budget?", {"card": ("AD BUDGET?", "what are you spending a month")}),
 ("pair", "1638", 14.10, 15.25, "A", "Five K a month.", {}),
 ("pair", "1639", 44.45, 45.85, "B", "Five thousand dollars a month.", {}),
 ("pair", "1638", 104.20, 110.20, "A", "I boost posts with no location limits, send the clicks to my homepage, and then I just respond to them whenever I feel like.", {"props": "A1"}),
 ("pair", "1639", 141.95, 147.55, "B", "I run a tight service radius campaign with real landing pages and respond to every lead within five minutes.", {"props": "B1"}),
 ("pair", None, 0.0, 1.40, None, None, {"days": True}),
 ("pair", "1638", 146.45, 149.75, "A", "Nah dude, marketing doesn't work. All these leads are just tire kickers.", {"props": "A2"}),
 ("pair", "1639", 219.80, 223.25, "B", "Doing great, man. I'm booked a month out and hired a whole new crew.", {"props": "B2"}),
 ("int",  "1640", 208.85, 214.66, None, "See, the difference wasn't the budget. It was the system around the ad. Go ahead and DM me AUDIT and I'll tell you which owner you are.", {"cta": True}),
]
STARTS = []; _t = 0.0
for b in BEATS:
    n = round((b[3] - b[2]) * FPS); STARTS.append((_t, n)); _t += n / FPS
TOTAL = _t

HOOKS = {"A": ("ROOFERS:", "SAME BUDGET", "ONLY ONE GETS JOBS", (255, 36, 36)),
         "B": ("$5K A MONTH:", "BOOKED SOLID", "VS TIRE KICKERS", (46, 232, 106)),
         "C": ("TWO ROOFERS,", "SAME TOWN", "SAME $5K BUDGET", (255, 214, 10))}

def font(path, size): return ImageFont.truetype(path, size)
F_ARCH = os.path.join(FONTS, "Archivo.ttf"); F_BLACK = "/usr/share/fonts/opentype/inter/Inter-Black.otf"

# ---------- neon hook block (kicker / big glowing line / sub) ----------
def neon_text(text, size, col, glow=True, stroke=6):
    f = font(F_ARCH, size); d = ImageDraw.Draw(Image.new("RGBA", (1, 1))); l, t, r, b = d.textbbox((0, 0), text, font=f, stroke_width=stroke)
    pad = 60 if glow else 10; im = Image.new("RGBA", (r - l + 2 * pad, b - t + 2 * pad), (0, 0, 0, 0))
    if glow:
        g = Image.new("RGBA", im.size, (0, 0, 0, 0)); ImageDraw.Draw(g).text((pad - l, pad - t), text, font=f, fill=col + (255,))
        halo = g.filter(ImageFilter.GaussianBlur(22)); a = np.asarray(halo).copy(); a[..., 3] = np.clip(a[..., 3] * 1.3, 0, 255); im.alpha_composite(Image.fromarray(a))
        im.alpha_composite(g.filter(ImageFilter.GaussianBlur(7)))
    face = tuple(min(255, int(c * 0.8 + 255 * 0.2)) for c in col) if glow else col
    ImageDraw.Draw(im).text((pad - l, pad - t), text, font=f, fill=face + (255,), stroke_width=stroke, stroke_fill=(10, 14, 12, 255))
    return im
_nb = {}
def neon_block(hk, big=False):
    if (hk, big) in _nb: return _nb[(hk, big)]
    kick, main, sub, col = HOOKS[hk]; s = 1.25 if big else 1.0
    a = neon_text(kick, int(40 * s), (255, 255, 255), False, 5); b = neon_text(main, int(118 * s), col); c = neon_text(sub, int(56 * s), (255, 255, 255), False, 6)
    maxw = SAFE_R - SAFE_L - 10
    if b.width - 120 > maxw: k = maxw / (b.width - 120); b = b.resize((int(b.width * k), int(b.height * k)), Image.LANCZOS)
    def ink(im):     # rows that hold the glyphs themselves (not the glow)
        a_ = np.asarray(im.getchannel("A")); rows = np.where(a_.max(1) > 200)[0]; return rows[0], rows[-1]
    (a0, a1), (b0, b1), (c0, c1) = ink(a), ink(b), ink(c); gap = 10
    ya = 60; yb = ya + a1 + gap - b0; yc = yb + b1 + gap - c0
    im = Image.new("RGBA", (W, yc + c.height + 60), (0, 0, 0, 0))
    im.alpha_composite(b, ((W - b.width) // 2, yb)); im.alpha_composite(a, ((W - a.width) // 2, ya)); im.alpha_composite(c, ((W - c.width) // 2, yc)); bb = im.getbbox()
    im = im.crop((0, bb[1], W, bb[3])); _nb[(hk, big)] = im; return im

def shade(h=640, a=160):
    arr = (np.clip(1 - np.arange(h) / h, 0, 1) ** 1.6 * a).astype(np.uint8)
    im = Image.new("RGBA", (W, h), (0, 0, 0, 0)); im.putalpha(Image.fromarray(np.repeat(arr[:, None], W, 1))); return im
SHADE = shade()

def ease(x): x = min(1, max(0, x)); return 1 - (1 - x) ** 3
def soft_shadow(im, blur=12, alpha=90, off=(0, 6)):
    sh = Image.new("RGBA", (im.width + 4 * blur, im.height + 4 * blur), (0, 0, 0, 0))
    m = Image.new("RGBA", im.size, (0, 0, 0, alpha)); m.putalpha(im.getchannel("A").point(lambda v: v * alpha // 255))
    sh.alpha_composite(m, (2 * blur + off[0], 2 * blur + off[1])); sh = sh.filter(ImageFilter.GaussianBlur(blur)); sh.alpha_composite(im, (2 * blur, 2 * blur)); return sh
def pop(ov, im, cx, cy, age, dur=0.2):
    if age < 0: return
    p = ease(age / dur); sc = 0.6 + 0.4 * p + 0.07 * math.sin(math.pi * min(1, age / dur))
    if abs(sc - 1) > 1e-3: im = im.resize((max(1, int(im.width * sc)), max(1, int(im.height * sc))), Image.LANCZOS)
    s = soft_shadow(im); ov.alpha_composite(s, (int(cx - s.width / 2), int(cy - s.height / 2)))

def tag(text, col=YEL, fg=INK, size=40, pad=16):
    f = font(F_BLACK, size); d = ImageDraw.Draw(Image.new("RGBA", (1, 1))); w = d.textlength(text, font=f)
    im = Image.new("RGBA", (int(w + 2 * pad), size + 2 * pad - 4), (0, 0, 0, 0)); dd = ImageDraw.Draw(im)
    dd.rounded_rectangle([0, 0, im.width - 1, im.height - 1], radius=8, fill=col + (255,)); dd.text((pad, pad - size * 0.18), text, font=f, fill=fg); return im

def card(lines, w=300):
    fs = [(font(F_BLACK, s), t, c) for t, s, c in lines]; d = ImageDraw.Draw(Image.new("RGBA", (1, 1)))
    hh = sum(f.size + 8 for f, _, _ in fs) + 28; im = Image.new("RGBA", (w, hh), (0, 0, 0, 0)); dd = ImageDraw.Draw(im)
    dd.rounded_rectangle([0, 0, w - 1, hh - 1], radius=18, fill=(255, 255, 255, 250)); y = 14
    for f, t, c in fs:
        tw = d.textlength(t, font=f); dd.text(((w - tw) / 2, y), t, font=f, fill=c); y += f.size + 8
    return im
def map_card(radius_px, label, col):
    im = Image.new("RGBA", (300, 300), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, 299, 299], radius=18, fill=(232, 240, 236, 255))
    for i in range(0, 380, 38): d.line([(i, 0), (i - 80, 300)], fill=(210, 222, 216), width=6)
    lay = Image.new("RGBA", im.size, (0, 0, 0, 0)); ImageDraw.Draw(lay).ellipse([150 - radius_px, 130 - radius_px, 150 + radius_px, 130 + radius_px], fill=col + (70,))
    im.alpha_composite(lay); d = ImageDraw.Draw(im); d.ellipse([150 - radius_px, 130 - radius_px, 150 + radius_px, 130 + radius_px], outline=col + (255,), width=5)
    d.ellipse([140, 120, 160, 140], fill=(220, 40, 40)); f = font(F_BLACK, 26); w = d.textlength(label, font=f)
    d.rounded_rectangle([12, 240, 288, 288], radius=10, fill=(255, 255, 255)); d.text(((300 - w) / 2, 248), label, font=f, fill=INK)
    mask = Image.new("L", im.size, 0); ImageDraw.Draw(mask).rounded_rectangle([0, 0, 299, 299], radius=18, fill=255); im.putalpha(Image.fromarray(np.minimum(np.asarray(im.getchannel("A")), np.asarray(mask)))); return im
def boost():
    im = Image.new("RGBA", (260, 86), (0, 0, 0, 0)); d = ImageDraw.Draw(im); d.rounded_rectangle([0, 0, 259, 85], radius=16, fill=(24, 119, 242, 255))
    f = font(F_BLACK, 40); w = d.textlength("Boost post", font=f); d.text(((260 - w) / 2, 18), "Boost post", font=f, fill=(255, 255, 255)); return im
GREEN = (26, 160, 70); RED = (215, 40, 40); GREY = (90, 90, 90)
PROPS = {
 "A1": [(0.05, boost), (1.2, lambda: map_card(160, "No location limits", RED)), (3.6, lambda: card([("Called back", 30, GREY), ("7:42 PM", 56, RED)], 260))],
 "B1": [(0.6, lambda: map_card(52, "15-mile radius", GREEN)), (2.0, lambda: card([("ROOF REPAIR", 30, INK), ("Get a free quote", 26, GREY), ("CALL NOW", 32, GREEN)], 280)),
        (3.9, lambda: card([("Texted in", 30, GREY), ("4 min", 60, GREEN)], 260))],
 "A2": [(0.9, lambda: card([("Jobs booked", 30, GREY), ("0", 90, RED)], 240))],
 "B2": [(1.0, lambda: card([("Booked out", 30, GREY), ("4 WEEKS", 56, GREEN)], 300)), (2.2, lambda: card([("+1 crew", 52, GREEN)], 240))],
}
PROP_K = 0.8; _pc = {}
def prop_img(pk, i):
    if (pk, i) not in _pc:
        im = PROPS[pk][i][1](); _pc[(pk, i)] = im.resize((int(im.width * PROP_K), int(im.height * PROP_K)), Image.LANCZOS)
    return _pc[(pk, i)]
def slot_y(pk, i):
    y = 1110
    for j in range(len(PROPS[pk])):
        h = prop_img(pk, j).height
        if j == i: return y + h / 2
        y += h + 12

# ---------- captions: spoken-word timing mapped onto the caption text ----------
def norm(w): return "".join(ch for ch in w.lower() if ch.isalnum())
def timed_words(bi):
    kind, clip, a, b, spk, cap, ex = BEATS[bi]
    if not cap: return []
    ws = [w for w in WORDS[f"{clip}_{a}"] if w[2] > a - 0.05 and w[1] < b + 0.05]
    toks = cap.split(); sm = difflib.SequenceMatcher(None, [norm(t) for t in toks], [norm(w[0]) for w in ws], autojunk=False)
    times = [None] * len(toks)
    for i, j, n in sm.get_matching_blocks():
        for k in range(n): times[i + k] = (ws[j + k][1], ws[j + k][2])
    known = [i for i, t in enumerate(times) if t]
    for i in range(len(toks)):                     # fill gaps by interpolation
        if times[i]: continue
        p = max([k for k in known if k < i], default=None); q = min([k for k in known if k > i], default=None)
        t0 = times[p][1] if p is not None else a; t1 = times[q][0] if q is not None else b
        lo = [k for k in range(len(toks)) if (p is None or k > p) and (q is None or k < q)]; idx = lo.index(i); span = (t1 - t0) / len(lo)
        times[i] = (t0 + idx * span, t0 + (idx + 1) * span)
    t0, n = STARTS[bi]
    return [(tok, t0 + max(0, s - a), t0 + max(0, e - a)) for tok, (s, e) in zip(toks, times)]
def chunks(words, maxw, f):
    d = ImageDraw.Draw(Image.new("RGBA", (1, 1))); out, cur = [], []
    for w in words:
        trial = " ".join(x[0] for x in cur + [w])
        if cur and (d.textlength(trial, font=f) > maxw or cur[-1][0][-1] in ".?!"): out.append(cur); cur = [w]
        else: cur.append(w)
    if cur: out.append(cur)
    res = []
    for i, c in enumerate(out):
        s = c[0][1]; e = out[i + 1][0][1] if i + 1 < len(out) else c[-1][2] + 0.4
        res.append((s, e, c))
    return res
F_CHEST = font(F_BLACK, 40); F_KCAP = font(F_BLACK, 58)
CH = [chunks(timed_words(i), 700 if b[0] == "pair" else 820, F_CHEST if b[0] == "pair" else F_KCAP) for i, b in enumerate(BEATS)]

def chest(ov, bi, now, side):
    for s, e, lit in CH[bi]:
        if not (s <= now < e): continue
        f = F_CHEST; d = ImageDraw.Draw(Image.new("RGBA", (1, 1))); sp = d.textlength(" ", font=f)
        ws = [d.textlength(t, font=f) for t, _, _ in lit]; tw = sum(ws) + sp * (len(ws) - 1)
        im = Image.new("RGBA", (int(tw + 36), 70), (0, 0, 0, 0)); dd = ImageDraw.Draw(im)
        dd.rounded_rectangle([0, 0, im.width - 1, 69], radius=10, fill=(255, 255, 255, 250)); x = 18
        for (t, a, b), w in zip(lit, ws):
            if a <= now < b + 0.05: dd.rounded_rectangle([x - 5, 10, x + w + 5, 60], radius=8, fill=POP)
            dd.text((x, 13), t, font=f, fill=INK); x += w + sp
        cx = min(max(PAIR_X[side], SAFE_L + im.width / 2), SAFE_RB - im.width / 2)
        s_ = soft_shadow(im, 10, 80, (0, 5)); ov.alpha_composite(s_, (int(cx - s_.width / 2), 1040 - 20)); return

def kcap(ov, bi, now, y):
    """trial-reel captions: the spoken word turns pop yellow with a small scale pop"""
    for s, e, lit in CH[bi]:
        if not (s <= now < e): continue
        f = F_KCAP; d = ImageDraw.Draw(Image.new("RGBA", (1, 1))); sp = d.textlength(" ", font=f) + 16
        ws = [d.textlength(t, font=f) for t, _, _ in lit]; x = (W - (sum(ws) + sp * (len(ws) - 1))) / 2
        for (t, a, b), w in zip(lit, ws):
            on = a <= now < b + 0.05; sc = 1.0 + (0.12 * max(0, 1 - (now - a) / 0.12) if on else 0)
            asc, desc = f.getmetrics(); l_, _, r_, _ = f.getbbox(t, stroke_width=6)        # shared baseline for every word
            lay = Image.new("RGBA", (r_ - l_ + 8, asc + desc + 14), (0, 0, 0, 0))
            ImageDraw.Draw(lay).text((4 - l_, 7 + asc), t, font=f, fill=POP if on else (255, 255, 255), stroke_width=6, stroke_fill=(0, 0, 0), anchor="ls")
            cx_ = x + (l_ + r_) / 2; cy_ = y
            if sc != 1: lay = lay.resize((int(lay.width * sc), int(lay.height * sc)), Image.LANCZOS)
            ov.alpha_composite(lay, (int(cx_ - lay.width / 2), int(cy_ - lay.height / 2))); x += w + sp
        return

def big_card(ov, line1, line2, age):
    if age < 0: return
    f1 = font(F_ARCH, 120); f2 = font(F_BLACK, 50); d = ImageDraw.Draw(Image.new("RGBA", (1, 1)))
    while d.textlength(line1, font=f1) > 840: f1 = font(F_ARCH, f1.size - 4)
    im = Image.new("RGBA", (W, 300), (0, 0, 0, 0)); dd = ImageDraw.Draw(im); w1 = dd.textlength(line1, font=f1); w2 = dd.textlength(line2, font=f2)
    dd.text(((W - w1) / 2, 10), line1, font=f1, fill=YEL, stroke_width=8, stroke_fill=(0, 0, 0))
    dd.text(((W - w2) / 2, 190), line2, font=f2, fill=(255, 255, 255), stroke_width=6, stroke_fill=(0, 0, 0))
    pop(ov, im, W / 2, 1180, age, 0.18)

# ---------- picture ----------
def read(clip, t, n, box):
    cw, ch, x0, y0 = box
    p = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{t:.3f}", "-i", SRC[clip], "-frames:v", str(n), "-vf",
                        f"{TONEMAP},crop={cw}:{ch}:{x0}:{y0},scale={W}:{H}:flags=lanczos,fps=30", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True)
    a = np.frombuffer(p.stdout, np.uint8).reshape(-1, H, W, 3)
    if len(a) == 0: raise RuntimeError(f"no frames from {clip} @ {t:.2f} {box}: {p.stderr.decode()[-400:]}")
    if len(a) < n: a = np.concatenate([a] + [a[-1:]] * (n - len(a)))
    return a
PAIRBOX = (CW, CROPH, X0, Y0)
_face = {}
def face_at(clip, a):
    if (clip, a) not in _face:
        det = cv2.CascadeClassifier(cv2.data.haarcascades + "haarcascade_frontalface_default.xml"); pts = []
        for dt in (0.2, 0.8, 1.4):
            p = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{a + dt:.2f}", "-i", SRC[clip], "-frames:v", "1", "-vf", "scale=1080:1920", "-f", "rawvideo", "-pix_fmt", "gray", "-"], capture_output=True)
            g = np.frombuffer(p.stdout, np.uint8).reshape(1920, 1080); fs = det.detectMultiScale(g, 1.1, 6, minSize=(120, 120))
            if len(fs): x, y, w, h = max(fs, key=lambda r: r[2] * r[3]); pts.append(((x + w / 2) * 2, (y + h / 2) * 2))
        _face[(clip, a)] = tuple(np.median(np.array(pts), axis=0)) if pts else (900, 1300)
    return _face[(clip, a)]
def int_frames(clip, a, n):
    z = 1.3; cw, ch = round(2160 / z) // 2 * 2, round(3840 / z) // 2 * 2; fx, fy = face_at(clip, a)
    x0 = int(min(max(fx - cw / 2, 0), 2160 - cw)) // 2 * 2; y0 = int(min(max(fy - ch * 0.40, 0), 3840 - ch)) // 2 * 2
    return read(clip, a, n, (cw, ch, x0, y0))
def idle_read(who, g0, n):
    clip, t0, dur = IDLE[who]; L = int(dur * FPS); P = 2 * L - 2; idx = [(g % P) if (g % P) < L else P - (g % P) for g in range(g0, g0 + n)]
    seq = read(clip, t0, L, PAIRBOX); return seq[idx]
_gain = {}
def seam(A, B, key):
    if key not in _gain:     # match B's exposure to A's using the background on each side of the seam
        sx = int(SEAM); la = A[200:900, sx - 60:sx - 10].reshape(-1, 3).mean(0); rb = B[200:900, sx + 10:sx + 60].reshape(-1, 3).mean(0)
        _gain[key] = np.clip(la / np.maximum(rb, 1), 0.85, 1.15)
    g = _gain[key]; out = A.astype(np.float32)
    w = np.clip((np.arange(W) - (SEAM - 24)) / 48, 0, 1)[None, :, None]
    Bf = np.clip(B.astype(np.float32) * g, 0, 255); out = out * (1 - w) + Bf * w
    return out.astype(np.uint8)
def beat_frames(bi, k0=0, n=None):
    kind, clip, a, b, spk, cap, ex = BEATS[bi]; n = n or STARTS[bi][1]
    if kind == "int": return int_frames(clip, a + k0 / FPS, n)
    g0 = bi * 23 + k0
    A = read(clip, a + k0 / FPS, n, PAIRBOX) if spk == "A" else idle_read("A", g0, n)
    B = read(clip, a + k0 / FPS, n, PAIRBOX) if spk == "B" else idle_read("B", g0 + 11, n)
    return np.stack([seam(A[i], B[i], bi) for i in range(min(len(A), len(B)))])
PAN_N = 7
def whip(prev, new, k):
    e = (k + 1) / (PAN_N + 1); e = e * e * (3 - 2 * e); off = int(round(e * W))
    out = np.empty_like(new); out[:, :W - off] = prev[:, off:]; out[:, W - off:] = new[:, :off]
    kw = int(90 * math.sin(math.pi * e)) | 1
    return cv2.blur(out, (kw, 1)) if kw > 1 else out
def punch(fr):
    if PUNCH <= 0: return fr
    dx, dy = int(W * PUNCH / 2), int(H * PUNCH / 2); return cv2.resize(fr[dy:H - dy, dx:W - dx], (W, H), interpolation=cv2.INTER_LANCZOS4)

def compose(fr, now, bi):
    kind, clip, a, b, spk, cap, ex = BEATS[bi]; t0, n = STARTS[bi]; lt = now - t0
    im = Image.fromarray(punch(fr)).convert("RGBA"); ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ov.alpha_composite(SHADE, (0, 0)); nb = neon_block(HOOK); ov.alpha_composite(nb, (0, SAFE_T))
    if kind == "pair":
        for who in ("A", "B"):
            t_ = tag("Roofer " + who, size=38, pad=12); c = tag("$5K/mo", (255, 255, 255), INK, 30, 10)
            tw = t_.width + c.width + 8; x = int(min(max(PAIR_X[who] - tw / 2, SAFE_L), SAFE_R - tw)); y = SAFE_T + nb.height + 14
            ov.alpha_composite(t_, (x, y)); ov.alpha_composite(c, (x + t_.width + 8, y + (t_.height - c.height) // 2))
        if ex.get("days"):
            f = font(F_ARCH, 110); d = ImageDraw.Draw(ov)
            while d.textlength("90 DAYS LATER", font=f) > 840: f = font(F_ARCH, f.size - 4)
            w = d.textlength("90 DAYS LATER", font=f); d.text(((W - w) / 2, 1080), "90 DAYS LATER", font=f, fill=(255, 255, 255), stroke_width=10, stroke_fill=(0, 0, 0))
        if spk in ("A", "B"): chest(ov, bi, now, spk)
        pk = ex.get("props")
        if pk:
            for i, (at, fn) in enumerate(PROPS[pk]): pop(ov, prop_img(pk, i), 540, slot_y(pk, i), lt - at)
    else:
        if ex.get("card"): big_card(ov, *ex["card"], lt - 0.05)
        if cap: kcap(ov, bi, now, 1400)
        if ex.get("cta") and lt > 3.4:
            p = ease((lt - 3.4) / 0.25); t = tag('DM "AUDIT"', (24, 187, 166), (255, 255, 255), 66, 30)
            t = t.resize((int(t.width * (0.7 + 0.3 * p)), int(t.height * (0.7 + 0.3 * p))), Image.LANCZOS)
            s_ = soft_shadow(t); ov.alpha_composite(s_, (int(W / 2 - s_.width / 2), int(1250 - s_.height / 2)))
    im.alpha_composite(ov); return im.convert("RGB")

# ---------- sound ----------
def click(sr=48000):
    t = np.arange(int(0.05 * sr)) / sr; rng = np.random.default_rng(3); nz = rng.standard_normal(len(t))
    spec = np.fft.rfft(nz); fr = np.fft.rfftfreq(len(t), 1 / sr); spec[(fr < 2500) | (fr > 9000)] = 0; nz = np.fft.irfft(spec, len(t))
    s = nz / np.abs(nz).max() * np.exp(-t / 0.0025) + 0.5 * np.sin(2 * np.pi * 900 * t) * np.exp(-t / 0.006); return s / np.abs(s).max()
def sfx_times():
    ts = []
    for bi, (kind, clip, a, b, spk, cap, ex) in enumerate(BEATS):
        t0 = STARTS[bi][0]
        if ex.get("card"): ts.append((t0 + 0.05, -4))
        if ex.get("props"): ts += [(t0 + at, -6) for at, _ in PROPS[ex["props"]]]
        if ex.get("cta"): ts.append((t0 + 3.4, -4))
    return ts

if MODE == "stills":
    ts = [float(x) for x in sys.argv[3].split(",")]; ims = []
    for now in ts:
        bi = max(i for i, (t0, n) in enumerate(STARTS) if t0 <= now + 1e-6); k = int((now - STARTS[bi][0]) * FPS)
        ims.append(compose(beat_frames(bi, k, 1)[0], now, bi).resize((360, 640), Image.LANCZOS))
    cols = min(6, len(ims)); rows = (len(ims) + cols - 1) // cols
    sh = Image.new("RGB", (360 * cols, 690 * rows), (250, 250, 250)); d = ImageDraw.Draw(sh)
    for i, (im, now) in enumerate(zip(ims, ts)):
        x, y = (i % cols) * 360, (i // cols) * 690; sh.paste(im, (x, y + 50)); d.text((x + 10, y + 8), f"{i + 1}  {now:.1f}s", font=font(F_BLACK, 28), fill=INK)
    sh.save(sys.argv[4], quality=90); print("total", round(TOTAL, 2), [round(x[0], 2) for x in STARTS])

if MODE == "cover":
    bi = 4; im = Image.fromarray(beat_frames(bi, 10, 1)[0]).convert("RGBA"); im.alpha_composite(Image.new("RGBA", (W, H), (0, 0, 0, 60)))
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ov.alpha_composite(shade(820, 180), (0, 0)); nb = neon_block(HOOK, True); ov.alpha_composite(nb, (0, 290))
    for who in ("A", "B"):
        t_ = tag("Roofer " + who, size=40, pad=12); ov.alpha_composite(t_, (int(min(max(PAIR_X[who] - t_.width / 2, SAFE_L), SAFE_R - t_.width)), 290 + nb.height + 14))
    im.alpha_composite(ov); im.convert("RGB").save(sys.argv[3], quality=95); print(sys.argv[3])

if MODE == "render":
    OUT = sys.argv[3]; sr = 48000; voice = np.zeros(int(TOTAL * sr) + sr, np.float32)
    for bi, (kind, clip, a, b, spk, cap, ex) in enumerate(BEATS):
        if clip is None or (kind == "pair" and spk is None): continue
        t0, n = STARTS[bi]; d = n / FPS
        raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{a:.3f}", "-t", f"{d:.3f}", "-i", SRC[clip], "-vn", "-ac", "1", "-ar", str(sr), "-f", "f32le", "-"], capture_output=True).stdout
        x = np.frombuffer(raw, np.float32).copy(); fl = int(0.02 * sr); x[:fl] *= np.linspace(0, 1, fl); x[-fl:] *= np.linspace(1, 0, fl)
        i0 = int(t0 * sr); voice[i0:i0 + len(x)] += x
    sfx = np.zeros_like(voice); ck = click()
    for t, db in sfx_times(): i0 = int(t * sr); sfx[i0:i0 + len(ck)] += ck * 10 ** (db / 20) * 0.5
    mix = np.clip(voice + sfx, -1, 1)[:int(TOTAL * sr)]
    wav = OUT + ".wav"; subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(sr), "-ac", "1", "-i", "-", wav], input=mix.astype(np.float32).tobytes(), check=True)
    enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-i", wav,
                            "-map", "0:v", "-map", "1:a", "-c:v", "libx264", "-preset", "veryfast", "-qp", "0", "-pix_fmt", "yuv444p",
                            "-c:a", "pcm_s16le", "-shortest", OUT], stdin=subprocess.PIPE)
    m = 0; last = None
    for bi in range(len(BEATS)):
        fr = beat_frames(bi)
        if bi > 0 and BEATS[bi - 1][0] == "int" and BEATS[bi][0] == "pair" and last is not None:
            fr = fr.copy()
            for k in range(min(PAN_N, len(fr))): fr[k] = whip(last, fr[k], k)
        last = fr[-1]
        for k in range(STARTS[bi][1]):
            enc.stdin.write(compose(fr[min(k, len(fr) - 1)], m / FPS, bi).tobytes()); m += 1
        print(bi, m, flush=True)
    enc.stdin.close(); enc.wait(); print("done", m, round(TOTAL, 2))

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
TRIM = json.load(open(f"{S}/out/trim.json")) if os.path.exists(f"{S}/out/trim.json") else {}
SEGS = []; LINE_T = {}; t = 0.0      # SEGS: (line, k, a, b, t0, n)
for li, lid in enumerate(ORDER):
    LINE_T[lid] = [t, None]
    for k, (a, b) in enumerate(CUT[lid]["chunks"]):      # TRIM drops dead air at either end of a chunk; i0 = frames skipped in its matte file
        ta, tb = TRIM.get(f"{lid}_{k}", (0, 0)); i0 = round(ta * FPS); a = a + i0 / FPS; b = b - tb
        n = round((b - a) * FPS); SEGS.append((lid, k, a, b, t, n, i0)); t += n / FPS
    LINE_T[lid][1] = t
TOTAL = t
def out_time(lid, raw):      # raw clip time -> output time
    segs = [s for s in SEGS if s[0] == lid]
    for (_, k, a, b, t0, n, _i) in segs:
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
# trial variants must not read as duplicates: each can have its own caption face, colour and height, backdrop, speaker size and direction
CAPCOL = tuple(int(x) for x in os.environ["CAPCOL"].split(",")) if os.environ.get("CAPCOL") else POP
CAPY = int(os.environ.get("CAPY", "1450")); F_KCAP = font(os.environ.get("CAPFONT") or F_BLACK, int(os.environ.get("CAPSIZE", "60")))
def chunks(words, maxw=800):
    d = ImageDraw.Draw(Image.new("RGBA", (1, 1))); out, cur = [], []
    for w in words:
        trial = " ".join(x[0] for x in cur + [w])
        if cur and (d.textlength(trial, font=F_KCAP) + 16 * len(cur) > maxw or cur[-1][0].rstrip("'")[-1] in ".?!:" or len(cur) >= 4): out.append(cur); cur = [w]
        else: cur.append(w)
    if cur: out.append(cur)
    return [(c[0][1], (out[i + 1][0][1] if i + 1 < len(out) else c[-1][2] + 0.3), c) for i, c in enumerate(out)]
CAPS = [c for lid in ORDER for c in chunks(timed_words(lid))]

def kcap(ov, now, y=CAPY):
    for s, e, lit in CAPS:
        if not (s <= now < e): continue
        f = F_KCAP; d = ImageDraw.Draw(Image.new("RGBA", (1, 1))); sp = d.textlength(" ", font=f) + 16
        ws = [d.textlength(t_, font=f) for t_, _, _ in lit]; x = (W - (sum(ws) + sp * (len(ws) - 1))) / 2; asc, desc = f.getmetrics()
        for (t_, a, b), w in zip(lit, ws):
            on = a <= now < b + 0.05; sc = 1.0 + (0.12 * max(0, 1 - (now - a) / 0.12) if on else 0)
            l_, _, r_, _ = f.getbbox(t_, stroke_width=7); lay = Image.new("RGBA", (r_ - l_ + 8, asc + desc + 16), (0, 0, 0, 0))
            ImageDraw.Draw(lay).text((4 - l_, 8 + asc), t_, font=f, fill=CAPCOL if on else (255, 255, 255), stroke_width=7, stroke_fill=(0, 0, 0), anchor="ls")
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
# ---------- motion graphics: one scene per idea, in the empty band above his head ----------
WHITE = (255, 255, 255); WOOD = (176, 124, 72); SOIL = (120, 92, 66); BLUE = (10, 132, 255); LGREY = (232, 234, 236)
SFX = []
def sx(t_, kind, db=-10): SFX.append((t_, kind, db))
_wt = {}
def T(lid, word=None, nth=0):
    if word is None: return LINE_T[lid][0]
    if lid not in _wt: _wt[lid] = timed_words(lid)
    return [w for w in _wt[lid] if norm(w[0]) == norm(word)][nth][1]
def eo(x): x = min(1, max(0, x)); return 1 - (1 - x) ** 3
def back(x): x = min(1, max(0, x)); c1 = 1.70158; return 1 + (c1 + 1) * (x - 1) ** 3 + c1 * (x - 1) ** 2
def lerp(a, b, p): return a + (b - a) * p
def put(ov, im, cx, cy, sc=1.0, al=1.0, rot=0):
    if al <= 0.02 or sc <= 0.02: return
    if rot: im = im.rotate(rot, Image.BICUBIC, expand=True)
    if abs(sc - 1) > 1e-3: im = im.resize((max(1, int(im.width * sc)), max(1, int(im.height * sc))), Image.LANCZOS)
    if al < 0.99: im = im.copy(); im.putalpha(im.getchannel("A").point(lambda v: int(v * al)))
    x, y = int(cx - im.width / 2), int(cy - im.height / 2); x0, y0 = max(0, -x), max(0, -y); x1, y1 = min(im.width, W - x), min(im.height, H - y)
    if x1 <= x0 or y1 <= y0: return
    ov.alpha_composite(im.crop((x0, y0, x1, y1)), (x + x0, y + y0))
def popin(ov, im, cx, cy, now, t0, dur=0.24, sc=1.0, rot=0):
    p = (now - t0) / dur
    if p >= 0: put(ov, im, cx, cy, sc * (0.55 + 0.45 * back(p)), min(1, p * 3), rot)
def slide(ov, im, cx, cy, now, t0, dx=0, dy=70, dur=0.28, al=1.0):
    p = (now - t0) / dur
    if p >= 0: e = eo(p); put(ov, im, cx + dx * (1 - e), cy + dy * (1 - e), 1.0, min(1, p * 2.5) * al)
def slam(ov, im, cx, cy, now, t0, dur=0.18, rot=0):
    p = (now - t0) / dur
    if p >= 0: put(ov, im, cx, cy, 1 + 1.1 * (1 - eo(p)), min(1, p * 2.5), rot)
def sh(key, fn): return G(key, lambda: soft_shadow(fn()))
def panel(w, h, r=20, fill=WHITE, border=None, bw=5):
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im); d.rounded_rectangle([0, 0, w - 1, h - 1], radius=r, fill=fill + (252,), outline=(border + (255,)) if border else None, width=bw if border else 0); return im
def tx(d, xy, text, size, fill, anchor="la"): d.text(xy, text, font=font(F_BLACK, size), fill=fill, anchor=anchor)
def ico(kind, frac, col, s=40):
    frac = round(min(1, max(0, frac)), 1); key = ("ico", kind, frac, col, s)
    def mk():
        k = 4; im = Image.new("RGBA", (s * k, s * k), (0, 0, 0, 0)); d = ImageDraw.Draw(im); w = int(s * k * 0.17)
        paths = {"check": [[(0.16, 0.54), (0.40, 0.78), (0.86, 0.24)]], "x": [[(0.22, 0.22), (0.78, 0.78)], [(0.78, 0.22), (0.22, 0.78)]]}[kind]
        tot = sum(math.dist(p[i], p[i + 1]) for p in paths for i in range(len(p) - 1)); left = tot * frac
        for p in paths:
            for i in range(len(p) - 1):
                L = math.dist(p[i], p[i + 1]); f = min(1, left / L) if left > 0 else 0; left -= L
                if f <= 0: continue
                a = (p[i][0] * s * k, p[i][1] * s * k); b = (lerp(p[i][0], p[i + 1][0], f) * s * k, lerp(p[i][1], p[i + 1][1], f) * s * k)
                d.line([a, b], fill=col + (255,), width=w)
                for q in (a, b): d.ellipse([q[0] - w / 2, q[1] - w / 2, q[0] + w / 2, q[1] + w / 2], fill=col + (255,))
        return im.resize((s, s), Image.LANCZOS)
    return G(key, mk)
def rowspr(text, w=660, size=34, tint=LGREY):
    def mk():
        im = panel(w, 62, 14); d = ImageDraw.Draw(im); d.ellipse([12, 11, 52, 51], fill=tint); tx(d, (66, 31), text, size, INK, "lm"); return im
    return sh(("row", text, w, tint), mk)
def markrow(ov, text, y, now, t0, kind="check", col=TEAL, w=660, shake=False, sc=1.0):
    if now < t0: return
    a = now - t0; dx = 9 * math.sin(a * 60) * max(0, 1 - a / 0.3) if shake else 0; p = eo(a / 0.26)
    put(ov, rowspr(text, w), 540 - 90 * (1 - p) + dx, y, sc, min(1, a / 0.1))
    f = (a - 0.14) / 0.18
    if f > 0: put(ov, ico(kind, f, col, 34), 540 - w / 2 * sc + 32 * sc - 90 * (1 - p) + dx, y, sc)
def rows3(ov, now, items, kind="check", col=TEAL, ys=(545, 613, 681)):
    for (text, t0), y in zip(items, ys): markrow(ov, text, y, now, t0, kind, col)
def rows_sfx(items, kind="tick"):
    for i, (_, t0) in enumerate(items): sx(t0, "whoosh", -22); sx(t0 + 0.16, kind, -12)
def head(ov, text, col, fg, now, t0, y=462, size=50):
    slam(ov, sh(("head", text, col), lambda: tag(text, col, fg, size, 20)), 540, y, now, t0)

# 01-02: three quotes on the fridge, the third one is $1,800 more
def qcard(n, hot, hl):
    im = panel(256, 124, 18, WHITE, RED if hot else None); d = ImageDraw.Draw(im); tx(d, (128, 34), f"QUOTE {n}", 28, GREY, "mm")
    f = font(F_BLACK, 36); tw = d.textlength("6 ft cedar", font=f)
    if hl > 0: d.rounded_rectangle([128 - tw / 2 - 8, 60, 128 - tw / 2 - 8 + (tw + 16) * hl, 104], radius=6, fill=POP)
    d.text((128, 82), "6 ft cedar", font=f, fill=INK, anchor="mm"); return im
Q0 = T("01", "Three"); QP = T("01", "$1,800"); QH = T("02", "all")
for i in range(3): sx(Q0 + 0.16 * i, "pop", -12 + i)
sx(QP, "thud", -9); sx(QP + 0.45, "ding", -15); sx(QH, "swipe", -17)
def s_quotes(ov, now):
    for i, x in enumerate((262, 540, 818)):
        hot = i == 2 and now >= QP; hl = round(eo((now - QH - 0.12 * i) / 0.2), 1) if now >= QH else 0; a = now - QP
        dx = 11 * math.sin(a * 55) * max(0, 1 - a / 0.35) if hot else 0
        slide(ov, sh(("q", i, hot, hl), lambda: qcard(i + 1, hot, hl)), x + dx, 660, now, Q0 + 0.16 * i)
    if now >= QP:
        v = int(round(1800 * eo((now - QP) / 0.45), -1)); popin(ov, sh(("qp", v), lambda: tag(f"+${v:,}", RED, WHITE, 50, 16)), 818, 548, now, QP)

# 03: posts only 18 inches deep, and nobody at the table knows
P0 = T("03", "posts"); P1 = T("03", "18"); PL = P1 + 0.9
sx(T("03") + 0.15, "whoosh", -20); sx(PL, "thud", -11)
for i in range(6): sx(P1 + 0.07 * i, "key", -16)
def s_post(ov, now):
    t0 = T("03") + 0.15
    if now < t0: return
    w, h = 600, 330; im = panel(w, h, 22).copy(); d = ImageDraw.Draw(im); gy = 196; px = 250
    d.rounded_rectangle([14, gy, w - 15, h - 15], radius=12, fill=(205, 184, 160)); d.line([14, gy, w - 15, gy], fill=(70, 120, 60), width=7)
    tx(d, (28, 22), "POST DEPTH", 26, GREY)
    dep = eo((now - P0) / 0.5); ang = math.radians(9 * eo((now - PL) / 0.5)); ub = 84 * dep
    def R(x, y): return (px + (x - px) * math.cos(ang) - (y - gy - ub) * math.sin(ang), gy + ub + (x - px) * math.sin(ang) + (y - gy - ub) * math.cos(ang))
    d.polygon([R(px - 20, 44), R(px + 20, 44), R(px + 20, gy + ub), R(px - 20, gy + ub)], fill=WOOD, outline=(110, 74, 40))
    for k in (-1, 1):       # rails and next pickets, so it reads as a fence
        d.polygon([R(px + k * 20, 80), R(px + k * 200, 80), R(px + k * 200, 100), R(px + k * 20, 100)], fill=(196, 146, 94)); d.polygon([R(px + k * 20, 150), R(px + k * 200, 150), R(px + k * 200, 170), R(px + k * 20, 170)], fill=(196, 146, 94))
    if now >= P1:
        n = int(round(18 * eo((now - P1) / 0.42))); bx = px + 60; by = gy + 84 * eo((now - P1) / 0.42)
        d.line([bx, gy + 4, bx, by], fill=RED, width=6); d.line([bx - 12, gy + 4, bx + 12, gy + 4], fill=RED, width=6); d.line([bx - 12, by, bx + 12, by], fill=RED, width=6)
        tx(d, (bx + 26, gy + 46), f'{n} in.', 54, RED, "lm"); tx(d, (bx + 190, gy + 50), "deep", 34, INK, "lm")
    slide(ov, soft_shadow(im), 540, 598, now, t0)

# 04: not price. Stranger. And a stranger can only compare the price
S_P = T("04", "price."); S_S = T("04", "stranger."); S_C = T("04", "one"); S_P2 = T("04", "price.", 1)
sx(S_P - 0.1, "pop", -11); sx(S_P + 0.3, "swipe", -13); sx(S_S, "thud", -8); sx(S_C, "whoosh", -20); sx(S_P2, "ding", -14)
def s_stranger(ov, now):
    if now < S_C:
        p = eo((now - S_S) / 0.25) if now >= S_S else 0
        pr = sh("pr", lambda: tag("PRICE", WHITE, INK, 92, 26)); cx, cy, sc = 540, lerp(600, 482, p), lerp(1, 0.5, p)
        popin(ov, pr, cx, cy, now, S_P - 0.1, sc=sc)
        f = eo((now - S_P - 0.3) / 0.16)
        if f > 0:
            hw = pr.width * sc * 0.5 - 30 * sc; d = ImageDraw.Draw(ov); d.line([cx - hw, cy + 6 * sc, cx - hw + 2 * hw * f, cy - 6 * sc], fill=RED + (255,), width=max(4, int(14 * sc)))
        slam(ov, sh("st", lambda: tag("STRANGER", RED, WHITE, 92, 26)), 540, 630, now, S_S, rot=-3)
    else:
        def mk():
            im = panel(700, 220, 22); d = ImageDraw.Draw(im); tx(d, (350, 52), "the only thing a stranger can compare", 30, GREY, "mm"); return im
        slide(ov, sh("cmp", mk), 540, 600, now, S_C)
        if now >= S_P2:
            f = eo((now - S_P2) / 0.2); d = ImageDraw.Draw(ov); d.rounded_rectangle([340, 590, 340 + 400 * f, 690], radius=10, fill=POP + (255,))
            popin(ov, G("tp", lambda: neon_text("THE PRICE", 84, INK, False, 0)), 540, 640, now, S_P2)

# 05: to them it's the same fence at three prices
def fcard(price):
    im = panel(256, 250, 18); d = ImageDraw.Draw(im)
    for k in range(6):
        x = 38 + k * 32; d.polygon([(x, 70), (x + 12, 48), (x + 24, 70), (x + 24, 150), (x, 150)], fill=WOOD)
    d.rectangle([30, 84, 226, 96], fill=(196, 146, 94)); d.rectangle([30, 124, 226, 136], fill=(196, 146, 94))
    if price: d.rounded_rectangle([58, 172, 198, 232], radius=12, fill=INK); tx(d, (128, 202), price, 44, WHITE, "mm")
    return im
F0 = T("05"); F1 = T("05", "different")
for i in range(3): sx(F0 + 0.14 * i, "pop", -13); sx(F1 + 0.2 * i, "tick", -11 + i)
def s_same(ov, now):
    for i, x in enumerate((262, 540, 818)):
        pr = ("$", "$$", "$$$")[i] if now >= F1 + 0.2 * i else ""
        im = sh(("f", pr), lambda: fcard(pr)); a = now - (F1 + 0.2 * i); sc = 1 + 0.08 * max(0, 1 - a / 0.15) if a >= 0 else 1
        p = (now - F0 - 0.14 * i) / 0.24
        if p >= 0: put(ov, im, x, 600, sc * (0.55 + 0.45 * back(p)), min(1, p * 3))
    for x in (401, 679): popin(ov, G("eq", lambda: neon_text("=", 70, WHITE, False, 6)), x, 560, now, T("05", "same"))

# 06: two fixes, the second one closes
X0 = T("06", "two"); X1 = T("06", "second"); X2 = T("06", "closes.")
sx(X0, "pop", -11); sx(X0 + 0.14, "pop", -10); sx(X1, "whoosh", -18); sx(X2, "ding", -13)
def s_two(ov, now):
    hot = now >= X1; a = now - X1
    popin(ov, sh("f1", lambda: tag("FIX 1", WHITE, INK, 66, 24)), 370, 570, now, X0)
    if hot: put(ov, sh("f2h", lambda: tag("FIX 2", TEAL, WHITE, 66, 24)), 710, 570, 1 + 0.14 * eo(a / 0.2))
    else: popin(ov, sh("f2", lambda: tag("FIX 2", WHITE, INK, 66, 24)), 710, 570, now, X0 + 0.14)
    popin(ov, sh("cl", lambda: tag("this one closes the job", INK, WHITE, 36, 14)), 710, 690, now, X2)

# 07-09: fix 1, the automatic pre-visit video
A0 = T("07", "fix"); A1 = T("07", "books,"); A2 = T("07", "two-minute"); A3 = T("07", "Automatically.")
R8 = [("Who you are", T("08", "Who")), ("What happens at the visit", T("08", "what")), ("What to do before I get there", T("08", "what", 1))]
R9 = [("Know the property lines", T("09", "know")), ("Check the HOA rules", T("09", "check")), ("Both decision-makers home", T("09", "both"))]
sx(A0, "thud", -9); sx(A1, "bloop", -13); sx(A2, "whoosh", -18); sx(A3, "ding", -12); rows_sfx(R8); rows_sfx(R9)
def vidcard(title, sub, prog, col=WHITE, fg=INK, w=620):
    im = panel(w, 132, 20, col); d = ImageDraw.Draw(im); d.rounded_rectangle([14, 14, 176, 118], radius=12, fill=(28, 34, 38)); d.polygon([(80, 44), (80, 88), (116, 66)], fill=WHITE)
    tx(d, (196, 42), title, 34, fg, "lm"); tx(d, (196, 80), sub, 24, GREY if col == WHITE else (225, 235, 255), "lm")
    d.rounded_rectangle([196, 102, w - 22, 110], radius=4, fill=(205, 208, 212)); d.rounded_rectangle([196, 102, 196 + (w - 218) * max(0.02, prog), 110], radius=4, fill=TEAL if col == WHITE else WHITE); return im
def s_fix1(ov, now):
    head(ov, "FIX #1", TEAL, WHITE, now, A0)
    if now < T("08"):
        def mk():
            im = panel(620, 76, 16); d = ImageDraw.Draw(im); d.ellipse([16, 16, 60, 60], fill=TEAL); im.alpha_composite(ico("check", 1, WHITE, 30), (23, 23)); tx(d, (76, 38), "Estimate booked", 34, INK, "lm"); return im
        slide(ov, sh("bk", mk), 540, 556, now, A1, dx=120, dy=0)
        if now >= A2: pr = round(min(1, (now - A2) / 2.2), 2); slide(ov, soft_shadow(vidcard("Video from you", "2:00  ·  before the visit", pr)), 540, 672, now, A2)
        popin(ov, sh("auto", lambda: tag("SENT AUTOMATICALLY", POP, INK, 30, 12)), 760, 600, now, A3, rot=4)
    elif now < T("09"): rows3(ov, now, R8)
    else: rows3(ov, now, R9)

# 10-13: the three mistakes
M0 = T("10", "show"); M1 = T("10", "three")
R3 = [("Cheapest quote, shallow posts", T("11", "cheapest")), ("No permits or property lines", T("12", "Never")), ("No written warranty", T("13", "no"))]
sx(M0, "pop", -12); sx(M1, "thud", -10); rows_sfx(R3[:2], "scratch"); sx(R3[2][1], "whoosh", -20); sx(R3[2][1] + 0.16, "thud", -8)
def s_mistakes(ov, now):
    if now < M0: return
    if now < M1: popin(ov, sh("showthem", lambda: tag("SHOW THEM", WHITE, INK, 50, 20)), 540, 462, now, M0)
    else:
        n = sum(now >= t0 + 0.16 for _, t0 in R3)
        def mk():
            im = tag("3 MISTAKES", WHITE, INK, 50, 20); out = Image.new("RGBA", (im.width + 150, im.height), (0, 0, 0, 0)); d = ImageDraw.Draw(out)
            d.rounded_rectangle([0, 0, out.width - 1, out.height - 1], radius=8, fill=WHITE + (255,)); out.alpha_composite(im, (0, 0))
            for k in range(3): d.ellipse([im.width + 4 + k * 44, im.height / 2 - 15, im.width + 34 + k * 44, im.height / 2 + 15], fill=RED if k < n else LGREY)
            return out
        slam(ov, sh(("m3", n), mk), 540, 462, now, M1)
    for i, ((text, t0), y) in enumerate(zip(R3, (545, 613, 681))): markrow(ov, text, y, now, t0, "x", RED, shake=i == 2)

# 14: every other quote gets graded against your standard
G0 = T("14", "every"); G1 = T("14", "graded"); G2 = T("14", "before")
sx(G0, "whoosh", -18); sx(G2, "ding", -12)
for r in range(3): sx(G0 + 0.3 + 0.13 * r, "tick", -13); sx(G1 + 0.13 * r, "scratch", -15); sx(G1 + 0.5 + 0.13 * r, "scratch", -15)
def s_grade(ov, now):
    if now < G0: return
    w, h = 800, 310; im = panel(w, h, 22).copy(); d = ImageDraw.Draw(im); cols = (410, 560, 712)
    tx(d, (30, 40), "THE STANDARD", 28, GREY, "lm")
    for x, t_, c in zip(cols, ("YOU", "QUOTE 2", "QUOTE 3"), (TEAL, GREY, GREY)): tx(d, (x, 40), t_, 26, c, "mm")
    for r, lab in enumerate(("Post depth", "Permits checked", "Written warranty")):
        y = 104 + r * 70; d.line([24, y - 35, w - 24, y - 35], fill=LGREY, width=3); tx(d, (30, y), lab, 34, INK, "lm")
        f = (now - G0 - 0.3 - 0.13 * r) / 0.18
        if f > 0: im.alpha_composite(ico("check", f, TEAL, 44), (cols[0] - 22, y - 22))
        for c, tq in ((1, G1), (2, G1 + 0.5)):
            f = (now - tq - 0.13 * r) / 0.16
            if f > 0: im.alpha_composite(ico("x", f, RED, 40), (cols[c] - 20, y - 20))
    slide(ov, soft_shadow(im), 540, 612, now, G0)
    popin(ov, sh("bef", lambda: tag("BEFORE YOU SHOW UP", POP, INK, 30, 12)), 760, 440, now, G2, rot=3)

# 15: fix 1 gets you in the door, fix 2 closes
D0 = T("15"); D1 = LINE_T["15"][1]
sx(D0 + 0.1, "whoosh", -18); sx(D0 + 0.3, "rise", -17); sx(D1 - 0.25, "pop", -10)
def s_door(ov, now):
    w, h = 760, 190; im = panel(w, h, 22).copy(); d = ImageDraw.Draw(im); f = min(1, max(0, (now - D0 - 0.3) / max(0.3, D1 - D0 - 0.55)))
    d.line([150, 70, w - 150, 70], fill=LGREY, width=12); d.line([150, 70, 150 + (w - 300) * f, 70], fill=TEAL, width=12)
    d.ellipse([112, 32, 188, 108], fill=TEAL); im.alpha_composite(ico("check", 1, WHITE, 48), (126, 46))
    on = f >= 1; rr = 38 + (6 * math.sin((now - D1) * 20) if on else 0); d.ellipse([w - 150 - rr, 70 - rr, w - 150 + rr, 70 + rr], fill=TEAL if on else WHITE, outline=TEAL, width=7); tx(d, (w - 150, 70), "2", 44, WHITE if on else TEAL, "mm")
    tx(d, (150, 146), "FIX 1: in the door", 30, GREY, "mm"); tx(d, (w - 150, 146), "FIX 2: closes it", 30, INK, "mm")
    slide(ov, soft_shadow(im), 540, 590, now, D0 + 0.1)

# 16-18: fix 2, the 60-second walkthrough texted with an itemized PDF
B0 = T("16", "Fix"); B1 = T("16", "phone"); B2 = T("16", "record"); B3 = T("18", "text"); B4 = T("18", "itemized")
R17 = [("Where the gate goes, and why", T("17", "gate")), ("The materials I'd use", T("17", "materials")), ("Exactly what's in your price", T("17", "exactly"))]
sx(B0, "thud", -9); sx(B1, "whoosh", -18); sx(B2, "beep", -15); rows_sfx(R17); sx(B3, "bloop", -12); sx(B4, "bloop", -11); sx(B4 + 0.5, "ding", -15)
for i in range(10): sx(B2 + 0.12 + 0.1 * i, "key", -19)
def s_fix2(ov, now):
    head(ov, "FIX #2", TEAL, WHITE, now, B0)
    if now < T("17"):
        if now < B1: return
        w, h = 620, 200; im = panel(w, h, 22, (28, 34, 38)).copy(); d = ImageDraw.Draw(im)
        for (x, y, sx_, sy) in ((20, 20, 1, 1), (w - 20, 20, -1, 1), (20, h - 20, 1, -1), (w - 20, h - 20, -1, -1)): d.line([x, y, x + 44 * sx_, y], fill=WHITE, width=6); d.line([x, y, x, y + 44 * sy], fill=WHITE, width=6)
        rec = now >= B2; sec = int(60 * min(1, max(0, (now - B2 - 0.1) / 1.1))) if rec else 0
        if rec and int((now - B2) * 4) % 2 == 0: d.ellipse([56, 50, 88, 82], fill=(255, 59, 48))
        tx(d, (104, 66), "REC", 34, WHITE if rec else GREY, "lm"); tx(d, (w - 56, 66), f"0:{sec:02d}" if sec < 60 else "1:00", 54, WHITE, "rm")
        tx(d, (w / 2, 142), "60-second walkthrough", 38, POP if sec >= 60 else WHITE, "mm")
        slide(ov, soft_shadow(im), 540, 640, now, B1)
    elif now < T("18"): rows3(ov, now, R17)
    else:
        if now >= B3: slide(ov, sh("mv", lambda: vidcard("Your walkthrough", "0:60  ·  video", 0.0, BLUE, WHITE, 560)), 600, 580, now, B3)
        def mk():
            im = panel(560, 96, 20, BLUE); d = ImageDraw.Draw(im); d.rounded_rectangle([18, 14, 78, 82], radius=8, fill=WHITE); tx(d, (48, 48), "PDF", 22, RED, "mm"); tx(d, (96, 36), "Itemized quote.pdf", 34, WHITE, "lm"); tx(d, (96, 70), "every line priced", 24, (225, 235, 255), "lm"); return im
        slide(ov, sh("pdf", mk), 600, 706, now, B4)

# 19: the person who wasn't home asks why you're more, and your video answers
C0 = T("19", "person"); C1 = T("19", "'why"); C2 = T("19", "Then"); C3 = T("19", "Not")
sx(C0, "bloop", -14); sx(C1, "bloop", -11); sx(C2, "whoosh", -18); sx(C2 + 0.25, "bloop", -11); sx(C3, "ding", -12)
def s_asks(ov, now):
    if now < C0: return
    if now < C1:
        im = panel(170, 84, 40, LGREY).copy(); d = ImageDraw.Draw(im)
        for k in range(3): o = 7 * math.sin((now - C0) * 9 - k * 0.9); d.ellipse([44 + k * 34, 34 - o, 62 + k * 34, 52 - o], fill=GREY)
        slide(ov, soft_shadow(im), 220, 490, now, C0)
    else:
        def mk():
            im = panel(480, 92, 40, LGREY); tx(ImageDraw.Draw(im), (240, 46), "Why are they more?", 40, INK, "mm"); return im
        popin(ov, sh("why", mk), 370, 490, now, C1)
    if now >= C2:
        pr = round(min(1, (now - C2) / 2.4), 2); slide(ov, soft_shadow(vidcard("Your walkthrough", "answers for you", pr, BLUE, WHITE, 560)), 660, 612, now, C2 + 0.2)
    popin(ov, sh("ya", lambda: tag("YOU answer. Not your price.", POP, INK, 30, 12)), 330, 722, now, C3, rot=-2)

# 20-22: already paying for the leads, so closing more of them is the cheapest growth
E0 = T("20", "already"); E1 = T("21", "closing"); E2 = T("21", "cheapest"); E3 = T("22", "same"); E4 = T("22", "way")
sx(E0, "pop", -11); sx(T("21"), "whoosh", -18); sx(E2, "ding", -12); sx(T("22") + 0.05, "whoosh", -18); sx(E4, "rise", -14); sx(E4 + 0.75, "ding", -10)
for k in range(3): sx(E1 + 0.3 * k, "tick", -12 + k)
def s_growth(ov, now):
    if now < T("21"):
        def mk():
            im = panel(640, 110, 20); d = ImageDraw.Draw(im); d.ellipse([22, 25, 82, 85], fill=TEAL); im.alpha_composite(ico("check", 1, WHITE, 40), (32, 35)); tx(d, (104, 38), "LEADS", 28, GREY, "lm"); tx(d, (104, 74), "Already paid for", 40, INK, "lm"); return im
        popin(ov, sh("paid", mk), 540, 590, now, E0)
    elif now < T("22"):
        n = 2 + sum(now >= E1 + 0.3 * k for k in range(3))
        def mk():
            im = panel(800, 250, 22); d = ImageDraw.Draw(im); tx(d, (400, 40), "ESTIMATES YOU ALREADY RAN", 28, GREY, "mm")
            for k in range(8):
                x = 52 + k * 90; on = k < n; d.rounded_rectangle([x, 76, x + 66, 160], radius=8, fill=TEAL if on else LGREY)
                for j in range(3): d.line([x + 12, 96 + j * 16, x + 54, 96 + j * 16], fill=WHITE if on else (190, 194, 198), width=5)
                if on: im.alpha_composite(ico("check", 1, WHITE, 26), (x + 20, 134 - 4))
            tx(d, (400, 206), "more booked, same leads" if n > 2 else "booked", 36, INK, "mm"); return im
        slide(ov, sh(("est", n), mk), 540, 590, now, T("21"))
        popin(ov, sh("cg", lambda: tag("CHEAPEST GROWTH THERE IS", POP, INK, 32, 12)), 720, 452, now, E2, rot=3)
    else:
        w, h = 780, 270; im = panel(w, h, 22).copy(); d = ImageDraw.Draw(im); g = eo((now - E4) / 0.75) if now >= E4 else 0
        tx(d, (34, 50), "AD SPEND", 30, GREY, "lm"); d.rounded_rectangle([34, 76, 34 + 330, 122], radius=10, fill=(150, 156, 162)); tx(d, (34 + 350, 99), "same", 34, GREY, "lm")
        tx(d, (34, 164), "BOOKED JOBS", 30, GREEN, "lm"); bw = 330 + 350 * g; d.rounded_rectangle([34, 190, 34 + bw, 236], radius=10, fill=GREEN)
        if g > 0.05: ax = 34 + bw - 34; d.polygon([(ax, 201), (ax + 20, 213), (ax, 225)], fill=WHITE)
        slide(ov, soft_shadow(im), 540, 590, now, T("22") + 0.05)

# 23: comment CLOSE
K0 = T("23"); K1 = T("23", "both")
for i in range(5): sx(K0 + 0.12 + 0.09 * i, "key", -11)
sx(K0 + 0.75, "bloop", -11); sx(K1, "pop", -11); sx(K1 + 0.14, "pop", -10)
def s_close(ov, now):
    n = int(min(5, max(0, (now - K0 - 0.12) / 0.09 + 1))) if now >= K0 + 0.12 else 0; sent = now >= K0 + 0.75
    w, h = 800, 120; im = panel(w, h, 60).copy(); d = ImageDraw.Draw(im); d.ellipse([18, 18, 102, 102], fill=LGREY); d.ellipse([44, 34, 76, 66], fill=GREY); d.pieslice([30, 68, 90, 128], 180, 360, fill=GREY)
    f = font(F_BLACK, 56); s_ = "CLOSE"[:n]; d.text((126, 60), s_, font=f, fill=INK, anchor="lm"); cx = 126 + d.textlength(s_, font=f) + 6
    if not sent and int(now * 3) % 2 == 0: d.line([cx, 30, cx, 90], fill=TEAL, width=5)
    if n == 0: tx(d, (126, 60), "Add a comment...", 36, (170, 174, 178), "lm")
    r = 40 + (5 * math.sin((now - K0) * 14) if n == 5 and not sent else 0); d.ellipse([w - 62 - r, 60 - r, w - 62 + r, 60 + r], fill=TEAL if n == 5 else LGREY); d.polygon([(w - 62, 38), (w - 82, 66), (w - 68, 66), (w - 68, 84), (w - 56, 84), (w - 56, 66), (w - 42, 66)], fill=WHITE)
    slide(ov, soft_shadow(im), 540, 560, now, K0 - 0.05, dur=0.2)
    for i, x in enumerate((380, 700)):
        def mk(i=i):
            im = panel(290, 84, 16); d = ImageDraw.Draw(im); d.rounded_rectangle([16, 14, 60, 70], radius=6, fill=TEAL)
            for j in range(3): d.line([24, 28 + j * 14, 52, 28 + j * 14], fill=WHITE, width=4)
            tx(d, (76, 42), f"Script {i + 1}", 38, INK, "lm"); return im
        popin(ov, sh(("scr", i), mk), x, 700, now, K1 + 0.14 * i)

SCENES = [("01", "02", s_quotes), ("03", "03", s_post), ("04", "04", s_stranger), ("05", "05", s_same), ("06", "06", s_two), ("07", "09", s_fix1), ("10", "13", s_mistakes),
          ("14", "14", s_grade), ("15", "15", s_door), ("16", "18", s_fix2), ("19", "19", s_asks), ("20", "22", s_growth), ("23", "23", s_close)]
HOOK_END = LINE_T[ORDER[0]][1]
def draw_scenes(ov, now):
    for a, b, fn in SCENES:
        if LINE_T[a][0] <= now < LINE_T[b][1]: fn(ov, now)

def synth(kind, sr=48000):
    rng = np.random.default_rng(7)
    def t(dur): return np.arange(int(dur * sr)) / sr
    def band(n, lo, hi):
        sp = np.fft.rfft(rng.standard_normal(n)); fr = np.fft.rfftfreq(n, 1 / sr); sp[(fr < lo) | (fr > hi)] = 0; x = np.fft.irfft(sp, n); return x / np.abs(x).max()
    def chirp(tt, f0, f1): return np.sin(2 * np.pi * np.cumsum(np.linspace(f0, f1, len(tt))) / sr)
    if kind == "tick": tt = t(0.05); s = band(len(tt), 2500, 9000) * np.exp(-tt / 0.0025) + 0.5 * np.sin(2 * np.pi * 900 * tt) * np.exp(-tt / 0.006)
    elif kind == "key": tt = t(0.035); s = band(len(tt), 3000, 10000) * np.exp(-tt / 0.002) + 0.3 * np.sin(2 * np.pi * 1500 * tt) * np.exp(-tt / 0.004)
    elif kind == "pop": tt = t(0.11); s = chirp(tt, 780, 300) * np.exp(-tt / 0.028)
    elif kind == "bloop": tt = t(0.14); s = chirp(tt, 520, 1040) * np.exp(-tt / 0.05) * np.minimum(1, tt / 0.004)
    elif kind == "whoosh": tt = t(0.3); s = band(len(tt), 500, 4500) * np.sin(np.pi * tt / 0.3) ** 2
    elif kind == "swipe": tt = t(0.2); s = band(len(tt), 1800, 7000) * np.sin(np.pi * tt / 0.2) ** 2
    elif kind == "scratch": tt = t(0.13); s = band(len(tt), 1500, 6000) * np.sin(np.pi * tt / 0.13) * (0.6 + 0.4 * np.sign(np.sin(2 * np.pi * 70 * tt)))
    elif kind == "thud": tt = t(0.28); s = chirp(tt, 95, 42) * np.exp(-tt / 0.07) + 0.25 * band(len(tt), 800, 4000) * np.exp(-tt / 0.004)
    elif kind == "ding": tt = t(0.7); s = (np.sin(2 * np.pi * 1318.5 * tt) + 0.5 * np.sin(2 * np.pi * 1975.5 * tt) + 0.25 * np.sin(2 * np.pi * 2637 * tt)) * np.exp(-tt / 0.16) * np.minimum(1, tt / 0.003)
    elif kind == "beep": tt = t(0.09); s = np.sin(2 * np.pi * 1000 * tt) * np.minimum(1, tt / 0.005) * np.minimum(1, (0.09 - tt) / 0.01)
    elif kind == "rise": tt = t(0.75); s = (chirp(tt, 260, 880) + 0.4 * band(len(tt), 1000, 5000)) * (tt / 0.75) ** 1.5 * np.minimum(1, (0.75 - tt) / 0.02)
    return (s / np.abs(s).max()).astype(np.float32)

# ---------- picture ----------
def cover(im, w, h):
    k = max(w / im.width, h / im.height); im = im.resize((int(im.width * k) + 1, int(im.height * k) + 1), Image.LANCZOS)
    x, y = (im.width - w) // 2, (im.height - h) // 2; return im.crop((x, y, x + w, y + h))
def backdrop():
    fs = sorted(glob.glob(f"{S}/bg_ok/*.jpg")); bg = Image.new("RGB", (W, H)); nc, nr = (int(x) for x in os.environ.get("BGLAYOUT", "2x3").split("x"))
    if os.environ.get("BGFILES"): fs = [fs[int(i)] for i in os.environ["BGFILES"].split(",")]
    tw, th = -(-W // nc), -(-H // nr)
    for i, f in enumerate(fs[:nc * nr]): bg.paste(cover(Image.open(f).convert("RGB"), tw, th), ((i % nc) * tw, (i // nc) * th))
    return np.asarray(ImageEnhance.Brightness(bg).enhance(0.72)).astype(np.float32)
BG = backdrop()
BASE = float(os.environ.get("BASE", "0.85")); FACE = (540, int(BASE * 896 + H * (1 - BASE))); MIRROR = os.environ.get("MIRROR") == "1"      # speaker scale, and his face centre after scaling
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
def deredden(rgb):      # owner: "make me look less red". Pull strong reds back toward a normal skin tone, leave everything else alone
    lab = cv2.cvtColor(rgb, cv2.COLOR_RGB2LAB).astype(np.float32); a = lab[..., 1] - 128; ex = np.maximum(a - 9, 0) * (lab[..., 2] > 122)
    lab[..., 1] -= ex * REDK; lab[..., 2] += ex * REDK * 0.30; lab[..., 0] += ex * REDK * 0.25
    return cv2.cvtColor(np.clip(lab, 0, 255).astype(np.uint8), cv2.COLOR_LAB2RGB)
REDK = float(os.environ.get("REDK", "0.55"))
def place(fg, al, lid):
    fg = deredden(fg)
    if MIRROR: fg = fg[:, ::-1].copy(); al = al[:, ::-1].copy()
    """cut-out speaker over the backdrop; alternate lines punch in 8% around the face (face-locked jump cuts)"""
    z = 1.08 if ORDER.index(lid) % 2 else 1.0; z *= 1 + PUNCH; s_ = BASE; k = s_ * z      # shrink toward the bottom centre, then punch in around the face
    M = np.float32([[k, 0, z * (W / 2) * (1 - s_) + FACE[0] * (1 - z)], [0, k, z * H * (1 - s_) + FACE[1] * (1 - z)]])
    fg = cv2.warpAffine(fg, M, (W, H), flags=cv2.INTER_AREA if k < 1 else cv2.INTER_LANCZOS4, borderMode=cv2.BORDER_REPLICATE); al = cv2.warpAffine(al, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=0)
    a = np.clip((al.astype(np.float32) / 255 - 0.08) / 0.84, 0, 1)[..., None]
    return (fg.astype(np.float32) * a + BG * (1 - a)).astype(np.uint8)

def compose(frame, now):
    im = Image.fromarray(frame).convert("RGBA"); ov = Image.new("RGBA", (W, H), (0, 0, 0, 0)); nb = neon_block()
    sh = Image.new("RGBA", (W, 560), (0, 0, 0, 0)); arr = (np.clip(1 - np.arange(560) / 560, 0, 1) ** 1.4 * 190).astype(np.uint8); sh.putalpha(Image.fromarray(np.repeat(arr[:, None], W, 1))); ov.alpha_composite(sh, (0, 0))
    k = 1 - 0.26 * eo((now - HOOK_END) / 0.3)       # the hook shrinks into a title band once it has been said
    if k < 0.999: nb = nb.resize((int(nb.width * k), int(nb.height * k)), Image.LANCZOS)
    ov.alpha_composite(nb, ((W - nb.width) // 2, SAFE_T))
    draw_scenes(ov, now)
    kcap(ov, now); im.alpha_composite(ov); return im.convert("RGB")

# voice clean-up: rumble out, light noise reduction, less boxiness, more presence and air, de-ess, even out the level
VOICE_FX = "highpass=f=85,afftdn=nr=8:nf=-50,equalizer=f=280:t=q:w=1.1:g=-3,equalizer=f=3800:t=q:w=1.0:g=3,highshelf=f=9000:g=2.5,deesser=i=0.35,acompressor=threshold=-21dB:ratio=3.2:attack=6:release=110:makeup=4,alimiter=limit=0.9"
def click(sr=48000):
    t_ = np.arange(int(0.05 * sr)) / sr; nz = np.random.default_rng(3).standard_normal(len(t_)); sp = np.fft.rfft(nz); fr = np.fft.rfftfreq(len(t_), 1 / sr); sp[(fr < 2500) | (fr > 9000)] = 0; nz = np.fft.irfft(sp, len(t_))
    s = nz / np.abs(nz).max() * np.exp(-t_ / 0.0025) + 0.5 * np.sin(2 * np.pi * 900 * t_) * np.exp(-t_ / 0.006); return s / np.abs(s).max()

def frame_at(now):
    lid, k, a, b, t0, n, i0 = max((s for s in SEGS if s[4] <= now + 1e-6), key=lambda s: s[4]); i = min(int(round((now - t0) * FPS)), n - 1)
    fg = read_fg(a + i / FPS, 1)[0]; al = read_alpha(lid, k, i0 + i, 1); al = al[0] if al is not None else matte_one(fg)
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
    for lid, k, a, b, t0, n, i0 in SEGS:
        raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{a:.3f}", "-t", f"{n / FPS:.3f}", "-i", SRC, "-vn", "-ac", "1", "-ar", str(sr), "-f", "f32le", "-"], capture_output=True).stdout
        x = np.frombuffer(raw, np.float32).copy(); fl = int(0.012 * sr); x[:fl] *= np.linspace(0, 1, fl); x[-fl:] *= np.linspace(1, 0, fl); i0 = int(t0 * sr); voice[i0:i0 + len(x)] += x
    sfx = np.zeros_like(voice); bank = {}
    for t_, kind, db in SFX + [(HOOK_END, "whoosh", -18)]:
        if kind not in bank: bank[kind] = synth(kind)
        i0 = max(0, int(t_ * sr)); x = bank[kind][:len(sfx) - i0]; sfx[i0:i0 + len(x)] += x * 10 ** (db / 20) * float(os.environ.get("SFXGAIN", "1"))
    voice = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-f", "f32le", "-ar", str(sr), "-ac", "1", "-i", "-", "-af", VOICE_FX, "-f", "f32le", "-"], input=voice.tobytes(), capture_output=True).stdout, np.float32)
    voice = np.pad(voice, (0, max(0, len(sfx) - len(voice))))[:len(sfx)]
    mix = np.clip(voice + sfx, -1, 1)[:int(TOTAL * sr)]; wav = OUT + ".wav"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(sr), "-ac", "1", "-i", "-", wav], input=mix.astype(np.float32).tobytes(), check=True)
    enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-i", wav, "-map", "0:v", "-map", "1:a",
                            "-c:v", "libx264", "-preset", "veryfast", "-qp", "0", "-pix_fmt", "yuv444p", "-c:a", "pcm_s16le", "-shortest", OUT], stdin=subprocess.PIPE); m = 0
    for lid, k, a, b, t0, n, i0 in SEGS:
        fg = read_fg(a, n); al = read_alpha(lid, k, i0, n); assert al is not None, f"matte missing for {lid}_{k}"
        for i in range(n): enc.stdin.write(compose(place(fg[i], al[i], lid), m / FPS).tobytes()); m += 1
        print(lid, k, m, flush=True)
    enc.stdin.close(); enc.wait(); print("done", m, round(TOTAL, 2))

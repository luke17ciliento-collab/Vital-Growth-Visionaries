"""Concept storyboards: eight animated-diagram reels in the style of the ball and pick-two videos.
Each concept gets three keyframes (start, middle, payoff) at 1080x1920, then a board image."""
import math, random, sys, os
from PIL import Image, ImageDraw, ImageFont, ImageFilter

R = "/tmp/claude-0/-home-user-Vital-Growth-Visionaries/406d8539-2a61-5ed6-b0d0-ca539ffc1f09/scratchpad"
OUT = f"{R}/concepts/out"; os.makedirs(OUT, exist_ok=True)
W, H = 1080, 1920
def F(n, s): return ImageFont.truetype(f"{R}/fonts/{n}.ttf", s)
B = lambda s: F("Montserrat-700", s); SB = lambda s: F("Montserrat-600", s); MONO = lambda s: F("PlexMono", s)
TEAL = (10, 142, 137); BTEAL = (24, 187, 166); LEAF = (83, 168, 83); RED = (229, 56, 59); YEL = (255, 214, 10)
INK = (22, 22, 26); CREAM = (244, 240, 232); DARK = (17, 20, 24); GREY = (120, 124, 132); WHITE = (255, 255, 255)

def canvas(bg):
    im = Image.new("RGBA", (W, H), bg + (255,)); g = Image.new("L", (W, H), 0); ImageDraw.Draw(g).ellipse((-300, -500, 1380, 900), fill=70)
    im.alpha_composite(Image.merge("RGBA", (Image.new("L", (W, H), 255),) * 3 + (g.filter(ImageFilter.GaussianBlur(180)),)) if sum(bg) < 200 else Image.new("RGBA", (W, H), (0, 0, 0, 0)))
    return im
def tw(d, t, f): return d.textlength(t, font=f)
def card(im, lines, y, size=52, fill=WHITE, ink=INK, hl=None):
    d = ImageDraw.Draw(im); f = B(size); lh = int(size * 1.25); w = max(tw(d, l.replace("*", ""), f) for l in lines) + 80; h = lh * len(lines) + 50
    x0 = (W - w) / 2; sh = Image.new("RGBA", im.size, (0, 0, 0, 0)); ImageDraw.Draw(sh).rounded_rectangle((x0, y + 12, x0 + w, y + h + 12), 26, fill=(0, 0, 0, 90))
    im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(16))); d = ImageDraw.Draw(im); d.rounded_rectangle((x0, y, x0 + w, y + h), 26, fill=fill)
    for i, l in enumerate(lines):
        x = (W - tw(d, l.replace("*", ""), f)) / 2
        for k, part in enumerate(l.split("*")):
            d.text((x, y + 25 + i * lh), part, font=f, fill=(hl if (k % 2 and hl) else ink)); x += tw(d, part, f)
    return y + h
def label(d, t, x, y, size=34, col=WHITE, anchor="mm", font=None): d.text((x, y), t, font=(font or B)(size), fill=col, anchor=anchor)
def pill(d, t, x, y, size=30, fill=TEAL, ink=WHITE):
    w = tw(d, t, B(size)) + 44; h = size + 26; d.rounded_rectangle((x - w / 2, y - h / 2, x + w / 2, y + h / 2), h / 2, fill=fill); d.text((x, y), t, font=B(size), fill=ink, anchor="mm")
def ball(d, x, y, r, col):
    d.ellipse((x - r, y - r + 4, x + r, y + r + 4), fill=(0, 0, 0, 70)); d.ellipse((x - r, y - r, x + r, y + r), fill=col)
    d.ellipse((x - r * 0.55, y - r * 0.6, x - r * 0.05, y - r * 0.15), fill=tuple(min(255, c + 70) for c in col[:3]) + (150,))
def kicker(d, t, y=300, col=WHITE): label(d, t, W / 2, y, 40, col)

# ---------- 1. Leaky bucket ----------
def bucket(stage):
    im = canvas(DARK); d = ImageDraw.Draw(im)
    if stage == 0: card(im, ["You don't have a lead problem.", "You have a *bucket* problem."], 290, 46, hl=RED)
    else: kicker(d, "PAINTERS: WHERE YOUR LEADS GO", 330, (200, 204, 210))
    d.rounded_rectangle((470, 560, 610, 640), 18, fill=(60, 64, 72)); label(d, "ADS", 540, 600, 34)
    random.seed(1)
    for i in range(9): ball(d, 540 + random.uniform(-30, 30), 680 + i * 38, 15, YEL)
    top, bot = 820, 1420; poly = [(300, top), (780, top), (720, bot), (360, bot)]
    lvl = [0.12, 0.45, 0.92][stage]; wy = bot - (bot - top) * lvl; xl = 360 - (360 - 300) * lvl; xr = 720 + (780 - 720) * lvl
    d.polygon([(xl, wy), (xr, wy), (720, bot), (360, bot)], fill=(10, 142, 137, 230))
    for k in range(int(lvl * 40)): ball(d, random.uniform(xl + 25, xr - 25), random.uniform(wy + 20, bot - 20), 13, YEL)
    d.line(poly + [poly[0]], fill=(220, 224, 230), width=8)
    holes = [("No reply in 5 min", 330, 980, -1), ("No follow-up", 760, 1120, 1), ("No review ask", 350, 1280, -1)]
    patches = ["Instant text back", "7-day follow-up", "Review request"]
    for i, (t, x, y, s) in enumerate(holes):
        patched = (stage == 1 and i < 2) or stage == 2
        if patched: pill(d, patches[i], x + s * 10, y, 26, TEAL)
        else:
            d.ellipse((x - 16, y - 16, x + 16, y + 16), fill=DARK, outline=(220, 224, 230), width=4)
            for j in range(4): ball(d, x + s * (50 + j * 48), y + j * j * 14, 12, (255, 214, 10, 200))
            label(d, t, x + s * 190, y - 50, 28, RED)
    if stage == 2: card(im, ["Same ads. Nothing leaks."], 1520, 46, fill=TEAL, ink=WHITE); pill(d, 'Comment "SYSTEM"', 540, 1700, 34, WHITE, INK)
    return im

# ---------- 2. One happy customer, multiplying ----------
def multiply(stage):
    im = canvas(CREAM); d = ImageDraw.Draw(im)
    if stage == 0: card(im, ["One happy customer.", "Two different businesses."], 290, 48, fill=INK, ink=WHITE)
    else: kicker(d, "ONE HAPPY CUSTOMER", 330, INK)
    boxes = [(90, 600, 520, 1440, "No review system", GREY), (560, 600, 990, 1440, "Review + referral system", TEAL)]
    counts = [[1, 1, 2], [1, 9, 70]][1]
    for k, (x0, y0, x1, y1, t, col) in enumerate(boxes):
        d.rounded_rectangle((x0, y0, x1, y1), 30, outline=col, width=8, fill=WHITE); label(d, t, (x0 + x1) / 2, y0 - 45, 28, col)
        n = ([1, 1, 2][stage] if k == 0 else counts[stage]); random.seed(10 + k)
        for i in range(n): ball(d, random.uniform(x0 + 40, x1 - 40), random.uniform(y0 + 40, y1 - 40), 22 if n < 20 else 17, (YEL if k else (200, 200, 205)))
        pill(d, f"{n} job{'s' if n > 1 else ''}", (x0 + x1) / 2, y1 + 60, 34, col)
    if stage == 1: label(d, "every wall hit = a review or a referral", 540, 1580, 30, GREY)
    if stage == 2: card(im, ["Every job should make the next one."], 1580, 44, fill=TEAL, ink=WHITE)
    return im

# ---------- 3. Same lead, four painters (marble race) ----------
def race(stage):
    im = canvas((14, 60, 66)); d = ImageDraw.Draw(im)
    if stage == 0: card(im, ["Same lead. 4 painters.", "Who books the job?"], 290, 48)
    else: kicker(d, "SAME LEAD. 4 PAINTERS.", 330)
    lanes = [("Texts back in 2 min", YEL), ("Calls back in 1 hr", (120, 180, 255)), ("Calls back tomorrow", (255, 140, 90)), ("Never calls back", (200, 120, 230))]
    top, bot = 600, 1500
    for i, (t, col) in enumerate(lanes):
        x = 180 + i * 240; d.rounded_rectangle((x - 70, top, x + 70, bot), 35, fill=(0, 0, 0, 60), outline=(255, 255, 255, 60), width=3)
        for g in range(5): d.line((x - 70, top + 150 + g * 160, x - 10 + (g % 2) * 60, top + 190 + g * 160), fill=(255, 255, 255, 90), width=6)
        prog = [0, [0.85, 0.55, 0.25, 0.05][i], [1.0, 0.7, 0.3, 0.05][i]][stage]; y = top + 50 + (bot - top - 100) * prog
        ball(d, x + (8 if stage == 1 else 0), y, 30, col); label(d, t, x, top - 40 if i % 2 == 0 else top - 85, 22, col)
    d.line((90, bot - 30, 990, bot - 30), fill=YEL, width=6); label(d, "BOOKED", 540, bot + 30, 34, YEL)
    if stage == 2:
        pill(d, "Already booked", 660, 1100, 26, RED); card(im, ["The fastest reply wins. Not the cheapest."], 1620, 40, fill=TEAL, ink=WHITE)
    return im

# ---------- 4. Lead plinko ----------
def plinko(stage):
    im = canvas(DARK); d = ImageDraw.Draw(im)
    if stage == 0: card(im, ["Where your leads", "actually end up"], 290, 50)
    else: kicker(d, "WHERE YOUR LEADS END UP", 330, (200, 204, 210))
    bins = ["Ghosted", "Went cheaper", "BOOKED", "Ghosted"]; by = 1380
    for r in range(8):
        for c in range(9 - (r % 2)):
            x = 150 + c * 98 + (r % 2) * 49; y = 620 + r * 86
            teal = stage >= 1 and c in (3, 4, 5) and r >= 3 and (stage == 2 or r % 2)
            d.ellipse((x - 11, y - 11, x + 11, y + 11), fill=(TEAL if teal else (190, 194, 200)))
    fill = [[9, 6, 2, 8], [6, 5, 7, 5], [2, 2, 19, 2]][stage]
    for k, t in enumerate(bins):
        x0 = 110 + k * 215; d.rounded_rectangle((x0, by, x0 + 200, by + 260), 18, outline=(TEAL if t == "BOOKED" else (190, 194, 200)), width=6)
        random.seed(k)
        for i in range(fill[k]): ball(d, x0 + 30 + (i % 5) * 35, by + 230 - (i // 5) * 36, 15, YEL)
        label(d, t, x0 + 100, by + 300, 26, TEAL if t == "BOOKED" else (200, 204, 210))
    random.seed(4)
    for i in range(5): ball(d, random.uniform(200, 880), random.uniform(560, 1300), 15, YEL)
    if stage >= 1: pill(d, "Follow-up texts", 540, 880 if stage == 1 else 820, 28, TEAL)
    if stage == 2: card(im, ["Same ads. Different bin."], 1720, 44, fill=TEAL, ink=WHITE)
    return im

# ---------- 5. Pick your marketing (3-circle Venn) ----------
def venn(stage):
    im = canvas(CREAM); d = ImageDraw.Draw(im)
    card(im, ["Which one is your", "business missing?"], 290, 50, fill=INK, ink=WHITE)
    cs = [(400, 900, "Ads", (240, 120, 80)), (680, 900, "Website", (90, 140, 230)), (540, 1140, "Reviews", (80, 170, 110))]; r = 260
    lay = Image.new("RGBA", im.size, (0, 0, 0, 0))
    for x, y, t, col in cs: ImageDraw.Draw(lay).ellipse((x - r, y - r, x + r, y + r), fill=col + (95,), outline=col + (255,), width=6)
    im.alpha_composite(lay); d = ImageDraw.Draw(im)
    for x, y, t, col in cs: label(d, t, x + (x - 540) * 0.55, y + (y - 980) * 0.75 - (40 if t != "Reviews" else -30), 40, col)
    if stage >= 1:
        for t, x, y in (("Clicks,|no trust", 540, 820), ("Calls you|can't close", 420, 1090), ("Trusted but|invisible", 660, 1090)):
            for j, s in enumerate(t.split("|")): label(d, s, x, y + j * 32, 24, INK)
    if stage == 2:
        d.ellipse((480, 930, 600, 1050), fill=YEL); label(d, "Booked", 540, 975, 26, INK); label(d, "solid", 540, 1003, 26, INK)
        card(im, ["Two isn't enough. Tag someone missing one."], 1520, 36, fill=TEAL, ink=WHITE)
    return im

# ---------- 6. Win at a higher price (balance scale) ----------
def scale(stage):
    im = canvas(CREAM); d = ImageDraw.Draw(im)
    if stage == 0: card(im, ["How to win the job", "when you're *not* the cheapest"], 290, 46, fill=INK, ink=WHITE, hl=YEL)
    else: kicker(d, "PAINTERS: WIN AT A HIGHER PRICE", 330, INK)
    ang = [-14, -4, 12][stage]; cx, cy = 540, 820; L = 360; a = math.radians(ang)
    lx, ly = cx - L * math.cos(a), cy - L * math.sin(a) * -1; rx, ry = cx + L * math.cos(a), cy + L * math.sin(a) * -1
    ly, ry = cy + L * math.sin(-a) * -1 * -1, cy - L * math.sin(-a) * -1 * -1
    ly, ry = cy - L * math.sin(a), cy + L * math.sin(a)
    d.polygon([(cx, cy), (cx - 70, 1500), (cx + 70, 1500)], fill=(70, 74, 82)); d.rounded_rectangle((cx - 160, 1490, cx + 160, 1530), 14, fill=(70, 74, 82))
    d.line((lx, ly, rx, ry), fill=INK, width=14); d.ellipse((cx - 22, cy - 22, cx + 22, cy + 22), fill=INK)
    for px, py in ((lx, ly), (rx, ry)): d.line((px, py, px - 120, py + 260), fill=GREY, width=4); d.line((px, py, px + 120, py + 260), fill=GREY, width=4); d.rounded_rectangle((px - 150, py + 250, px + 150, py + 280), 12, fill=INK)
    d.rounded_rectangle((lx - 110, ly + 120, lx + 110, ly + 248), 16, fill=RED); label(d, "Your price", lx, ly + 160, 28); label(d, "+$2,000", lx, ly + 210, 36)
    items = ["Walkthrough video", "Prep photos", "Written warranty", "5-star reviews"][: [0, 2, 4][stage]]
    for i, t in enumerate(items): pill(d, t, rx, ry + 225 - i * 62, 24, TEAL)
    if stage == 2: card(im, ["Price isn't the problem.", "An empty scale is."], 1600, 42, fill=TEAL, ink=WHITE)
    return im

# ---------- 7. The quote iceberg ----------
def iceberg(stage):
    im = canvas((12, 40, 70)); d = ImageDraw.Draw(im)
    if stage == 0: card(im, ["What the homeowner sees", "vs. what you actually do"], 290, 44)
    else: kicker(d, "PAINTERS: THE QUOTE ICEBERG", 330)
    wl = [700, 1060, 1540][stage]
    sea = Image.new("RGBA", im.size, (0, 0, 0, 0)); ImageDraw.Draw(sea).rectangle((0, wl, W, H), fill=(20, 90, 150, 200));
    d.polygon([(540, 600), (640, 700), (440, 700)], fill=(240, 248, 255))
    d.polygon([(440, 700), (640, 700), (860, 1100), (760, 1500), (320, 1500), (200, 1080)], fill=(200, 225, 245))
    im.alpha_composite(sea); d = ImageDraw.Draw(im)
    pill(d, "$4,200 · 2 coats", 540, 640, 30, WHITE, INK)
    below = ["Pressure wash", "Scrape + sand", "Prime bare wood", "Caulk every gap", "Licensed + insured", "Written warranty"]
    n = [0, 3, 6][stage]
    for i, t in enumerate(below[:n]): pill(d, t, 540 + (-120 if i % 2 else 120), 820 + i * 105, 26, TEAL)
    if stage == 2: card(im, ["Your quote only shows the tip.", "Show them the rest."], 1600, 40, fill=YEL, ink=INK)
    return im

# ---------- 8. Jenga tower ----------
def jenga(stage):
    im = canvas(DARK); d = ImageDraw.Draw(im)
    if stage == 0: card(im, ["Pull one block.", "Watch the business fall."], 290, 50)
    else: kicker(d, "YOUR MARKETING, AS A TOWER", 330, (200, 204, 210))
    blocks = ["Ads", "Website", "Google reviews", "Follow-up", "CRM", "Referrals", "Social posts"]; bh = 100
    for i, t in enumerate(blocks):
        y = 1500 - (i + 1) * bh; x0, x1 = 300, 780
        if stage == 2 and i >= 3:
            rot = (i - 2) * 9; blk = Image.new("RGBA", (480, 92), (0, 0, 0, 0)); bd = ImageDraw.Draw(blk); bd.rounded_rectangle((0, 0, 479, 91), 12, fill=(196, 160, 110)); bd.text((240, 46), t, font=B(32), fill=INK, anchor="mm")
            blk = blk.rotate(rot * (1 if i % 2 else -1), expand=True, resample=Image.BICUBIC); im.alpha_composite(blk, (int(300 + (i - 2) * 60 * (1 if i % 2 else -1)), int(y + 90 + (i - 3) * 40))); d = ImageDraw.Draw(im); continue
        if t == "Follow-up" and stage >= 1:
            off = 260 if stage == 1 else 500; d.rounded_rectangle((x0 + off, y + 4, x1 + off, y + bh - 4), 12, fill=YEL); label(d, t, (x0 + x1) / 2 + off, y + bh / 2, 32, INK); continue
        d.rounded_rectangle((x0, y + 4, x1, y + bh - 4), 12, fill=(196, 160, 110)); label(d, t, 540, y + bh / 2, 32, INK)
    if stage == 2: card(im, ["Without follow-up,", "the rest doesn't stand."], 1560, 44, fill=TEAL, ink=WHITE)
    return im

CONCEPTS = [
 ("Leaky bucket", bucket, "Physics loop, 12 to 15 s, music only", "Ads pour leads into a bucket that leaks through holes: no reply in 5 minutes, no follow-up, no review ask. Each hole gets patched by one part of the system, the water rises, and it overflows into booked jobs.", "Same 'ads only vs ads + system' lesson as the ball video, but anyone can feel the waste of a leak in two seconds with the sound off."),
 ("One happy customer, two businesses", multiply, "Split-screen physics, 10 to 12 s, music only", "Two boxes, one ball each. Left: no review system, the ball just bounces. Right: every wall hit spawns a new ball (a review or a referral). By the end the right box is full.", "The 'two dots multiply until the screen fills' clip is one of the most-shared ball formats right now; this gives it a business meaning."),
 ("Same lead, four painters", race, "Marble race, 12 to 15 s, music only", "One lead drops into four tracks: texts back in 2 minutes, calls in an hour, calls tomorrow, never calls. The fast one hits BOOKED while the others stall at a gate that says 'already booked'.", "Marble races hold viewers because people pick a marble to root for. The painter watching roots for his own speed."),
 ("Where your leads end up", plinko, "Plinko board, 12 s, music only", "Lead balls fall through pegs into bins: Ghosted, Went cheaper, BOOKED, Ghosted. Most land in Ghosted. Then the middle pegs turn teal (follow-up texts) and steer the balls into BOOKED.", "Satisfying physics plus a visible before/after in one shot; a strong loop candidate."),
 ("Which one is your business missing?", venn, "3-circle Venn, 7 to 9 s, like pick-two", "Ads, Website, Reviews. Overlaps: ads + website = clicks, no trust; ads + reviews = calls you can't close; website + reviews = trusted but invisible. Center lights up: Booked solid.", "Built to be sent: owners tag the friend who's missing one. That's the same share mechanic as your pick-two Venn."),
 ("Win at a higher price", scale, "Balance scale, 10 to 12 s", "Your price (+$2,000) sits on one pan and the scale tips against you. Pills drop onto the other pan: walkthrough video, prep photos, written warranty, 5-star reviews. It tips your way.", "Same message as the painters carousel in one image; pairs with CLOSE."),
 ("The quote iceberg", iceberg, "Iceberg meme, 8 to 10 s", "Above the water: '$4,200, 2 coats', all the homeowner sees. The water drops and reveals the rest: pressure wash, scrape, prime, caulk, insurance, warranty.", "The iceberg meme is instantly understood; trade-specific versions (painters, roofers, HVAC) give the playbook's preferred trade-named hook."),
 ("Pull one block", jenga, "Jenga tower, 8 to 10 s", "A tower of blocks: ads, website, reviews, follow-up, CRM, referrals. A hand slides out 'Follow-up' and everything above it falls.", "Tension in the pull plus a crash payoff; makes 'follow-up holds everything up' felt, not said."),
]
def board(i, title, fn, fmt, what, why):
    frames = [fn(s).convert("RGB").resize((360, 640), Image.LANCZOS) for s in range(3)]
    bw = 3 * 360 + 4 * 30; bh = 640 + 460; im = Image.new("RGB", (bw, bh), (26, 27, 31)); d = ImageDraw.Draw(im)
    d.text((30, 26), f"{i}. {title}", font=B(46), fill=WHITE); d.text((30, 92), fmt, font=SB(28), fill=YEL)
    def wrap(t, f, mw):
        out = [""]
        for w_ in t.split():
            s = (out[-1] + " " + w_).strip()
            if d.textlength(s, font=f) > mw: out.append(w_)
            else: out[-1] = s
        return out
    y = 146
    for ln in wrap(what, SB(26), bw - 60): d.text((30, y), ln, font=SB(26), fill=(225, 225, 230)); y += 36
    y += 8
    for ln in wrap("Why: " + why, SB(24), bw - 60): d.text((30, y), ln, font=SB(24), fill=(150, 210, 200)); y += 33
    for k, fr in enumerate(frames):
        x = 30 + k * 390; im.paste(fr, (x, bh - 670)); d.text((x, bh - 706), ["Start", "Middle", "Payoff"][k], font=B(26), fill=YEL)
    im.save(f"{OUT}/concept_{i}.jpg", quality=92)
if __name__ == "__main__":
    for i, c in enumerate(CONCEPTS, 1): board(i, *c)

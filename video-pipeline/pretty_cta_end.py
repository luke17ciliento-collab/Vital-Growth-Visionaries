"""Pretty Websites original (hit-synced, short): website tour, then one closing slide: Comment "DEMO", then the offer.
Each element lands one frame before a hit in the song. Usage: python cta_end.py stills | render"""
import sys, json, subprocess, numpy as np
from PIL import Image, ImageDraw
R = "/tmp/claude-0/-home-user-Vital-Growth-Visionaries/406d8539-2a61-5ed6-b0d0-ca539ffc1f09/scratchpad"
sys.path.insert(0, f"{R}/handled/code")
from handled_v2 import I, BRICO, ease, logo
W, H, FPS = 1080, 1920, 30
DG = (9, 57, 53); GREEN = (87, 168, 81); INKD = (10, 37, 34); WHITE = (255, 255, 255)
CUT = round(10.691 * FPS) - 1   # hard cut to the slide one frame before the hit at 10.69 (phone frame 297 is the last still one)
L1 = CUT                       # "Comment DEMO" is there on the cut
L2 = round(11.540 * FPS) - 1   # the offer headline on the hit at 11.54
L3 = round(12.536 * FPS) - 1   # the small line on the hit at 12.54
END = round(14.239 * FPS)      # cut on the hit at 14.24
ENT = 4                        # entrance length in frames

def text_img(lines, font, col, gap=8):
    d = ImageDraw.Draw(Image.new("RGBA", (1, 1))); boxes = [d.textbbox((0, 0), t, font=font) for t in lines]
    w = max(b[2] - b[0] for b in boxes) + 20; lh = [b[3] - b[1] for b in boxes]; h = sum(lh) + gap * (len(lines) - 1) + 20
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); dd = ImageDraw.Draw(im); y = 10
    for t, b, hh in zip(lines, boxes, lh): dd.text(((w - (b[2] - b[0])) / 2 - b[0], y - b[1]), t, font=font, fill=col); y += hh + gap
    return im
def mark():
    lg = logo(600); a = np.asarray(lg); rows = np.where(a[..., 3].max(1) > 40)[0]; gaps = np.where(np.diff(rows) > 8)[0]
    top = lg.crop((0, 0, lg.width, rows[gaps[0]] + 2 if len(gaps) else lg.height // 2)); top = top.crop(top.getbbox())
    s = 92 / max(top.size); top = top.resize((int(top.width * s), int(top.height * s)), Image.LANCZOS)
    im = Image.new("RGBA", (132, 132), (0, 0, 0, 0)); ImageDraw.Draw(im).ellipse((0, 0, 131, 131), fill=WHITE); im.alpha_composite(top, ((132 - top.width) // 2, (132 - top.height) // 2)); return im
def pill():
    f = BRICO(150, 800); d = ImageDraw.Draw(Image.new("RGBA", (1, 1))); l, t, r, b = d.textbbox((0, 0), "DEMO", font=f)
    w, h = r - l + 120, b - t + 70; im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); dd = ImageDraw.Draw(im)
    dd.rounded_rectangle((0, 0, w - 1, h - 1), h // 2, fill=GREEN); dd.text((60 - l, 35 - t), "DEMO", font=f, fill=WHITE); return im
MARK = mark()
COMMENT = text_img(["Comment"], BRICO(96, 800), WHITE)
PILL = pill()
KICK = text_img(["T H E   O F F E R"], I("SemiBold", 24), GREEN)
HEAD = text_img(["See your new site", "before you pay a cent."], BRICO(66, 800), WHITE, gap=10)
SUBT = text_img(["We'll build a custom demo", "for your business. Free."], I("SemiBold", 34), (215, 228, 224), gap=10)

def put(base, im, cx, cy, sc=1.0, al=1.0):
    if al <= 0.01: return
    if abs(sc - 1) > 0.003: im = im.resize((max(1, int(im.width * sc)), max(1, int(im.height * sc))), Image.BICUBIC)
    if al < 0.995: im = im.copy(); im.putalpha(im.getchannel("A").point(lambda v: int(v * al)))
    base.alpha_composite(im, (int(cx - im.width / 2), int(cy - im.height / 2)))
def p(f, land): return ease(min(1.0, max(0.0, (f - (land - ENT)) / ENT)))   # 0 -> 1, landed on `land`
def pop(q): return 0.82 + 0.18 * q + 0.06 * np.sin(np.pi * q) if q < 1 else 1.0   # small overshoot
def slide(f, L1=None, L2=None, L3=None):
    L1 = CUT if L1 is None else L1; L2 = globals()['L2'] if L2 is None else L2; L3 = globals()['L3'] if L3 is None else L3
    base = Image.new("RGBA", (W, H), DG + (255,))
    a = ease(min(1.0, (f - L1) / ENT)); k = 1.06 - 0.06 * a   # a hard cut, then a small settle
    put(base, MARK, 540, 520, k); put(base, COMMENT, 540, 690, k); put(base, PILL, 540, 860, k)
    b = p(f, L2); put(base, KICK, 540, 1060 + (1 - b) * 18, 1, b); put(base, HEAD, 540, 1170 + (1 - b) * 24, 1, b)
    c = p(f, L3); put(base, SUBT, 540, 1330 + (1 - c) * 18, 1, c)
    return base.convert("RGB")

if __name__ == "__main__":
    if sys.argv[1] == "stills":
        for f in (L1, L2, L3, END - 1): slide(f).save(f"{R}/sync/cta_{f}.png")
        sys.exit()
    idx = json.load(open(f"{R}/sync/idx_short2.json"))[:CUT]; NF = END
    wav = f"{R}/sync/cta_song.wav"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", "4.055", "-i", f"{R}/sync/src/rec.mp4", "-t", f"{NF / FPS:.4f}", "-vn", "-af", f"afade=t=out:st={NF / FPS - 0.15:.4f}:d=0.15", "-ar", "48000", "-ac", "2", wav], check=True)
    FS = W * H * 3
    dec = subprocess.Popen(["ffmpeg", "-v", "error", "-i", f"{R}/sync/video.mp4", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
    enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-i", wav, "-map", "0:v", "-map", "1:a", "-c:v", "libx264", "-preset", "veryfast", "-qp", "0", "-pix_fmt", "yuv444p", "-c:a", "pcm_s16le", "-shortest", sys.argv[2]], stdin=subprocess.PIPE)
    cur = -1; buf = None
    for k in idx:
        while cur < k: buf = dec.stdout.read(FS); cur += 1
        enc.stdin.write(buf)
    dec.kill()
    for f in range(CUT, NF): enc.stdin.write(slide(f).tobytes())
    enc.stdin.close(); enc.wait()

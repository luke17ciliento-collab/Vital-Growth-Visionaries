"""Second pass: re-transcribe a tight window around each picked take for accurate word times, then split on silences.
Writes out/cut.json: [{id, text, words:[[w,s,e]], chunks:[[a,b]..]}] with times in the raw clip."""
import json, os, wave, difflib, numpy as np
from faster_whisper import WhisperModel
S = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
beats = json.load(open(f"{S}/out/beats.json")); exec(open(f"{S}/code/pick.py").read().split("out = []; floor = 0")[0].split("LINES = ")[0])  # norm, W, N
import re; LINES = dict(eval("[" + open(f"{S}/code/pick.py").read().split("LINES = [")[1].split("\n]\n")[0] + "]"))
w = wave.open(f"{S}/out/1725.wav"); A = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768; SR = 16000
m = WhisperModel("small.en", device="cpu", compute_type="int8"); out = []
for b in beats:
    T = [norm(x) for x in LINES[b["id"]].split()]; T = [t for t in T if t]
    a0 = max(0, b["a"] - 2.5); b0 = min(len(A) / SR, b["b"] + 1.0); seg = A[int(a0 * SR):int(b0 * SR)]
    segs, _ = m.transcribe(seg, word_timestamps=True, vad_filter=False, condition_on_previous_text=False)
    ws = [[x.word.strip(), a0 + x.start, a0 + x.end] for s in segs for x in s.words]; n = [norm(x[0]) for x in ws]
    best = (0, 0, len(ws))
    for i in range(len(n)):
        for L in range(max(2, len(T) - 3), len(T) + 4):
            if i + L > len(n): break
            r = difflib.SequenceMatcher(None, n[i:i + L], T, autojunk=False).ratio()
            if r > best[0] + 1e-9 or (abs(r - best[0]) < 1e-9 and i >= best[1]): best = (r, i, L)
    r, i, L = best; ws = ws[i:i + L]
    # speech chunks from RMS inside [first word - 0.15, last word + 0.25]
    lo, hi = ws[0][1] - 0.15, ws[-1][2] + 0.25; x = A[int(lo * SR):int(hi * SR)]; hop = 160
    rms = np.array([np.sqrt(np.mean(x[k:k + 400] ** 2) + 1e-12) for k in range(0, len(x) - 400, hop)]); db = 20 * np.log10(rms)
    thr = max(np.percentile(db, 95) - 28, -50); on = db > thr; chunks = []; k = 0
    while k < len(on):
        if on[k]:
            j = k
            while j < len(on) and (on[j] or not on[j:j + 38].any() is False and on[j:j + 38].any()): j += 1     # bridge gaps < 0.38 s
            chunks.append([lo + k * hop / SR - 0.07, lo + j * hop / SR + 0.10]); k = j
        else: k += 1
    chunks = [c for c in chunks if c[1] - c[0] > 0.25]
    merged = []
    for c in chunks:
        if merged and c[0] - merged[-1][1] < 0.12: merged[-1][1] = c[1]
        else: merged.append(c)
    dur = sum(c[1] - c[0] for c in merged)
    out.append({"id": b["id"], "text": " ".join(x[0] for x in ws), "score": round(r, 2), "words": [[x[0], round(x[1], 3), round(x[2], 3)] for x in ws], "chunks": [[round(c[0], 3), round(c[1], 3)] for c in merged]})
    print(f"{b['id']} {r:.2f} {dur:5.2f}s in {len(merged)} chunk(s) [{merged[0][0]:7.2f}-{merged[-1][1]:7.2f}]  {' '.join(x[0] for x in ws)}", flush=True)
json.dump(out, open(f"{S}/out/cut.json", "w"), indent=1)
print("body", round(sum(sum(c[1] - c[0] for c in o["chunks"]) for o in out if o["id"][0] != "H"), 1), "s")

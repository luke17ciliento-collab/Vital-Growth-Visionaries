import sys, json, wave, numpy as np
from faster_whisper import WhisperModel
wav, out = sys.argv[1], sys.argv[2]
w = wave.open(wav); a = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768
m = WhisperModel("small.en", device="cpu", compute_type="int8")
segs, _ = m.transcribe(a, word_timestamps=True, vad_filter=True, vad_parameters=dict(min_silence_duration_ms=400),
                       initial_prompt="Fence company. Kitchen table. Six-foot cedar. Posts 18 inches deep. HOA. Itemized PDF. Comment CLOSE.")
res = []
for s in segs:
    res.append({"s": round(s.start, 2), "e": round(s.end, 2), "t": s.text.strip(), "w": [[x.word.strip(), round(x.start, 2), round(x.end, 2)] for x in s.words]})
    print(f"[{s.start:7.2f}-{s.end:7.2f}] {s.text.strip()}", flush=True)
json.dump(res, open(out, "w"))

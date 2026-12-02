"""One continuous read per version (so intonation flows), then find where each line starts from word timestamps."""
import json, subprocess, os, re, numpy as np
import soundfile as sf
from kokoro_onnx import Kokoro
from faster_whisper import WhisperModel
k=Kokoro('kokoro/kokoro-v1.0.onnx','kokoro/voices-v1.0.bin'); wm=WhisperModel('small',compute_type='int8')
P=[("Charcoal and white. Clean, but nothing to click.","Add ten percent orange! Now every button stands out."),
   ("Ice blue and navy. Looks calm.","Add electric blue! Now your eye lands on call."),
   ("Linen and black. Looks finished.","Add one green! Now the free estimate is the first thing you see.")]
R=["Sixty percent main colour.","Thirty percent second.","Ten percent loud, and only on what you want clicked!"]
CTA="Comment demo, and I'll build you a free demo of your website!"
V={"XA":("am_puck","en-us",1.10,"Your website only needs three colours!",[0,1,2]),
   "XB":("af_sarah","en-us",1.10,"Your website has too many colours!",[2,0,1]),
   "XC":("bm_fable","en-gb",1.12,"One colour decides where people click!",[1,2,0])}
NUM={"sixty":"60","thirty":"30","ten":"10"}
def norm(w): w=re.sub(r"[^a-z0-9']","",w.lower()); return NUM.get(w,w)
for ver,(vn,lang,sp,hook,order) in V.items():
    os.makedirs(ver,exist_ok=True)
    lines=[("hook",hook)]+[x for e in order for x in ((f"p{e}a",P[e][0]),(f"p{e}b",P[e][1]))]+[("r1",R[0]),("r2",R[1]),("r3",R[2]),("cta",CTA)]
    s,sr=k.create(" ".join(t for _,t in lines),voice=vn,speed=sp,lang=lang); sf.write(f"{ver}/raw.wav",s,sr)
    subprocess.run(["ffmpeg","-v","error","-y","-i",f"{ver}/raw.wav","-af","silenceremove=start_periods=1:start_threshold=-55dB,areverse,silenceremove=start_periods=1:start_threshold=-55dB,areverse","-ar","48000","-ac","1",f"{ver}/full.wav"],check=True)
    raw=subprocess.run(["ffmpeg","-v","error","-i",f"{ver}/full.wav","-f","f32le","-ar","16000","-ac","1","-"],capture_output=True).stdout; au=np.frombuffer(raw,np.float32)
    words=[w for seg in wm.transcribe(au,word_timestamps=True,language="en")[0] for w in seg.words]
    starts=[]; i=0
    for key,t in lines:
        if key=="hook": starts.append(0.0); continue
        w1,w2=[norm(x) for x in t.split()[:2]]; hit=None
        for j in range(i,len(words)):
            if norm(words[j].word)==w1: hit=j; break
        if hit is None: raise SystemExit(f"{ver}: could not find line {key!r}; heard: "+" ".join(w.word for w in words[i:i+12]))
        starts.append(0.0 if key=="hook" else max(0,words[hit].start-0.06)); i=hit+1
    total=len(au)/16000; d={"single":True,"total":total}
    for n,(key,_) in enumerate(lines): d[key]=round(float((starts[n+1] if n+1<len(lines) else total)-starts[n]),3)
    json.dump(d,open(f"{ver}/dur.json","w"),indent=1); print(ver,vn,d,flush=True)

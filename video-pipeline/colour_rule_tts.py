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
V={"YA":("am_fenrir","en-us",0.92,"Your website only needs three colours!",[0,1,2]),
   "YB":("af_heart","en-us",0.85,"Your website has too many colours!",[2,0,1]),
   "YC":("af_bella","en-us",0.94,"One colour decides where people click!",[1,2,0])}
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
    # Cut the continuous read at the quietest point just before each line, so pauses can be added between lines
    # without losing the sentence-to-sentence flow of a single take.
    full,sr2=sf.read(f"{ver}/full.wav"); full=full.astype(np.float32); cuts=[0]
    for st in starts[1:]:
        lo=max(0,int((st-0.28)*sr2)); hi=int((st+0.04)*sr2); fr=int(0.02*sr2)
        e=[np.sqrt((full[p:p+fr]**2).mean()) for p in range(lo,hi,fr//2)]; cuts.append(lo+int(np.argmin(e))*(fr//2)+fr//2)
    cuts.append(len(full)); d={}; fade=int(0.008*sr2)
    for n,(key,_) in enumerate(lines):
        seg=full[cuts[n]:cuts[n+1]].copy(); idx=np.where(np.abs(seg)>0.004)[0]; seg=seg[max(0,idx[0]-int(0.02*sr2)):idx[-1]+int(0.05*sr2)]
        seg[:fade]*=np.linspace(0,1,fade); seg[-fade:]*=np.linspace(1,0,fade); sf.write(f"{ver}/{key}.wav",seg,sr2); d[key]=round(len(seg)/sr2,3)
    json.dump(d,open(f"{ver}/dur.json","w"),indent=1); nw=sum(len(t.split()) for _,t in lines)
    print(ver,vn,d,"spoken %.1fs, %.2f words/s"%(sum(d.values()),nw/sum(d.values())),flush=True)

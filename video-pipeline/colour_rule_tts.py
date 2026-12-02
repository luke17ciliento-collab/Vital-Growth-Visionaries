import json, subprocess, os
import soundfile as sf
from kokoro_onnx import Kokoro
k=Kokoro('kokoro/kokoro-v1.0.onnx','kokoro/voices-v1.0.bin')
V={"KA":("am_michael","en-us",1.04,"Your website only needs three colours."),"KB":("af_heart","en-us",1.04,"Your website has too many colours."),"KC":("bm_george","en-gb",1.08,"One colour decides where people click.")}
L={"p0a":"Charcoal and white. Clean, but nothing to click.","p0b":"Add ten percent orange. Now every button stands out.",
   "p1a":"Ice blue and navy. Looks calm.","p1b":"Add electric blue. Now your eye lands on call.",
   "p2a":"Linen and black. Looks finished.","p2b":"Add one green. Now the free estimate is the first thing you see.",
   "r1":"Sixty percent main colour.","r2":"Thirty percent second.","r3":"Ten percent loud, and only on what you want clicked.",
   "cta":"Comment demo, and I'll build you a free demo of your website."}
for ver,(vn,lang,sp,hook) in V.items():
    os.makedirs(ver,exist_ok=True); d={}
    for key,t in {"hook":hook,**L}.items():
        s,sr=k.create(t,voice=vn,speed=sp,lang=lang); raw=f"{ver}/{key}_raw.wav"; sf.write(raw,s,sr); out=f"{ver}/{key}.wav"
        subprocess.run(["ffmpeg","-v","error","-y","-i",raw,"-af","silenceremove=start_periods=1:start_threshold=-45dB,areverse,silenceremove=start_periods=1:start_threshold=-45dB,areverse","-ar","48000","-ac","1",out],check=True)
        d[key]=float(subprocess.check_output(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",out]))
    json.dump(d,open(f"{ver}/dur.json","w"),indent=1); print(ver,vn,{a:round(b,2) for a,b in d.items()},round(sum(d.values()),1))

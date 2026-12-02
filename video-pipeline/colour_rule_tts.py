import sys, json, wave, subprocess, os
from piper import PiperVoice
V={"A":("en_US-ryan-high","Your website only needs three colours."),"B":("en_US-hfc_female-medium","Your website has too many colours."),"C":("en_GB-alan-medium","One colour decides where people click.")}
L={"p0a":"Charcoal and white. Clean, but nothing to click.","p0b":"Add ten percent orange. Now every button stands out.",
   "p1a":"Ice blue and navy. Looks calm.","p1b":"Add electric blue. Now your eye lands on call.",
   "p2a":"Linen and black. Looks finished.","p2b":"Add one green. Now the free estimate is the first thing you see.",
   "r1":"Sixty percent main colour.","r2":"Thirty percent second.","r3":"Ten percent loud, and only on what you want clicked.",
   "cta":"Comment demo, and I'll build you a free demo of your website."}
for ver,(vn,hook) in V.items():
    voice=PiperVoice.load(f"voices/{vn}.onnx"); os.makedirs(ver,exist_ok=True); d={}
    for k,t in {"hook":hook,**L}.items():
        raw=f"{ver}/{k}_raw.wav"
        with wave.open(raw,"wb") as wf: voice.synthesize_wav(t,wf)
        out=f"{ver}/{k}.wav"
        subprocess.run(["ffmpeg","-v","error","-y","-i",raw,"-af","silenceremove=start_periods=1:start_threshold=-45dB,areverse,silenceremove=start_periods=1:start_threshold=-45dB,areverse","-ar","48000","-ac","1",out],check=True)
        d[k]=float(subprocess.check_output(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",out]))
    json.dump(d,open(f"{ver}/dur.json","w"),indent=1); print(ver,vn,{k:round(v,2) for k,v in d.items()},round(sum(d.values()),1))

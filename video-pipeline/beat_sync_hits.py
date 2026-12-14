# Re-time the original's cuts onto the song's audible hits (like the reference): each word plays at near its own speed, then sits until the next hit.
import numpy as np, json, math, subprocess, sys
H=[0.0]+json.load(open('hits.json'))
A=[0,.37,.8,1.17,1.6,2.23,2.6,3.0,3.43,3.83,4.23,4.6,4.97,5.47,10.03,10.4,10.77,11.3,11.73,12.2,12.6]
L=[A[i+1]-A[i] for i in range(len(A)-1)]
dp={0:(0.0,[0])}
for l in L:
    nd={}
    for j,(c,path) in dp.items():
        for k in range(j+1,len(H)):
            g=H[k]-H[j]
            if g<l/1.35: continue
            if l<2 and g>l+0.9: break
            if l>=2 and abs(g-l)>0.1: continue   # the phone scene plays at its own speed (no repeated frames)
            if l<2 and g<min(l,0.3): continue   # a shorter slot only trims the still tail of the word
            cc=c+((l-g)*3 if g<l else (g-l)*1.0) if l<2 else c+abs(g-l)*10
            if k not in nd or cc<nd[k][0]: nd[k]=(cc,path+[k])
    dp=nd
c,path=min(dp.values(),key=lambda v:v[0]); LEAD=2/30; T=[0.0]+[H[k]-LEAD for k in path[1:]]   # cut two frames before the hit so the word is landed when the sound hits, like the reference
settle=0.6; T_end=min(T[-1]+0.95, H[-1]+0.2)
print('cuts',[round(t,3) for t in T[1:]],'end',round(T_end,2))
segs=[(A[i],A[i+1],T[i],T[i+1]) for i in range(len(L))]
n=len(segs)+1; fc=f"[0:v]split={n}"+"".join(f"[v{i}]" for i in range(n))+";"
for i,(s0,s1,t0,t1) in enumerate(segs):
    l=s1-s0; g=t1-t0
    # always real speed: a longer slot holds the still word, a shorter one trims its still tail
    fc+=f"[v{i}]trim=start={s0:.4f}:end={s1:.4f},setpts=PTS-STARTPTS,tpad=stop_mode=clone:stop_duration={max(0,g-l)+0.1:.4f},trim=0:{g:.4f},setpts=PTS-STARTPTS[s{i}];"
i=len(segs); fc+=f"[v{i}]trim=start={A[-1]:.4f}:end={A[-1]+settle:.4f},setpts=PTS-STARTPTS,fps=30,tpad=stop_mode=clone:stop_duration=1,trim=0:{T_end-T[-1]:.4f},setpts=PTS-STARTPTS[s{i}];"
fc+="".join(f"[s{i}]" for i in range(n))+f"concat=n={n}:v=1:a=0,fps=30,trim=0:{T_end:.4f}[v];"
off=4.055
fc+=f"[1:a]atrim=start={off:.4f}:duration={T_end:.4f},asetpts=PTS-STARTPTS,afade=t=out:st={T_end-0.15:.4f}:d=0.15,aresample=48000[a]"
subprocess.run(["ffmpeg","-v","error","-y","-i","video.mp4","-i","src/rec.mp4","-filter_complex",fc,"-map","[v]","-map","[a]","-c:v","libx264","-preset","veryfast","-qp","0","-pix_fmt","yuv444p","-c:a","pcm_s16le","hits_master.mkv"],check=True)
json.dump({'cuts':T[1:],'end':T_end},open('plan_hits.json','w'))

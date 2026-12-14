"""Beat-sync: re-time a finished edit so every cut lands on the beat of a song.
Needs beat2.npy (beat period, phase), video.mp4 (the edit), src/rec.mp4 (the song). Cut list A = source cut times.
Each word is stretched or squeezed (0.75x to 1.3x) so its cut hits a beat; a small DP prefers whole beats over half-beats."""
import numpy as np, json, math, subprocess, sys
P,ph=np.load('beat2.npy'); Hh=P/2
A=[0,.37,.8,1.17,1.6,2.23,2.6,3.0,3.43,3.83,4.23,4.6,4.97,5.47,10.03,10.4,10.77,11.3,11.73,12.2,12.6]
L=[A[i+1]-A[i] for i in range(len(A)-1)]; dp={0:(0.0,[])}
for l in L:
    nd={}
    for pos,(c,path) in dp.items():
        for n in range(1,40):
            st=l/(n*Hh)
            if st<0.75 or st>1.3: continue
            q=pos+n; cc=c+abs(math.log(st))*4+(0.5 if q%2 else 0)
            if q not in nd or cc<nd[q][0]: nd[q]=(cc,path+[n])
    dp=nd
c,path=min(dp.values(),key=lambda v:v[0]); T=[0.0]
for n in path: T.append(T[-1]+n*Hh)
settle=0.6; T_end=T[-1]+math.ceil((settle+0.4)/P)*P
segs=[(A[i],A[i+1],T[i],T[i+1]) for i in range(len(L))]+[(A[-1],A[-1]+settle,T[-1],T[-1]+settle)]
k=math.ceil((4.0-ph)/P); off=ph+k*P + float(sys.argv[1] if len(sys.argv)>1 else 0)
print('song starts at',round(off,3),'length',round(T_end,3),'off-beat cuts',sum(1 for s in segs if abs((s[2]/Hh)%2-1)<1e-6))
n=len(segs); fc=f"[0:v]split={n}"+"".join(f"[v{i}]" for i in range(n))+";"
for i,(s0,s1,t0,t1) in enumerate(segs): fc+=f"[v{i}]trim=start={s0:.4f}:end={s1:.4f},setpts=(PTS-STARTPTS)*{(t1-t0)/(s1-s0):.5f}[s{i}];"
fc+="".join(f"[s{i}]" for i in range(n))+f"concat=n={n}:v=1:a=0,fps=30,tpad=stop_mode=clone:stop_duration={T_end-segs[-1][3]+0.2:.3f},trim=0:{T_end:.4f}[v];"
fc+=f"[1:a]atrim=start={off:.4f}:duration={T_end:.4f},asetpts=PTS-STARTPTS,afade=t=out:st={T_end-0.15:.4f}:d=0.15,aresample=48000[a]"
subprocess.run(["ffmpeg","-v","error","-y","-i","video.mp4","-i","src/rec.mp4","-filter_complex",fc,"-map","[v]","-map","[a]","-c:v","libx264","-preset","veryfast","-qp","0","-pix_fmt","yuv444p","-c:a","pcm_s16le","sync_master.mkv"],check=True)
json.dump({'cuts':[s[2] for s in segs[1:]],'P':float(P)},open('plan2.json','w'))

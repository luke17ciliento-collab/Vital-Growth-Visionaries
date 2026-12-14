# Re-time the original onto the song's hits. Each word is timed by the moment it becomes readable (its entrance animation
# plays before the hit), the footage always runs at real speed, and holds/trims happen only while the word sits still.
import numpy as np, json, subprocess, os
FPS=30; LEAD=1   # the word is readable one frame before the hit
H=json.load(open('hits.json')); d=np.load('src_diff.npy')
A=[0,.37,.8,1.17,1.6,2.23,2.6,3.0,3.43,3.83,4.23,4.6,4.97,5.47,10.03,10.4,10.77,11.3,11.73,12.2,12.6]
F=[int(round(a*FPS)) for a in A]+[int(round(13.2*FPS))]
seg=[]
for i in range(len(F)-1):
    a,b=F[i],F[i+1]
    if b-a>40: seg.append(dict(a=a,b=b,R=a,hs=None)); continue
    R=next((j for j in range(a,b-1) if d[j]<2.5 and d[j+1]<2.5), a)      # first readable frame
    still=[j for j in range(R,b-1) if d[j]<0.8]
    hf=max(still) if still else R                                         # last still frame: holds and trims happen here
    s0=min(still) if still else R
    seg.append(dict(a=a,b=b,R=R,hf=hf,s0=s0))
n=len(seg); e=[(s['R']-s['a'])/FPS for s in seg]; nat=[(s['b']-s['a'])/FPS for s in seg]
# DP: hit index for each word's readable moment (word 0 starts the video)
INF=1e9; dp={None:(0.0,[None])}
# words pinned to a hit (segment index -> hit time): LAWNS, patios, and, full, YARDS each take the next hit, the phone lands on 6.21
FORCE=json.loads(os.environ.get('FORCE','{}')); FORCE={int(k):v for k,v in FORCE.items()}
for i in range(1,n):
    nd={}
    for k,(c,path) in dp.items():
        O_prev = 0.0 if k is None else H[k]-LEAD/FPS-e[i-1]
        for k2 in ([0] if k is None else ([H.index(FORCE[i])] if i in FORCE else range(k+1, len(H)))):   # the second word lands on the first hit, like the reference's opening
            O = H[k2]-LEAD/FPS-e[i]; g=O-O_prev; x=g-nat[i-1]; s=seg[i-1]
            if seg[i-1]['hs'] if 'hs' in seg[i-1] else False: pass
            if 'hf' not in s:   # the phone scene: real speed, at most 2 frames off
                if abs(x)>2.5/FPS and not (os.environ.get('PHONEFREE') and x>0): continue   # PHONEFREE: the short cut ends after the tour, so the word after it may wait
                cc=c+abs(x)*20
            else:
                maxtrim=(s['hf']-s['s0'])/FPS
                if x< -maxtrim-1e-6: continue
                if x>1.0: break
                cc=c+(x if x>0 else -3*x)
            if k2 not in nd or cc<nd[k2][0]: nd[k2]=(cc,path+[k2])
    dp=nd
c,path=min(dp.values(),key=lambda v:v[0])
O=[0.0]+[H[k]-LEAD/FPS-e[i] for i,k in enumerate(path) if i>0]
# the phone scene keeps its own length exactly; the word after it absorbs the frame or two
for i in range(1,n):
    if 'hf' not in seg[i-1]: O[i]=O[i-1]+nat[i-1]
T_end=min(O[-1]+nat[-1]+0.35, H[-1]+0.2)
print('readable at',[round(O[i]+e[i],3) for i in range(n)],'end',round(T_end,2))
pieces=[]
for i,s in enumerate(seg):
    gf=int(round((O[i+1] if i+1<n else T_end)*FPS))-int(round(O[i]*FPS)); natf=s['b']-s['a']   # whole frames from absolute positions, so rounding never drifts
    if 'hf' not in s: pieces.append((s['a'],s['b'],0)); continue
    x=gf-natf
    if i==n-1: x=max(0,gf-natf)
    if x>=0: pieces += [(s['a'],s['hf']+1,x),(s['hf']+1,s['b'],0)]
    else: pieces += [(s['a'],s['hf']+1+x,0),(s['hf']+1,s['b'],0)]

# place every output frame by exact source index (the filter-graph holds were dropping frames)
idx=[]
for p0,p1,hold in pieces: idx+=list(range(p0,p1))+[p1-1]*hold
NF=int(round(T_end*FPS)); idx=(idx+[idx[-1]]*NF)[:NF]
W,Hh=1080,1920; FS=W*Hh*3//2
dec=subprocess.Popen(["ffmpeg","-v","error","-i","video.mp4","-f","rawvideo","-pix_fmt","yuv420p","-"],stdout=subprocess.PIPE)
wav="hits_song.wav"
subprocess.run(["ffmpeg","-v","error","-y","-ss","4.055","-i","src/rec.mp4","-t",f"{NF/FPS:.4f}","-vn","-af",f"afade=t=out:st={NF/FPS-0.15:.4f}:d=0.15","-ar","48000","-ac","2",wav],check=True)
enc=subprocess.Popen(["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","yuv420p","-s",f"{W}x{Hh}","-r","30","-i","-","-i",wav,"-map","0:v","-map","1:a","-c:v","libx264","-preset","veryfast","-qp","0","-pix_fmt","yuv444p","-c:a","pcm_s16le","-shortest","hits_master.mkv"],stdin=subprocess.PIPE)
cur=-1; buf=None
for k in idx:
    while cur<k:
        b=dec.stdout.read(FS)
        if len(b)<FS: break
        buf=b; cur+=1
    enc.stdin.write(buf)
enc.stdin.close(); enc.wait(); dec.kill()
json.dump({'readable':[O[i]+e[i] for i in range(n)],'end':NF/FPS,'idx':idx},open('plan_hits2.json','w'))

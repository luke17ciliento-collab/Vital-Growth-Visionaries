import numpy as np, subprocess, json, sys
f=sys.argv[1]; pl=json.load(open('plan2.json')); P=pl['P']
sr=22050; a=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f,'-ac','1','-ar',str(sr),'-f','f32le','-'],capture_output=True).stdout,np.float32)
hop=128;N=1024;w=np.hanning(N); fr=np.array([np.abs(np.fft.rfft(a[i:i+N]*w)) for i in range(0,len(a)-N,hop)]); fl=np.maximum(0,np.diff(np.log1p(fr*10),axis=0)).sum(1); t=np.arange(1,len(fl)+1)*hop/sr+N/2/sr
ph=max(((fl[np.minimum(np.searchsorted(t,np.arange(p,t[-1],P)),len(fl)-1)].sum(),p) for p in np.arange(0,P,0.002)))[1]
errs=[]
for c in pl['cuts']:
    k=round((c-ph)/(P/2)); errs.append((c-(ph+k*P/2))*1000)
print('cut timing vs beat (ms):',' '.join(f'{e:+.0f}' for e in errs)); print('mean',round(np.mean(errs)),'max abs',round(np.max(np.abs(errs))))

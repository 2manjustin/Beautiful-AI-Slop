# pitch.py files... -> middle pitch (Hz), change from first to last third, speech seconds. Normalised autocorrelation, numpy only.
import sys,os,numpy as np
def track(y,sr):
    N=int(.045*sr);lo,hi=int(sr/420),int(sr/75);out=[];top=np.sqrt(np.mean(y**2))
    for s in range(0,len(y)-N-hi,int(.01*sr)):
        a=y[s:s+N]
        if np.sqrt(np.mean(a**2))<.35*top: continue
        c=np.correlate(y[s:s+N+hi],a,'valid');e=np.convolve(y[s:s+N+hi]**2,np.ones(N),'valid')
        r=c/np.sqrt(e*e[0]+1e-12);r[:lo]=-1;m=r[lo:].max()
        if m<.6: continue
        k=lo+np.argmax(r[lo:]>=.92*m)          # first strong peak: avoids octave-down errors
        while k+1<len(r) and r[k+1]>r[k]: k+=1
        out.append(sr/k)
    return np.array(out)
if __name__=='__main__':
    import soundfile as sf
    for f in (120,180,250):
        t=np.arange(24000)/24000;h=track(sum(np.sin(2*np.pi*f*n*t)/n for n in range(1,8)),24000);print('test tone',f,'->',round(np.median(h)))
    for p in sys.argv[1:]:
        y,sr=sf.read(p);y=y if y.ndim==1 else y.mean(1);i=np.where(abs(y)>.02*abs(y).max())[0];h=track(y,sr);n=max(1,len(h)//3)
        name=os.path.basename(p)[:-4] if 'voices' not in p else 'LOCKED '+p.split('/')[-2]
        print('%-20s %4.0f Hz  change %+4.0f  %.2f s'%(name,np.median(h),np.median(h[-n:])-np.median(h[:n]),(i[-1]-i[0])/sr),flush=True)

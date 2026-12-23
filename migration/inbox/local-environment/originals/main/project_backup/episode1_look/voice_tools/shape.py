# shape.py out formant pitch eq_amount lines : the user's own clear take, throat size and pitch moved separately, tone matched to TEEN (limited), same timing
import sys,os,subprocess,numpy as np,librosa,soundfile as sf
from scipy.ndimage import gaussian_filter1d as G
from scipy.signal import firwin2,fftconvolve
o,k,p,q,ls=sys.argv[1:6];k,p,q=float(k),float(p),float(q);os.makedirs(o,exist_ok=True);sr=48000
def lt(y):
    S=np.abs(librosa.stft(y,n_fft=2048,hop_length=512))**2;e=S.sum(0);return 10*np.log10(S[:,e>np.percentile(e,40)].mean(1)+1e-9)
T=lt(librosa.load('ref/TEEN.wav',sr=sr)[0]);f=np.linspace(0,sr/2,1025)
for l in ls.split('+'):
    t=f'{o}/{l}_t.wav';subprocess.run(['ffmpeg','-v','error','-y','-i',f'flat/{l}.wav','-af',f'asetrate={int(sr*k)},aresample={sr},rubberband=tempo={1/k}:pitch={p/k}:formant=preserved:pitchq=quality',t],check=True)
    y=librosa.load(t,sr=sr)[0];os.remove(t);n=sf.info(f'flat/{l}.wav').frames;y=np.pad(y,(0,max(0,n-len(y))))[:n];d=G(T,25)-G(lt(y),25);b=(f>150)&(f<8000);d-=d[b].mean();d=np.clip(d*q,-6,6);d[f<120]=0;d[f>9000]=0
    if q: y=fftconvolve(y,firwin2(1025,f/(sr/2),10**(G(d,6)/20)),'same')
    r=np.sqrt((y**2).mean());y=y*.13/r;y=np.tanh(y/.95)*.95*min(1,.84/abs(y).max()) if abs(y).max()>.84 else y;sf.write(f'{o}/{l}.wav',y,sr)

# hyb.py srcdir convdir outdir lines : character voice for the voiced sounds, the user's own consonants (hiss, t, k, p) from the clear take
import sys,os,numpy as np,librosa,soundfile as sf
from scipy.ndimage import gaussian_filter1d
a,b,o,ks=sys.argv[1:5];os.makedirs(o,exist_ok=True);sr=24000;h=240
for k in ks.split('+'):
    s=librosa.load(f'{a}/{k}.wav',sr=sr)[0];c=librosa.load(f'{b}/{k}.wav',sr=sr)[0]
    es,ec=[librosa.feature.rms(y=y,frame_length=480,hop_length=48)[0] for y in(s,c)];n=min(len(es),len(ec));r=range(-30,31);q=max(r,key=lambda d:np.corrcoef(es[40:n-40],ec[40+d:n-40+d])[0,1]);c=np.roll(c,-q*48)[:len(s)];c=np.pad(c,(0,len(s)-len(c)))
    S=np.abs(librosa.stft(s,n_fft=480,hop_length=h))**2;f=librosa.fft_frequencies(sr=sr,n_fft=480);hi=S[f>2500].sum(0)/(S.sum(0)+1e-9);e=10*np.log10(S.sum(0)+1e-9);m=((hi>.35)&(e>e.max()-45)).astype(float);m=np.clip(gaussian_filter1d(np.maximum(m,np.roll(m,1)),.8),0,1)
    M=np.interp(np.arange(len(s)),np.arange(len(m))*h,m);g=np.sqrt((c**2).mean()/(s**2).mean());y=c*np.cos(M*np.pi/2)+s*g*np.sin(M*np.pi/2);y*=.89/max(.89,abs(y).max());sf.write(f'{o}/{k}.wav',y,sr);print(k,'shift %d ms'%(q*2),'own consonants %.0f%%'%(100*m.mean()))

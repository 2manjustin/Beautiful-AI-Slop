import subprocess, numpy as np, re, sys
CUT="C:/Users/justi/OneDrive/Desktop/AI slop for claude/samples/ep1_clips/episode1_cut_so_far.mp4"; MIX="../S7/ep1_full_mix.wav"
def rd(p): return np.frombuffer(subprocess.run(["ffmpeg","-v","error","-i",p,"-f","f32le","-ac","2","-ar","48000","-"],capture_output=True).stdout,np.float32).reshape(-1,2).astype(float)
def lu(p,a=0,d=99):
    t=subprocess.run(["ffmpeg","-nostats","-ss",str(a),"-t",str(d),"-i",p,"-af","ebur128=peak=true","-f","null","-"],capture_output=True,text=True).stderr; return float(re.findall(r"I:\s+(-?[\d.]+) LUFS",t)[-1]), float(re.findall(r"Peak:\s+(-?[\d.]+) dBFS",t)[-1])
a,b=rd(CUT),rd(MIX); print("samples",len(a),len(b)); n=min(len(a),len(b)); x,y=a[:n,0],b[:n,0]
N=1<<int(np.ceil(np.log2(2*n))); c=np.fft.irfft(np.fft.rfft(x,N)*np.conj(np.fft.rfft(y,N)),N); k=int(np.argmax(c)); k=k-N if k>N/2 else k; print("shift samples",k)
a=np.roll(a,-k,0)[:n]; b=b[:n]; d=a-b; db=lambda v:20*np.log10(max(1e-9,v)); r=lambda v:np.sqrt((v**2).mean())
print("whole: difference rms %.1f dBFS, biggest sample %.1f dBFS at %.3f s, mix rms %.1f dBFS"%(db(r(d)),db(abs(d).max()),abs(d).max(1).argmax()/48000,db(r(b))))
W=4800; L=[(abs(db(r(a[i:i+W]))-db(r(b[i:i+W]))),i/48000) for i in range(0,n-W,W) if r(b[i:i+W])>1e-3]; print("largest level difference in 0.1 s: %.3f dB at %.1f s"%max(L))
S=[0,5.917,15,21.5,32,39.417,49.917,58.208,63.708,68.708]
for i in range(9): print("clip",i+1,"cut",lu(CUT,S[i],S[i+1]-S[i]),"mix",lu(MIX,S[i],S[i+1]-S[i]))
print("all cut",lu(CUT),"mix",lu(MIX))

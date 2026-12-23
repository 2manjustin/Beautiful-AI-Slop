import re,wave,numpy as np,subprocess
def rd(f):
    w=wave.open(f);return np.frombuffer(w.readframes(w.getnframes()),np.int16)/32768,w.getframerate()
A,sr=rd('src2.wav');B,_=rd('src.wav');S=lambda x,a,b:x[int(a*sr):int(b*sr)].copy()
def xf(a,b,t=.012):
    n=int(t*sr);r=np.linspace(0,1,n);return np.concatenate([a[:-n],a[-n:]*np.sqrt(1-r)+b[:n]*np.sqrt(r),b[n:]])
src=open('cut6.py').read()
def rp(x,q): n=int(len(x)*q);return np.interp(np.linspace(0,len(x)-1,n),np.arange(len(x)),x)
m=S(B,8.815,8.88);gB=rp(S(B,13.63,13.885),1.12)*1.55
def j(*p):
    y=p[0]
    for q in p[1:]: y=xf(y,q,.010)
    return y
V={'d':(46.68,j(gB,S(B,8.815,9.03)*.55)),'e':(46.69,j(S(A,46.69,46.925)*1.45,m*1.3,S(A,46.995,47.19)*.95)),'f':(46.68,j(gB,m*1.3,S(A,46.995,47.19)*.9)),'g':(46.69,j(S(A,46.69,46.925)*1.45,m*1.1,rp(S(B,13.995,14.14),1.12)*1.5))}
for k,(cut,ma) in V.items():
    f=int(.05*sr);ma[-f:]*=np.linspace(1,0,f)**.7
    y=xf(S(A,42.70,cut),ma);y=np.concatenate([y,np.zeros(int(.03*sr)),S(A,48.22,54.92)])
    w=wave.open(f'g_{k}.wav','w');w.setnchannels(1);w.setsampwidth(2);w.setframerate(sr);w.writeframes((np.clip(y,-1,1)*32767).astype(np.int16).tobytes());w.close()
    s=src.replace("A,sr=rd('src2.wav')",f"A,sr=rd('g_{k}.wav')").replace("(42.70,47.22),(48.22,54.92)",f"(0,{len(y)/sr:.3f})").replace("ep1/","ep1g_%s_"%k)
    subprocess.run([__import__('sys').executable,'-c',s],check=True)
    subprocess.run(['ffmpeg','-v','error','-y','-i',f'ep1g_{k}_6_leo.wav','-af','adelay=300,apad=pad_dur=0.5','-ar','16000',f'kg_{k}.wav'])

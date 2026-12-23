import subprocess as sp, numpy as np, wave
SR=48000; V="sound/voices/"; C="user_mad/candidates/"; O="D:/AI slop for claude/samples/ep3_mad_voice/"
def ld(f): return np.frombuffer(sp.run(["ffmpeg","-v","error","-nostdin","-i",f,"-ac","1","-ar",str(SR),"-f","f32le","-"],capture_output=True).stdout,np.float32).copy()
db=lambda y:20*np.log10(np.sqrt(np.mean(y**2))+1e-9)
def act(y):
    h=SR//50; e=np.array([np.mean(y[i:i+h]**2) for i in range(0,len(y)-h,h)]); return 10*np.log10(np.mean(e[e>e.max()*.01])+1e-12)
W={k:ld(f) for k,f in dict(c1=V+"1_leo_t2.wav",c4=V+"4_leo_t5.wav",c6=V+"6_leo_t6.wav",m1=C+"1_own_w1s6_loud.wav",m4=C+"4_own_v3s5_loud.wav",m6=C+"6_own_v3s5_loud.wav").items()}
def q(k,t,r=.13):  # quietest 12 ms spot near t
    x=W[k]; h=int(.012*SR); s=range(max(0,int((t-r)*SR)),min(len(x)-h,int((t+r)*SR)),h//4)
    i=min(s,key=lambda i:np.sum(x[i:i+h]**2)); return i+h//2, db(x[i:i+h])
def seg(k,a,b):
    x=W[k]; i,d1=(0,-99) if a is None else q(k,a); j,d2=(len(x),-99) if b is None else q(k,b)
    y=x[i:j].copy(); y*=10**(((-23 if k[0]=="c" else -16.5)-act(y))/20)
    print(f"  {k} {i/SR:.2f}-{j/SR:.2f} s, cut levels {d1:.0f}/{d2:.0f} dB, voice {act(y):.1f}, peak {20*np.log10(abs(y).max()):.1f}"); return y
def join(p,x=.012):
    n=int(x*SR); o=p[0]
    for y in p[1:]:
        f=np.linspace(0,1,n); o=np.concatenate([o[:-n],o[-n:]*(1-f)+y[:n]*f,y[n:]])
    k=np.where(abs(o)>.006)[0]; return o[max(0,k[0]-1500):k[-1]+5000]
def save(name,ls):
    o=[]; t=0
    for l in ls: print(f" {name} line at {t:.1f} s, {len(l)/SR:.2f} s"); o+=[l,np.zeros(int(.8*SR),np.float32)]; t+=len(l)/SR+.8
    y=np.concatenate(o[:-1]); g=np.abs(y); lim=.84; y=np.where(g>.7,np.sign(y)*(.7+(lim-.7)*np.tanh((g-.7)/(lim-.7))),y); print(" softly limited samples %.3f %%"%(100*np.mean(g>.7)))
    w=wave.open("user_mad/"+name+".wav","wb"); w.setparams((1,2,SR,0,"NONE","")); w.writeframes((y*32767).astype("<i2").tobytes()); w.close()
    sp.run(["ffmpeg","-v","error","-nostdin","-y","-i","user_mad/"+name+".wav","-b:a","192k",O+name+".mp3"])
l1=join([seg("c1",None,2.60),seg("m1",2.68,None)]); l6=join([seg("c6",None,2.26),seg("m6",2.68,None)])
save("sample_1_big_moments",[l1,join([seg("c4",None,3.80),seg("m4",3.42,4.78),seg("c4",5.56,None)]),l6])
save("sample_2_every_other",[l1,join([seg("c4",None,1.05),seg("m4",1.03,2.36),seg("c4",2.56,3.80),seg("m4",3.42,4.78),seg("c4",5.56,None)]),l6])

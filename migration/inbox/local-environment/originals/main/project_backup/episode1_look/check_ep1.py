"""checks the delivered files, not the plan. part 1: track without voices. part 2: ducking with stand-in speech-like test voices"""
import sys, numpy as np, sound_kit as K, ep1
from sound_kit import SR, _n
C=ep1.cues(); r=K.mix(C,[],60.,"ep1_music_sfx.wav",stems=True); y=K.load("ep1_music_sfx.wav"); print("file",len(y)/SR,"s LUFS",r["lufs"],"dBTP",r["peak"],"master gain",round(r["gain"],1))
z=K.filt(y,("hp",250)).mean(1); worst=0
for c in C:
    n=c["sound"]; x=K.music(n[6:],**c["opts"]) if n.startswith("music:") else K.effect(n,**c["opts"])
    if n in K._BEDS: continue
    x=K.filt(x,("hp",250)).mean(1)[:_n(1.2)]; a=_n(c["t"]); w=_n(.1); s=np.pad(z,(w,w+len(x)))[a:a+2*w+len(x)]; m=1<<20
    k=np.fft.irfft(np.fft.rfft(s,m)*np.conj(np.fft.rfft(x,m)),m)[:2*w+1]; lag=(np.abs(k).argmax()-w)/SR; q=np.abs(k).max()/np.sqrt((x**2).sum()*(s**2).sum()); worst=max(worst,abs(lag))
    print(f"  {c['t']:6.2f}  {n:12s} found at {c['t']+lag:8.4f}  match {q:.2f}")
print("worst cue error ms",worst*1000,"(1 frame = 41.7)")
l=lambda a,b:K.lk(y[_n(a):_n(b)],.05).max()
for a,b,t in ((49.8,50.,"piano before scratch"),(50.75,51.95,"dead silence before thwap"),(53.7,53.98,"before slurp"),(13.3,13.5,"lofi end")): print(f"  {t}: {l(a,b):.0f} LUFS (50 ms max)")
mu=r["stems"]["music"]; print("music stem peak 13.5-19.5:",np.abs(mu[_n(13.5):_n(19.5)-1]).max()," 50-60:",np.abs(mu[_n(50):]).max())
print("mix sections, LUFS:",[(a,round(float(10*np.log10(np.mean(10**(K.lk(y[_n(a):_n(b)],.4)/10)))),1)) for a,b in ((0,5.5),(5.5,13),(13,19.5),(19.5,27.5),(27.5,34.5),(34.5,42.5),(42.5,50),(50,55.5),(55.5,60))])
print("clicks:",[float(t) for t in K.clicks(y)]); print("edges at cuts:",[float(np.abs(np.diff(y[_n(t)-300:_n(t)+20],axis=0)).max().round(4)) for t in (13.5,50.)])
# part 2
W={"1_leo":18,"2_leo":28,"3a_leo":7,"3b_mom":4,"4_leo":29,"5a_leo":7,"5b_leo":11,"6_leo":32,"7_leo":27,"9_leo":11}; V=[]
for i,t,e in ep1.VOICE:
    if i in("5b_leo",): V.append(dict(id=i,t=t,end=e,src="nope/5b_leo.wav")); continue
    d=min(W[i]/3.6,e-t-.1); n=_n(d); q=np.random.default_rng(len(V)); f=115+25*K.slow(q,n,3); s=K.saw(f); syl=np.clip(K.slow(q,n,8)+.55,0,1)
    x=sum(K.filt(s,("bp",F,5))*(.5+.5*K.slow(q,n,7)) for F in(500,1300,2500))*syl*.02*(1+len(V)%3); x=np.concatenate([np.zeros(_n(.4)),x])
    if i=="1_leo": K.save("_v.mp3",K.st(x),"libmp3lame"); x="_v.mp3"
    V.append(dict(id=i,t=t,end=e,src=x))
r=K.mix(C,V,60.,"_test_voices.wav",stems=True); print("WITH VOICES LUFS",r["lufs"],"dBTP",r["peak"],"missing",r["missing"],r["warnings"])
S=r["stems"]; bed=S["music"]+S["sfx"]+S["amb"]; a=K.lk(S["voice"],.4); b=K.lk(bed,.4); on=a>-26; print("voice above bed dB while talking: median",np.median((a-b)[on]).round(1),"5%",np.percentile((a-b)[on],5).round(1),"min",(a-b)[on].min().round(1))
j=np.flatnonzero(on); w=j[np.argsort((a-b)[on])[:400:40]]; print("worst at",[(round(i*.01,2),round(float(a[i]-b[i]),1),"voice",round(float(a[i])),"music/sfx/amb",[round(float(K.lk(S[k],.4)[i])) for k in("music","sfx","amb")]) for i in w])
print("voice during bleep:",np.abs(S["voice"][_n(26.21):_n(26.69)]).max()); print("all voices missing:",K.mix(C[:1],[dict(t=0,src=None)],5.,"_t.wav")["lufs"])

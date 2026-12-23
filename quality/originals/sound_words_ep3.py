"""check.py B1 [old] : measures a finished version against the present mix"""
import sys; v=sys.argv[1]; from kit import *; import json
P={"old":"D:/AI slop for claude/studio/build/ep03/audio/"}; A=P.get(v,f"{v}/audio/"); T=json.load(open(P["old"]+"timing.json",encoding="utf8")); x=rd(A+"mix.wav"); vo=rd(A+"voices.wav"); s=rd(A+"music_sfx.wav"); db=lambda y:round(float(10*np.log10(np.mean(y**2)+1e-9)),1)
def nm(t):
    t=t.lower().replace("’","'")
    for a,b in ((r"f\S*\[bleep\]\S*|fucking|f\*+(ing)?","xx"),(r"back ?space","backspace"),(r"deep[- ]fried","deepfried"),(r"cr[au]b[- ]*ran+[ -]?d?[ -]?go+n","crab rangoon"),(r"\b650\b|six hundred (and )?fifty","sixfifty"),(r"\b(8|eight) ?a\.? ?m\b\.?","eightam"),(r"\b375\b","threeseventyfive")): t=re.sub(a,b,t)
    return norm(t)
def band(y): Y=np.fft.rfft(y); f=np.fft.rfftfreq(len(y),1/SR); Y[(f<300)|(f>5000)]=0; return np.fft.irfft(Y,len(y))
bv,bs=band(vo),band(s); tot=0; allw=[]
for l in T["lines"]:
    a,b=int(max(0,l["start"]-.1)*SR),int(min(len(x)/SR,l["end"]+.12)*SR); h=hear(x[a:b])["text"].strip(); e=wer(nm(l["text"].replace("—"," ") if "BLEEP" not in l["text"] else l["text"]),nm(h)); tot+=e
    w=[(w_,round(db(bv[int(p*SR):int(q*SR)])-db(bs[int(p*SR):int(q*SR)]),1)) for w_,p,q in l["words"] if "BLEEP" not in w_]; allw+=[z[1] for z in w]; print(l["id"],"errors",e,"|",h,"| weakest",sorted(w,key=lambda z:z[1])[:3])
print("word errors",tot,"| voice over rest in the speech band: median",np.median(allw),"lowest",min(allw),"words under 5 dB:",sum(z<5 for z in allw))
E1=[db(s[i*SR:(i+1)*SR]) for i in range(int(len(s)/SR))]; print("music+effects per second",E1)
def flux(y):
    y=rs(y,16000); F=np.abs(np.lib.stride_tricks.sliding_window_view(y,512)[::160]@np.eye(512) if 0 else np.fft.rfft(np.lib.stride_tricks.sliding_window_view(y,512)[::160]*np.hanning(512))); L=np.log1p(100*F/F.max()); return np.maximum(0,np.diff(L,axis=0)).sum(1)
f=flux(s); on=[k for k in range(3,len(f)-3) if f[k]==f[k-3:k+4].max() and f[k]>np.median(f)+1.0*f.std()]; print("clear attacks per second",round(len(on)/(len(s)/SR),2))
print("quiet spots (music+effects under -45 dB) :",[round(i/20,2) for i in range(int(len(s)/SR*20)) if db(s[i*SR//20:(i+1)*SR//20])<-45])
if v!="old":
    S=json.load(open(f"{v}/score.json")); mu=rd(f"{v}/music.wav"); g=flux(mu)
    for q in S["sections"]:
        z=g[int(q["start"]*100):int(q["end"]*100)]; z=z-z.mean(); 
        if len(z)<200: continue
        ac=np.correlate(z,z,"full")[len(z)-1:]; k=np.arange(len(ac)); c=60*100/q["bpm"]; near=k[(k>c*.9)&(k<c*1.1)]; print("tempo",q["name"],"written",q["bpm"],"measured",round(6000/near[ac[near].argmax()],1),"strength",round(float(ac[near].max()/ac[0]),2))
    print("music level by section",[(q["name"],db(mu[int(q["start"]*SR):int(q["end"]*SR)])) for q in S["sections"]]); X=np.abs(np.fft.rfft(mu))**2; fr=np.fft.rfftfreq(len(mu),1/SR); print("share below 150 / 150-2000 / above 2000 Hz",[round(float(X[(fr>=a)&(fr<b)].sum()/X.sum()),2) for a,b in((0,150),(150,2000),(2000,24000))])
print("peak",round(float(np.abs(x).max()),3)); print("CHECKED",v)

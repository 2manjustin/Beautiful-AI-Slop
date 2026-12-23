"""checks voice intake, the bleep and the mix with humming test tones (no voices)"""
import json, sys, wave, numpy as np
import studio as ST, studio_plan as SP, studio_voices as VO, studio_post as PO
SR=44100; r=np.random.default_rng(1)
def tone(path, spans, T, noise=0.0):
    t=np.arange(int(T*SR))/SR; x=r.standard_normal(len(t))*noise
    for a,b in spans: k=(t>=a)&(t<b); x[k]+=.3*np.sign(np.sin(2*np.pi*140*t[k]))*(.6+.4*np.sin(2*np.pi*5*t[k]))
    with wave.open(path,"wb") as o: o.setnchannels(1); o.setsampwidth(2); o.setframerate(SR); o.writeframes((np.clip(x,-1,1)*32000).astype(np.int16).tobytes())
tone("t_sound/voices/1_leo.wav",[(1.0,2.8),(3.1,5.9)],7.5); tone("t_sound/voices/4_leo.wav",[(.7,2.3),(2.6,4.0),(4.3,8.2)],9.0,.004)
S=json.load(open("stories/booth_four.json",encoding="utf-8")); S["voices"]="C:/Users/justi/AppData/Local/Temp/claude/s/005653541762/scratchpad/swarm/look4/S5/t_sound/voices"; json.dump(S,open("t_sound/ep1_tones.json","w",encoding="utf-8"),ensure_ascii=False)
print("written")

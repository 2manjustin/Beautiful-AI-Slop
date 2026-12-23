"""the story's music and effects without voices, compared second by second with the mix the user approved"""
import json, os, numpy as np, wave, studio as ST, studio_plan as SP, studio_voices as VO, studio_post as PO
b=os.path.abspath("stories"); kh,kit=ST.kit_info(); S,_=SP.check(SP.load("stories/booth_four.json"),b,kit); P=SP.plan(S,{}); V=P["videos"][""]
os.makedirs("t_sound",exist_ok=True); print(PO.sound(S,P,V,b,os.path.abspath("t_sound/novoice.wav")))
def rd(f):
    w=wave.open(f); a=np.frombuffer(w.readframes(w.getnframes()),np.int16 if w.getsampwidth()==2 else np.uint8); 
    if w.getsampwidth()==3: a=a.reshape(-1,3).astype(np.int32); a=(a[:,0]|a[:,1]<<8|a[:,2]<<16); a=np.where(a>=1<<23,a-(1<<24),a)/256
    return a.reshape(-1,w.getnchannels()).mean(1)/32768,w.getframerate()
a,r=rd("t_sound/novoice.wav"); c,q=rd("../S7/ep1_music_sfx.wav"); print(len(a)/r,len(c)/q,r,q)
db=lambda x:20*np.log10(np.sqrt((x**2).mean())+1e-6)
print([round(db(a[i*r:(i+1)*r])-db(c[i*q:(i+1)*q]),1) for i in range(60)])

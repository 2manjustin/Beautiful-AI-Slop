import sys; sys.path[:0]=['skill/scripts']
import numpy as np, wave
from speech import Speech
B="C:/Users/justi/OneDrive/Desktop/AI slop for claude/story_research/voices/Booth Four/"
T={"1_leo":"Every kid has a dream school. Mine is Yale. Every kid has a study desk. Mine is Booth Four."}
for k,t in T.items():
    w=wave.open(B+k+".wav"); sr=w.getframerate(); n=w.getnframes(); ch=w.getnchannels(); x=np.frombuffer(w.readframes(n),np.int16 if w.getsampwidth()==2 else np.int32).reshape(-1,ch).mean(1).astype(float); x/=abs(x).max(); h=sr//50; e=np.array([np.sqrt((x[i:i+h]**2).mean()) for i in range(0,len(x)-h,h)]); q=e>.02
    print(k,'sr',sr,'len %.2f'%(n/sr)); runs=[];s=None
    for i,v in enumerate(np.r_[q,False]):
        if v and s is None: s=i
        if not v and s is not None: runs.append((s*.02,i*.02)); s=None
    S=Speech(.25,B+k+'.wav',t); print('w',S.w, 'start',S.start,'end',S.end)

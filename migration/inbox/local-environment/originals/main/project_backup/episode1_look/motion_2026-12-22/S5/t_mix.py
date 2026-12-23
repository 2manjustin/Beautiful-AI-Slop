import json, os, numpy as np, studio as ST, studio_plan as SP, studio_voices as VO, studio_post as PO
st="t_sound/ep1_tones.json"; base=os.path.abspath("t_sound"); kh,kit=ST.kit_info(); S,_=SP.check(SP.load(st),base,kit); VO.attach(S,base,"ep1_tones",base+"/out",SP.guess_len); P=SP.plan(S,{}); V=P["videos"][""]
print(PO.sound(S,P,V,base,base+"/mix.wav")); C=json.load(open(base+"/mix.cues.json")); print([ (v["no"],v["t0"],v["mute"]) for v in C["voices"]])

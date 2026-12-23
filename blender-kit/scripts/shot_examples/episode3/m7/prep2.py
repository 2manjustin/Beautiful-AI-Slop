import json
d = json.load(open("m7/cues3.json", encoding="utf-8")); T = "You told Yale you're a fried wonton? And why does my kitchen smell like skunk? Dishes. Now."
t = [(.10,.19),(.19,.49),(.49,.71),(.71,.99),(.99,1.05),(1.15,1.33),(1.33,2.07),(2.07,2.15),(2.15,2.39),(2.39,2.53),(2.53,2.69),(2.69,2.91),(2.91,3.23),(3.23,3.43),(3.43,3.79),(4.11,4.47),(4.59,4.90)]; W = T.split(); assert len(W) == len(t)
d["clips"]["mom"]["lines"] = [dict(who="MOM", vo=False, wav="D:/AI slop for claude/render_work/swarm/look4/E3_v3/sound/voices/7_mom_t1.wav", text=T, at=-.31, t0=.10, t1=4.90, words=[[w, a, b] for w, (a, b) in zip(W, t)])]; d["clips"]["mom"]["beats"]["shutdown"] = 4.15
json.dump(d, open("m7/cues3.json", "w", encoding="utf-8"), indent=1, ensure_ascii=False)

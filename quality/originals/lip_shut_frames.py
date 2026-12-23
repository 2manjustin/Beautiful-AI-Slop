import sys; sys.path.insert(0,"C:/Users/justi/AppData/Local/Temp/claude/s/005653541762/scratchpad/swarm/look4/S5/skill/scripts"); sys.dont_write_bytecode=True
from speech import Speech; import numpy as np
V="D:/AI slop for claude/VoiceStudio/out/ep2/"
for f,t in (("1b_mom_t1","Leo. When are you doing the dishes?"),("2b_mom_t1","Okay, okay. I don't bother you."),("3b_mom_t1","So you're not doing the dishes?"),("4_mom_t1","Am I annoying? Tell me. Be honest. Am I an annoying mom? I work twelve hours, I ask one tiny thing, when are you doing the dishes? and suddenly I'm the villain.")):
    s=Speech(0.,V+f+".wav",t); o=[round(s.at(i/24)[0]*s.at(i/24)[2],2) for i in range(int(s.end*24)+3)]
    print(f,"mouth %.2f-%.2f"%(s.start,s.end),"snr",round(s.snr),"max",max(o),"shut frames",sum(x<.05 for x in o),"of",len(o)); print("  "+"".join(" .:-=+*#%@"[min(9,int(x*10))] for x in o))

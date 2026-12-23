"""fast clarity of many takes of one line: mean log probability of the script words : clar.py GLOB"""
import sys, os, glob; F = [os.path.abspath(f).replace("\\", "/") for f in sorted(glob.glob(sys.argv[1]))]; H = "D:/AI slop for claude/render_work/swarm/look4/E3_v3"; os.chdir(H + "/scream_s4"); sys.path.insert(0, "."); from kit import *; from takes_src import src
SAY = {"1_leo": "Getting geeked to write my Yale essay just ruined my entire life.", "4_leo": "Twelve minutes. Six hundred fifty words. Zero backspace. Pure fucking Shakespeare. I literally told New Haven to build my statue.", "6_leo": "Why are there three paragraphs claiming I'm a Crab Rangoon deep-fried at 375 degrees?!"}
torch.set_num_threads(4)
for f in F: i = os.path.basename(f)[:5]; x = src(f); v = [q for _, q in track(x) if q]; print("C", os.path.basename(f)[:-4], round(clarity(x, SAY[i]), 2), "pitch", round(float(np.median(v))), flush=True)
print("RESULT")

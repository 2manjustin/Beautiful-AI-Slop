"""cmp_timing.py SHOT FOLDER : does the build use the beats and word times of the present timing.json? (exit 1 = no)"""
import json, sys
c, d = sys.argv[1:3]; b = json.load(open(d + "/built.json", encoding="utf-8")); t = json.load(open(__file__.replace("\\", "/").rsplit("/", 2)[0] + "/timing.json", encoding="utf-8")); n, a = t["clips"][c], b["timing"]
W = lambda x: [(l["id"], l.get("say_words") or l["words"]) for l in x["lines"]]; q = dict(frames=b["frames"] == n["frames"], beats=a["beats"] == n["beats"], words=W(a) == W(n))
print(c, b["code"], b["look"], b["warnings"], q); q["beats"] or print(" build", a["beats"], "\n now  ", n["beats"]); q["words"] or print(" build", W(a), "\n now  ", W(n))
import os, time
at = time.strftime("%H:%M:%S", time.localtime(os.path.getmtime(d + "/built.json"))); wet = c in "s1 s2 s3 s4a s4b s4c s5a s5c s6 s7a s7b s7c".split(); late = os.path.getmtime(d + "/built.json") >= time.mktime((2026, 12, 22, 18, 41, 0, 0, 0, -1))
print("built", at, "| wet sponge" if wet else "", "" if late or not wet else "| TOO OLD: PLAN.md asks for a build after 18:41 (softer coat)"); sys.exit(not (all(q.values()) and (late or not wet)))

"""mk_cues.py - first estimate of the times (from the script) -> ../cues.json. Run ONCE; afterwards edit cues.json: new lengths, beats, line and word times.
All times are seconds from the start of the clip. beats = moments the movements hang on, lines = who says what from when to when (vo = mouth closed), words = [word, from, to]."""
import json, re, os
def L(who, text, t0, t1, vo=False, **k):
    w = text.replace("—", " ").replace("...", " ").split(); syl = [max(1, len(re.findall(r"[aeiouy]+", q.lower().rstrip("e")))) + (.9 if q[-1] in ".?!" else .45 if q[-1] in ",;:" else 0) for q in w]; T = sum(syl); a = t0; W = []
    for q, s in zip(w, syl): b = a + (t1 - t0) * s / T; W.append([q.strip(".,?!'"), round(a, 3), round(b - ((t1 - t0) * (.7 if q[-1] in ".?!" else .3) / T if q[-1] in ".,?!" else 0), 3)]); a = b
    return dict(who=who, vo=vo, text=text, t0=t0, t1=t1, words=W, **k)
C = {
 "1": dict(length=5.5, beats=dict(mom_in=3.2), lines=[L("TEEN", "I am literally three sentences away from finishing my Yale essay.", .2, 3.1, True), L("MOM", "Leo. When are you doing the dishes?", 3.5, 5.2)]),
 "2": dict(length=4.7, beats=dict(look_up=.1, hand_up=.45), lines=[L("TEEN", "Mom, I'm applying to an Ivy League right now. Give me ten minutes, I swear.", .3, 4.5)]),
 "2b": dict(length=2.8, beats=dict(nod=.35, walk=1.6), lines=[L("MOM", "Okay, okay. I don't bother you.", .3, 1.9)]),
 "3a": dict(length=1.7, beats=dict(tick=.2, rush=.45, land=1.35), lines=[L("TEEN", "Forty-five seconds later.", .2, 1.5, True)]),
 "3": dict(length=5.3, beats=dict(type_end=1.2, pop=1.3), lines=[L("MOM", "So... you're not doing the dishes?", 1.5, 3.2), L("TEEN", "Mom, it hasn't even been a minute!", 3.5, 5.0)]),
 "4": dict(length=8.5, beats=dict(honest=1.5, villain=7.2), lines=[L("MOM", "Am I annoying? Tell me. Be honest. Am I an annoying mom? I work twelve hours, I ask one tiny thing—when are you doing the dishes?—and suddenly I'm the villain.", .2, 8.2)]),
 "5": dict(length=6.0, beats=dict(lips=2.0, down=4.9, give_up=4.2, bleep=4.7), lines=[L("TEEN", "Bro, Grandpa won't even make eye contact. I am so f-ing cooked.", .3, 5.5, True)]),
 "6": dict(length=8.0, beats=dict(cut1=2.7, cut2=5.4), lines=[L("TEEN", "You cannot out-argue a Chinese mom. You just accept your fate, speedrun forty plates at Mach 5, and pray Yale accepts 'dishwashing' as a varsity sport.", .3, 7.7, True)]),
 "7": dict(length=7.0, beats=dict(sit=1.3, wipe=.2, sigh=2.9, touch=3.9), lines=[L("TEEN", "Done. Spotless. Finally.", 1.0, 3.0), L("TEEN", "Three sentences left. We are so back.", 4.3, 6.7, True)]),
 "8": dict(length=5.5, beats=dict(peek=.05, stare=3.6, shutdown=4.7), lines=[L("MOM", "Okay, good. Now when are you gonna take out the trash?", .5, 3.4)]),
 "9": dict(length=5.0, beats=dict(blink=.5, hold=3.5), lines=[L("TEEN", "...I'm never getting into Yale.", 1.0, 3.3)])}
if __name__ == "__main__":
    p = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "cues.json"); assert not os.path.exists(p), "cues.json exists: edit it instead"
    json.dump(dict(_="Episode 2 timing, estimated from the script. Every movement is driven by this file: change lengths, beats, lines or words here and rebuild (motion/go.sh).", fps=24, clips=C), open(p, "w", encoding="utf-8"), indent=1, ensure_ascii=False); print("ok")

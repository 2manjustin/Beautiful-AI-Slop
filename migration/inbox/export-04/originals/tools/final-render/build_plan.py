"""build_plan.py - make splice plan.json from the final renders + one absolute-time overlay list.
usage: python build_plan.py [--allow-missing]   -> final/plan.json (+ final/seg18 merged frame dir)
"""
import json, math, os, shutil, sys

R = os.path.dirname(os.path.abspath(__file__))
SW = os.path.dirname(R)
SEGS = json.load(open(os.path.join(SW, "..", "ref2", "segments.json")))
VIDEO = os.path.join(SW, "..", "ref2", "sample.mp4")

# segment -> (episode, [shots])
SHOTMAP = {11: ("EP2", [1]), 12: ("EP2", [2]), 13: ("EP2", [3]), 14: ("EP2", [4]), 15: ("EP2", [5]), 16: ("EP2", [6]),
           17: ("EP2", [7]), 18: ("EP2", [8, 9]), 19: ("EP2", [10])}
SHOTMAP.update({21 + k: ("EP3", [1 + k]) for k in range(12)})
SHOTMAP.update({40: ("EP4", [1]), 41: ("EP4", [2]), 42: ("EP4", [3]), 43: ("EP4", [4])})
SHOTMAP.update({45: ("EP5", [1]), 46: ("EP5", [2]), 47: ("EP5", [3]), 49: ("EP5", [4]), 50: ("EP5", [5])})

B_EPS = {"EP3", "EP1"}
O = []  # absolute-time overlays


def sub(t0, t1, text):
    O.append({"type": "sub", "text": text, "T0": t0, "T1": t1})


def hud(t0, t1, title, s="", colour="cyan", pos="tr", progress=None, scale=1.4, width=None):
    O.append({"type": "hud", "title": title, "sub": s, "colour": colour, "pos": pos, "progress": progress,
              "scale": scale, "width": width, "T0": t0, "T1": t1})


def ramp(t0, t1, p0, p1, step=0.25, **kw):
    n = max(1, int(round((t1 - t0) / step)))
    for k in range(n):
        a = t0 + (t1 - t0) * k / n
        hud(a, t0 + (t1 - t0) * (k + 1) / n, progress=p0 + (p1 - p0) * (k + 0.5) / n, **kw)


def clock(sec):
    return f"00:{sec // 60:02d}:{sec % 60:02d}"


# ---------------- EP2 ----------------
sub(78.1, 80.9, "Carry the two... x equals six."); sub(83.6, 85.0, "Order up!")
hud(81.0, 85.5, "PRACTICE TEST 7/10", colour="cyan", pos="tl", progress=0.7)
sub(86.1, 88.0, "Pop quiz! Ubiquitous."); sub(88.1, 91.0, "Found everywhere! Like your opinions."); sub(91.1, 93.4, "Correct. Table nine!")
hud(89.0, 93.5, "COMBO x3", "VOCAB STREAK!", "gold", "tr", progress=0.6)
sub(96.1, 97.5, "Brain food. Eat."); sub(97.6, 99.5, "Thanks, Nai Nai.")
sub(102.6, 105.0, "Twenty percent tip. Go!"); sub(106.1, 107.5, "Nine seventy-two!"); sub(107.6, 110.5, "Correct. Now carry the plates.")
hud(108.0, 111.0, "MENTAL MATH", "COMBO x3", "gold", "tc")
for a, b, v in [(111.0, 112.0, 299), (112.0, 113.0, 298), (113.0, 114.75, 297), (114.75, 116.12, 295),
                (116.12, 117.0, 294), (117.0, 118.0, 293), (118.0, 119.0, 292)]:
    hud(a, b, "TIME REMAINING", clock(v), "orange", "tr")
sub(121.6, 123.2, "I did it!"); sub(123.6, 125.5, "Of course you did!")
hud(124.08, 127.5, "SAT CLEARED", "+20% QUEST PROGRESS", "gold", "tc")

# ---------------- EP3 ----------------
BOSS = dict(title="BOSS: THE PERSONAL ESSAY", colour="red", pos="tc", width=1310)
hud(136.0, 143.02, progress=1.0, **BOSS)
sub(137.6, 140.9, "Six hundred fifty words... about myself?")
hud(143.02, 151.02, "BOSS HP: 100%", colour="red", pos="tc", progress=1.0, width=1310)
sub(146.6, 149.9, "Leo. The floor is not a trash can.")
sub(151.6, 155.5, "My name is Leo. I was born at a very young age."); sub(156.0, 159.0, "I have read better soup labels.")
hud(156.0, 159.02, "ATTACK MISSED", "0 DAMAGE", "red", "tr")
sub(160.0, 164.9, "When we opened, we had four tables and one wok. And a lot of hope.")
hud(169.0, 171.0, "DAY ONE", "TABLES: 4 \u00b7 WOKS: 1 \u00b7 HOPE: MAX", "gold", "tl")
sub(171.0, 174.4, "Welcome! You are our very first customer!"); sub(174.6, 176.9, "Then I'll have everything.")
ramp(177.02, 179.56, 1.0, 0.72, **BOSS)
ramp(179.56, 181.36, 0.45, 0.15, **BOSS)
ramp(181.36, 182.36, 0.05, 0.0, **BOSS)
hud(182.36, 186.02, "BOSS DEFEATED", "+25% QUEST PROGRESS", "cyan", "tc")
sub(183.6, 186.0, "Four tables. One wok. Done!")

# ---------------- EP4 ----------------
sub(220.2, 221.3, "Why Yale?"); sub(223.7, 228.6, "Because I want to build something, like my family did.")
hud(226.6, 228.0, "CONFIDENCE +15", colour="cyan", pos=[1500, 204], scale=1.3)
sub(231.2, 234.0, "Question two. Why are you not eating?"); sub(234.2, 235.9, "Excellent question.")
hud(229.7, 233.9, "RANDOM ENCOUNTER", "INTERVIEWER #2: NAI NAI", "cyan", [1480, 220], scale=1.5)
sub(238.7, 241.3, "Three... two... one."); sub(242.7, 245.0, "That's my boy!")
ramp(242.6, 243.6, 0.23, 0.48, title="APPLICATION SUBMITTED", s="+25% QUEST PROGRESS", colour="cyan", pos=[960, 190], scale=1.75)
hud(243.6, 246.0, "APPLICATION SUBMITTED", "+25% QUEST PROGRESS", "cyan", [960, 190], progress=0.48, scale=1.75)

# ---------------- EP5 (manifest times were segment-relative) ----------------
s45, s46, s49, s50 = 252.82, 260.61, 284.77, 293.65
sub(s45 + 2.0, s45 + 4.9, "Leo. That table is already clean."); sub(s45 + 5.0, s45 + 7.3, "It could be cleaner.")
for k in range(8):
    hud(s45 + max(0, k - 0.5), s45 + min(7.79, k + 0.5), "DECISION IN", clock(600 - k), "cyan", [720, 175])
sub(s46 + 3.5, s46 + 5.4, "Nobody breathe.")
hud(s46 + 0.6, s46 + 8.0, "FINAL STAGE", "DECISION DAY", "cyan", "tc")
sub(s49 + 0.6, s49 + 3.9, "Four tables. One wok. And now, you."); sub(s49 + 4.4, s49 + 7.5, "I'm taking this photo with me.")
hud(s49 + 5.8, s49 + 8.88, "HIDDEN ACHIEVEMENT", "FOUR TABLES, ONE WOK", "gold", "tc")
hud(s50 + 2.6, s50 + 5.3, "MAIN QUEST COMPLETE", "GET INTO YALE - 100%", "cyan", [1460, 430], progress=1.0)
hud(s50 + 5.6, s50 + 9.0, "NEW QUEST UNLOCKED", "SURVIVE FRESHMAN YEAR", "orange", [1460, 600])
sub(s50 + 7.2, s50 + 9.0, "...Oh no.")


def main():
    allow_missing = "--allow-missing" in sys.argv
    replace, missing = {}, []
    for s in SEGS:
        i = s["i"]
        if i not in SHOTMAP:
            continue
        ep, shots = SHOTMAP[i]
        alt = os.path.join(SW, "final_B")   # a second session may render some shots there; use whichever has them finished
        base = alt if all(os.path.isfile(os.path.join(alt, ep, f"s{n:02d}.done")) for n in shots) else R
        dirs = [os.path.join(base, ep, "shots", f"s{n:02d}") for n in shots]
        if not all(os.path.isfile(os.path.join(base, ep, f"s{n:02d}.done")) for n in shots):
            missing.append(i)
            if not allow_missing:
                continue
            if not all(os.path.isdir(d) and os.listdir(d) for d in dirs):
                continue
        if len(dirs) == 1:
            clip = dirs[0]
        else:  # merge several shots into one numbered frame dir
            clip = os.path.join(R, f"seg{i}")
            shutil.rmtree(clip, ignore_errors=True); os.makedirs(clip)
            k = 1
            for d in dirs:
                for fn in sorted(f for f in os.listdir(d) if f.endswith(".png")):
                    shutil.copyfile(os.path.join(d, fn), os.path.join(clip, f"{k:04d}.png")); k += 1
        ovs = []
        for o in O:
            a, b = max(o["T0"], s["start"]), min(o["T1"], s["end"])
            if b - a > 0.02:
                q = {k: v for k, v in o.items() if k not in ("T0", "T1")}
                q["t0"], q["t1"] = round(a - s["start"], 3), round(b - s["start"], 3)
                ovs.append(q)
        replace[str(i)] = {"clip": clip, "fps": 24, "overlays": ovs}
    plan = {"video": os.path.abspath(VIDEO), "segments": SEGS, "replace": replace}
    json.dump(plan, open(os.path.join(R, "plan.json"), "w"), indent=1)
    print("replaced", len(replace), "segments; not finished:", missing)


if __name__ == "__main__":
    main()

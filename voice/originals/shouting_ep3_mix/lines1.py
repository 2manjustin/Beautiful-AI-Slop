"""the three lines of the coordinator's sample 1 as separate files (same cuts, same levels; cut_samples.py is only read)"""
import os, wave; os.chdir("D:/AI slop for claude/render_work/swarm/look4/E3_v3"); s = open("user_mad/cut_samples.py", encoding="utf8").read(); exec(s[:s.index("def save(")]); L1 = s[s.index("l1=join("):s.index('save("sample_1')]; exec(L1); l4 = eval(s[s.index("[l1,") + 4:s.index(",l6]")]); 
def place(segs, at):      # every piece starts at its place (seconds); silence between, so that the later words come when they did in the approved take
    o = np.zeros(int(9 * SR), np.float32); f = int(.012 * SR); e = 0
    for y, t in zip(segs, at):
        i = max(int(t * SR), e - f if e else 0); y = y.copy(); y[:f] *= np.linspace(0, 1, f); y[-f:] *= np.linspace(1, 0, f); o[i:i + len(y)] += y; e = i + len(y)
    k = np.where(abs(o[:e]) > .006)[0]; return o[max(0, k[0] - 1500):min(e, k[-1] + 5000)]
def on(y): h = 480; r = np.sqrt((y[:len(y) // h * h].reshape(-1, h) ** 2).mean(1)); return np.where(r > .08 * r.max())[0][0] / 100      # first sound of a piece
OLD = dict(Six=17.65, Zero=19.10, Pure=20.70, I=22.20); S0 = 16.81      # film times; Pure so that the bleep falls on Grandpa's flinch (20.89)
p1 = [seg("c4", None, 3.80), seg("m4", 3.42, 4.78), seg("c4", 5.56, None)]; b = on(p1[0]); l4 = place(p1, [0, b + OLD["Pure"] - S0 - on(p1[1]), b + OLD["I"] - S0 - on(p1[2])])
p2 = [seg("c4", None, 1.05), seg("m4", 1.03, 2.36), seg("c4", 2.56, 3.80), seg("m4", 3.42, 4.78), seg("c4", 5.56, None)]; b = on(p2[0]); l4b = place(p2, [0] + [b + OLD[k] - S0 - on(p) for k, p in zip(("Six", "Zero", "Pure", "I"), p2[1:])])
os.makedirs("mad_mix/s1", exist_ok=True)
for n, y in (("1", l1), ("4", l4), ("4b", l4b), ("6", l6)):
    y = y * .6; print(n, round(len(y) / SR, 2), "peak", abs(y).max()); w = wave.open(f"mad_mix/s1/{n[0]}_leo_{'s2' if n[1:] else 's1'}.wav", "wb"); w.setparams((1, 3, SR, 0, "NONE", "")); w.writeframes((np.clip(y, -1, 1) * 8388607).astype("<i4").view(np.uint8).reshape(-1, 4)[:, :3].tobytes()); w.close()

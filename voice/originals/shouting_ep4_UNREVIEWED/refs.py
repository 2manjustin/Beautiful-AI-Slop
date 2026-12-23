import sys; sys.path.insert(0, "D:/AI slop for claude/render_work/swarm/look4/E3_v3/scream"); from hybkit import *
H = "D:/AI slop for claude/render_work/swarm/look4/E4_v3/leo_voice/"; v = S + "mad_mix/v4/"
def trim(x): e = np.sqrt((x[:len(x) // 480 * 480].reshape(-1, 480) ** 2).mean(1)); q = np.where(e > .012 * np.percentile(e, 98))[0]; return x[max(0, q[0] * 480 - 2400):q[-1] * 480 + 5760]
a, b = trim(rd(v + "4_leo_v4.wav")), trim(rd(v + "1_leo_v4.wav")); s = rd(S4); sc = cut(s, 3.45, 4.90)
g = .85 / max(np.abs(a).max(), np.abs(b).max()); wr(H + "sw4.wav", a * g); wr(H + "sw41.wav", join([b, a]) * g); wr(H + "yell.wav", join([sc, sc]) * (.85 / np.abs(sc).max())); print(len(a) / SR, len(b) / SR)

"""snd.py CLIP LEN VOICE_AT OUT.wav [voice.wav] : approved music and effects (S7/ep1.py cues, gains untouched) of one clip + the voice as separate input"""
import sys; sys.dont_write_bytecode = True; sys.path.insert(0, "../S7")
import sound_kit as K, ep1 as E
ST = {"1": (0, 5.5), "2": (5.5, 13), "3": (13, 19.5), "7": (42.5, 50), "9": (55.5, 60)}
c, n, va, out = sys.argv[1], float(sys.argv[2]), float(sys.argv[3]), sys.argv[4]; a, b = ST[c]; Q = []
for q in E.cues():
    if a <= q["t"] < b and not (c != "1" and q["t"] < a): q = dict(q); q["t"] -= a; [q.__setitem__(k, q[k] - a) for k in ("cut", "end") if k in q]; Q.append(q)
r = K.mix(Q, [dict(id=c, t=va, end=n, src=sys.argv[5])] if len(sys.argv) > 5 else [], n, out); print({k: v for k, v in r.items() if k != "audio"})

"""cap.py CLIP DIR TRACK STILLFRAME : coordinator's ruling: the two face brightness checks are measured against the approved still's own value + .02, on every frame"""
import sys, os, json, glob; sys.path.insert(0, os.path.abspath('.')); import finish_kit as FK
if __name__ == "__main__":
    c, d, t, sf = sys.argv[1:5]; T = json.load(open(t))["faces"]; F = sorted(glob.glob(d + "/*.png")); out = {}
    for n, b in T.items():
        g = lambda f: b.get(str(f)) or next(iter(b.values())); s = FK._face(FK.stats(f"../approved_stills/{c}.png")[1], g(int(sf)))
        if not s: print(n, "no face in the still's box"); continue
        r = {int(os.path.basename(p)[:-4]): FK._face(FK.stats(p)[1], g(int(os.path.basename(p)[:-4]))) for p in F}; r = {k: v for k, v in r.items() if v}
        for nm, i, base in (("skin red>245", 2, .32), ("median", 0, .79)):
            lim = max(base, s[i] + .02); k = max(r, key=lambda q: r[q][i]); bad = [q for q in r if r[q][i] > lim]; print(f"CAP {c} {n} {nm}: still {s[i]:.3f} limit {lim:.3f} worst {r[k][i]:.3f} (f{k}) over {len(bad)} frames {bad[:3]}..{bad[-2:]}")

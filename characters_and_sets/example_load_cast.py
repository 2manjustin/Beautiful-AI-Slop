"""example_load_cast.py - builds the five family members on the CPU and checks them. Nothing is rendered.
    python example_load_cast.py            Exit code 0 = everything is fine"""
import sys
import load_kit as L

before = L.repo_files(); L.begin(); bad = []
NAMES = {"leo": "TEEN", "mom": "MOM", "grandpa": "GRANDPA", "nainai": "GRANDMA", "mei": "GIRL"}
print(f"{'name':9}{'code':9}{'height':>7}{'feet z':>8}{'arm':>6}{'meshes':>8}{'faces':>7}  hands")
for i, (who, code) in enumerate(NAMES.items()):
    f = L.make(who); f.root.location.x = i * 3.0                    # x = to the right in the picture, figures look to -y
    lo, hi = L.bounds(f.root); n = sum(L.shown(o) for o in f.root.children_recursive)
    print(f"{who:9}{f.cid:9}{hi[2] - lo[2]:7.2f}{lo[2]:8.3f}{f.L1 + f.L2:6.2f}{n:8}{len(f.faces):7}  {' '.join(f.hands['R'])}")
    if f.cid != code: bad.append(f"{who} is {f.cid}, not {code}")
    if abs(lo[2]) > .02: bad.append(f"{who}: feet are not on the floor ({lo[2]:.3f})")
    if len(f.faces) != 30: bad.append(f"{who}: {len(f.faces)} printed faces instead of 30")
    for e in L.FB.EXPRS:
        f.show_face(e)
        if not any(L.shown(o) for o in f.faces[(e, False)]): bad.append(f"{who}: face {e} does not show")
    f.show_face("smile")
bad += [f"picture missing: {p}" for p in L.lost_pictures()]
if L.repo_files() != before: bad.append("a file inside blender-kit changed")
print("CHECK", "OK" if not bad else "FAILED\n  " + "\n  ".join(bad)); sys.exit(bool(bad))

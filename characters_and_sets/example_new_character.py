"""example_new_character.py - invents a person, dresses Leo in other clothes, gives the new person a cup and a mood.
CPU only, nothing is rendered.     python example_new_character.py [file.blend]      (with a file name the scene is saved there)"""
import os, sys
import load_kit as L

before = L.repo_files(); L.begin(); bad = []
AUNT = dict(age="adult", body="slim", build=.95, height=1.03, skin="tan", hair="bob", hair_color="auburn", lashes=True, lips="#A8443E",
            glasses="square", outfit="cardigan", color="#33557F", under="#F1E6CF", bottom_color="#4A3A33", shoes="#5A2F2A")
aunt = L.CK.custom(AUNT, "AUNT", exprs=["smile", "blink", "flat", "worried"])      # exprs: only the faces you need = faster
leo = L.make("leo", dict(outfit="hoodie", color="#5E4B9A"), "LEO_HOODIE")          # same face, hair and skin, other clothes
aunt.root.location.x = 3.0

L.A.pose(aunt, "stand"); cup = L.K.get("cup", id="CUP")
L.A.hold(aunt, cup, "R", "chest"); r = L.A.check(aunt, [cup])["R"]; print("hand and cup:", r)
aunt.show("proud", viseme="AH"); leo.show("frantic")                              # mood + mouth shape

for f in (aunt, leo):
    lo, hi = L.bounds(f.root); print(f"{f.name:11} height {hi[2] - lo[2]:.2f}  feet z {lo[2]:.3f}  face id {f.cid}")
    if abs(lo[2]) > .02: bad.append(f"{f.name}: feet are not on the floor")
    if not any(L.shown(o) for o in f.faces[("shown", False)]): bad.append(f"{f.name}: the mood face does not show")
if leo.cid != "TEEN": bad.append("Leo lost his own face")
if r["gap"] > .03 or r["in_prop"] > .05: bad.append(f"hand does not meet the cup: {r}")
try: L.CK.custom(dict(hair="mohawk")); bad.append("a wrong option was accepted")
except ValueError as e: print("wrong options are refused:", str(e)[:60])
bad += [f"picture missing: {p}" for p in L.lost_pictures()]
if L.repo_files() != before: bad.append("a file inside blender-kit changed")
if len(sys.argv) > 1: L.bpy.ops.file.pack_all(); L.bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(sys.argv[1])); print("saved", sys.argv[1])
print("CHECK", "OK" if not bad else "FAILED\n  " + "\n  ".join(bad)); sys.exit(bool(bad))

"""run3.py SHOT : builds one shot of Episode 2 V3 -> ../<SHOT>/<base>/pack.  E2_v2's ep2.py and ep2_motion.py are used as libraries (never edited); shots are in shots3.py: SHOT -> (base, timing entry, function).
Shots with their own staging (stage3.py) get it put into a copy of ep2.py in memory. Look: E2_v3/look.py as soon as look.json is there, else the old "beauty"."""
import sys, os, json, types; sys.dont_write_bytecode = True; HB = os.path.dirname(os.path.abspath(__file__)).replace("\\", "/"); R = "D:/AI slop for claude/render_work/swarm/look4"; V3 = R + "/E2_v3"; new = os.path.exists(V3 + "/look.json")
if not new: os.environ.setdefault("LOOK", "beauty")
os.environ["CUES"] = V3 + "/timing.json"; sys.path[:0] = [HB, *([V3] if new else []), R + "/E2_v2/motion"]
import ep2_motion as Z, look
if V3 not in sys.path: sys.path.append(V3)
def go(shot):
    import shots3; base, clip, fn, *pre = shots3.S[shot]; Z.CU["clips"] = {base: clip}; Z.H = V3; Z.WK = shot; Z.K.OUT = HB + "/tex"; os.makedirs(Z.K.OUT, exist_ok=True); sys.path.append(R + "/E2_v2/motion")
    if base == shot:      # own staging
        src = open(R + "/E2_v2/ep2.py", encoding="utf-8").read(); k = "    bpy.ops.file.pack_all()"; assert src.count(k) == 1; m = types.ModuleType("ep3"); m.__file__ = R + "/E2_v2/ep2.py"; exec(compile(src.replace(k, open(HB + "/stage3.py", encoding="utf-8").read() + "\n" + k), "ep2+stage3", "exec"), m.__dict__); Z.ep2 = m; Z.warp = lambda *a: None; f0 = look.finish
        def fin(sc, s): f0(sc, s); [(setattr(o, "hide_render", True), setattr(o, "hide_viewport", True)) for o in Z.bpy.data.objects if o.name.startswith(("tea_", "steam_tea"))]      # the cup stands where sponge and timer go
        look.finish = fin
    Z.__dict__["clip" + base] = fn; [p() for p in pre]; print("LOOKFILE", look.__file__); Z.main(base); json.dump(dict(shot=shot, base=base), open(f"{Z.H}/{shot}/base.json", "w"))
if __name__ == "__main__" and 0: go(sys.argv[1])

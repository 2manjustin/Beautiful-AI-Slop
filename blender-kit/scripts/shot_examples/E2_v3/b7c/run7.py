"""run7.py SHOT : builds s7b or s8 -> ../<SHOT>/7/pack. ep2_motion.py of E2_v2 is a library here, never edited."""
import sys, os, json; sys.dont_write_bytecode = True; HB = os.path.dirname(os.path.abspath(__file__)).replace("\\", "/"); R = "D:/AI slop for claude/render_work/swarm/look4"; V3 = os.path.exists(R + "/E2_v3/beauty_v3.py"); os.environ["LOOK"] = "beauty_v3" if V3 else "beauty"; sys.path[:0] = [HB, R + "/E2_v2/motion"]
if V3: import importlib.util as U; q = U.spec_from_file_location("look", R + "/E2_v3/look.py"); m = U.module_from_spec(q); q.loader.exec_module(m); sys.modules["look"] = m
import ep2_motion as Z, bpy
def no_tea():
    """the cup of the look is in the way of timer and sponge: out, with its steam"""
    import look; f0 = look.finish
    def fin(sc, w): f0(sc, w); q = [o for o in sc.objects if "tea" in o.name.lower().split("_")]; print("SOUNDS tea removed:", [o.name for o in q][:8], "| steam left:", [o.name for o in sc.objects if "steam" in o.name.lower() and o not in q][:6]); [setattr(o, k, True) for o in q for k in ("hide_render", "hide_viewport")]
    look.finish = fin
def go(shot):
    import shots7; base, fn, pre = shots7.S[shot]; Z.CU = json.load(open(R + "/E2_v3/timing.json", encoding="utf-8")); c = Z.CU["clips"][shot.split("_")[0]]; c.update(dict(s7b_c=dict(frames=30, length=1.25)).get(shot, {})); Z.CU["clips"] = {base: c}; Z.OLD[base] = dict(lines=[]); Z.H = R + "/E2_v3"; Z.WK = shot; Z.K.OUT = HB + "/tex"; sys.path.append(R + "/E2_v2/motion")
    pre(); no_tea(); import look, tuck2; f1 = look.finish; look.finish = lambda sc, w: (f1(sc, w), tuck2.bend(Z.FIG['TEEN'], dict(s7b_c=range(13, 26), s8_c=range(52, 67))[shot])); Z.__dict__["clip" + base] = fn; Z.main(base); json.dump(dict(shot=shot, base=base), open(f"{Z.H}/{shot}/base.json", "w"))
if __name__ == "__main__": go(sys.argv[1])

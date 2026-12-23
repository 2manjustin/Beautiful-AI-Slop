"""check.py : measures every frame of clip9.blend (true meshes): contacts, cuts, jumps, sliding; writes face/hand pixels for the skin test"""
import bpy, sys, os, json, math; import numpy as np
sys.dont_write_bytecode = True; H = os.path.dirname(os.path.abspath(__file__)).replace("\\", "/"); sys.path.insert(0, H); HQ = H
from ep4 import *
H = HQ; bpy.ops.wm.open_mainfile(filepath=H + "/work/clip9.blend"); sc = bpy.context.scene; O = bpy.data.objects; I = json.load(open(H + "/work/info.json")); T = O["table_hero"] if "table_hero" in O else None
vis = lambda pre, bad=("flat", "slab", "mitt", "cup", "arch", "point"): [o for o in O if o.type == "MESH" and not o.hide_render and o.name.startswith(pre)]
hand = lambda who, s: [o for o in O if o.type == "MESH" and not o.hide_render and o.name.startswith(who) and o.name.split("_")[1] in ("slab" + s, "flat" + s, "mitt" + s, "cup" + s, "arch" + s)]
R = {k: [] for k in "cup leoHand_book leoHand_table gpHand_cup gpHand_table cup_leo cup_book cup_table steam gp_table gp_leo leoHand_body cup2_gp cup2_other handL_cup2 handL_body cuffR_hand".split()}; Z = {}; J = {}
def dep(a, b):
    if not a or not b: return 0.
    P = np.concatenate([PL._surface(o, .12) for o in a]); s = A.Solid(b); P = P[((P > s.lo - .02) & (P < s.hi + .02)).all(1)]; return round(max([0.] + [s.depth(P[i:i + 500])[0] for i in range(0, len(P), 500)]), 3)
TT = [o for o in O if o.name.startswith("table_hero_top")]; tz = max((o.matrix_world @ Vector(c)).z for o in TT for c in o.bound_box); CUP = [o for o in O if o.type == "MESH" and o.name.startswith("CUP9_c_b")]; BK = [o for o in O if o.type == "MESH" and o.name.startswith("PHYS_")]
gap = lambda a, b: round(float(A.Solid(b).gap(np.concatenate([A._co(o)[0] for o in a]))), 3)
G = {"palm-cup": [], "fingertip-cup": [], "gp hand-table z": [], "book hand-book": []}; J["cup"] = []; pos = {}
far = I["far"]; sd = I["side"]
from bpy_extras.object_utils import world_to_camera_view as wv
SK_ = {}
# check.py FROM TO STEP [move] : frames FROM, FROM+STEP ...; continues where an earlier run stopped, saves after every frame, stops itself after 370 s; move = only the positions, every frame
import pickle, time; T0 = time.time(); P0, P1, ST = int(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3]); MV = len(sys.argv) > 4; OUTP = f"{H}/work/chk_{'move' if MV else P0}.pkl"; DONE = []
if os.path.exists(OUTP): R, G, Z, pos, SK_, DONE = pickle.load(open(OUTP, "rb")); J = {}; pos.setdefault("CUP", [])
for f in range(P0, P1 + 1, ST):
    if f in DONE: continue
    if time.time() - T0 > 370: print("STOPPED before", f, flush=True); sys.exit(3)
    sc.frame_set(f); bpy.context.view_layer.update(); LHs = {s: hand("TEEN", s) for s in "RL"}; gR = hand("GRANDPA", "R"); gL = [o for o in O if o.type == "MESH" and not o.hide_render and "grasp" in o.name and o.name.startswith("GRANDPA")]; C2 = [o for o in O if o.type == "MESH" and o.name.startswith("CUP9B")]; gB = [o for o in O if o.type == "MESH" and not o.hide_render and o.name.startswith("GRANDPA_") and any(k in o.name for k in ("torso_m", "headm", "moust", "hair", "bow"))]; LL_ = LHs["R"] + LHs["L"]; leo = [o for o in vis("TEEN_") if o not in LL_]; gp = [o for o in vis("GRANDPA_") if o not in gR and 'grasp' not in o.name]
    if not MV:
        for k, v in dict(leoHand_book=(LL_, BK), leoHand_table=(LL_, TT), gpHand_cup=(gR, CUP), gpHand_table=(gR, TT), cup_leo=(CUP, LL_ + leo), cup2_gp=(C2, gB), cup2_other=(C2, TT + CUP + LL_ + leo + gR + [O["GRANDPA_armmR"]]), handL_cup2=(gL, C2), handL_body=(gL, gB + gR + TT), cup_book=(CUP, BK), cup_table=(CUP, TT), gp_table=(gp, TT), gp_leo=(gp + gR, leo + LL_), leoHand_body=(LL_, [o for o in leo if "torso_m" in o.name or "headm" in o.name])).items(): R[k].append(dep(*v) )
        st = vis("ST9"); R["steam"].append(max(dep(st, gR), dep(st, leo + LL_), dep(st, gp))); G["palm-cup"].append(gap(gR, CUP)); G["fingertip-cup"].append(gap(LHs[far], CUP)); G["gp hand-table z"].append(round(float(min(A._co(o)[0][:, 2].min() for o in gR)) - tz, 3)); G["book hand-book"].append(gap(LHs[sd], BK))
    for n in ("TEEN", "GRANDPA"):
        for tag in ("headm", "torso_m", "armmR", "armmL", "cfR", "cfL"):
            o = O.get(f"{n}_{tag}")
            if o: pos.setdefault(f"{n}_{tag}", []).append(np.array([o.matrix_world @ Vector(c) for c in o.bound_box]))
    pos.setdefault("CUP", []).append(np.array([CUP[0].matrix_world @ Vector(c) for c in CUP[0].bound_box])); [pos.setdefault("LeoHand" + s, []).append(np.concatenate([[LHs[s][0].matrix_world @ Vector(c)] for c in LHs[s][0].bound_box])) for s in "RL"]; pos.setdefault("GpHand", []).append(np.array([gR[0].matrix_world @ Vector(c) for c in gR[0].bound_box]))
    for n in ("TEEN", "GRANDPA"):
        fo = [o for o in O if o.type == "MESH" and not o.hide_render and o.name.startswith(n + "_shown")]; Z.setdefault(n, []).append(len(fo)); o = fo[0]; c_ = sc.camera.matrix_world.translation; N3 = o.matrix_world.to_3x3(); SK_.setdefault(n, {})[f] = [(round(q.x, 4), round(1 - q.y, 4)) for v in o.data.vertices for w in [o.matrix_world @ v.co] if (N3 @ v.normal).normalized().dot((c_ - w).normalized()) > .3 for q in [wv(sc, sc.camera, w)] if 0 < q.x < 1]
    DONE.append(f); pickle.dump((R, G, Z, pos, SK_, DONE), open(OUTP + ".tmp", "wb")); os.replace(OUTP + ".tmp", OUTP)
print("PARTOK", P0, len(DONE), "frames", round(time.time() - T0), "s", flush=True)

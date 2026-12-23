import sys,os; sys.path[:0]=[os.getcwd()]
"""clip1_final.py OUT.blend : Episode 1, clip 1 in motion.  Room V2, light only through set_kit.light, camera and staging = S1/ep.py clip 1 (word for word), acting = ep1_moves.clip1"""
import sys, math
import clip_f1 as F
import bpy
from mathutils import Vector
import set_kit as SK, props_kit as K, act_kit as A, move_kit as M, shots as S_, ep1_moves as EP, teafx as X
out = sys.argv[1]; N = 132; V = lambda *a: Vector(a); cam, tgt = F.stage((1080, 1920)); sc = bpy.context.scene; sc.cycles.transparent_max_bounces = 8
S = SK.restaurant(mood="day", focus="booth4_leo"); MK, TB = S["marks"], S["tables"]; z = TB["hero"]["z"]; TAB = TB["hero"]["obj"]; ld = TB["hero"].get("laid"); [setattr(q, "hide_render", True) for q in ([ld, *ld.children_recursive] if ld else [])]
leo = S_.FE.Figure("TEEN", cid="TEEN"); m = dict(MK["booth4_leo"]); m["rot"] -= 16; m["pos"] = (m["pos"][0] + .12, m["pos"][1] - .10, m["pos"][2]); A.place(leo, m, table=TAB); A.upd()
nb = K.get("notebook", ink=.34); nb.scale = (.86,) * 3; pc = K.get("pen", kind="pencil"); pc.scale *= 1.35; M.study(leo, lambda: A.pose(leo, "write", prop=pc, page=nb, table=TAB, hunch=10), [pc]); tb = K.get("textbook", loc=(1.22, .05, z + .003), rot=168); tb.scale = (.8,) * 3; K.get("cup", loc=(-.98, -.10, z + .003), s=.8); A.upd()
for q in leo.legs.values(): [setattr(o, "visible_camera", False) for o in [q, *q.children_recursive]]
# head place of the still (hunched pose) aims light and focus
def still(): A.pose(leo, "write", prop=pc, page=nb, table=TAB, keep=True, target=K.ink_pos(nb, .45), hunch=10); A.upd(); still.h = leo.head.matrix_world @ V(0, -leo.hd / 2, leo.CH + leo.hh * .5)

M.study(leo, still, [pc]); h = still.h
print("nb", nb.location, [round(math.degrees(x)) for x in nb.rotation_euler], "book", tb.location)
for v0 in (.34, .22, .45):
    P = {}
    def f(): P["r"] = A.pose(leo, "write", prop=pc, page=nb, table=TAB, keep=True, target=K.ink_pos(nb, v0), hunch=10)
    Q = M.study(leo, f, [pc]); q = M.wm; res = []
    H = q(leo.torso) @ Q["R"]["TW"]; t0 = K.ink_pos(nb, v0)
    for v in (.01, .05, .10, .15, .20, .25, .30, .35, .40, .45):
        W = H + K.ink_pos(nb, v) - t0; R, el, miss, E = M.solve(leo, "R", W, Q["R"]["pole"], None) if 0 else M.solve(leo, "R", W, Q["R"]["pole"]); res.append((v, round(miss, 2), round(math.degrees(el))))
    print(v0, P["r"].get("R", P["r"]) if isinstance(P["r"], dict) else P["r"], res)

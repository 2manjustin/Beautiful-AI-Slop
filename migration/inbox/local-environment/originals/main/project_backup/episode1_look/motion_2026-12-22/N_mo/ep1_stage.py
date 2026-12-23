"""ep1_stage.py CLIP OUT.blend : Episode 1 clips 2, 7, 9 in motion.  Staging, camera and light = S1/final/scenes/ep.py line by line, acting = move_kit"""
import sys, os, math
import clip_f1 as F
import bpy
from mathutils import Vector
import set_kit as SK, props_kit as K, act_kit as A, move_kit as M, shots as S_, teafx as X
rad = math.radians; V = lambda *a: Vector(a); w, out = sys.argv[1], sys.argv[2]; N = {"2": 218, "7": 199, "9": 120}[w]; T = N / 24; SRC = open("../S1/final/scenes/ep.py", encoding="utf8").read(); exec(SRC[SRC.index("def nolegs("):SRC.index("def cast():")])
cam, tgt = F.stage((1080, 1920)); sc = bpy.context.scene; sc.cycles.transparent_max_bounces = 8; S = SK.restaurant(mood="day" if w == "2" else "closed", focus="booth4_leo"); MK, SP, TB = S["marks"], S["spots"], S["tables"]; z = TB["hero"]["z"]; TAB = TB["hero"]["obj"]
def fig(cid, mark, turn=0, d=(0, 0)):
    f = S_.FE.Figure(cid, cid=cid); m = dict(MK[mark]); m["rot"] += turn; m["pos"] = (m["pos"][0] + d[0], m["pos"][1] + d[1], m["pos"][2]); A.place(f, m, table=TAB if m["seated"] else None); A.upd(); return f
def head(f): A.upd(); return f.head.matrix_world @ V(0, -f.hd / 2, f.CH + f.hh * .5)
def shot(c, at, lens, pose, fst=.75, **k):
    """the still's own pose aims light and focus, then everything goes back"""
    h = []; M.study(leo, lambda: (pose(), h.append(head(leo))), PROPS); h = h[0]; c, at = V(*c), V(*at); cam.location = c; tgt.location = at; cam.data.lens = lens; cam.data.shift_y = 0; d = cam.data.dof; d.use_dof = True; d.focus_object = None; A.upd(); d.focus_distance = (h - c).dot((at - c).normalized()); d.aperture_fstop = fst; SK.light(S, c, h, **k); print(w, "hidden", SK.clear_view(S, [c], [h], near=1.6), "head", [round(q, 2) for q in h])
def cup(x, y, s=.8): K.get("cup", loc=(x, y, z + .003), s=s); return x, y
PROPS = []; steam = None
if w == "7":
    leo = fig("TEEN", "booth4_leo", -20, (.55, -.12)); nb = K.get("notebook", ink=.94, loc=(.22, .22, z + .003), rot=172); nb.scale = (.86,) * 3; pc = K.get("pen", kind="pencil"); pc.scale *= 1.35; nolegs(leo); PROPS = [pc]; up = V(-1.6, 3.3, 5.3)
    rest = lambda: A.pose(leo, "arms_on_table", table=TAB, kind=dict(R="flat", L="slab"), wide=1.42, angle=-.2)
    steam = cup(-1.05, -.35); shot((-1.0, -6.4, 3.95), (.1, 2.4, 4.05), 38, lambda: (rest(), A.look_at(leo, up, body_=0, max_yaw=36, up=18)))
    path = M.on_surface(lambda v: K.ink_pos(nb, v), nb); ink = dict(name="ink", set_=lambda v: K.ink_set(nb, v), key=lambda fr: K.ink_key(nb, fr)); side = os.environ.get("SIDE", "L"); v0, v1 = .94, 1.
    M.idle(leo, 1., blinks=False); M.blink(leo, 1.2, 3.05, 4.55, 7.2); M.expr(leo, "focus"); M.move(leo, "lean", -9, 6, .1)
    P = M.study(leo, lambda: A.pose(leo, "write", prop=pc, table=TAB, side=side, page=nb, keep=True, target=path(v1), hunch=10), [pc]); R = M.study(leo, rest, []); P["R" if side == "L" else "L"]["TW"] += V(*[float(q) for q in os.environ.get("FIST", ".44,-.12,-.085").split(",")]); M.pose_to(leo, P, -1); M.take(leo, pc, -1, P)
    M.look(leo, path(.97), amount=.5, eyes=(-1., -3.6)); e = M.write_on(leo, pc, path, -.3, 3.0, v0, v1, side); M.animate(**ink, t=-.3, v=v1, dur=3.3, start=v0, ease=e)
    ac = M.actor(leo); M1 = M._at(pc, 3.05); HD = M1 @ P["rel"][pc.name][1].inverted(); tip = V(*map(float, os.environ.get("TIP", "-.14,.12").split(",")), z + float(os.environ.get("UP", ".44"))); to = HD.translation + tip - M1.translation      # the hand carries the pencil to the middle of the page ..
    ax = M.rot(M1) @ V(0, 0, 1); sd = V(-.34, .88, 0).normalized(); fl = V(ax.x, ax.y, 0).normalized().lerp(sd, float(os.environ.get("TURN", ".6"))); flat = V(fl.x, fl.y, .035).normalized(); LD = V(*map(float, os.environ.get("LAND", ".52,-.32").split(",")), 0); print("LEAN", ax, "FLAT", flat); lie = (ax.rotation_difference(flat) @ M.rot(M1).to_quaternion()).to_euler()      # .. lets go, and it topples over the way it leans
    ac.to(side, 3.02, dict(W=to, Q=M.rot(HD).to_quaternion(), pole=P[side]["pole"], kind=P[side]["kind"]), .50, "smooth"); land = M.drop(pc, 3.54, to=(LD.x, LD.y), rest=[math.degrees(q) for q in lie], rest_z=z + .115, bounce=.14, g=16.)
    M.pose_to(leo, R, 3.62, .85); M.expr(leo, "smile", 3.6, .5); Z = M.study(leo, lambda: (rest(), A.look_at(leo, up, body_=0, max_yaw=36, up=18)), [])["head"]; print("STILL HEAD", Z); M.look(leo, path(.97), 3.5, .5, .4, head=13, eyes=(-.8, -2.6)); M.move(leo, "lean", 3.5, 0, 1.0); M.look(leo, (Z[0], 6.), 4.45, .55, 1., head=9, eyes=(-2.2, .2)); M.look(leo, tuple(Z), 4.8, .85, 1., head=Z[1], eyes=(-2.6, 2.2)); s = dict(write=[0], drop=[land], levelup=[6.])
if w == "9":
    leo = fig("TEEN", "booth4_leo", 4, (-.75, -.45)); n = K.get("note"); q = SP["sign"]; n.location = (q[0], q[1], q[2] - .43); nb = K.get("notebook", ink=1.0, loc=(1.0, -.25, z + .003), rot=160); nb.scale = (.8,) * 3; dim(nb, .85); c = (.45, -6.4, 5.75)
    still = lambda: (A.pose(leo, "arms_on_table", table=TAB, wide=1.0, angle=-.3), A.look_at(leo, c, body_=0)); shot(c, (-.12, 2.4, 3.95), 39, still, 1.3, key=470 * float(os.environ.get("DIM9", ".98"))); P = M.study(leo, still, []); M.pose_to(leo, P, -1)
    M.idle(leo, .5, blinks=False); M.expr(leo, "flat"); M.blink(leo, 1.55, 3.75); M.look(leo, "camera", amount=1., head=P["head"][1]); M.expr(leo, "deadpan", 1.0, .5); M.look(leo, "camera", 1.0, .7, 1., head=P["head"][1] + float(os.environ.get("DIP", "2.6"))); M.freeze(leo, .1, 99., .4); s = dict(boom=[4.2])
if w == "2":
    os.environ.setdefault("NB", ".17,-.13")
    leo = fig("TEEN", "booth4_leo", 26, (-.25, -.10)); nb = K.get("notebook", ink=.14); nb.scale = (.86,) * 3; pc = K.get("pen", kind="pencil"); pc.scale *= 1.35; PROPS = [pc]; M.study(leo, lambda: A.pose(leo, "write", prop=pc, page=nb, table=TAB, hunch=10), [pc]); tb = K.get("textbook", loc=(1.12, -.72, z + .003), rot=38); tb.scale = (.8,) * 3; dim(tb, .74); dim(nb, .84); nolegs(leo);      # no cup: the approved still (S1 round 1) has none, S1 added it later
    DX, DY = map(float, os.environ.get("NB", "0,0").split(",")); nb.location.x += DX; nb.location.y += DY
    path = M.on_surface(lambda v: K.ink_pos(nb, v), nb); ink = dict(name="ink", set_=lambda v: K.ink_set(nb, v), key=lambda fr: K.ink_key(nb, fr)); wr = lambda v: A.pose(leo, "write", prop=pc, page=nb, table=TAB, keep=True, target=path(v), hunch=10)
    shot((2.9, -5.5, 4.35), (.42, 1.0, 3.62), 39, lambda: wr(.3), 1.0, key=500, tint=(1.06, .95, .76)); v = (.14, .20, .30)
    P = M.study(leo, lambda: wr(v[2]), [pc]); M.idle(leo, 1.1, blinks=False); M.blink(leo, 1.4, 3.3, 5.6, 7.9); M.move(leo, "lean", -9, 6, .1); M.expr(leo, "focus"); M.pose_to(leo, P, -1); M.take(leo, pc, -1, P)
    M.look(leo, path(v[0]), amount=.5, eyes=(-1.2, -3.6)); e = M.write_on(leo, pc, path, -.3, 4.7, v[0], v[1], "R", lift=.045); M.animate(**ink, t=-.3, v=v[1], dur=5., start=v[0], ease=e)
    M.look(leo, tb, 4.75, .4, .6, eyes=(-1.6, -3.)); M.look(leo, path(v[1]), 6.0, .4, .5, eyes=(-1.2, -3.6)); e = M.write_on(leo, pc, path, 6.2, T + .5, v[1], v[2], "R", start=.55, lift=.045); M.animate(**ink, t=6.2, v=v[2], dur=T - 5.7, ease=e); s = dict(pencil=[0, 6.2])
print("SOUNDS", s); F.finish(out, N)
if steam: X.steam("steam_cup", (steam[0], steam[1] + .02, z + .34), 1, N, F.FPS, w=.5, h=.8, a=.16)
assert M.save(out) == 0; M.check(N, F.FPS, res=(1080, 1920))

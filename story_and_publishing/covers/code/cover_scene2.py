"""cover_scene.py A|B : staging of the Episode 2 cover (one picture) -> A/pack/A.blend ; rendered on the MacBook by c.sh. E2_v2 and the look are only used, never changed.
A = Mom with trash bag and sweet smile beside Leo's dead face, big timer in front.  B = Mom towers over Leo and holds the timer out."""
import sys, os, json, math, inspect; sys.dont_write_bytecode = True; HB = os.path.dirname(os.path.abspath(__file__)).replace("\\", "/"); R = "D:/AI slop for claude/render_work/swarm/look4"; os.environ["LOOK"] = "beauty_v3"; sys.path[:0] = [HB, R + "/E2_v2/motion"]
import ep2_motion as Z, bpy, importlib.util as IU; sys.path.append(R + "/E2_v3"); import props as P3
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view as W2
V = lambda *a: Vector(a); rad = math.radians; A, K, ep2 = Z.A, Z.K, Z.ep2; W = sys.argv[1]
C = dict(A=dict(cam=(-.35, -6.0, 4.35), at=(.44, 1.0, 2.86), lens=42, mom=(1.32, 1.5, .36), rot=-6, lean=6, tilt=-6, timer=(.25, -.35), ts=1.55, turn=-4, bag=(1.50, .10, 3.30), bs=.68, mface="smile", lface="deadpan"),
         A2=dict(cam=(-.33, -6.0, 4.35), at=(.52, 1.0, 2.86), lens=41, mom=(1.64, 2.62, .42), rot=-8, lean=5, tilt=-3, tloc=(.25, -.35, 1.843), ts=1.55, turn=-4, mface="smile", lface="deadpan"),
         A2b=dict(cam=(-.33, -6.0, 4.35), at=(.52, 1.0, 2.86), lens=41, mom=(1.64, 2.62, .42), rot=-8, lean=5, tilt=-3, tloc=(.25, -.35, 1.843), ts=1.55, turn=-4, mface="smile", lface="deadpan"),
         A2c=dict(cam=(-.33, -6.0, 4.35), at=(.52, 1.0, 2.86), lens=41, mom=(1.64, 2.62, .42), rot=-8, lean=5, tilt=-3, tloc=(.25, -.35, 1.843), ts=1.55, turn=-4, mface="smile", lface="deadpan"),
         B=dict(cam=(-.35, -5.9, 3.6), at=(.36, 1.0, 3.0), lens=42, mom=(1.40, 2.0, .80), rot=-6, lean=9, tilt=-9, ts=1.55, tloc=(.25, -.35, 1.843), turn=-4, mface="angry", lface="worried"))[W]; C.update(json.loads(os.environ.get("CV") or "{}"))
q_dx = lambda c: c[4] * 1.5
def hip(mom, sc):
    """hand on hip: tries poses, keeps the one whose hand rests on the body with the whole arm inside the picture"""
    import itertools, numpy as np; m = A.M(mom); tor = A.Solid([o for o in A.meshes(mom) if any(q in o.name for q in ("_torso_m", "_pelvis", "_flap", "_hem"))]); print("CV M", {q: round(getattr(m, q), 3) for q in ("half", "px", "sz", "w", "fr", "th", "L1", "L2", "aw")}); best = []; x0 = mom.root.location.x
    def measure():
        A.upd(); P = A.hand_pts(mom, "R"); g = min((Vector(p) - tor.t.find_nearest(p.tolist())[0]).length for p in P[::6]); dp = tor.depth(P)[0]; df = tor.depth(A.fore_pts(mom, "R"))[0]; c = np.concatenate([P, A._co(A.arm_mesh(mom, "R"))[0]]); X = [W2(sc, sc.camera, V(*map(float, p))) for p in c[::5]]; H = [W2(sc, sc.camera, V(*map(float, p))) for p in P[::9]]
        return g, dp, df, max(q.x for q in X) * 1080, sum(q.x for q in H) / len(H) * 1080, (1 - sum(q.y for q in H) / len(H)) * 1920
    def do(c):
        z, y, pole, fwd, dx = c; mom.root.location.x = x0 + dx; A.upd(); return A.arm(mom, "R", (m.half + .30 * m.w, y * m.fr, z * m.th), fwd, (.75, -.2, .5), pole, "mitt")
    for c in itertools.product((.12, .22), (-.6, -.3), ((.3, 1.5, -.2), (0, 1.5, -.2), (0, 1.3, -.8), (.4, 1.1, -.9), (.6, .8, -1.2)), ((-.35, -.75, -.45), (-.8, -.5, -.3)), (0, -.05, -.1)):
        e = do(c); g, dp, df, x, hx, hy = measure(); best.append((g * 3 + dp * 4 + df * 4 + max(0, x - 1045) / 100 + e - q_dx(c), c, [round(q, 3) for q in (e, g, dp, df, x, hx, hy)]))
    best.sort(key=lambda q: q[0]); [print("CV HIP", round(q[0], 3), q[1], q[2]) for q in best[:14] + best[-1:]]; q = best[int(C.get("pick", 0))]; do(q[1]); print("CV HIP USED", q[1], [round(v, 3) for v in measure()])
def scene(n):
    fig, seat, shot, hd, HT, z, nolegs = [n[q] for q in ("fig", "seat", "shot", "hd", "HT", "z", "nolegs")]; leo, lp = seat(0, (-.45, -.1), "flat", "typing"); [setattr(o, q, True) for o in [lp, *lp.children_recursive] for q in ("hide_render", "hide_viewport")]
    A.pose(leo, "arms_on_table", table=HT, reach=-.3, wide=1.0, angle=-.3); nolegs(leo); A.expr(leo, C["lface"]); cam = V(*C["cam"]); A.look_at(leo, cam, body_=0)
    mom = fig("MOM", "booth4_side"); A.place(mom, dict(pos=C["mom"], rot=C["rot"], seated=False)); A.pose(mom, "stand"); mom.torso.rotation_euler = (rad(C["lean"]), rad(C["tilt"]), 0); A.upd(); m = A.M(mom); T = mom.torso.matrix_world
    inv = lambda p, s: (lambda q: (q.x * A.sx(s), q.y, q.z))(T.inverted() @ p); d = T.to_3x3().normalized().transposed()
    t = K.get("red_timer", id="timer0", s=C["ts"])
    for o in t.children_recursive:      # cover only: the narrow 1 leaves a hole on the left, so the four digits move together to the middle
        if "seg" in o or "_col" in o.name: o.location.x -= .042
    P3.timer_set(t, "10:00"); P3.timer_dial(t, 10)
    if W == "A":
        t.location = (*C["timer"], z + .003); t.rotation_euler.z = rad(C["turn"]); fw, bk = d @ V(-.30, -.95, .05), d @ V(.9, -.3, .1); print("CV arm", A.arm(mom, "R", inv(V(*C["bag"]), "R"), tuple(fw), tuple(bk), (.8, .2, -.8), "cup", free=False, bend=80)); g = K.get("trash_bag"); g.scale = (C["bs"],) * 3
        import types as _t; src = inspect.getsource(IU.module_from_spec) if False else open(R + "/E2_v3/s9a/stage9.py", encoding="utf-8").read(); i = src.index("def neck_in"); exec(src[i:src.index("def scene(")], globals()); neck_in(mom, "R", g); extra = [t, g]
    else: t.location = C["tloc"]; t.rotation_euler.z = rad(C["turn"]); A.pose(mom, "hands_on_hips"); W[:2] == "A2" and A.hang(mom, A.M(mom), "L", out=.0); mom.torso.rotation_euler = (rad(C["lean"]), rad(C["tilt"]), 0); A.upd(); extra = [t]
    A.look_at(mom, cam if W[0] == "A" else hd(leo), body_=0, max_yaw=30, down=16); A.expr(mom, C["mface"], False); n["timer"] = t
    shot(C["cam"], C["at"], C["lens"], [leo, mom], focus=hd(leo), fst=3.2, near=1.0, key=250); A.upd(); sc = bpy.context.scene; r = sc.render; r.resolution_x, r.resolution_y = 1080, 1920; bpy.context.view_layer.update()
    if W[:3] in ("A2b", "A2c"): hip(mom, sc)
    for nm, obs in (("leo head", A.meshes(leo.head) if hasattr(leo.head, "children_recursive") else []), ("mom head", A.meshes(mom.head)), ("timer", A.meshes(t)), *((("bag", A.meshes(extra[1])),) if W == "A" else ())):
        P = [W2(sc, sc.camera, V(*map(float, p))) for o in obs if not o.hide_render for p in A._co(o)[0][::7]]; print("CV", nm, "x", round(min(p.x for p in P) * 1080), round(max(p.x for p in P) * 1080), "y", round((1 - max(p.y for p in P)) * 1920), round((1 - min(p.y for p in P)) * 1920), "world", [round(q, 2) for q in obs[0].matrix_world.translation])
s = inspect.getsource(ep2.run); a = s.index('    if w == "4":'); b = s.index('    if w == "5":'); s = s[:a] + '    if w == "4": __import__("sys").modules["__main__"].scene({**globals(), **locals()})\n' + s[b:]; exec(compile(s, "ep2_cover", "exec"), ep2.__dict__); P3.install(); Z.K.OUT = HB + "/tex"
q = IU.spec_from_file_location("look", R + "/E2_v3/look.py"); look = IU.module_from_spec(q); sys.modules["look"] = look; q.loader.exec_module(look); sc = Z.stage("4"); 
if C["lface"] == "deadpan":      # the drawn dead face of s9b lives in the motion kit: one baked frame
    leo = Z.FIG["TEEN"]; Z.M.expr(leo, "deadpan"); Z.M.bake(1, 24, f"{HB}/{W}/faces")
    for im in bpy.data.images:
        if im.source == "SEQUENCE": im.source = "FILE"; im.reload()
look.apply(sc, "4", Z.FIG, Z.PROP); sc.frame_start = sc.frame_end = 1; sc.frame_set(1); look.finish(sc, "4")
[(setattr(o, "hide_render", True), setattr(o, "hide_viewport", True)) for o in bpy.data.objects if o.name.startswith(("tea_", "steam_tea", "sticker_"))]
os.makedirs(f"{HB}/{W}/pack", exist_ok=True); bpy.context.preferences.filepaths.save_version = 0; bpy.ops.file.pack_all(); bpy.ops.wm.save_as_mainfile(filepath=f"{HB}/{W}/pack/{W}.blend"); print("CV images", [(i.name, i.source) for i in bpy.data.images if i.source == "SEQUENCE"][:6]); 
from mathutils.bvhtree import BVHTree
dg = bpy.context.evaluated_depsgraph_get()
def tree(o): e = o.evaluated_get(dg); m = e.to_mesh(); v = [e.matrix_world @ q.co for q in m.vertices]; t = BVHTree.FromPolygons(v, [tuple(p.vertices) for p in m.polygons]); e.to_mesh_clear(); return t
vis = [o for o in bpy.context.scene.objects if o.type == "MESH" and not o.hide_render and o.visible_camera]; cam_ = bpy.context.scene.camera
G = dict(MOM=[o for o in vis if o.name.startswith("MOM")], LEO=[o for o in vis if o.name.startswith("TEEN")], TIMER=[o for o in vis if o.name.startswith("timer0")], TABLE=[o for o in vis if o.name.startswith("table_hero")]); mp = Z.FIG["MOM"].torso.matrix_world.translation; import numpy as np
def near(o): q = [o.matrix_world @ Vector(c) for c in o.bound_box]; return all(min(p[i] for p in q) < mp[i] + 1.6 and max(p[i] for p in q) > mp[i] - 1.6 for i in range(3))
used = {o.name for q in G.values() for o in q}; G["SET"] = [o for o in vis if o.name not in used and near(o) and len(o.data.polygons) < 60000 and o.name[:3] not in ("hal",)]; TR = {o.name: tree(o) for q in G.values() for o in q}
for a, b in (("MOM", "LEO"), ("MOM", "TIMER"), ("LEO", "TIMER"), ("MOM", "TABLE"), ("MOM", "SET"), ("LEO", "TABLE")):
    H = []
    for o in G[a]:
        for u in G[b]:
            h = TR[o.name].overlap(TR[u.name])
            if h: P = [W2(bpy.context.scene, cam_, o.evaluated_get(dg).matrix_world @ o.evaluated_get(dg).data.vertices[o.evaluated_get(dg).data.polygons[i].vertices[0]].co) for i, _ in h[:200]]; H.append((o.name, u.name, len(h), round(sum(q.x for q in P) / len(P) * 1080), round((1 - sum(q.y for q in P) / len(P)) * 1920)))
    print("CV CUTS", a, b, H)
print("CV SAVED", W)

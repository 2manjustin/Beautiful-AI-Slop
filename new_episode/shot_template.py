"""shot_template.py OUT_FOLDER [SHOT_NAME]   stages ONE simple shot and saves it as a Blender file. It never renders.
    python -X utf8 shot_template.py D:/my_episode/s3 s3        ->  D:/my_episode/s3/s3_staged.blend

What is in the picture: Leo sits at Booth Four in the restaurant, a closed book lies on the table, evening light, sharp on his face.
To make your own shot, copy this file and change only SHOT and stage(). motion_template.py uses the same stage().

Folders: the kit is found next to this folder (../blender-kit). If yours is somewhere else: set BRICK_KIT=/path/to/blender-kit
Needs Python with bpy 5.3.1, numpy and Pillow, and the Windows fonts (the kit reads C:/Windows/Fonts)."""
import json, math, os, sys
sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__)).replace("\\", "/")
KIT = os.environ.get("BRICK_KIT", os.path.dirname(HERE) + "/blender-kit").replace("\\", "/")
if not os.path.isdir(KIT + "/E4/shots/kit"): sys.exit(f"STOP: no kit in {KIT}. Set BRICK_KIT to the blender-kit folder.")
sys.path[:0] = [KIT + p for p in ("/E4/shots/kit", "/E4/shots/kit/skill/scripts", "/E4/cast", "/E4/places")]

# ------------------------------------------------------------ the numbers of this shot
SHOT = dict(
    size=(1080, 1920),            # upright film
    seat="booth4_leo", turn=-2,   # a named place of the room, and how far he is turned on it (degrees)
    face="deadpan",               # his face for the still
    eye=(1.05, -7.6, 3.95),       # where the camera stands (room units: x right, y away from us, z up)
    look_down=.42,                # the camera looks this much below the middle of his face
    lens=40, fstop=3.6,           # millimetres; a smaller f-number blurs the background more
    light="booth_four", light_k=.90)      # light recipe from places_ep4.py, and how strong it is on the people


def load_kit(out):
    """imports the kit. Every picture the kit draws for this shot (faces, book cover) goes to OUT/tex and not into the repository"""
    global OUT, RH, bpy, V, Matrix, A, SK, PL, C4, FE, K, BVHTree, start, rad
    OUT = out; tex = out + "/tex"; os.makedirs(tex, exist_ok=True)
    import bpy; from mathutils import Vector, Matrix; from mathutils.bvhtree import BVHTree
    import kit_env, act_kit as A, set_kit as SK, props_kit as K, figure_e as FE
    K.OUT = tex; import places_ep4 as PL; PL.TX = tex; import cast_ep4 as C4; C4.TEX = tex; sys.path.append(KIT + "/scripts/shot_examples/episode4_shared"); import rest_hand as RH
    V = lambda *a: Vector(a); start, rad = kit_env.start, math.radians
    return tex


def face_point(f):
    """middle of the front of the face, in the room"""
    A.upd(); return f.head.matrix_world @ V(0, -f.hd / 2, f.CH + f.hh * .5)


def meshes(root): return [o for o in [root, *root.children_recursive] if o.type == "MESH" and not o.hide_render]


def tree(objs):
    P, F = [], []; dg = bpy.context.evaluated_depsgraph_get()
    for o in objs: e = o.evaluated_get(dg); m = e.to_mesh(); n = len(P); P += [o.matrix_world @ v.co for v in m.vertices]; F += [tuple(i + n for i in p.vertices) for p in m.polygons]; e.to_mesh_clear()
    return BVHTree.FromPolygons(P, F) if F else None


def picture_box(objs):
    """left, top, right, bottom in the picture, 0 to 1"""
    from bpy_extras.object_utils import world_to_camera_view as w
    A.upd(); sc = bpy.context.scene; Q = [w(sc, sc.camera, o.matrix_world @ v.co) for o in objs for v in o.data.vertices]
    return [round(float(q), 3) for q in (min(p.x for p in Q), 1 - max(p.y for p in Q), max(p.x for p in Q), 1 - min(p.y for p in Q))]


def rest_hands(leo, table_z, shot):
    """lays both hands on the table so that the white cuffs stay whole (a bent hand breaks through its cuff: the most common fault of the old shots).
    The search takes about 40 seconds a hand, so the result is kept: in resting_hands.json here for the seat of this template, else in OUT/resting_hands.json. A stopped run goes on where it was"""
    from mathutils import Quaternion
    key = f"{shot['seat']} {shot['turn']} arms_on_table .55"; own = OUT + "/resting_hands.json"; R_ = lambda p: json.load(open(p, encoding="utf-8")) if os.path.exists(p) else {}
    known = {**R_(HERE + "/resting_hands.json"), **R_(own)}.get(key, {})
    for s, side in (("R", 1), ("L", -1)):
        if s in known: q = known[s]; RH.put(A, leo, s, dict(W=V(*q["W"]), Q=Quaternion(q["Q"]), p=V(*q["p"]), k=q["k"])); continue
        print(f"searching the resting pose of hand {s}, about 40 seconds ...", flush=True); q = RH.rest(A, leo, s, table_z, out=side); known[s] = {k: v if k == "k" else [round(float(x), 5) for x in v] for k, v in q.items()}; json.dump({**R_(own), key: known}, open(own, "w"), indent=1)


def stage(shot=SHOT):
    """room, Leo, props, camera, focus. Returns the things that motion needs"""
    cam, target = start(shot["size"]); sc = bpy.context.scene
    PL.night_windows()                                                    # must come before the room is built
    S = SK.restaurant(mood="evening", focus=shot["seat"]); table = S["tables"]["hero"]["obj"]
    leo = FE.Figure("TEEN", cid="TEEN"); A.place(leo, dict(S["marks"][shot["seat"]], rot=shot["turn"]), table=table)
    A.pose(leo, "arms_on_table", table=table, wide=.55); rest_hands(leo, A.table_z(table), shot); C4.show(leo, shot["face"])
    for leg in leo.legs.values(): [setattr(o, "visible_camera", False) for o in [leg, *leg.children_recursive]]      # legs are under the table; they must not poke into the picture
    z = A.table_z(table); book = C4.physics_book("BOOK", loc=(-.55, -.45, z + .002), rot=168, shut=1.0, s=.8)
    face = face_point(leo); cam.location = shot["eye"]; target.location = face + V(-.02, 0, -shot["look_down"]); cam.data.lens = shot["lens"]; cam.data.shift_y = 0
    focus = bpy.data.objects.new("focus", None); sc.collection.objects.link(focus); focus.location = face
    d = cam.data.dof; d.use_dof = True; d.focus_object = focus; d.aperture_fstop = shot["fstop"]; A.upd()
    return dict(S=S, table=table, table_z=z, leo=leo, book=book, cam=cam, target=target, focus=focus, face=face)


def light(X, shot=SHOT):
    """the approved light on the people, then hides what stands between camera and faces. Do this last: it needs the final camera and face"""
    eye = X["cam"].location.copy(); p = PL.rig(X["S"], shot["light"]); SK.light(X["S"], eye, X["face"], **{k: v * shot["light_k"] for k, v in p.items()})
    print("HIDDEN because it stood in the way:", SK.clear_view(X["S"], [eye], [X["face"]], near=1.4))


def check_stage(X):
    """measured, not judged: is the face in the picture, do things cut into each other"""
    leo, bad = X["leo"], []; b = picture_box(meshes(leo.head)); print("CHECK face in the picture (left top right bottom):", b)
    if min(b) < 0 or max(b) > 1: bad.append("the head is cut off by the picture edge")
    if b[1] < .075: bad.append("the head is under the app's top bar")
    top = A.Solid([o for o in meshes(X["table"]) if "_top" in o.name])
    for s in "RL":
        d = top.depth(A.hand_pts(leo, s))[0]; print(f"CHECK hand {s} is {d:.3f} deep in the table (up to .02 is contact)")
        if d > .02: bad.append(f"hand {s} is inside the table")
        c = RH.cuff_out(leo, s); print(f"CHECK hand {s} through its cuff: {c:.3f} (0 or less = the band runs whole)")
        if c > .02: bad.append(f"hand {s} comes through its cuff")
    if tree(meshes(leo.root)).overlap(tree(meshes(X["book"]))): bad.append("Leo and the book cut into each other")
    f = (X["cam"].location - X["focus"].location).length; g = (X["cam"].location - face_point(leo)).length; print(f"CHECK focus distance {f:.2f}, face distance {g:.2f}")
    if abs(f - g) > .3: bad.append("the focus is not on the face")
    print("CHECK STAGE", "OK" if not bad else "FAULTS: " + "; ".join(bad)); return bad


def save(path):
    bpy.ops.file.pack_all(); bpy.context.preferences.filepaths.save_version = 0; bpy.ops.wm.save_as_mainfile(filepath=path, compress=True); print("SAVED", path, f"{os.path.getsize(path) / 1e6:.1f} MB", flush=True)


if __name__ == "__main__":
    if len(sys.argv) < 2: sys.exit(__doc__)
    out = os.path.abspath(sys.argv[1]).replace("\\", "/"); name = sys.argv[2] if len(sys.argv) > 2 else "s3"
    load_kit(out); X = stage(); light(X); bad = check_stage(X); save(f"{out}/{name}_staged.blend"); sys.exit(1 if bad else 0)

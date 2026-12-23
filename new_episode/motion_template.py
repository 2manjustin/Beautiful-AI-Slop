"""motion_template.py OUT_FOLDER [SHOT_NAME] [LIPS.json]   stages the shot of shot_template.py and lets Leo act. It never renders.
    python -X utf8 motion_template.py D:/my_episode/s3 s3 lips_example.json
 -> D:/my_episode/s3/s3_motion.blend, s3_faces/face_0001.png ... (one mouth picture per frame), s3_motion.json (what was measured)

What happens: head turns to the side and back, right arm lifts from the table and goes down again, mouth follows the lips file, two blinks, slow camera push.
Then every frame is measured: jumps, elbow flips, hands in the table or in the body. The last line says OK or FAULTS (exit code 1).
FAULT=elbow or FAULT=jump in the environment puts a mistake in on purpose, to see that the check finds it.

Order that matters (learned in Episodes 3 and 4)
- One face object per person for the whole shot, only its picture changes. A face that is switched on in a moving frame turns pale in the motion blur.
- Poses are solved once (snap) and then blended. Solving the arm anew in every frame can throw the elbow to the other side.
- Light comes last, when camera and face stand where they are in the middle of the shot."""
import json, os, shutil, sys
sys.dont_write_bytecode = True; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import shot_template as T
from shot_template import *
import numpy as np
from math import sin, cos, pi, degrees, acos

FPS, FRAMES = 24, 60                     # must be the same number as "frames" of this shot in the settings file
TURN = dict(start=.20, there=.65, back=1.70, end=2.15, yaw=-20)          # seconds; degrees, minus = to his right
ARM = dict(up=.35, top=.80, down=1.60, rest=2.10)                         # seconds
BLINKS = (.28, 1.95); MOOD = "deadpan"
LIMIT = dict(jump=.12, elbow=25, table=.02, body=.03, cuff=.02)                     # room units, degrees per frame, room units ...

smooth = lambda x: (lambda u: u * u * (3 - 2 * u))(max(0., min(1., x)))
part = lambda t, a, b: smooth((t - a) / (b - a))          # 0 before a, 1 after b, soft in between


def mouth_at(lips, t): return next((v for a, v in reversed(lips) if t >= a - .001), None)
def nod(t, accents): return sum(0 if t < a - .05 else smooth((t - a + .05) / .07) if t < a + .02 else 2.718 ** (-(t - a - .02) / .14) for a in accents)


def poses(X):
    """two solved arm poses: A = both hands on the table, B = right hand lifted in front of the shoulder. Same hand shape in both, so nothing pops.
    Several turns of the hand and elbow are tried; taken is the one that keeps the cuff whole all the way"""
    leo = X["leo"]; a = T.A.snap(leo); m = T.A.M(leo); best = None
    for back in ((0, 1, .2), (.5, .8, .2), (.8, .5, .2), (1, 0, .1), (-.5, .8, .2)):          # where the back of the hand points
        for elbow in ((.8, .2, -1), (.3, .2, -1)):
            T.A.load(leo, a); T.A.arm(leo, "R", (m.px + .20 * m.L, -(m.fr + .42 * m.L), m.sz + .02 * m.L), None, back, elbow, a["hand"]["R"]); b = T.A.snap(leo); worst = -9
            for i in range(11): T.A.load(leo, blend(a, b, i / 10)); worst = max(worst, T.RH.cuff_out(leo, "R"))
            if best is None or worst < best[0]: best = (worst, b, back, elbow)
    T.A.load(leo, a); print(f"ARM hand through cuff at most {best[0]:.3f}, back of the hand {best[2]}, elbow {best[3]}"); return a, best[1]


def act(X, lips, accents):
    """one key per frame for every moving part -> list of the face used in each frame"""
    leo, sc = X["leo"], T.bpy.context.scene; a, b = poses(X); head0 = leo.head.rotation_euler.copy(); torso0 = leo.torso.rotation_euler.copy(); eye0 = X["cam"].location.copy(); at = X["target"].location.copy(); faces = {}; used = []
    for f in range(1, FRAMES + 1):
        t = (f - 1) / FPS; up = part(t, ARM["up"], ARM["top"]) * (1 - part(t, ARM["down"], ARM["rest"])); side = part(t, TURN["start"], TURN["there"]) * (1 - part(t, TURN["back"], TURN["end"])); n = nod(t, accents)
        T.A.load(leo, blend(a, b, up))
        leo.torso.rotation_euler = torso0; leo.head.rotation_euler = head0; leo.head.rotation_euler.z += T.rad(TURN["yaw"] * side); leo.head.rotation_euler.x += T.rad(3.5 * n); leo.head.rotation_euler.y += T.rad(1.0 * sin(t * 2.3))
        if os.environ.get("FAULT") == "elbow" and f == 25: T.A.upd(); h = leo.props["handR"].matrix_world.translation.copy(); leo.reach("R", h, leo.torso.matrix_world.to_3x3() @ T.V(-.8, .2, 1))
        if os.environ.get("FAULT") == "jump" and f == 25: leo.head.rotation_euler.z += T.rad(25)
        T.A.key(leo, f)
        lid = max([0.] + [(.55, .95, .95, .45)[k] for q in BLINKS for k in [f - 1 - round(q * FPS)] if 0 <= k < 4]); key = (MOOD, mouth_at(lips, t), lid)
        if key not in faces:
            T.C4.show(leo, key[0], key[1], lid=key[2]); o = leo.faces[("shown", False)][0]; im = next(q for q in o.data.materials[0].node_tree.nodes if q.type == "TEX_IMAGE").image; faces[key] = T.bpy.path.abspath(im.filepath)
        used.append(faces[key])
        X["cam"].location = eye0 + (at - eye0).normalized() * (.45 * smooth(t * FPS / FRAMES)); X["focus"].location = T.face_point(leo)
        for o in (X["cam"], X["target"], X["focus"]): o.keyframe_insert("location", frame=f)
    print(f"ACT {FRAMES} frames, {len(faces)} different faces"); return used


def blend(a, b, u): return T.A.blend(a, b, .5 - sin(__import__("math").asin(1 - 2 * u) / 3))        # A.blend softens by itself; this takes its softening out, because u is soft already


def film_the_face(leo, used, out, name):
    """the pictures of the faces become one numbered film on the one face object. The path is relative: keep the folder beside the .blend"""
    d = f"{out}/{name}_faces"; shutil.rmtree(d, ignore_errors=True); os.makedirs(d); [shutil.copyfile(p, f"{d}/face_{i:04d}.png") for i, p in enumerate(used, 1)]
    nd = next(q for q in leo.faces[("shown", False)][0].data.materials[0].node_tree.nodes if q.type == "TEX_IMAGE"); im = T.bpy.data.images.load(f"{d}/face_0001.png", check_existing=False); im.name = "faceseq_" + leo.name; im.source = "SEQUENCE"; nd.image = im
    u = nd.image_user; u.frame_duration, u.frame_start, u.frame_offset, u.use_auto_refresh, u.use_cyclic = len(used), 1, 0, True, False; return im


def curves():
    """all curves of the file. Blender 5 keeps them in the layers of an action"""
    return [c for a in T.bpy.data.actions for l in a.layers for s in l.strips for b in s.channelbags for c in b.fcurves]
def tidy_keys():
    """angles never run the long way round (350 -> 10 degrees); hiding switches hard, everything else runs straight from frame to frame"""
    for c in curves():
        last = None
        for p in c.keyframe_points:
            if "rotation" in c.data_path:
                y = p.co.y
                while last is not None and y - last > pi: y -= 2 * pi
                while last is not None and y - last < -pi: y += 2 * pi
                p.co.y = last = y
            p.interpolation = "CONSTANT" if "hide" in c.data_path else "LINEAR"


def check_motion(X):
    """plays the finished keys and measures every frame"""
    leo, sc = X["leo"], T.bpy.context.scene; P = {}; E = {s: [] for s in "RL"}; bad = []; top = T.A.Solid([o for o in meshes(X["table"]) if "_top" in o.name]); deep = {}; body = {}; cuff = {}; RH = T.RH
    for f in range(1, FRAMES + 1):
        sc.frame_set(f); T.A.upd()
        for o in meshes(leo.root):
            if "_shown" not in o.name: P.setdefault(o.name, []).append([o.matrix_world @ T.V(*c) for c in o.bound_box])
        for s in "RL":
            sh, e, w = (q.matrix_world.translation for q in (leo.arms[s], leo.elbows[s], leo.props["hand" + s])); d = (w - sh).normalized(); p = (e - sh) - d * (e - sh).dot(d); E[s].append(((leo.torso.matrix_world.to_3x3().inverted() @ p).normalized(), p.length))
            q = T.A.hand_pts(leo, s); deep[(f, s)] = top.depth(q)[0]; cuff[(f, s)] = RH.cuff_out(leo, s)
            if f % 6 == 1: body[(f, s)] = T.A.body(leo).depth(q)[0]
    J = []
    for n, L in P.items():
        if len(L) < FRAMES: continue                       # a second hand shape that is only shown for a while
        L = np.array(L, float); step = np.linalg.norm(np.diff(L, axis=0), axis=2).max(1); change = np.linalg.norm(np.diff(L, 2, axis=0), axis=2).max(1); J.append((round(float(change.max()), 3), int(change.argmax()) + 2, round(float(step.max()), 3), n))
    J.sort(reverse=True); print("CHECK sudden change of speed (biggest first: change, frame, fastest step, part):", J[:4])
    if J[0][0] > LIMIT["jump"]: bad.append(f"jump at frame {J[0][1]}: {J[0][3]} changes its speed by {J[0][0]} (limit {LIMIT['jump']})")
    turn = {}
    for s in "RL":
        a = [(degrees(acos(max(-1, min(1, u.dot(v))))) if min(k, l) > .06 else 0, i + 2) for i, ((u, k), (v, l)) in enumerate(zip(E[s], E[s][1:]))]; turn[s] = max(a); print(f"CHECK elbow {s}: turns at most {turn[s][0]:.1f} degrees from one frame to the next, at frame {turn[s][1]}")      # an almost straight arm has no side the elbow could flip to
        if turn[s][0] > LIMIT["elbow"]: bad.append(f"elbow {s} flips at frame {turn[s][1]}: {turn[s][0]:.0f} degrees")
    for what, D, lim in (("table", deep, LIMIT["table"]), ("own body", body, LIMIT["body"])):
        (f, s), v = max(D.items(), key=lambda q: q[1]); print(f"CHECK hand in the {what}: {v:.3f} at most (hand {s}, frame {f})")
        if v > lim: bad.append(f"hand {s} is {v:.3f} inside the {what} at frame {f}")
    (f, s), v = max(cuff.items(), key=lambda q: q[1]); print(f"CHECK hand through its cuff: {v:.3f} (hand {s}, frame {f}); 0 or less = the band runs whole")
    if v > LIMIT["cuff"]: bad.append(f"hand {s} comes through its cuff by {v:.3f} at frame {f}: turn the hand less against the forearm (rest_hand.py)")
    print("CHECK MOTION", "OK" if not bad else "FAULTS: " + "; ".join(bad)); return dict(jumps=J[:8], elbow=turn, table=round(max(deep.values()), 3), body=round(max(body.values()), 3), cuff=round(max(cuff.values()), 3), faults=bad)


if __name__ == "__main__":
    if len(sys.argv) < 2: sys.exit(__doc__)
    out = os.path.abspath(sys.argv[1]).replace("\\", "/"); name = sys.argv[2] if len(sys.argv) > 2 else "s3"; lf = sys.argv[3] if len(sys.argv) > 3 else HERE + "/lips_example.json"
    L = json.load(open(lf, encoding="utf-8")); lips, accents = L.get(name, []), L.get(name + "_accents", []); lips or print(f"NOTE: no mouth shapes for {name} in {lf}: the mouth stays still")
    known = set(load_kit(out) and T.C4.CF.VISEMES); wrong = {v for _, v in lips if v is not None} - known
    if wrong: sys.exit(f"STOP: unknown mouth shapes {sorted(wrong)}; known: {sorted(known)}")
    if lips and lips[-1][0] > FRAMES / FPS: sys.exit("STOP: the lips run longer than the shot")
    X = stage(); sc = T.bpy.context.scene; r = sc.render; r.fps = FPS; sc.frame_start, sc.frame_end = 1, FRAMES
    used = act(X, lips, accents); im = film_the_face(X["leo"], used, out, name); tidy_keys(); rep = check_motion(X)
    r.use_motion_blur = True; r.motion_blur_shutter = .4; r.motion_blur_position = "CENTER"
    sc.frame_set(FRAMES // 2); X["face"] = T.face_point(X["leo"]); light(X); sc.frame_set(1); T.A.upd()
    save(f"{out}/{name}_motion.blend"); im.filepath = f"//{name}_faces/face_0001.png"; T.bpy.ops.wm.save_mainfile(relative_remap=False, compress=True)
    json.dump(dict(shot=name, frames=FRAMES, fps=FPS, lips=lf, **rep), open(f"{out}/{name}_motion.json", "w"), indent=1); sys.exit(1 if rep["faults"] else 0)

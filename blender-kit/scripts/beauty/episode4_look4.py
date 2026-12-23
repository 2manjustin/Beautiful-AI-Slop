"""look4.py : beauty_v3 for scenes of Episode 4 that are not packs yet (stills, raw blends), and the strong police light of the last shot.
  python look4.py SRC.blend OUT_FOLDER SPEC.json      SRC is only read. SPEC: heads, table, off (as in recut4.py), frames=[a,b] or none, police=dict(..) or none, hook="file.py" (changes to the scene before the look)
Police light: a red beam from the street on the left and a blue one from the right, both through a window frame (its shadow lies on wall and people), sweeping. The room goes down under them. RATE full red-blue rounds a second = 2 x RATE changes of colour, always under 3 a second."""
import sys, os, json, time, math, hashlib
H = os.path.dirname(os.path.abspath(__file__)).replace("\\", "/"); L4 = os.path.dirname(H); sys.dont_write_bytecode = True; sys.path[:0] = [H, L4 + "/E2_v3", L4 + "/BEAUTY"]
import bpy, beauty_v3 as B3; from mathutils import Vector; V = Vector
def make_look(S):
    class Look4(B3.Look):
        def __init__(s, *q):
            super().__init__(*q); s.figs = [x for x in s.sc.objects if x.name.endswith("_root") and any(o.name.endswith("_headm") for o in x.children_recursive)]
            if S.get("heads"): s.heads = [(lambda e: sum(e, V((0, 0, 0))) / 8)([x.matrix_world @ V(k) for k in x.bound_box]) for x in s.sc.objects if x.name in S["heads"]]; s.mid = sum(s.heads, V((0, 0, 0))) / len(s.heads)
        def lamp_place(s):
            t = s.sc.objects[S.get("table", "table_hero") + "_top"]; e = [t.matrix_world @ V(k) for k in t.bound_box]; e = sum(e, V((0, 0, 0))) / 8; return V((e.x - .5, e.y + .9, 6.9)), V((e.x, e.y - .1, 2.0))
    return Look4
smooth = lambda x: (lambda u: u * u * (3 - 2 * u))(max(0., min(1., x)))
def police(sc, P):
    """P: start (s), rise (s), rate, power, room (share of the room light that stays), t_still (moment for a one-frame scene)"""
    for o in [o for o in sc.objects if o.name.startswith("pol_")]: bpy.data.objects.remove(o)
    fps, N, rate, pw = sc.render.fps, sc.frame_end, P.get("rate", 1.1), P.get("power", 1.); assert 2 * rate < 3
    aim = V(P.get("aim", (.6, 1.2, 3.0))); LL = []
    fr = bpy.data.materials.new("pol_frame"); fr.use_nodes = True
    for k, x, col, e in (("red", P.get("rx", -5.2), (1., .015, .008), 9000), ("blue", P.get("bx", 6.4), (.012, .07, 1.), 15000)):
        d = bpy.data.lights.new("pol4_" + k, "SPOT"); o = bpy.data.objects.new("pol4_" + k, d); sc.collection.objects.link(o); o.location = (x, P.get("y", -9.8), P.get("z", 4.6)); d.color = col; d.spot_size = math.radians(58); d.spot_blend = .55; d.shadow_soft_size = .07; o.visible_glossy = True; LL.append((k, o, e * pw * P.get(k, 1.)))
        q = (aim - o.location).to_track_quat("-Z", "Y"); c = o.location + q @ V((0, 0, -1.7)); r = .045      # window bars, seen by this lamp only as shadow
        for i in (-1, 0, 1):
            for a in (0, 1):
                s_ = (r, 2.6, .02) if a == 0 else (2.6, r, .02); w = V((i * .56, 0, 0)) if a == 0 else V((0, i * .56, 0)); me = bpy.data.meshes.new("pol_bar"); X = [V((u * s_[0], v * s_[1], 0)) for u, v in ((-.5, -.5), (.5, -.5), (.5, .5), (-.5, .5))]; me.from_pydata([tuple(p) for p in X], [], [(0, 1, 2, 3)]); me.materials.append(fr); b = bpy.data.objects.new(f"pol_bar_{k}{i}{a}", me); sc.collection.objects.link(b); b.rotation_mode = "QUATERNION"; b.rotation_quaternion = q; b.location = c + q @ w; b.visible_camera = b.visible_diffuse = b.visible_glossy = b.visible_transmission = False
    # the room light under it: lamps, world, and the painted glow of walls and wood (one node group)
    lamps = [o for o in sc.objects if o.type == "LIGHT" and not o.name.startswith("pol4_")]; bg = sc.world.node_tree.nodes["Background"].inputs[1]; w0 = bg.default_value; g = bpy.data.node_groups["beauty_pools"]; out = next(n for n in g.nodes if n.type == "GROUP_OUTPUT"); src = out.inputs[0].links[0].from_socket; mu = g.nodes.new("ShaderNodeVectorMath"); mu.operation = "SCALE"; g.links.new(src, mu.inputs[0]); g.links.new(mu.outputs[0], out.inputs[0]); room = P.get("room", .45); E0 = {}
    for f in range(1, N + 1):
        sc.frame_set(f); E0[f] = [o.data.energy for o in lamps]
    for f in range(1, N + 1):
        t = (f - 1) / fps if N > 1 else P["t_still"]; e = smooth((t - P.get("start", .3)) / P.get("rise", .5)); ph = 2 * math.pi * rate * (t - P.get("start", .3)); m = 1 - (1 - room) * e
        for o, v in zip(lamps, E0[f]): o.data.energy = v * m; o.data.keyframe_insert("energy", frame=f)
        bg.default_value = w0 * m; bg.keyframe_insert("default_value", frame=f); mu.inputs["Scale"].default_value = m; mu.inputs["Scale"].keyframe_insert("default_value", frame=f)
        for k, o, v in LL:
            s_ = 1 if k == "red" else -1; o.data.energy = v * e * (.10 + .90 * (.5 + .5 * s_ * math.cos(ph)) ** 1.5); o.data.keyframe_insert("energy", frame=f); a = aim + V((s_ * 1.5 * math.sin(ph), 0, 0)); o.rotation_euler = (a - o.location).to_track_quat("-Z", "Y").to_euler(); o.keyframe_insert("rotation_euler", frame=f)
    return [k for k, *_ in LL], round(2 * rate, 2)
if __name__ == "__main__":
    src, out, S = sys.argv[1].replace("\\", "/"), sys.argv[2].replace("\\", "/"), json.load(open(sys.argv[3])); assert "/E4_v3/" in out + "/" and not os.path.exists(out), "OUT exists"
    bpy.ops.wm.open_mainfile(filepath=src); bpy.context.preferences.filepaths.save_version = 0; sc = bpy.context.scene; w = os.path.basename(out); sc.render.fps = 24
    if S.get("still"): sc.frame_start = sc.frame_end = 1
    if S.get("hook"): import importlib; importlib.import_module(S["hook"][:-3]).run(sc, S)
    log = make_look(S)(w, "look", [k for k in B3.ALL if k not in S.get("off", [])]).go(); print("LOOK", json.dumps(log)[:500])
    if S.get("police"): print("POLICE", police(sc, S["police"]))
    sc.frame_set(1); os.makedirs(out + "/pack"); n = hashlib.md5(f"{w}{time.time()}".encode()).hexdigest()[:10]; bpy.ops.file.pack_all(); bpy.ops.wm.save_as_mainfile(filepath=f"{out}/pack/{n}.blend", relative_remap=False, compress=True)
    json.dump(dict(code=n, frames=sc.frame_end, look="beauty_v3", from_file=src, spec=S, log=log), open(out + "/built.json", "w"), indent=1); print("LOOK4", w, n, sc.frame_end, "frames", flush=True)

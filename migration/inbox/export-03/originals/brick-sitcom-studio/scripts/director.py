"""director.py — render an episode JSON into per-shot PNG frame sequences with Blender (bpy).

Usage (Blender's python, i.e. the venv with `bpy`):
    python director.py EPISODE.json OUTDIR [--shots 1,2] [--preview] [--check] [--stills]

Needs OUTDIR/timing.json from voices.py (run that first; it fixes shot durations to fit dialogue).
--check   validate the episode (marks, cast, props, acts) without rendering
--stills  render only the middle frame of each shot (fast QA)
--preview 480x270, 6 samples
"""
import json, math, os, random, sys, time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

FPS = 12
SIZES = {  # distance, lens, fstop, camera height above head, aim offset below head centre
    "wide": (19.0, 24, 6.0, 3.6, 1.3), "full": (12.0, 30, 4.0, 1.8, 0.9), "medium": (8.6, 40, 2.8, 0.9, 0.25),
    "close": (7.0, 50, 2.0, 0.4, -0.05), "xclose": (4.8, 60, 1.8, 0.2, -0.1),
}
ACTS = {"idle", "talk", "wave", "cheer", "hold", "hold_tray", "type", "point", "gesture", "shrug", "facepalm",
        "slump", "sleep", "walk", "nod", "shake", "eat", "think", "jump", "bow", "cross_arms", "clap", "write", "roll"}
EXPRS = {"smile", "grin", "open", "frown", "flat", "smirk", "worried", "sad", "shock", "angry"}
PROPS = {"tray", "carafe", "teapot", "cards", "note", "letter", "laptop", "plates", "plate", "steamer", "jacket",
         "bowtie", "teacups"}
HELD_ONE_HAND = {"carafe", "teapot", "cards", "note", "letter", "bowtie"}
BROWS = {"smile": "neutral", "grin": "raised", "open": "raised", "frown": "neutral", "flat": "neutral",
         "smirk": "angry", "worried": "worried", "sad": "worried", "shock": "raised", "angry": "angry"}
MOUTH = {"angry": "frown"}


def ease(u):
    u = max(0.0, min(1.0, u))
    return u * u * (3 - 2 * u)


def load(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


# ----------------------------------------------------------------------------- validation (no bpy)
def check(ep, marks=None):
    from cast import CAST
    errs = []
    for i, sh in enumerate(ep["shots"], 1):
        for name, c in sh.get("cast", {}).items():
            if name not in CAST:
                errs.append(f"shot {i}: unknown cast {name}")
            for k in ("at", "to"):
                if k in c and marks is not None and c[k] not in marks:
                    errs.append(f"shot {i}: {name}.{k} unknown mark {c[k]}")
            if c.get("act", "idle") not in ACTS:
                errs.append(f"shot {i}: {name} unknown act {c.get('act')}")
            for k in ("expr", "expr2"):
                if k in c and c[k] not in EXPRS:
                    errs.append(f"shot {i}: {name} unknown {k} {c[k]}")
            if "hold" in c and c["hold"] not in PROPS:
                errs.append(f"shot {i}: {name} unknown hold {c['hold']}")
        for p in sh.get("props", []):
            if p["p"] not in PROPS:
                errs.append(f"shot {i}: unknown prop {p['p']}")
            if marks is not None and p["at"] not in marks:
                errs.append(f"shot {i}: prop at unknown mark {p['at']}")
        for ln in sh.get("lines", []):
            if ln["who"] not in CAST:
                errs.append(f"shot {i}: line by unknown {ln['who']}")
            elif ln["who"] not in sh.get("cast", {}) and not ln.get("offscreen"):
                errs.append(f"shot {i}: {ln['who']} speaks but is not in cast (set offscreen: true)")
        cam = sh.get("cam", {})
        if cam.get("size", "medium") not in SIZES:
            errs.append(f"shot {i}: bad cam size")
        on = cam.get("on")
        for o in ([on] if isinstance(on, str) else (on or [])):
            if o not in sh.get("cast", {}) and (marks is None or o not in marks):
                errs.append(f"shot {i}: cam.on {o} is neither in cast nor a mark")
    return errs


# ----------------------------------------------------------------------------- bpy part
def main():
    args = sys.argv[1:]
    ep_path, out = args[0], args[1]
    flags = set(a for a in args[2:] if a.startswith("--"))
    only = None
    if "--shots" in args:
        only = {int(x) for x in args[args.index("--shots") + 1].split(",")}
    ep = load(ep_path)

    import bpy
    import brick_engine as E
    import figure_hq as FH
    from cast import CAST, look

    preview = "--preview" in flags
    res = (480, 270) if preview else tuple(ep.get("resolution", (960, 540)))
    cam, tgt = E.reset_scene(res=res, fps=FPS, engine="CYCLES", samples=6 if preview else ep.get("samples", 8))
    sc = bpy.context.scene
    sc.cycles.max_bounces = 3; sc.cycles.diffuse_bounces = 2; sc.cycles.glossy_bounces = 2
    sc.cycles.transparent_max_bounces = 2
    sc.render.use_persistent_data = True
    sc.cycles.use_adaptive_sampling = True
    sc.cycles.adaptive_threshold = float(os.environ.get("BRICK_NOISE", "0.04"))
    if os.environ.get("BRICK_SAMPLES"):
        sc.cycles.samples = int(os.environ["BRICK_SAMPLES"])
    S = E.build_restaurant(school=ep.get("school", "IVY HALL"))
    errs = check(ep, E.MARKS)
    if errs:
        print("EPISODE ERRORS:\n  " + "\n  ".join(errs))
        sys.exit(2)
    if "--check" in flags:
        print("CHECK OK", len(ep["shots"]), "shots")
        return

    timing = load(os.path.join(out, "timing.json"))
    P = E.make_props()
    # move prop prototypes into hidden collections to instance them
    proto = {}
    for name, root in P.items():
        if name == "laptop_light":
            continue
        coll = bpy.data.collections.new(f"PROP_{name}")
        objs = [root] + list(root.children_recursive)
        for o in objs:
            for c in list(o.users_collection):
                c.objects.unlink(o)
            coll.objects.link(o)
        root.location = (0, 0, 0)
        proto[name] = coll
    laptop_light_data = P["laptop_light"].data

    figs = {n: FH.Figure(n, look(n)) for n in CAST}
    for f in figs.values():
        f.root.location = (0, 0, -60)

    def instance(pname, parent=None, loc=(0, 0, 0), rot=0.0):
        o = bpy.data.objects.new(f"inst_{pname}", None)
        o.instance_type = "COLLECTION"; o.instance_collection = proto[pname]
        bpy.context.scene.collection.objects.link(o)
        if parent is not None:
            o.parent = parent
        o.location = loc; o.rotation_euler = (0, 0, math.radians(rot))
        return o

    def head_pos(name, root_loc):
        f = figs[name]
        return (root_loc[0], root_loc[1], root_loc[2] + f.head_z * f.scale)

    def facing(rot):
        r = math.radians(rot)
        return (math.sin(r), -math.cos(r))

    def clamp_room(p):
        return (max(-13.4, min(13.4, p[0])), max(-17.5, min(7.5, p[1])), max(0.6, min(11.4, p[2])))

    shots_dir = os.path.join(out, "shots"); os.makedirs(shots_dir, exist_ok=True)
    for si, sh in enumerate(ep["shots"], 1):
        if only and si not in only:
            continue
        tsh = timing["shots"][si - 1]
        N = max(2, int(round(tsh["dur"] * FPS)))
        dur = N / FPS
        rng = random.Random(si * 97)
        t0 = time.time()
        # ---- clean previous shot
        for o in list(bpy.data.objects):
            if o.name.startswith(("inst_", "fx_")):
                bpy.data.objects.remove(o, do_unlink=True)
        for o in bpy.data.objects:
            if o.animation_data:
                o.animation_data_clear()
        for f in figs.values():
            f.root.location = (0, 0, -60)
            f.root.keyframe_insert("location", frame=1)
        E.set_lighting(S, sh.get("light", "day"), sh.get("lantern"))
        night = sh.get("light", "day") != "day"
        laptop_light_data.energy = 60 if night else 6
        # ---- props on tables
        for p in sh.get("props", []):
            m = E.MARKS[p["at"]]
            x, y, z = m["pos"]
            instance(p["p"], None, (x + p.get("dx", 0), y + p.get("dy", 0), z if m["pose"] == "prop" else 0),
                     p.get("rot", 0))
        # ---- confetti fx
        confetti = []
        if sh.get("fx") == "confetti":
            cols = ["#F2C230", "#E8433A", "#3A7BE8", "#4CC36A", "#FFFFFF"]
            cx, cy, cz = head_pos(list(sh["cast"])[0], E.MARKS[list(sh["cast"].values())[0]["at"]]["pos"])
            for k in range(70):
                o = E.box(f"fx_conf{k}", (0.16, 0.02, 0.12), (0, 0, 0), E.mat(f"conf{k % 5}", E.hexc(cols[k % 5]), rough=0.5), bevel=0)
                confetti.append((o, cx + rng.uniform(-5, 5), cy + rng.uniform(-3, 2), rng.uniform(0.6, 1.4), rng.uniform(0, 0.4), rng.uniform(0, 6.28)))
        # ---- per-character setup
        lines = tsh["lines"]  # [{who, start, end}]
        held = {}
        for name, c in sh.get("cast", {}).items():
            f = figs[name]
            if "hold" in c:
                pn = c["hold"]
                if pn in HELD_ONE_HAND and "handR" in f.props:
                    held[name] = instance(pn, f.props["handR"], (0, 0, 0))
                elif pn == "tray":
                    held[name] = instance(pn, f.torso, (0, -0.7, 1.15) if not f.robot else (0, -0.35, 0.65))
                else:
                    held[name] = instance(pn, f.torso, (0, -1.0, 0.9))

        def speaking(name, t):
            for ln in lines:
                if ln["who"] == name and ln["start"] <= t < ln["end"]:
                    return True
            return False

        def current_speaker(t):
            for ln in lines:
                if ln["start"] <= t < ln["end"] + 0.3:
                    return ln["who"]
            return None

        def expr_at(name, c, t):
            e = c.get("expr", "smile")
            if "expr2" in c and t >= c.get("expr2_at", 0.6) * dur:
                e = c["expr2"]
            for ln in lines:
                if ln["who"] == name and t >= ln["end"] and ln.get("after"):
                    e = ln["after"]
                if ln["who"] == name and ln["start"] <= t < ln["end"] and ln.get("expr"):
                    e = ln["expr"]
            return e

        def root_state(name, c, t):
            m = E.MARKS[c["at"]]
            x, y, z = m["pos"]; rot = c.get("rot", m["rot"])
            pose = c.get("pose", m["pose"])
            if "to" in c:
                m2 = E.MARKS[c["to"]]
                w0, w1 = c.get("walk", [0.0, 0.85])
                u = ease((t / dur - w0) / max(0.01, (w1 - w0)))
                x2, y2, z2 = m2["pos"]
                moving = 0 < (t / dur - w0) / max(0.01, w1 - w0) < 1
                ang = math.degrees(math.atan2(x2 - x, -(y2 - y)))
                nx, ny, nz = x + (x2 - x) * u, y + (y2 - y) * u, z + (z2 - z) * u
                if u >= 1:
                    rot = c.get("rot2", m2["rot"]); pose = c.get("pose2", m2["pose"])
                else:
                    rot = ang; pose = "walk" if moving else pose
                x, y, z = nx, ny, nz
            return (x, y, z), rot, pose

        # ---- keyframe all frames
        for fi in range(N):
            t = fi / FPS
            frame = fi + 1
            for name, c in sh.get("cast", {}).items():
                f = figs[name]
                (x, y, z), rot, pose = root_state(name, c, t)
                act = c.get("act", "idle")
                sp = speaking(name, t)
                ph = t * 2 * math.pi
                seed = (sum(map(ord, name)) % 100) / 17.0
                arm = {"L": [0.0, 0.0, 0.0], "R": [0.0, 0.0, 0.0]}
                legs = {"L": 0.0, "R": 0.0}
                head = [0.0, 0.0, 0.0]  # pitch, roll, yaw (deg)
                torso = [0.0, 0.0]      # pitch, yaw
                dz = 0.0
                if pose == "sit":
                    legs = {"L": -90.0, "R": -90.0}; z_off = 1.25 - f.hips_z * f.scale if not f.robot else 0.0
                else:
                    z_off = 0.0
                if pose == "walk" or act == "roll":
                    sw = math.sin(t * 2 * math.pi * 1.6)
                    if not f.robot:
                        legs = {"L": 28 * sw, "R": -28 * sw}
                        arm["L"][0] = -18 * sw; arm["R"][0] = 18 * sw
                        dz = abs(math.sin(t * 2 * math.pi * 1.6)) * 0.08
                    else:
                        torso[0] = 3 * sw
                # acts
                if act == "wave":
                    arm["R"] = [-20, -150 + 0 * seed, 0]; arm["R"][1] = -150 + 18 * math.sin(ph * 1.8)
                elif act == "cheer":
                    arm["L"] = [0, 150 + 15 * math.sin(ph * 2.2), 0]; arm["R"] = [0, -150 - 15 * math.sin(ph * 2.2 + 1), 0]
                    dz += max(0, math.sin(ph * 1.6)) * (0.35 if pose != "sit" else 0.12)
                elif act in ("hold", "hold_tray"):
                    if c.get("hold") in HELD_ONE_HAND:
                        arm["R"][0] = -75
                    else:
                        arm["L"][0] = arm["R"][0] = -80
                elif act == "type":
                    arm["L"][0] = -62 + 4 * math.sin(ph * 5 + 1); arm["R"][0] = -62 + 4 * math.sin(ph * 5.5)
                    head[0] = 6
                elif act == "write":
                    arm["R"][0] = -60 + 3 * math.sin(ph * 4); head[0] = 12
                elif act == "point":
                    arm["R"] = [-88, 0, 0]
                elif act == "gesture" or (act == "talk" and sp):
                    arm["R"][0] = -35 - 15 * math.sin(ph * 1.3 + seed)
                    arm["L"][0] = -10 - 6 * math.sin(ph * 1.1)
                elif act == "shrug":
                    k = 0.5 + 0.5 * math.sin(ph * 0.8)
                    arm["L"] = [-30, 25 * k, 0]; arm["R"] = [-30, -25 * k, 0]; head[1] = 10 * k
                elif act == "facepalm":
                    arm["R"] = [-150, 15, 0]; head[0] = 12
                elif act == "slump":
                    torso[0] = 12; head[0] = 18
                elif act == "sleep":
                    torso[0] = 40; head[0] = 25; arm["L"][0] = arm["R"][0] = -70
                elif act == "nod":
                    head[0] = 10 * math.sin(ph * 2.0)
                elif act == "shake":
                    head[2] = 18 * math.sin(ph * 2.5)
                elif act == "eat":
                    k = max(0, math.sin(ph * 1.2))
                    arm["R"][0] = -40 - 90 * k; head[0] = -5 * k
                elif act == "think":
                    arm["R"] = [-125, 20, 0]; head[1] = 8; head[0] = -5
                elif act == "jump":
                    dz += max(0, math.sin(ph * 1.5)) * 0.8
                    arm["L"] = [0, 120, 0]; arm["R"] = [0, -120, 0]
                elif act == "bow":
                    torso[0] = 30 * ease(t / max(0.5, dur * 0.5)); head[0] = 10
                elif act == "cross_arms":
                    arm["L"] = [-40, 0, -18]; arm["R"] = [-40, 0, 18]; torso[0] -= 3
                elif act == "clap":
                    k = abs(math.sin(ph * 3))
                    arm["L"] = [-75, 0, -25 * k]; arm["R"] = [-75, 0, 25 * k]
                # idle life
                torso[0] += 1.2 * math.sin(ph * 0.5 + seed)
                head[2] += 4 * math.sin(ph * 0.33 + seed)
                # looking
                spk = current_speaker(t)
                look_at = c.get("look_at")
                if look_at is None and spk and spk != name and spk in sh.get("cast", {}):
                    look_at = spk
                if "look" in c:
                    head[2] += c["look"]
                elif look_at and look_at in sh.get("cast", {}) and pose != "walk":
                    (ox, oy, _), _, _ = root_state(look_at, sh["cast"][look_at], t)
                    want = math.degrees(math.atan2(ox - x, -(oy - y)))
                    rel = (want - rot + 180) % 360 - 180
                    head[2] += max(-55, min(55, rel))
                if sp:
                    head[0] += 3 * math.sin(ph * 2.7)
                # apply
                f.root.location = (x, y, z + z_off + dz)
                f.root.rotation_euler = (0, 0, math.radians(rot))
                f.root.keyframe_insert("location", frame=frame)
                f.root.keyframe_insert("rotation_euler", frame=frame)
                for side in ("L", "R"):
                    if side in f.arms:
                        a = arm[side]
                        f.arms[side].rotation_euler = (math.radians(a[0]), math.radians(a[1]), math.radians(a[2]))
                        f.arms[side].keyframe_insert("rotation_euler", frame=frame)
                    if side in f.legs:
                        f.legs[side].rotation_euler = (math.radians(legs[side]), 0, 0)
                        f.legs[side].keyframe_insert("rotation_euler", frame=frame)
                f.torso.rotation_euler = (math.radians(torso[0]), 0, math.radians(torso[1]))
                f.torso.keyframe_insert("rotation_euler", frame=frame)
                f.head.rotation_euler = (math.radians(head[0]), math.radians(head[1]), math.radians(head[2]))
                f.head.keyframe_insert("rotation_euler", frame=frame)
                # held prop stays upright when held in hand
                if name in held and c.get("hold") in HELD_ONE_HAND:
                    held[name].rotation_euler = (math.radians(-arm["R"][0]), 0, 0)
                    held[name].keyframe_insert("rotation_euler", frame=frame)
                # face
                e = expr_at(name, c, t)
                mouth = MOUTH.get(e, e)
                if sp and ((fi // 2) % 2 == 0 or rng.random() < 0.25):
                    mouth = "talk" if e not in ("grin", "shock", "open") else e
                    if e in ("grin", "open") and (fi // 2) % 2 == 1:
                        mouth = "smile"
                brow = BROWS.get(e, "neutral")
                show = {id(o) for o in f.mouths.get(mouth, [])}   # aliases (sad == frown) share objects
                for k, objs in f.mouths.items():
                    for o in objs:
                        o.hide_render = id(o) not in show; o.keyframe_insert("hide_render", frame=frame)
                for k, objs in f.brows.items():
                    for o in objs:
                        o.hide_render = (k != brow); o.keyframe_insert("hide_render", frame=frame)
                fx = set(c.get("fx", []))
                for k, objs in f.extra_toggle.items():
                    for o in objs:
                        o.hide_render = k not in fx; o.keyframe_insert("hide_render", frame=frame)
            # confetti
            for (o, cx, cy, spd, delay, spin) in confetti:
                tt = max(0.0, t - delay)
                o.location = (cx + 0.4 * math.sin(tt * 3 + spin), cy, 10.5 - tt * 3.2 * spd)
                o.rotation_euler = (spin + tt * 4, spin * 0.5 + tt * 3, spin)
                o.keyframe_insert("location", frame=frame); o.keyframe_insert("rotation_euler", frame=frame)
            # camera
            camspec = sh.get("cam", {})
            size = camspec.get("size", "medium")
            dist, lens, fstop, def_h, aim = SIZES[size]
            on = camspec.get("on") or list(sh.get("cast", {}).keys())[:1]
            on = [on] if isinstance(on, str) else on
            pts = []
            for o in on:
                if o in sh.get("cast", {}):
                    (ox, oy, oz), orot, _ = root_state(o, sh["cast"][o], t)
                    pts.append((head_pos(o, (ox, oy, oz)), orot))
                else:
                    m = E.MARKS[o]; pts.append(((m["pos"][0], m["pos"][1], m["pos"][2] + 3.85), m["rot"]))
            hx = sum(p[0][0] for p in pts) / len(pts); hy = sum(p[0][1] for p in pts) / len(pts)
            hz = sum(p[0][2] for p in pts) / len(pts) + camspec.get("aim_dz", 0.0)
            if len(pts) > 1:
                spread = max(math.dist(p[0][:2], (hx, hy)) for p in pts)
                dist = max(dist, spread * 2.6 + 2.0)
            u = ease(t / dur)
            move = camspec.get("move", "static")
            d = dist * camspec.get("dist", 1.0)
            ang = camspec.get("dir") if "dir" in camspec else pts[0][1] + camspec.get("angle", 0)
            if "ots" in camspec and camspec["ots"] in sh.get("cast", {}):
                # 3/4 view from the listener's side: listener ends up at the frame edge, not filling it
                (ox, oy, oz), _, _ = root_state(camspec["ots"], sh["cast"][camspec["ots"]], t)
                ang = math.degrees(math.atan2(ox - hx, -(oy - hy))) + 32 * camspec.get("side", 1)
            hgt = camspec.get("height", def_h)
            if move == "push": d *= 1.0 - 0.22 * u
            elif move == "pull": d *= 0.78 + 0.22 * u
            elif move == "pan_l": ang -= 14 * (u - 0.5)
            elif move == "pan_r": ang += 14 * (u - 0.5)
            elif move == "orbit": ang += 28 * (u - 0.5)
            elif move == "rise": hgt += 2.0 * u
            elif move == "drop": hgt += 2.0 * (1 - u)
            fx_, fy_ = facing(ang)
            if False:
                oname = camspec["ots"]
                (ox, oy, oz), orot, _ = root_state(oname, sh["cast"][oname], t)
                ohx, ohy, ohz = head_pos(oname, (ox, oy, oz))
                vx, vy = hx - ohx, hy - ohy; L = math.hypot(vx, vy) or 1
                vx, vy = vx / L, vy / L
                side = camspec.get("side", 1)
                back = camspec.get("ots_back", 3.4); lat = camspec.get("ots_side", 1.7)
                cpos = (ohx - vx * back + (-vy) * lat * side, ohy - vy * back + vx * lat * side, ohz + 0.7)
            else:
                cpos = (hx + fx_ * d, hy + fy_ * d, hz + hgt)
            if move == "handheld" or camspec.get("shake"):
                cpos = (cpos[0] + 0.05 * math.sin(t * 3.1), cpos[1] + 0.04 * math.sin(t * 2.3 + 1), cpos[2] + 0.04 * math.sin(t * 2.7 + 2))
            cpos = clamp_room(cpos)
            cam.location = cpos; tgt.location = (hx, hy, hz - camspec.get("aim", aim))
            cam.data.lens = camspec.get("lens", lens)
            cam.data.dof.aperture_fstop = camspec.get("fstop", fstop)
            cam.keyframe_insert("location", frame=frame); tgt.keyframe_insert("location", frame=frame)
            cam.data.keyframe_insert("lens", frame=frame)
        # ---- render
        sdir = os.path.join(shots_dir, f"s{si:02d}"); os.makedirs(sdir, exist_ok=True)
        sc.frame_start = 1; sc.frame_end = N
        # ---- "fourth wall": hide set pieces that block the camera's view of any cast member
        blockers = [o for o in bpy.data.objects if o.type == "MESH" and o.name.split("_")[0] in ("family", "b2", "b3", "b4", "chair0", "chair1", "lone", "pillar")
                    and not o.name.endswith(("_table", "_tleg")) and "table" not in o.name]
        for o in blockers:
            o.hide_render = False
        test_frames = sorted({1, max(1, N // 2), N})
        heads = []
        for fr in test_frames:
            sc.frame_set(fr)
            cp = cam.matrix_world.translation.copy()
            for name in sh.get("cast", {}):
                f = figs[name]
                hp = f.head.matrix_world.translation.copy()
                heads.append((cp, hp))
                heads.append((cp, (hp + f.torso.matrix_world.translation) * 0.5))
        from mathutils import Vector
        def seg_hits_box(p0, p1, bb_min, bb_max):
            d = p1 - p0; t0, t1 = 0.0, 1.0
            for ax in range(3):
                if abs(d[ax]) < 1e-9:
                    if p0[ax] < bb_min[ax] or p0[ax] > bb_max[ax]:
                        return False
                else:
                    a_ = (bb_min[ax] - p0[ax]) / d[ax]; b_ = (bb_max[ax] - p0[ax]) / d[ax]
                    if a_ > b_: a_, b_ = b_, a_
                    t0 = max(t0, a_); t1 = min(t1, b_)
                    if t0 > t1:
                        return False
            return t1 > 0.0 and t0 < 0.97
        hidden = 0
        for o in blockers:
            cs = [o.matrix_world @ Vector(c) for c in o.bound_box]
            mn = Vector((min(c.x for c in cs), min(c.y for c in cs), min(c.z for c in cs)))
            mx = Vector((max(c.x for c in cs), max(c.y for c in cs), max(c.z for c in cs)))
            if any(seg_hits_box(p0, p1, mn, mx) for p0, p1 in heads):
                o.hide_render = True; hidden += 1
        if "--stills" in flags:
            mid = max(1, N // 2)
            sc.frame_set(mid)
            print(f"  shot {si}: cam={tuple(round(v, 2) for v in cam.matrix_world.translation)} tgt={tuple(round(v, 2) for v in tgt.location)} hidden={hidden}")
            sc.render.filepath = os.path.join(out, "stills", f"s{si:02d}.png")
            bpy.ops.render.render(write_still=True)
        else:
            sc.render.filepath = os.path.join(sdir, "")
            bpy.ops.render.render(animation=True)
        print(f"SHOT {si}/{len(ep['shots'])} frames={N} took {time.time() - t0:.0f}s", flush=True)
    print("DONE")


if __name__ == "__main__":
    main()

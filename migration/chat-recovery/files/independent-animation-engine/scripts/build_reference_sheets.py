"""Reference sheets rendered FROM THE FROZEN 3-D MODELS (never from generated images).

  xvfb-run -a blender -b -P scripts/build_reference_sheets.py -- OUTDIR [--ids CHAR_01,CHAR_02] \
        [--sheets turnaround,expressions,visemes,poses,motion,materials,scale,interaction] [--cell 512] [--samples 12]

Per character: OUTDIR/<ID>/<ID>_{turnaround,expressions,visemes,poses,motion_walk,motion_sit,motion_celebrate,materials}.png
Cast-wide:     OUTDIR/cast_scale.png, OUTDIR/cast_interactions.png
Every sheet is stamped with the character's lock fingerprint so a sheet can always be traced to the model it came from.
Sheet regions marked PROPOSED (back/top views) show geometry the original lineup never showed.
"""
import bpy, sys, os, math, json
from mathutils import Vector
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, ROOT); os.environ["MIOOTH_ROOT"] = ROOT
from engine import assets, lighting, face, motion
from PIL import Image, ImageDraw, ImageFont

argv = sys.argv[sys.argv.index("--") + 1:]
OUT = os.path.abspath(argv[0])
opt = {argv[i]: argv[i + 1] for i in range(1, len(argv) - 1) if argv[i].startswith("--")}
IDS = opt.get("--ids", "CHAR_01,CHAR_02,CHAR_03,CHAR_04").split(",")
SHEETS = opt.get("--sheets", "turnaround,expressions,visemes,poses,motion,materials,scale,interaction").split(",")
CELL = int(opt.get("--cell", 512)); SAMPLES = int(opt.get("--samples", 12))
CANON = json.load(open(os.path.join(ROOT, "canon", "characters.json")))
TMP = os.path.join(OUT, "_cells"); os.makedirs(TMP, exist_ok=True)
R = math.radians


def font(sz):
    for p in ("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"):
        if os.path.exists(p): return ImageFont.truetype(p, sz)
    return ImageFont.load_default()


# ------------------------------------------------------------------ scene
def fresh():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    face._TIMELINE.clear()
    sc = bpy.context.scene
    lighting.apply("studio_sheet", ROOT, target=(0, 0, 1.0)); Q = lighting.quality("sheet", ROOT); lighting.tune(Q)
    sc.eevee.taa_render_samples = SAMPLES; sc.eevee.use_ssr = False
    bpy.ops.mesh.primitive_plane_add(size=40); fl = bpy.context.object; fl.name = "sheet_floor"
    m = bpy.data.materials.new("sheet_floor"); m.use_nodes = True
    m.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.62, 0.62, 0.64, 1); fl.data.materials.append(m)
    w = bpy.context.scene.world
    if w and w.use_nodes:
        bg = w.node_tree.nodes.get("Background")
        if bg: bg.inputs["Color"].default_value = (0.7, 0.71, 0.74, 1)
    cam = bpy.data.objects.new("sheet_cam", bpy.data.cameras.new("sheet_cam")); sc.collection.objects.link(cam); sc.camera = cam
    cam.data.type = 'ORTHO'; cam.data.clip_end = 100
    return sc, cam


def aim(cam, target, az, el=0.0, dist=8.0, scale=2.2):
    """az: degrees around the character, 0 = front (character faces -Y), +90 = from the character's LEFT (+X)."""
    d = Vector((math.sin(R(az)) * math.cos(R(el)), -math.cos(R(az)) * math.cos(R(el)), math.sin(R(el))))
    cam.location = Vector(target) + d * dist
    cam.rotation_euler = (-d).to_track_quat('-Z', 'Y').to_euler()
    cam.data.ortho_scale = scale


def shot(sc, name, w, h, frame=1):
    sc.frame_set(frame); sc.render.resolution_x, sc.render.resolution_y = w, h
    p = os.path.join(TMP, name + ".png"); sc.render.filepath = p
    bpy.ops.render.render(write_still=True); return p


def reset_pose(rig):
    if rig.animation_data: rig.animation_data.action = None
    face._TIMELINE.pop(rig.name, None)
    for pb in rig.pose.bones:
        pb.location = (0, 0, 0); pb.rotation_euler = (0, 0, 0); pb.rotation_quaternion = (1, 0, 0, 0); pb.scale = (1, 1, 1)
    rig.location = (0, 0, 0); rig.rotation_euler = (0, 0, 0)


def head_center(rig):
    return Vector((rig.location.x, rig.location.y, (rig["dim_hair_top"] + rig["dim_chin"]) / 2))


def grid(cells, cols, title, sub, out, labels_bottom=True):
    """cells: list of (png path, label). Writes the sheet with header + footer."""
    ims = [Image.open(p).convert("RGB") for p, _ in cells]; cw, ch = ims[0].size
    rows = -(-len(ims) // cols); head = 92; lab = 40 if labels_bottom else 0; foot = 34
    S = Image.new("RGB", (cols * cw, head + rows * (ch + lab) + foot), (245, 244, 240)); D = ImageDraw.Draw(S)
    D.text((18, 12), title, fill=(20, 20, 24), font=font(34)); D.text((18, 56), sub, fill=(70, 70, 80), font=font(18))
    for i, (im, (_, label)) in enumerate(zip(ims, cells)):
        x, y = (i % cols) * cw, head + (i // cols) * (ch + lab); S.paste(im, (x, y))
        col = (170, 30, 30) if "PROPOSED" in label else (30, 30, 36)
        D.text((x + 10, y + ch + 8), label, fill=col, font=font(20))
    D.text((18, S.size[1] - foot + 6), FOOT, fill=(90, 90, 100), font=font(15))
    os.makedirs(os.path.dirname(out), exist_ok=True); S.save(out); print("SHEET", out)


def lockinfo(cid):
    L = json.load(open(os.path.join(ROOT, "assets", "characters", cid, "lock.json")))
    return L.get("fingerprint", "?")[:12], L.get("status", "?")


# ------------------------------------------------------------------ per-character sheets
TURN = [(0, 0, "front"), (45, 0, "3/4 front (left)"), (90, 0, "left side"), (-90, 0, "right side"),
        (135, 0, "3/4 back - PROPOSED"), (180, 0, "back - PROPOSED"), (0, 89, "top - PROPOSED")]
POSES = [("rest", {}, 0.1, "neutral"), ("wave", {}, 0.75, "happy"), ("point", {}, 0.8, "determined"), ("think", {}, 1.0, "thinking"),
         ("cross_arms", {}, 1.0, "frustrated"), ("celebrate", {"jump": False}, 0.55, "excited"), ("dejected", {}, 1.2, "sad"),
         ("reach", {}, 0.55, "neutral"), ("carry_pose", {}, 0.6, "neutral"), ("talk", {}, 0.7, "talking"),
         ("laugh", {}, 0.5, "laughing"), ("exhausted", {}, 1.6, "exhausted")]

for cid in IDS:
    fp, status = lockinfo(cid); name = CANON["characters"][cid].get("name", cid)
    FOOT = f"{cid} {name}  |  model lock {fp} ({status})  |  rendered from assets/characters/{cid}/{cid}.blend by scripts/build_reference_sheets.py"
    od = os.path.join(OUT, cid)

    def load():
        sc, cam = fresh(); rig, body, coll = assets.load_character(cid, ROOT); return sc, cam, rig, body

    if "turnaround" in SHEETS:
        sc, cam, rig, body = load(); cells = []
        face.set_face(rig, 1, "neutral")
        for az, el, lab in TURN:
            aim(cam, (0, 0, 0.95), az, el, scale=2.15 if el < 80 else 1.2)
            if el >= 80: cam.location = (0, 0, 8); cam.rotation_euler = (0, 0, 0)
            cells.append((shot(sc, f"{cid}_turn_{az}_{el}", CELL, int(CELL * 1.5)), lab))
        grid(cells, 7, f"{cid} - {name} - TURNAROUND", "Orthographic. Lineup is canon; back/top views show proposed geometry the lineup never showed.", os.path.join(od, f"{cid}_turnaround.png"))

    if "expressions" in SHEETS or "visemes" in SHEETS:
        sc, cam, rig, body = load(); idx = face.index(cid, ROOT); hc = head_center(rig)
        aim(cam, hc, 12, 4, scale=(rig["dim_hair_top"] - rig["dim_chin"]) * 1.55)
        if "expressions" in SHEETS:
            cells = []
            for k, e in enumerate(idx["upper"]):
                face.set_face(rig, k + 1, e); cells.append((shot(sc, f"{cid}_expr_{e}", CELL // 2 + 64, CELL // 2 + 64, k + 1), e))
            grid(cells, 7, f"{cid} - {name} - EXPRESSIONS", "Face = 2-D decal atlas on the rigid head (assets/characters/<ID>/face). Upper (eyes+brows) and mouth layers switch independently.", os.path.join(od, f"{cid}_expressions.png"))
        if "visemes" in SHEETS:
            cells = []; reset_pose(rig)
            vis = [k.split(":")[1] for k in idx["mouth"] if k.startswith("viseme:")]
            for k, v in enumerate(vis):
                fr = 200 + k; face.set_expression(rig, fr, "neutral"); face.set_mouth(rig, fr, f"viseme:{v}")
                cells.append((shot(sc, f"{cid}_vis_{v}", CELL // 2 + 64, CELL // 2 + 64, fr), f"viseme {v}"))
            grid(cells, 9, f"{cid} - {name} - MOUTH / LIP-SYNC", "Rhubarb-compatible viseme set: X rest, A MBP, B most consonants, C EH/AE, D AA, E AO/ER, F UW/OW/W, G F/V, H L.", os.path.join(od, f"{cid}_visemes.png"))

    if "poses" in SHEETS:
        cells = []
        for k, (mname, params, t, expr) in enumerate(POSES):
            sc, cam, rig, body = load(); a = motion.Actor(rig, ROOT); motion.REGISTRY[mname](a, 1, **params)
            fr = 1 + a.f(t); face.set_face(rig, fr, expr)
            aim(cam, (0, 0, 1.0), 28, 6, scale=2.4)
            cells.append((shot(sc, f"{cid}_pose_{mname}", CELL, int(CELL * 1.25), fr), f"{mname} ({expr})"))
        grid(cells, 6, f"{cid} - {name} - POSES", "Poses are sampled from the motion library (animations/library.json) on the frozen rig - rigid parts, no deformation.", os.path.join(od, f"{cid}_poses.png"))

    if "motion" in SHEETS:
        # walk: side view, 8 samples over one full stride cycle, camera follows the root
        sc, cam, rig, body = load(); a = motion.Actor(rig, ROOT)
        end = motion.REGISTRY["walk"](a, 1, to=(4.0, 0.0), settle=False); n = 8
        # sample the steady part of the cycle
        half = a.f(a.p["step_time"]); f0 = 1 + a.f(1.0) + half
        cells = []
        for i in range(n):
            fr = int(f0 + i * (2 * half) / n); sc.frame_set(fr)
            aim(cam, (rig.location.x, rig.location.y, 0.95), -90 + 90, 0, scale=2.3)   # character walks toward +X: view from -Y side
            cam.location = Vector((rig.location.x, -8, 0.95)); cam.rotation_euler = (R(90), 0, 0)
            cells.append((shot(sc, f"{cid}_walk_{i}", CELL // 2 + 96, int(CELL * 1.1), fr), f"f{fr}"))
        grid(cells, n, f"{cid} - {name} - WALK CYCLE", f"profile tempo {a.p['tempo']}, stride {a.p['stride_deg']} deg, arm swing {a.p['arm_swing_deg']} deg, step {a.p['step_time']} s. Contact -> passing -> contact. Rigid legs: hips drop instead of knees bending.", os.path.join(od, f"{cid}_motion_walk.png"))
        # sit down + stand up
        sc, cam, rig, body = load(); a = motion.Actor(rig, ROOT)
        bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0.42, 0.225)); bpy.context.object.scale = (0.7, 0.5, 0.45)
        e1 = motion.REGISTRY["sit_down"](a, 1, seat_height=0.45); e2 = motion.REGISTRY["stand_up"](a, e1 + 8)
        frs = [int(1 + (e2 - 1) * i / 7) for i in range(8)]; cells = []
        for fr in frs:
            aim(cam, (0, 0, 0.9), 70, 4, scale=2.3)
            cells.append((shot(sc, f"{cid}_sit_{fr}", CELL // 2 + 96, int(CELL * 1.1), fr), f"f{fr}"))
        grid(cells, 8, f"{cid} - {name} - SIT DOWN / STAND UP", "Anticipation (look + lean), controlled descent, settle; rise leads with the chest.", os.path.join(od, f"{cid}_motion_sit.png"))
        # celebrate
        sc, cam, rig, body = load(); a = motion.Actor(rig, ROOT); face.set_face(rig, 1, "excited")
        e = motion.REGISTRY["celebrate"](a, 1); frs = [int(1 + (e - 1) * i / 7) for i in range(8)]; cells = []
        for fr in frs:
            aim(cam, (0, 0, 1.05), 20, 4, scale=2.6)
            cells.append((shot(sc, f"{cid}_cel_{fr}", CELL // 2 + 96, int(CELL * 1.1), fr), f"f{fr}"))
        grid(cells, 8, f"{cid} - {name} - CELEBRATE", "Anticipation crouch -> arms up (outward V) -> follow-through -> settle.", os.path.join(od, f"{cid}_motion_celebrate.png"))

    if "materials" in SHEETS:
        sc, cam, rig, body = load(); face.set_face(rig, 1, "neutral"); cells = []
        aim(cam, (0, 0, rig["dim_torso_top"] - 0.15), 25, 5, scale=0.75); cells.append((shot(sc, f"{cid}_mat_torso", CELL, CELL), "torso / outfit detail"))
        aim(cam, (0, 0, rig["dim_torso_top"] - 0.15), 160, 5, scale=0.75); cells.append((shot(sc, f"{cid}_mat_back", CELL, CELL), "back detail - PROPOSED"))
        aim(cam, (0, 0, 0.12), 35, 12, scale=0.6); cells.append((shot(sc, f"{cid}_mat_shoes", CELL, CELL), "legs / shoes"))
        aim(cam, head_center(rig), 30, 8, scale=0.62); cells.append((shot(sc, f"{cid}_mat_hair", CELL, CELL), "hair / head"))
        # palette chips
        pal = CANON["characters"][cid]["palette"]; chips = Image.new("RGB", (CELL, CELL), (245, 244, 240)); D = ImageDraw.Draw(chips)
        for i, (k, hx) in enumerate(pal.items()):
            y = 14 + i * min(56, (CELL - 20) // max(1, len(pal)))
            D.rectangle((14, y, 84, y + 44), fill=hx, outline=(40, 40, 40)); D.text((96, y + 10), f"{k}  {hx}", fill=(20, 20, 24), font=font(20))
        cp = os.path.join(TMP, f"{cid}_chips.png"); chips.save(cp); cells.append((cp, "canon palette (from lineup swatches)"))
        grid(cells, 5, f"{cid} - {name} - MATERIALS", "Colours are the lineup swatches (canon/characters.json); fabric patterns are procedural (engine/util.py).", os.path.join(od, f"{cid}_materials.png"))

# ------------------------------------------------------------------ cast sheets
FOOT = "MIOOTH cast  |  rendered from the frozen models by scripts/build_reference_sheets.py  |  lineup (references/original-character-lineup) is canon"
if "scale" in SHEETS:
    sc, cam = fresh(); rigs = {}
    xs = {"CHAR_01": -1.65, "CHAR_02": -0.55, "CHAR_03": 0.55, "CHAR_04": 1.65}
    for cid, x in xs.items():
        rig, body, coll = assets.load_character(cid, ROOT); rig.location.x = x; rigs[cid] = rig; face.set_face(rig, 1, "neutral")
    W, H = 1800, 1000; k = 4.6 / W
    aim(cam, (0, 0, 1.0), 0, 0, scale=W * k)
    p = shot(sc, "cast_scale", W, H); im = Image.open(p).convert("RGB"); D = ImageDraw.Draw(im)
    def zpx(z): return int(H / 2 - (z - 1.0) / k)
    for z10 in range(0, 21, 5):
        z = z10 / 10; y = zpx(z); D.line((0, y, W, y), fill=(120, 120, 130), width=1); D.text((6, y - 18), f"{z:.1f} m", fill=(60, 60, 70), font=font(15))
    for cid, rig in rigs.items():
        x = int(W / 2 + rig.location.x / k); top = rig["dim_hair_top"]; y = zpx(top)
        D.line((x - 120, y, x + 120, y), fill=(200, 40, 40), width=2)
        D.text((x - 110, y - 46), f"{cid}  {top:.3f} m", fill=(170, 30, 30), font=font(20))
        D.text((x - 110, H - 40), CANON["characters"][cid].get("name", ""), fill=(20, 20, 24), font=font(20))
    out = os.path.join(OUT, "cast_scale.png"); im.save(out); print("SHEET", out)

if "interaction" in SHEETS:
    cells = []
    # 1 hug: Mother hugs Protagonist
    sc, cam = fresh(); r1, *_ = assets.load_character("CHAR_01", ROOT); r2, *_ = assets.load_character("CHAR_02", ROOT)
    r1.location = (0, -0.3, 0); r1.rotation_euler.z = R(180); r2.location = (0, 0.3, 0)
    a1, a2 = motion.Actor(r1, ROOT), motion.Actor(r2, ROOT)
    e = motion.REGISTRY["hug"](a2, 1, other=a1, duration=1.5); motion.REGISTRY["hug"](a1, 1, other=a2, duration=1.5)
    face.set_face(r1, 1, "happy"); face.set_face(r2, 1, "proud")
    aim(cam, (0, 0, 1.0), 70, 6, scale=2.6); cells.append((shot(sc, "int_hug", CELL, int(CELL * 1.1), 1 + a2.f(1.0)), "hug (CHAR_02 + CHAR_01)"))
    # 2 comfort: Grandmother comforts seated Protagonist
    sc, cam = fresh(); r1, *_ = assets.load_character("CHAR_01", ROOT); r3, *_ = assets.load_character("CHAR_03", ROOT)
    bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0.42, 0.225)); bpy.context.object.scale = (0.7, 0.5, 0.45)
    a1, a3 = motion.Actor(r1, ROOT), motion.Actor(r3, ROOT); motion.REGISTRY["seated"](a1, 1, seat_height=0.45)
    r3.location = (0.62, 0.05, 0); r3.rotation_euler.z = R(-75)
    motion.REGISTRY["comfort_shoulder"](a3, 1, hand="R", duration=2.0); face.set_face(r1, 1, "sad"); face.set_face(r3, 1, "happy")
    aim(cam, (0.3, 0, 0.9), -25, 6, scale=2.4); cells.append((shot(sc, "int_comfort", CELL, int(CELL * 1.1), 1 + a3.f(1.0)), "comfort (CHAR_03 -> seated CHAR_01)"))
    # 3 conversation: Grandfather and Protagonist face each other
    sc, cam = fresh(); r1, *_ = assets.load_character("CHAR_01", ROOT); r4, *_ = assets.load_character("CHAR_04", ROOT)
    r1.location = (-0.45, 0, 0); r1.rotation_euler.z = R(90); r4.location = (0.45, 0, 0); r4.rotation_euler.z = R(-90)
    a1, a4 = motion.Actor(r1, ROOT), motion.Actor(r4, ROOT); motion.REGISTRY["talk"](a4, 1, duration=2.0); motion.REGISTRY["listen"](a1, 1, duration=2.0)
    face.set_face(r4, 1, "talking"); face.set_face(r1, 1, "listening")
    aim(cam, (0, 0, 1.0), -20, 4, scale=2.6); cells.append((shot(sc, "int_talk", CELL, int(CELL * 1.1), 1 + a4.f(0.7)), "talk: CHAR_04 -> CHAR_01"))
    # 4 family celebration
    sc, cam = fresh(); rs = {}
    for cid, (x, y, h) in {"CHAR_01": (0, 0, 0), "CHAR_02": (-0.9, 0.35, 30), "CHAR_03": (0.85, 0.35, -30), "CHAR_04": (1.6, 0.6, -40)}.items():
        r, *_ = assets.load_character(cid, ROOT); r.location = (x, y, 0); r.rotation_euler.z = R(h); rs[cid] = motion.Actor(r, ROOT)
    for k_, (cid, a) in enumerate(rs.items()):
        if cid == "CHAR_04": motion.REGISTRY["laugh"](a, 1); face.set_face(a.rig, 1, "laughing")
        else: motion.REGISTRY["celebrate"](a, 1 + k_ * 2, jump=False); face.set_face(a.rig, 1, "excited")
    aim(cam, (0.35, 0.3, 0.95), 0, 20, scale=4.3); cells.append((shot(sc, "int_family", CELL, int(CELL * 1.1), 1 + rs["CHAR_01"].f(0.6)), "family celebration"))
    grid(cells, 2, "CAST - INTERACTIONS", "Contact poses from the motion library. QC checks intersections every frame.", os.path.join(OUT, "cast_interactions.png"))
print("DONE")

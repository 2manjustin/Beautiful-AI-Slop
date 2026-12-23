"""set_ep2.py — Episode 2 ("Side quest: the SAT") set hooks (owned by the EP2 agent).

Two sets share one episode JSON:
  * restaurant (default): E.build_restaurant + extra standing marks for the two-shots.
  * classroom  (env EP2_SET=classroom): the restaurant is built (so every mark/light the director expects exists),
    then its geometry is removed and an SAT exam hall is built in the same footprint, with seated extras.
Render restaurant shots and classroom shots in two director runs (--shots).
extra_props swaps a few prop prototypes for EP2-specific ones (same names, so the director's checker accepts them):
  cards -> "UBIQUITOUS" vocab card, note -> receipt "$48.60", letter -> phone, jacket -> SAT prep book,
  steamer -> worksheet papers (flat), bowtie -> pencil.
"""
import math, os, random
import bpy

CLASS_MARKS = {}


def _marks(E):
    # restaurant two-shot marks (in front of the family booth, pennant behind)
    E.mark("ep2_l", -1.4, -1.2, 12)
    E.mark("ep2_r", 1.2, -1.2, -12)
    # QA: wider two-shot marks, turned toward each other so held props cross the frame instead of pointing at the lens
    E.mark("ep2_l2", -1.55, -1.2, 28)
    E.mark("ep2_r2", 1.55, -1.2, -28)
    E.mark("ep2_row_l", -5.2, 1.0, 14)
    E.mark("ep2_row_c", -1.8, 0.4, 0)
    E.mark("ep2_row_r", 1.6, 1.0, -14)
    E.mark("ep2_gma_side", -8.0, 2.2, 28)
    E.mark("ep2_mom_side", -1.7, 3.3, -40)
    # classroom marks
    E.mark("cls_leo", 0.0, 0.0, 0, "sit")
    E.mark("cls_desk", 0.0, -1.55, 0, "prop", 2.1)
    E.mark("cls_clock", 0.0, 11.3, 0, "stand", 8.6 - 3.85)


def _loc_fcurves(o):
    """location f-curves {index: fcurve} for legacy and layered (Blender 4.4+/5) actions."""
    ad = o.animation_data
    if not ad or not ad.action:
        return {}
    act = ad.action
    curves = []
    try:
        curves = list(act.fcurves)
    except AttributeError:
        try:
            from bpy_extras import anim_utils
            cb = anim_utils.action_get_channelbag_for_slot(act, ad.action_slot)
            curves = list(cb.fcurves) if cb else []
        except Exception:
            for ly in act.layers:
                for st in ly.strips:
                    for cb in st.channelbags:
                        curves += list(cb.fcurves)
    return {c.array_index: c for c in curves if c.data_path == "location"}


def _confetti_guard(scene, *args):
    """QA (fix agent): keep director confetti (fx_conf*) from ever crossing a face.
    Each piece falls straight down a fixed (x, y) column (+-0.4 sway). If that column lies between the camera and any
    cast head (checked against the camera at the first/middle/last frame of the push), the whole column is moved
    behind the heads (y 2.0-2.9), so the piece reads as background confetti and never covers a face.
    Runs on the first frame_set after the director has keyframed the shot; idempotent (tags the pieces)."""
    objs = [o for o in bpy.data.objects if o.name.startswith("fx_conf") and o.animation_data and o.animation_data.action]
    todo = [o for o in objs if not o.get("ep2_guard")]
    if not todo:
        return
    heads = []
    for o in bpy.data.objects:
        if o.type == "EMPTY" and o.name.endswith("_head") and not o.name.startswith("STU"):
            p = o.matrix_world.translation
            if p.z > 0.5:
                heads.append((p.x, p.y))
    if not heads:
        return
    cam = bpy.data.objects.get("cam")
    cams = []
    if cam is not None:
        fc = _loc_fcurves(cam)
        if 0 in fc and 1 in fc:
            f0, f1 = fc[0].range()
            for fr in (f0, (f0 + f1) / 2, f1):
                cams.append((fc[0].evaluate(fr), fc[1].evaluate(fr)))
        else:
            cams.append((cam.matrix_world.translation.x, cam.matrix_world.translation.y))
    R_FACE, PIECE, SWAY = 1.3, 0.15, 0.45
    y_back = max(h[1] for h in heads) + 1.0
    moved = 0
    for k, o in enumerate(todo):
        fcs = _loc_fcurves(o)
        if 0 not in fcs or 1 not in fcs:
            o["ep2_guard"] = 1
            continue
        xs = [kp.co[1] for kp in fcs[0].keyframe_points]
        yp = sum(kp.co[1] for kp in fcs[1].keyframe_points) / max(1, len(fcs[1].keyframe_points))
        xp = (min(xs) + max(xs)) / 2
        half = (max(xs) - min(xs)) / 2
        risky = False
        for (cx, cy) in cams:
            for (fx, fy) in heads:
                if yp >= fy + 0.9 or yp <= cy + 0.05 or fy <= cy:
                    continue
                s = (yp - cy) / (fy - cy)
                xl = cx + (fx - cx) * s
                if abs(xp - xl) < R_FACE * s + PIECE + max(half, SWAY):
                    risky = True
        if risky:
            ny = y_back + ((k * 0.618) % 1.0) * 0.9
            dy = ny - yp
            for kp in fcs[1].keyframe_points:
                kp.co[1] += dy; kp.handle_left[1] += dy; kp.handle_right[1] += dy
            fcs[1].update()
            moved += 1
        o["ep2_guard"] = 1
    print(f"  ep2 confetti guard: {moved}/{len(todo)} pieces moved behind the faces (heads={len(heads)}, cams={len(cams)})", flush=True)


def _install_confetti_guard():
    for hl in (bpy.app.handlers.frame_change_pre, bpy.app.handlers.frame_change_post):
        for h in list(hl):
            if getattr(h, "__name__", "") == "_confetti_guard":
                hl.remove(h)
    # post: head empties are evaluated for the current frame; the edited f-curves apply from the next evaluation on
    # (the director always frame_sets again before rendering the still / animation).
    bpy.app.handlers.frame_change_post.append(_confetti_guard)


def build(E, ep):
    S = E.build_restaurant(school=ep.get("school", "YALE"))
    _install_confetti_guard()
    _marks(E)
    if os.environ.get("EP2_SET") == "classroom":
        _strip_restaurant(S)
        _classroom(E)
    return S


# ------------------------------------------------------------------ classroom
def _strip_restaurant(S):
    keep = set()
    for k, v in S.items():
        if isinstance(v, list):
            for o in v:
                if hasattr(o, "name"):
                    keep.add(o.name)
        elif hasattr(v, "name"):
            keep.add(v.name)
    for o in list(bpy.data.objects):
        if o.name in ("cam", "cam_target"):
            continue
        if o.name in keep:
            o.hide_render = True; o.hide_viewport = True
            continue
        bpy.data.objects.remove(o, do_unlink=True)


def _figure_spec(rng, shirt, hair, hair_c, skin, girl=False):
    return {"skin": skin, "hair": hair, "hair_color": hair_c, "brow": "#141414", "shirt": shirt,
            "shirt_kind": "fabric", "pants": rng.choice(["#2B3F6B", "#3A3A40", "#4A3B2E"]),
            "shoes": "#1C1C1C", "lashes": girl}


def _classroom(E):
    import figure_hq as FH
    rng = random.Random(7)
    wallc = E.mat("cls_wall", E.hexc("#DCD6CB"), rough=0.85, coat=0.0)
    navy = E.mat("cls_navy", E.hexc("#24345E"), rough=0.6, coat=0.1)
    floor = E.wood_mat("cls_floor", "#B88A55", plank=1.2, axis="Y", rough=0.4, coat=0.4, grain=0.2, var=0.15, seam_dark=0.6)
    trim = E.wood_mat("cls_trim", "#7A4E2C", plank=0.8, axis="X", var=0.15)
    desk_top = E.wood_mat("cls_desk", "#D9B27A", plank=0.9, axis="X", rough=0.35, coat=0.6, var=0.12, seam_dark=0.2)
    metal = E.mat("cls_metal", E.hexc("#8E959C"), rough=0.3, metallic=0.85)
    chair_m = E.mat("cls_chair", E.hexc("#2C3A52"), rough=0.35, coat=0.5)
    paper = E.mat("cls_paper", E.hexc("#F7F4EC"), rough=0.8, coat=0.0)
    ink = E.mat("cls_ink", E.hexc("#3A3A44"), rough=0.6, coat=0.0)
    ceil = E.mat("cls_ceiling", E.hexc("#F1EEE7"), rough=0.9, coat=0.0)
    panel = E.mat("cls_panel", E.hexc("#FFF6E6"), emit=E.hexc("#FFF3DE"), emit_strength=2.0)
    E.box("cls_floor", (30, 34, 0.2), (0, -4, -0.1), floor, bevel=0)
    E.box("cls_ceiling", (30, 34, 0.2), (0, -4, 12.1), ceil, bevel=0)
    E.box("cls_wall_back", (30, 0.3, 12), (0, 11.75, 6), wallc, bevel=0)
    E.box("cls_wall_l", (0.3, 34, 12), (-14.15, -4, 6), wallc, bevel=0)
    E.box("cls_wall_r", (0.3, 34, 12), (14.15, -4, 6), wallc, bevel=0)
    E.box("cls_wall_front", (30, 0.3, 12), (0, -20.5, 6), wallc, bevel=0)
    # navy chair-rail band + wood skirting (as in the original), cork board, pennants, clock
    E.box("cls_band", (30, 0.1, 1.0), (0, 11.55, 3.2), navy, bevel=0)
    for x in (-14.0, 14.0):
        E.box(f"cls_bandside{x}", (0.1, 34, 1.0), (x * 0.99, -4, 3.2), navy, bevel=0)
    E.box("cls_skirt", (30, 0.15, 0.5), (0, 11.55, 0.25), trim, bevel=0.02)
    cork = E.mat("cls_cork", E.hexc("#B98B5A"), rough=0.9, coat=0)
    E.box("cls_board", (6.0, 0.12, 3.0), (-8.0, 11.55, 6.8), trim, bevel=0.04)
    E.box("cls_board_c", (5.6, 0.14, 2.6), (-8.0, 11.55, 6.8), cork, bevel=0)
    for k, c in enumerate(("#F4E27A", "#9FD0F0", "#F7B7A3", "#FFFFFF", "#B9E0A5")):
        E.box(f"cls_memo{k}", (0.8, 0.05, 0.9), (-10.0 + k * 1.05, 11.45, 6.9 + (0.4 if k % 2 else -0.3)), E.mat(f"memo{k}", E.hexc(c), rough=0.8, coat=0), bevel=0, rot=(0, math.radians(rng.uniform(-8, 8)), 0))
    E.box("cls_wb", (7.0, 0.12, 3.2), (7.5, 11.55, 6.6), metal, bevel=0.04)
    E.box("cls_wb_c", (6.7, 0.14, 2.9), (7.5, 11.55, 6.6), E.mat("cls_wb_w", E.hexc("#F4F6F6"), rough=0.15, coat=1.0), bevel=0)
    t = E.text3d("cls_wb_txt", "SAT  -  SECTION 3", (7.5, 11.45, 7.3), E.mat("cls_marker", E.hexc("#2A55B5"), rough=0.5), size=0.45, extrude=0.002)
    # clock
    cz = 8.6
    E.cyl("cls_clock_rim", 1.05, 0.22, (0, 11.5, cz), E.mat("cls_clock_rim", E.hexc("#141416"), rough=0.35, coat=0.5), rot=(math.radians(90), 0, 0), seg=64, bevel=0.05)
    E.cyl("cls_clock_face", 0.92, 0.1, (0, 11.36, cz), E.mat("cls_clock_face", E.hexc("#FBFBF8"), rough=0.4, coat=0.6), rot=(math.radians(90), 0, 0), seg=64)
    for h in range(12):
        a = h / 12 * 2 * math.pi
        L = 0.16 if h % 3 == 0 else 0.08
        E.box(f"cls_tick{h}", (0.04 if h % 3 else 0.06, 0.02, L), (0.78 * math.sin(a), 11.3, cz + 0.78 * math.cos(a)), ink, bevel=0, rot=(0, a, 0))
    hand = E.mat("cls_hand", E.hexc("#111114"), rough=0.4)
    for nm, ang, L, w in (("hr", 300, 0.5, 0.07), ("min", 60, 0.72, 0.05)):
        a = math.radians(ang)
        E.box(f"cls_clock_{nm}", (w, 0.02, L), (L / 2 * math.sin(a), 11.27, cz + L / 2 * math.cos(a)), hand, bevel=0, rot=(0, a, 0))
    E.box("cls_clock_sec", (0.02, 0.02, 0.8), (0.4 * math.sin(2.3), 11.25, cz + 0.4 * math.cos(2.3)), E.mat("cls_sec", E.hexc("#C8262B")), bevel=0, rot=(0, 2.3, 0))
    E.sphere("cls_clock_pin", 0.05, (0, 11.24, cz), hand)
    # windows on the left wall (bright daylight)
    sky = E.mat("cls_sky", E.hexc("#DDEBF5"), emit=E.hexc("#FFF4DC"), emit_strength=1.6)
    for k, y in enumerate((-12.0, -4.0, 4.0)):
        E.box(f"cls_win{k}", (0.2, 4.6, 4.2), (-13.95, y, 6.4), trim, bevel=0.03)
        E.box(f"cls_winp{k}", (0.22, 4.2, 3.8), (-13.95, y, 6.4), sky, bevel=0)
        E.box(f"cls_winm{k}", (0.26, 0.12, 3.8), (-13.95, y, 6.4), trim, bevel=0)
    # ceiling panels
    for x in (-7, 0, 7):
        for y in (-10, -2, 6):
            E.box(f"cls_lamp{x}_{y}", (2.6, 1.2, 0.08), (x, y, 11.95), panel, bevel=0)

    def desk(nm, x, y):
        E.box(f"{nm}_top", (2.3, 1.45, 0.12), (x, y, 2.04), desk_top, bevel=0.04)
        for lx in (-1.0, 1.0):
            for ly in (-0.6, 0.6):
                E.box(f"{nm}_leg{lx}{ly}", (0.09, 0.09, 1.98), (x + lx, y + ly, 0.99), metal, bevel=0.01)
        E.box(f"{nm}_shelf", (2.0, 1.2, 0.05), (x, y + 0.05, 1.3), metal, bevel=0.01)
        E.box(f"{nm}_paper", (0.85, 1.1, 0.012), (x + rng.uniform(-0.15, 0.15), y + 0.05, 2.11), paper, bevel=0,
              rot=(0, 0, math.radians(rng.uniform(-6, 6))))
        for r_ in range(5):
            E.box(f"{nm}_ln{r_}", (0.6 * rng.uniform(0.5, 1.0), 0.05, 0.004), (x - 0.05, y + 0.45 - r_ * 0.2, 2.118), ink, bevel=0)

    def chair(nm, x, y):
        E.box(f"{nm}_seat", (1.25, 1.15, 0.14), (x, y, 1.15), chair_m, bevel=0.05)
        E.box(f"{nm}_back", (1.25, 0.12, 1.25), (x, y + 0.65, 2.15), chair_m, bevel=0.05)
        for lx in (-0.52, 0.52):
            for ly in (-0.48, 0.55):
                E.box(f"{nm}_leg{lx}{ly}", (0.07, 0.07, 1.12), (x + lx, y + ly, 0.56), metal, bevel=0.01)

    cols = [-9.9, -6.6, -3.3, 0.0, 3.3, 6.6, 9.9]
    rows = [-4.0, 0.0, 3.9, 7.8]
    # templates (unique figures, then linked copies) — varied tees like the original exam hall
    shirts = ["#E3B93A", "#3C79C8", "#C8473F", "#7C5BB0", "#4D9A5B", "#E08A3A", "#5AA9C9", "#B84F7A"]
    hairs = [("short", "#141414"), ("short", "#5A3A22"), ("curly", "#141414"), ("pigtails", "#1A1A1A"),
             ("short", "#2A1E16"), ("bun", "#141414"), ("short", "#8A5A30"), ("swoop", "#18120E")]
    skins = ["#F2C29B", "#E8B48A", "#C98E64", "#F5CBA7"]
    templates = []
    for k in range(8):
        hs, hc = hairs[k]
        spec = _figure_spec(rng, shirts[k], hs, hc, skins[k % 4], girl=hs in ("pigtails", "bun"))
        f = FH.Figure(f"STU{k}", spec)
        _seat_pose(f, k)
        templates.append(f)
    seat_i = 0
    for r, y in enumerate(rows):
        for c, x in enumerate(cols):
            nm = f"cls_d{r}{c}"
            desk(nm, x, y - 1.55)
            if (x, y) != (0.0, -4.0):
                chair(f"cls_c{r}{c}", x, y + 0.05)
            if (x, y) == (0.0, 0.0):
                continue  # Leo's seat
            if (x, y) == (0.0, -4.0):
                continue  # keep the line to Leo clear (desk + paper only)
            tf = templates[(seat_i * 3 + r) % len(templates)]
            seat_i += 1
            _place_copy(tf, x + rng.uniform(-0.05, 0.05), y, rng)
    for f in templates:
        f.root.location = (0, 0, -80)
    # classroom lights (restaurant lights are hidden)
    def area(name, loc, rot, size, color, energy):
        ld = bpy.data.lights.new(name, "AREA"); ld.size = size; ld.color = color; ld.energy = energy
        lo = bpy.data.objects.new(name, ld); lo.location = loc; lo.rotation_euler = rot
        bpy.context.scene.collection.objects.link(lo)
        return lo
    area("cls_key", (-6, -14, 10), (math.radians(55), 0, math.radians(-25)), 10, (1.0, 0.88, 0.72), 1300)
    area("cls_fill", (8, -12, 7), (math.radians(65), 0, math.radians(30)), 12, (1.0, 0.93, 0.84), 450)
    area("cls_win_light", (-12.5, -2, 7), (0, math.radians(-70), 0), 14, (1.0, 0.9, 0.7), 1300)
    area("cls_top", (0, 0, 11.6), (0, 0, 0), 16, (1.0, 0.95, 0.88), 900)
    area("cls_rim", (0, 9.5, 10), (math.radians(-40), 0, 0), 14, (1.0, 0.85, 0.66), 900)
    # QA: soft camera-side fill so Leo's face (tilted down to write, under his hair) keeps its sheet skin tone
    area("cls_face_fill", (0, -9.5, 5.5), (math.radians(77.5), 0, 0), 2.5, (1.0, 0.92, 0.82), float(os.environ.get("EP2_FILL", "420")))


def _seat_pose(f, k):
    """Seated, writing/thinking pose on the template figure (sits at the seat height used by the director)."""
    for side in ("L", "R"):
        if side in f.legs:
            f.legs[side].rotation_euler = (math.radians(-90), 0, 0)
    a = [(-62, 0, 0), (-58, 0, 0), (-66, 8, 0), (-60, 0, 0)][k % 4]
    if "R" in f.arms:
        f.arms["R"].rotation_euler = tuple(math.radians(v) for v in a)
    if "L" in f.arms:
        f.arms["L"].rotation_euler = (math.radians(-55), 0, 0)
    f.head.rotation_euler = (math.radians(8 + (k % 3) * 3), 0, math.radians((k % 5 - 2) * 6))
    # faces: concentrating
    mouth = ["flat", "worried", "flat", "smile"][k % 4]
    for kk, objs in f.mouths.items():
        for o in objs:
            o.hide_render = True
    for o in f.mouths.get(mouth, []):
        o.hide_render = False
    brow = "worried" if mouth == "worried" else "neutral"
    for kk, objs in f.brows.items():
        for o in objs:
            o.hide_render = kk != brow
    for kk, objs in f.extra_toggle.items():
        for o in objs:
            o.hide_render = True
    f._zoff = 1.25 - f.hips_z * f.scale


def _place_copy(f, x, y, rng):
    objs = [f.root] + list(f.root.children_recursive)
    mp = {}
    for o in objs:
        c = o.copy()
        for col in o.users_collection:
            col.objects.link(c)
        mp[o] = c
    for o, c in mp.items():
        if o.parent in mp:
            c.parent = mp[o.parent]
            c.matrix_parent_inverse = o.matrix_parent_inverse.copy()
    r = mp[f.root]
    r.location = (x, y, f._zoff)
    r.rotation_euler = (0, 0, math.radians(rng.uniform(-6, 6)))
    h = mp[f.head]
    h.rotation_euler = (h.rotation_euler[0], h.rotation_euler[1], h.rotation_euler[2] + math.radians(rng.uniform(-10, 10)))


# ------------------------------------------------------------------ props
def _likeness_overrides():
    """QA: Nai Nai's sheet hair is a mid silver-grey with defined sculpted curls; the engine's #C8C9CC renders near-white
    and foamy under the warm lanterns. Pre-seed figure_hq's material cache (key '<name>|<kind>') before the figures are
    built, so the sculpted hair picks up this darker, glossier grey. Episode-local; the engine is untouched."""
    import figure_hq as FH
    col = os.environ.get("EP2_GMA_HAIR", "#9A9B9F")
    m = FH.tmat("GRANDMA_hairA", col, "hair")
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Roughness"].default_value = 0.34
    b.inputs["Coat Weight"].default_value = 0.35
    for nd in m.node_tree.nodes:
        if nd.type == "BUMP":
            nd.inputs["Strength"].default_value = float(os.environ.get("EP2_GMA_BUMP", "0.12"))


def extra_props(E, P, ep):
    _likeness_overrides()
    # QA: the director parents the plate stack to the torso at (0,-1.0,0.9); pull it in against the body / hands
    if "plates" in P:
        dy, dz = (float(v) for v in os.environ.get("EP2_PLATES", "0.25,-0.72").split(","))
        for o in P["plates"].children:
            o.location.y += dy; o.location.z += dz
            k = float(os.environ.get("EP2_PLATE_XY", "1.6")); o.scale.x *= k; o.scale.y *= k
    def drop(name):
        root = P[name]
        for o in [root] + list(root.children_recursive):
            bpy.data.objects.remove(o, do_unlink=True)

    def group(name):
        return E.empty(f"prop_{name}", (0, 0, -100))

    paper = E.mat("ep2_paper", E.hexc("#FBF8F0"), rough=0.75, coat=0.1)
    inkm = E.mat("ep2_ink", E.hexc("#15151A"), rough=0.5, coat=0.0)
    font = None
    for fp in ("C:/Windows/Fonts/arialbd.ttf", "C:/Windows/Fonts/segoeuib.ttf"):
        if os.path.exists(fp):
            font = bpy.data.fonts.load(fp, check_existing=True); break

    def txt(name, body, loc, parent, size, rot=(math.radians(90), 0, 0), m=inkm):
        t = E.text3d(name, body, loc, m, parent, size=size, rot=rot, extrude=0.003)
        if font:
            t.data.font = font
        return t

    # vocab card (held in the right hand, facing the camera)
    drop("cards"); g = group("cards")
    E.box("ep2_card", (1.25, 0.03, 0.62), (0.0, -0.3, 0.42), paper, g, 0.02)
    E.box("ep2_card_edge", (1.29, 0.02, 0.66), (0.0, -0.28, 0.42), E.mat("ep2_cardedge", E.hexc("#2A4F9A")), g, 0.02)
    txt("ep2_card_txt", "UBIQUITOUS", (0.0, -0.33, 0.37), g, 0.17)
    P["cards"] = g

    # receipt
    # QA (fix agent): the 0.55 x 0.36 slip with 0.13 text did not read at 1080p. Bigger slip, big bold total, and the
    # slip is turned toward the camera (Mom stands on ep2_r2, rot -28) so the text is not foreshortened.
    drop("note"); g = group("note")
    rw, rh, rz, ts, rx = (float(v) for v in os.environ.get("EP2_RCPT", "0.95,0.54,0.25,0.27,-0.42").split(","))
    rr = math.radians(float(os.environ.get("EP2_RCPT_ROT", "26")))
    sub = E.empty("ep2_rcpt_root", (0, 0, 0), g); sub.rotation_euler = (0, 0, rr)
    E.box("ep2_rcpt", (rw, 0.015, rh), (rx, -0.25, rz), paper, sub, 0.01)
    txt("ep2_rcpt_h", "TOTAL", (rx, -0.265, rz + rh * 0.28), sub, ts * 0.5)
    txt("ep2_rcpt_t", "$48.60", (rx, -0.265, rz - rh * 0.1), sub, ts)
    P["note"] = g

    # phone (held, screen to camera)
    drop("letter"); g = group("letter")
    E.box("ep2_phone", (0.34, 0.05, 0.62), (0, -0.25, 0.35), E.mat("ep2_phone_m", E.hexc("#15161A"), rough=0.2, coat=1.0), g, 0.04)
    E.box("ep2_phone_s", (0.29, 0.01, 0.54), (0, -0.28, 0.35), E.mat("ep2_scr", E.hexc("#CFE7FF"), emit=E.hexc("#BFE0FF"), emit_strength=1.5), g, 0.02)
    P["letter"] = g

    # SAT prep book (flat on a table)
    drop("jacket"); g = group("jacket")
    E.box("ep2_book", (1.0, 1.3, 0.18), (0, 0, 0.09), E.mat("ep2_book_m", E.hexc("#E8792B"), rough=0.4, coat=0.4), g, 0.03)
    E.box("ep2_book_pg", (0.94, 1.24, 0.14), (0.04, 0, 0.09), paper, g, 0.01)
    txt("ep2_book_t", "SAT", (0, -0.05, 0.185), g, 0.32, rot=(0, 0, 0), m=E.mat("ep2_white", E.hexc("#FFFFFF"), rough=0.4))
    P["jacket"] = g

    # worksheets (flat)
    drop("steamer"); g = group("steamer")
    for i, (dx, dy, r) in enumerate(((-0.4, 0.0, 8), (0.45, -0.1, -5), (-0.2, 0.15, 20))):
        s = E.box(f"ep2_sheet{i}", (0.75, 1.0, 0.012), (dx, dy, 0.01 + i * 0.008), paper, g, 0, rot=(0, 0, math.radians(r)))
        for k in range(5):
            E.box(f"ep2_sheet{i}_l{k}", (0.45, 0.035, 0.004), (dx, dy + 0.3 - k * 0.15, 0.02 + i * 0.008), inkm, g, 0, rot=(0, 0, math.radians(r)))
    P["steamer"] = g

    # pencil (held)
    drop("bowtie"); g = group("bowtie")
    E.cyl("ep2_pencil", 0.035, 0.7, (0.0, -0.2, -0.05), E.mat("ep2_pencil_m", E.hexc("#F2C230"), rough=0.4), g, rot=(math.radians(-35), 0, 0), seg=6)
    E.cone("ep2_pencil_tip", 0.035, 0.0, 0.12, (0.0, -0.42, -0.36), E.mat("ep2_wood_tip", E.hexc("#E8C79A"), rough=0.6), g, rot=(math.radians(145), 0, 0), seg=6)
    P["bowtie"] = g

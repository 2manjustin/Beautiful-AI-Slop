"""set_ep3.py — EP3 "Boss fight: the essay" dressing on top of the standard restaurant.

Owned by the EP3 agent. Per shot, via the shot's optional "ep3" key:
  "dress":  groups to show: paper (crumpled essay drafts), photo (GRAND OPENING photo flat on the family
            table), photo_up (same photo propped beside the laptop), banner (GRAND OPENING banner on the
            back wall for the flashback; hides the YALE pennant)
  "screen": "blank" | "typed"  -> image on the laptop screen ("Personal Essay" doc)
Mechanism: wraps E.set_lighting (called once per shot by director.py) and reads the current shot dict
from the caller's frame, so director.py needs no change.
"""
import inspect, math, os, random

import bpy, bmesh

HERE = os.path.dirname(os.path.abspath(__file__))
TEX = os.environ.get("EP3_TEX", os.path.normpath(os.path.join(HERE, "..", "..", "..", "EP3", "work", "tex")))
GROUPS = {"paper": [], "photo": [], "photo_up": [], "banner": []}
SCREEN = {}


def _font(names, size):
    from PIL import ImageFont
    for n in names:
        p = os.path.join("C:/Windows/Fonts", n)
        if os.path.exists(p):
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()


def _make_textures():
    from PIL import Image, ImageDraw
    os.makedirs(TEX, exist_ok=True)
    out = {}
    W, H = 800, 600
    im = Image.new("RGB", (W, H), (246, 236, 214)); d = ImageDraw.Draw(im)
    d.rectangle([40, 40, W - 40, H - 40], fill=(236, 214, 170))
    d.rectangle([110, 190, W - 110, H - 70], fill=(196, 72, 40))
    d.rectangle([W // 2 - 45, 300, W // 2 + 45, H - 70], fill=(92, 36, 22))
    for x0 in (170, W - 290):
        d.rectangle([x0, 280, x0 + 120, 360], fill=(250, 238, 205))
    d.rectangle([130, 95, W - 130, 165], fill=(250, 244, 230))
    f = _font(["georgiab.ttf", "timesbd.ttf", "arialbd.ttf"], 54)
    t = "GRAND OPENING"; tw = d.textlength(t, font=f)
    d.text(((W - tw) / 2, 100), t, fill=(190, 40, 30), font=f)
    out["photo"] = os.path.join(TEX, "photo.png"); im.save(out["photo"])
    W, H = 1600, 300
    im = Image.new("RGB", (W, H), (196, 30, 34)); d = ImageDraw.Draw(im)
    d.rectangle([12, 12, W - 12, H - 12], outline=(236, 196, 96), width=10)
    f = _font(["georgiab.ttf", "timesbd.ttf", "arialbd.ttf"], 170)
    t = "GRAND OPENING"; tw = d.textlength(t, font=f)
    d.text(((W - tw) / 2, 50), t, fill=(250, 226, 150), font=f)
    out["banner"] = os.path.join(TEX, "banner.png"); im.save(out["banner"])
    essay = ("Four tables. One wok. And a lot of hope. That is how my family began, and it is how I learned "
             "to build things. Every night I refill the water, fold the napkins and watch my grandmother "
             "turn strangers into regulars. I want to")
    for key in ("blank", "typed"):
        W, H = 1000, 620
        im = Image.new("RGB", (W, H), (236, 240, 245)); d = ImageDraw.Draw(im)
        d.rectangle([0, 0, W, 34], fill=(205, 214, 226))
        d.rectangle([150, 60, W - 150, H], fill=(222, 225, 230))
        ft = _font(["georgiab.ttf", "timesbd.ttf"], 42)
        d.text((200, 95), "Personal Essay", fill=(30, 30, 34), font=ft)
        fs = _font(["arial.ttf"], 16)
        d.text((560, 112), "650 words max", fill=(165, 170, 178), font=fs)
        fb = _font(["georgia.ttf", "times.ttf"], 27)
        y = 160
        if key == "typed":
            line = ""
            for w in essay.split():
                if d.textlength(line + " " + w, font=fb) > W - 420:
                    d.text((200, y), line.strip(), fill=(55, 55, 60), font=fb); y += 40; line = ""
                line += " " + w
            d.text((200, y), line.strip(), fill=(55, 55, 60), font=fb)
            cx = 200 + d.textlength(line.strip(), font=fb) + 4
        else:
            cx = 200
        d.rectangle([cx, y + 2, cx + 3, y + 28], fill=(20, 20, 20))
        out[key] = os.path.join(TEX, f"screen_{key}.png"); im.save(out[key])
    return out


def _emis_input(b):
    return b.inputs["Emission Color"] if "Emission Color" in b.inputs else b.inputs["Emission"]


def _img_mat(name, path, emit=0.0, rough=0.6):
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; b = nt.nodes["Principled BSDF"]
    tx = nt.nodes.new("ShaderNodeTexImage"); tx.image = bpy.data.images.load(path)
    nt.links.new(tx.outputs["Color"], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = rough
    if emit:
        nt.links.new(tx.outputs["Color"], _emis_input(b))
        b.inputs["Emission Strength"].default_value = emit
    return m


def _quad(name, w, h, loc, rot, material, group):
    """Quad in local XZ (front faces -Y), UV 0..1."""
    me = bpy.data.meshes.new(name)
    vs = [(-w / 2, 0, -h / 2), (w / 2, 0, -h / 2), (w / 2, 0, h / 2), (-w / 2, 0, h / 2)]
    me.from_pydata(vs, [], [(0, 1, 2, 3)]); me.update()
    uv = me.uv_layers.new(name="UVMap")
    for li, (u, v) in enumerate([(0, 0), (1, 0), (1, 1), (0, 1)]):
        uv.data[li].uv = (u, v)
    o = bpy.data.objects.new(name, me); o.data.materials.append(material)
    o.location = loc; o.rotation_euler = rot
    bpy.context.scene.collection.objects.link(o)
    GROUPS[group].append(o)
    return o


def _paper_balls(E):
    rng = random.Random(3)
    pm = E.mat("ep3_paper", E.hexc("#F4F1EA"), rough=0.85, coat=0.0)
    spots = [(rng.uniform(-6.6, -0.9), rng.uniform(1.5, 3.3), 0.0) for _ in range(40)]
    spots += [(rng.uniform(-6.6, -3.4), rng.uniform(2.9, 4.1), 2.08) for _ in range(5)]
    for k, (x, y, z) in enumerate(spots):
        bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=1, radius=0.22)
        for v in bm.verts:
            v.co *= rng.uniform(0.75, 1.2)
        me = bpy.data.meshes.new(f"ep3_paper{k}"); bm.to_mesh(me); bm.free()
        o = bpy.data.objects.new(f"ep3_paper{k}", me); o.data.materials.append(pm)
        o.location = (x, y, z + 0.17); o.rotation_euler = (rng.uniform(0, 6), rng.uniform(0, 6), rng.uniform(0, 6))
        bpy.context.scene.collection.objects.link(o)
        GROUPS["paper"].append(o)


def _fix_chef(E):
    """CHEF's sheet-extruded hat/hair reads as a flat slab + black blocks from 3/4 views: swap in a modelled
    toque and small side tufts, parented to the head (EP3-only workaround, see NOTES.md)."""
    from mathutils import Vector
    hair = bpy.data.objects.get("CHEF_hair"); hm = bpy.data.objects.get("CHEF_headm")
    if hair is None or hm is None or hair.get("ep3_fixed"):
        return
    hair["ep3_fixed"] = 1; hair.hide_render = True
    head = hm.parent
    cs = [hm.matrix_local @ Vector(c) for c in hm.bound_box]
    mn = Vector([min(c[i] for c in cs) for i in range(3)]); mx = Vector([max(c[i] for c in cs) for i in range(3)])
    cx, cy = (mn.x + mx.x) / 2, (mn.y + mx.y) / 2; w = mx.x - mn.x; top = mx.z; h = mx.z - mn.z
    white = E.mat("ep3_toque", E.hexc("#E4E0D6"), rough=0.75, coat=0.0)
    black = E.mat("ep3_chefhair", E.hexc("#1A1514"), rough=0.35, coat=0.5)
    E.cyl("ep3_toque_band", w * 0.40, h * 0.30, (cx, cy, top + h * 0.08), white, head, seg=40, bevel=0.03)
    E.sphere("ep3_toque_puff0", w * 0.42, (cx, cy, top + h * 0.36), white, head, scale=(1, 1, 0.62), seg=32)
    for k in range(6):
        a = k / 6 * 6.283
        E.sphere(f"ep3_toque_puff{k + 1}", w * 0.2, (cx + math.cos(a) * w * 0.26, cy + math.sin(a) * w * 0.26, top + h * 0.40),
                 white, head, scale=(1, 1, 0.8), seg=20)
    d = mx.y - mn.y
    for sx in (-1, 1):   # rounded side tufts (sheet: soft black puffs above the ears, not slabs)
        E.sphere(f"ep3_chef_tuft{sx}", h * 0.16, (cx + sx * (w / 2 + w * 0.005), cy + d * 0.12, mn.z + h * 0.66),
                 black, head, scale=(0.32, 1.25, 1.0), seg=24)
    E.sphere("ep3_chef_back", h * 0.16, (cx, mx.y + w * 0.005, mn.z + h * 0.66), black, head,
             scale=(w * 0.46 / (h * 0.16), 0.32, 0.9), seg=24)


def _screen_uv():
    o = bpy.data.objects.get("lap_screen")
    if o is None or "ep3uv" in o.data.uv_layers:
        return
    me = o.data; uv = me.uv_layers.new(name="ep3uv")
    for poly in me.polygons:
        for li in poly.loop_indices:
            v = me.vertices[me.loops[li].vertex_index].co
            uv.data[li].uv = (v.x / 1.0 + 0.5, v.z / 0.62 + 0.5)


def build(E, ep):
    S = E.build_restaurant(school=ep.get("school", "YALE"))
    tex = _make_textures()
    SCREEN.update({k: bpy.data.images.load(tex[k]) for k in ("blank", "typed")})
    photo_m = _img_mat("ep3_photo", tex["photo"], emit=0.15, rough=0.35)
    frame_m = E.mat("ep3_frame", E.hexc("#3B2416"), rough=0.4)
    # flat on the family table: rotate the XZ quad to lie in XY, front up
    _quad("ep3_photo_flat", 1.15, 0.86, (-4.0, 3.2, 2.095), (math.radians(-90), 0, math.radians(8)), photo_m, "photo")
    rot_up = (math.radians(-12), 0, math.radians(-18))
    _quad("ep3_photo_up", 0.9, 0.68, (-3.5, 2.95, 2.5), rot_up, photo_m, "photo_up")
    fr = E.box("ep3_photo_up_frame", (1.0, 0.05, 0.78), (-3.5, 2.99, 2.49), frame_m, None, 0.02, rot=rot_up)
    GROUPS["photo_up"].append(fr)
    ban_m = _img_mat("ep3_banner", tex["banner"], emit=0.25, rough=0.7)
    _quad("ep3_banner", 5.2, 0.98, (0.7, -4.6, 5.55), (0, 0, 0), ban_m, "banner")
    _paper_balls(E)
    E.mark("ep3_kitchen_r", 6.4, 5.4, -30)
    E.mark("ep3_fb_host", -2.1, -6.6, 15)
    E.mark("ep3_fb_cust", 0.8, -6.4, -20)
    E.mark("ep3_fb_door", 1.0, -1.5, 180)
    E.mark("ep3_window", 3.6, 8.9, 0, "stand", 0.85)
    E.mark("ep3_desk", -5.0, 3.6, 0, "prop", 2.08)
    E.mark("ep3_photo", -4.0, 3.2, 0, "prop", 2.08)

    orig = E.set_lighting
    pennant = [ob for ob in bpy.data.objects if ob.name.startswith("pennant")]

    def set_lighting(S_, mode, focus=None):
        orig(S_, mode, focus)
        _fix_chef(E)
        _screen_uv()
        fr_ = inspect.currentframe().f_back
        sh = (fr_.f_locals.get("sh") if fr_ is not None else None) or {}
        cfg = sh.get("ep3", {})
        dress = set(cfg.get("dress", []))
        if "kitchen" in cfg:
            S_["kitchen_light"].data.energy = cfg["kitchen"]
        for g, objs in GROUPS.items():
            for ob in objs:
                ob.hide_render = g not in dress
        for ob in pennant:
            ob.hide_render = "banner" in dress
        # QA (fix agent): "hide": ["family_front", ...] hides whole set-piece groups for this shot. The director's
        # fourth-wall pass re-shows every bench before testing camera->head lines; with cam.frame_end the walk-in
        # camera no longer crosses the front bench, so it stayed in the shot (seg 23). Renamed objects are skipped
        # by that pass; other shots get them back.
        hide = tuple(f"{g}_" for g in cfg.get("hide", []))
        for ob in list(bpy.data.objects):
            nm = ob.name
            if nm.startswith("ep3hid-"):
                base = nm[len("ep3hid-"):]
                if not base.startswith(hide) if hide else True:
                    ob.name = base; ob.hide_render = False
            elif hide and nm.startswith(hide):
                ob.name = "ep3hid-" + nm; ob.hide_render = True
        m = bpy.data.materials.get("laptop_screen")
        if m is not None:
            nt = m.node_tree; b = nt.nodes["Principled BSDF"]
            tx = nt.nodes.get("ep3_screen")
            if tx is None:
                tx = nt.nodes.new("ShaderNodeTexImage"); tx.name = "ep3_screen"
                uvn = nt.nodes.new("ShaderNodeUVMap"); uvn.uv_map = "ep3uv"
                nt.links.new(uvn.outputs["UV"], tx.inputs["Vector"])
                gam = nt.nodes.new("ShaderNodeGamma"); gam.inputs[1].default_value = 1.9
                nt.links.new(tx.outputs["Color"], gam.inputs[0])
                nt.links.new(gam.outputs[0], _emis_input(b))
                b.inputs["Base Color"].default_value = (0.02, 0.02, 0.025, 1)
                b.inputs["Roughness"].default_value = 0.55
                for nm in ("Coat Weight", "Clearcoat"):
                    if nm in b.inputs:
                        b.inputs[nm].default_value = 0.0
            tx.image = SCREEN.get(cfg.get("screen", "blank"), SCREEN["blank"])

    E.set_lighting = set_lighting
    return S


def extra_props(E, P, ep):
    """QA (fix agent): seat Mom's dumpling tray in her hands (EP3 shot 3, seg 23 - the only tray shot in EP3).
    The director parents the tray at torso (0,-0.7,1.15) with the plate 0.55 further out (radius 0.75), which leaves it
    short of and below the hands, so it floats between them. Move the plate out/up to the hands and widen it so the rim
    sits in both hand slots. EP3_TRAY = "dy,dz,scale" (defaults tuned for act "carry": plate centre ~(0,-1.4,0.42) in torso space, radius 0.98, rim in both hand slots)."""
    if "tray" not in P:
        return
    dy, dz, k = (float(v) for v in os.environ.get("EP3_TRAY", "-0.15,-0.73,1.3").split(","))
    kids = list(P["tray"].children)
    plate = next((o for o in kids if o.name.startswith("tray_plate")), None)
    cx, cy, cz = plate.location if plate is not None else (0.0, -0.55, 0.0)
    cx, cy, cz = float(cx), float(cy), float(cz)
    for o in kids:
        x, y, z = o.location
        o.location = (cx + (x - cx) * k, cy + (y - cy) * k + dy, z + dz)
        if o is plate:
            o.scale.x *= k; o.scale.y *= k
        else:
            o.scale = tuple(v * min(k, 1.12) for v in o.scale)

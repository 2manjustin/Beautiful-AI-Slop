"""Antigravity Studio v4 — Snappy Viral Roblox/Brick-Toy Animation!

Keeps the exact v3 cast, JADE GARDEN set, lighting & textures, and massively upgrades:
- Volume-preserving squash & stretch on every emotional hit & footstep
- Anticipation wind-ups + fast overshoot snaps (inspired by goopie.yt & zaylento)
- Livelier character acting (Leo typing pop-up, Mom spatula slam, Leo swagger walk + groan,
  Grandma/Grandpa warm banter, Mr. Wu bill-thrust anticipation, Bao-Bot turbo roll-in & brake!)
- Punchier camera energy (mid-shot reaction punch-in cuts on Shot 1 & Shot 5, zoom pops)
"""

import json
import math
import os
from pathlib import Path

import bpy
from mathutils import Vector

FPS = 30
RES_X = 720
RES_Y = 1280
SAMPLES = 18

ROOT = Path(os.path.abspath("antigravity_studio_v4"))
TEX = Path(os.path.abspath("antigravity_studio_v3/textures"))
OUT = Path(os.path.abspath("export/_work/antigravity_studio_v4"))
OUT.mkdir(parents=True, exist_ok=True)

BEATS = json.loads((ROOT / "audio/beats.json").read_text(encoding="utf-8"))
TOTAL_SEC = BEATS["total"]
TOTAL_FRAMES = int(round(TOTAL_SEC * FPS))

F = [1]
for b in BEATS["beats"]:
    F.append(int(round(b["end"] * FPS)))
F[-1] = TOTAL_FRAMES
B1_S, B1_E = 1, F[1]
B2_S, B2_E = F[1] + 1, F[2]
B3_S, B3_E = F[2] + 1, F[3]
B4_S, B4_E = F[3] + 1, F[4]
B5_S, B5_E = F[4] + 1, F[5]
B6_S, B6_E = F[5] + 1, TOTAL_FRAMES


def reset_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.render.engine = "BLENDER_EEVEE"
    sc.render.resolution_x = RES_X
    sc.render.resolution_y = RES_Y
    sc.render.resolution_percentage = 100
    sc.render.fps = FPS
    sc.frame_start = 1
    sc.frame_end = TOTAL_FRAMES
    if hasattr(sc.eevee, "taa_render_samples"):
        sc.eevee.taa_render_samples = SAMPLES
    sc.view_settings.view_transform = "AgX"
    try:
        sc.view_settings.look = "AgX - High Contrast"
    except Exception:
        pass
    sc.render.image_settings.file_format = "JPEG"
    sc.render.image_settings.quality = 95
    sc.render.filepath = str(OUT / "frame_")
    return sc


def make_vinyl_mat(name, color, roughness=0.28, metallic=0.0, coat=0.75, emission=None, emission_strength=0.0):
    if name in bpy.data.materials:
        return bpy.data.materials[name]
    mat = bpy.data.materials.new(name=name)
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (*color, 1.0)
    bsdf.inputs["Roughness"].default_value = roughness
    bsdf.inputs["Metallic"].default_value = metallic
    if "Coat Weight" in bsdf.inputs:
        bsdf.inputs["Coat Weight"].default_value = coat
        bsdf.inputs["Coat Roughness"].default_value = 0.13
    if "Specular IOR Level" in bsdf.inputs:
        bsdf.inputs["Specular IOR Level"].default_value = 0.54
    if emission is not None and "Emission Color" in bsdf.inputs:
        bsdf.inputs["Emission Color"].default_value = (*emission, 1.0)
        bsdf.inputs["Emission Strength"].default_value = emission_strength
    return mat


def make_tex_mat(name, png_name, roughness=0.28, coat=0.68, use_alpha=False, emission_strength=0.0):
    if name in bpy.data.materials:
        return bpy.data.materials[name]
    mat = bpy.data.materials.new(name=name)
    nt = mat.node_tree
    bsdf = nt.nodes.get("Principled BSDF")
    tex = nt.nodes.new("ShaderNodeTexImage")
    tex.image = bpy.data.images.load(str(TEX / png_name))
    nt.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
    if use_alpha:
        nt.links.new(tex.outputs["Alpha"], bsdf.inputs["Alpha"])
        if hasattr(mat, "surface_render_method"):
            mat.surface_render_method = "DITHERED"
    if emission_strength > 0 and "Emission Color" in bsdf.inputs:
        nt.links.new(tex.outputs["Color"], bsdf.inputs["Emission Color"])
        bsdf.inputs["Emission Strength"].default_value = emission_strength
    bsdf.inputs["Roughness"].default_value = roughness
    if "Coat Weight" in bsdf.inputs:
        bsdf.inputs["Coat Weight"].default_value = coat
        bsdf.inputs["Coat Roughness"].default_value = 0.13
    return mat


def add_box(name, size, loc, mat, parent=None, bevel=0.036):
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=loc)
    obj = bpy.context.active_object
    obj.name = name
    obj.scale = size
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    if bevel > 0:
        mod = obj.modifiers.new("Bevel", "BEVEL")
        mod.width = bevel
        mod.segments = 4
    obj.data.materials.append(mat)
    if parent:
        obj.parent = parent
    return obj


def add_sphere(name, radius, loc, scale, mat, parent=None):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=radius, location=loc, segments=32, ring_count=20)
    obj = bpy.context.active_object
    obj.name = name
    obj.scale = scale
    bpy.ops.object.shade_smooth()
    obj.data.materials.append(mat)
    if parent:
        obj.parent = parent
    return obj


def add_plane(name, w, h, loc, rot, mat, parent=None, no_shadow=False):
    bpy.ops.mesh.primitive_plane_add(size=1.0, location=loc, rotation=rot)
    obj = bpy.context.active_object
    obj.name = name
    obj.scale = (w, h, 1.0)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    obj.data.materials.append(mat)
    if no_shadow and hasattr(obj, "visible_shadow"):
        obj.visible_shadow = False
    if parent:
        obj.parent = parent
    return obj


def add_empty(name, loc, parent=None):
    e = bpy.data.objects.new(name, None)
    e.location = loc
    bpy.context.collection.objects.link(e)
    if parent:
        e.parent = parent
    return e


def add_c_hand(name, loc, skin_mat, parent):
    h = add_empty(name, loc, parent=parent)
    add_box(f"{name}_P", (0.24, 0.20, 0.14), (0, 0, -0.02), skin_mat, parent=h, bevel=0.045)
    add_box(f"{name}_L", (0.075, 0.20, 0.16), (-0.09, 0, -0.13), skin_mat, parent=h, bevel=0.035)
    add_box(f"{name}_R", (0.075, 0.20, 0.16), (0.09, 0, -0.13), skin_mat, parent=h, bevel=0.035)
    return h


def squash_key(obj, frame, sz=1.0):
    """Volume-preserving squash & stretch keyframe on Z axis."""
    inv = 1.0 / math.sqrt(max(0.4, sz))
    obj.scale = (inv, inv, sz)
    obj.keyframe_insert("scale", frame=frame)


def set_vis(obj, ranges):
    def inside(f):
        return any(a <= f <= b for a, b in ranges)
    pts = {1, TOTAL_FRAMES}
    for a, b in ranges:
        pts.update([max(1, a - 1), max(1, a), min(TOTAL_FRAMES, b), min(TOTAL_FRAMES, b + 1)])
    for f in sorted(pts):
        v = not inside(f)
        obj.hide_render = v
        obj.hide_viewport = v
        obj.keyframe_insert("hide_render", frame=f)
        obj.keyframe_insert("hide_viewport", frame=f)


def get_fcurves(obj):
    if not obj.animation_data or not obj.animation_data.action:
        return []
    act = obj.animation_data.action
    if hasattr(act, "fcurves"):
        return list(act.fcurves)
    fcs = []
    if hasattr(act, "layers"):
        for layer in act.layers:
            for strip in layer.strips:
                for cb in getattr(strip, "channelbags", []):
                    fcs.extend(cb.fcurves)
    return fcs


def smooth_all_curves(obj, const_frames=()):
    for fc in get_fcurves(obj):
        for kp in fc.keyframe_points:
            f = int(round(kp.co.x))
            kp.interpolation = "CONSTANT" if f in const_frames else "BEZIER"


def build_set():
    m_floor = make_vinyl_mat("Floor", (0.24, 0.17, 0.13), roughness=0.35, coat=0.45)
    m_wood = make_vinyl_mat("Wood", (0.26, 0.12, 0.06), roughness=0.36, coat=0.48)
    m_cream = make_vinyl_mat("Cream", (0.68, 0.52, 0.38), roughness=0.60, coat=0.12)
    m_booth = make_vinyl_mat("Booth", (0.64, 0.06, 0.06), roughness=0.20, coat=0.82)
    m_table = make_vinyl_mat("Table", (0.50, 0.33, 0.19), roughness=0.20, coat=0.72)
    m_steel = make_vinyl_mat("Steel", (0.76, 0.78, 0.82), roughness=0.18, metallic=0.90, coat=0.35)
    m_dark = make_vinyl_mat("Dark", (0.10, 0.11, 0.14), roughness=0.28, metallic=0.65)
    m_gold = make_vinyl_mat("Gold", (0.90, 0.68, 0.18), roughness=0.24, metallic=0.75)
    m_lantern = make_vinyl_mat("Lantern", (0.96, 0.14, 0.04), roughness=0.28, emission=(1.0, 0.24, 0.05), emission_strength=6.8)
    m_flame = make_vinyl_mat("Flame", (1.0, 0.46, 0.05), roughness=0.2, emission=(1.0, 0.52, 0.08), emission_strength=11.0)
    m_white = make_vinyl_mat("White", (0.96, 0.95, 0.92), roughness=0.30, coat=0.58)
    m_steam = make_vinyl_mat("Steam", (0.94, 0.94, 0.96), roughness=0.8, coat=0.0, emission=(0.9, 0.9, 0.94), emission_strength=0.45)
    m_screen = make_vinyl_mat("LapScr", (0.30, 0.74, 1.0), roughness=0.1, emission=(0.35, 0.80, 1.0), emission_strength=8.5)
    m_rain = make_vinyl_mat("RainWin", (0.04, 0.10, 0.22), roughness=0.14, coat=0.92, emission=(0.06, 0.14, 0.30), emission_strength=1.4)

    m_yale = make_tex_mat("YaleMat", "yale_pennant.png", roughness=0.42, coat=0.15)
    m_tips = make_tex_mat("TipsMat", "tips_label.png", roughness=0.40, coat=0.15)
    m_menu = make_tex_mat("MenuMat", "menu_board.png", roughness=0.35, coat=0.25, emission_strength=0.35)
    m_fu = make_tex_mat("FuMat", "fu_banner.png", roughness=0.35, coat=0.30, emission_strength=0.45)
    m_neon = make_tex_mat("NeonOpenMat", "neon_open.png", roughness=0.15, coat=0.90, emission_strength=2.8)
    m_poster = make_tex_mat("PosterDishMat", "poster_dish.png", roughness=0.36, coat=0.25, emission_strength=0.28)

    add_box("Floor", (16, 16, 0.2), (0, 0, -0.1), m_floor, bevel=0)
    add_box("Ceiling", (16, 16, 0.2), (0, 0, 5.2), m_cream, bevel=0)
    add_box("WallBack_L", (5.2, 0.25, 5.2), (-4.8, 5.2, 2.6), m_wood, bevel=0)
    add_box("WallBack_R", (5.2, 0.25, 5.2), (4.8, 5.2, 2.6), m_wood, bevel=0)
    add_box("WallBack_T", (4.4, 0.25, 1.8), (0, 5.2, 4.3), m_wood, bevel=0)
    add_box("WallBack_B", (4.4, 0.25, 1.4), (0, 5.2, 0.7), m_wood, bevel=0)
    add_box("PassShelf", (4.7, 0.85, 0.14), (0, 5.05, 1.46), m_steel, bevel=0.03)
    add_box("KitchenBack", (8.0, 0.2, 5.2), (0, 7.8, 2.6), m_steel, bevel=0)
    add_box("WokStove", (2.6, 0.9, 1.0), (0.6, 6.9, 0.5), m_steel, bevel=0.02)
    flame = add_sphere("WokFlame", 0.44, (0.6, 6.85, 1.24), (1.1, 0.7, 1.8), m_flame)

    for i in range(4):
        bpy.ops.mesh.primitive_cylinder_add(radius=0.18, depth=0.08, location=(-1.45, 5.02, 1.56 + i * 0.085))
        bpy.context.active_object.data.materials.append(m_white)
    for px in (-1.2, -0.5, 0.9, 1.5):
        bpy.ops.mesh.primitive_cylinder_add(radius=0.22, depth=0.05, location=(px, 7.55, 3.05), rotation=(math.pi / 2, 0, 0))
        bpy.context.active_object.data.materials.append(m_dark)

    add_box("WallL", (0.25, 16, 5.2), (-7.0, 0, 2.6), m_cream, bevel=0)
    add_box("WallR", (0.25, 16, 5.2), (7.0, 0, 2.6), m_wood, bevel=0)
    add_box("RainWindow", (0.14, 4.2, 2.8), (6.85, 0.2, 2.55), m_rain, bevel=0.02)
    add_box("WallFront", (16, 0.25, 5.2), (0, -6.8, 2.6), m_wood, bevel=0)

    # All wall decor normals facing inward!
    add_plane("MenuBoard_BackL", 2.2, 1.1, (-3.6, 5.04, 3.25), (math.pi / 2, 0, 0), m_menu)
    add_plane("YalePennant", 1.4, 0.7, (3.1, 5.04, 3.25), (math.pi / 2, 0, 0), m_yale)
    add_plane("NeonOpen_Back", 1.6, 0.8, (3.3, 5.04, 2.10), (math.pi / 2, 0, 0), m_neon)
    add_plane("FuDiamond_L", 0.95, 0.95, (-2.65, 5.04, 2.15), (math.pi / 2, 0, math.pi / 4), m_fu)
    add_plane("FuDiamond_R", 0.95, 0.95, (2.65, 5.04, 4.20), (math.pi / 2, 0, math.pi / 4), m_fu)
    add_plane("Poster_Left1", 1.05, 1.32, (-6.82, -2.1, 2.65), (math.pi / 2, 0, math.pi / 2), m_poster)
    add_plane("MenuBoard_Left", 2.1, 1.05, (-6.82, 0.4, 2.85), (math.pi / 2, 0, math.pi / 2), m_menu)
    add_plane("FuDiamond_LWall", 0.95, 0.95, (-6.82, 2.8, 2.85), (math.pi / 2, 0, math.pi / 2), m_fu)
    add_plane("Poster_Right1", 1.05, 1.32, (6.82, -2.6, 2.65), (math.pi / 2, 0, -math.pi / 2), m_poster)
    add_plane("NeonOpen_Right", 1.5, 0.75, (6.82, 2.8, 2.75), (math.pi / 2, 0, -math.pi / 2), m_neon)
    add_plane("FuDiamond_Elders", 0.90, 0.90, (-3.95, -6.62, 2.55), (math.pi / 2, 0, math.pi * 1.25), m_fu)
    add_plane("MenuBoard_Elders", 2.0, 1.0, (-2.35, -6.62, 2.90), (math.pi / 2, 0, math.pi), m_menu)

    m_city_pink = make_vinyl_mat("CityPink", (1.0, 0.22, 0.56), emission=(1.0, 0.22, 0.56), emission_strength=3.6)
    m_city_cyan = make_vinyl_mat("CityCyan", (0.14, 0.88, 1.0), emission=(0.14, 0.88, 1.0), emission_strength=3.6)
    m_city_gold = make_vinyl_mat("CityGold", (1.0, 0.78, 0.22), emission=(1.0, 0.78, 0.22), emission_strength=3.6)
    for i, (cy, cz, mat) in enumerate(((-1.0, 2.9, m_city_pink), (0.2, 2.4, m_city_cyan), (1.4, 3.1, m_city_gold), (0.8, 1.9, m_city_pink))):
        add_box(f"CityNeon_{i}", (0.06, 0.65, 0.18), (6.72, cy, cz), mat, bevel=0.02)

    bulb_mats = [m_city_gold, m_city_cyan, m_city_pink]
    for row_i, by in enumerate((-3.2, -1.2, 0.8, 2.8, 4.4)):
        for col_i, bx in enumerate((-4.2, -2.6, -1.0, 0.6, 2.2, 3.8)):
            sag = 0.28 * math.sin((col_i / 5.0) * math.pi)
            add_sphere(f"Bulb_{row_i}_{col_i}", 0.065, (bx, by, 4.78 - sag), (1, 1, 1), bulb_mats[(row_i + col_i) % 3])

    bokeh_objs = []
    bokeh_spots = [
        (-5.6, 4.6, 3.5), (-4.2, 4.8, 3.9), (-2.2, 4.7, 4.1), (2.4, 4.7, 4.0), (4.6, 4.6, 3.6),
        (5.8, 3.2, 3.4), (5.8, 1.2, 3.7), (5.8, -1.4, 3.5), (-5.8, -3.5, 3.3), (-4.2, -5.8, 3.6),
        (-1.4, -5.8, 3.8), (1.8, -5.6, 3.5), (0.0, 4.4, 4.3), (-5.5, 2.2, 3.8),
    ]
    for i, (bx, by, bz) in enumerate(bokeh_spots):
        mat = m_city_gold if i % 3 == 0 else (m_city_cyan if i % 3 == 1 else m_city_pink)
        bokeh_objs.append(add_sphere(f"Bokeh_{i}", 0.042 + (i % 2) * 0.014, (bx, by, bz), (1, 1, 1), mat))

    lantern_pivs = []
    for idx, (lx, ly) in enumerate(((-2.8, 1.2), (0.0, 2.3), (2.4, 1.0), (0.0, -2.0))):
        piv = add_empty(f"LanPiv_{idx}", (lx, ly, 5.0))
        add_sphere(f"Lan_{idx}", 0.42, (0, 0, -0.96), (1.18, 1.18, 0.86), m_lantern, parent=piv)
        add_box(f"LanCT_{idx}", (0.34, 0.34, 0.08), (0, 0, -0.60), m_gold, parent=piv, bevel=0.01)
        add_box(f"LanCB_{idx}", (0.28, 0.28, 0.08), (0, 0, -1.32), m_gold, parent=piv, bevel=0.01)
        add_box(f"LanT_{idx}", (0.09, 0.09, 0.38), (0, 0, -1.55), m_gold, parent=piv, bevel=0.01)
        lantern_pivs.append(piv)

    for bx in (-2.6, 2.6):
        for by in (-2.5, 0.2):
            add_box(f"BSeat_{bx}_{by}", (2.15, 1.05, 0.56), (bx, by, 0.28), m_booth, bevel=0.08)
            add_box(f"BBack_{bx}_{by}", (2.15, 0.30, 1.42), (bx, by - 0.55, 0.96), m_booth, bevel=0.08)
            add_box(f"BTab_{bx}_{by}", (2.05, 1.05, 0.11), (bx, by + 0.95, 0.95), m_table, bevel=0.03)
            add_box(f"BLeg_{bx}_{by}", (0.18, 0.18, 0.95), (bx, by + 0.95, 0.475), m_dark, bevel=0.01)

    add_box("LapBase", (0.66, 0.46, 0.04), (2.50, 1.12, 1.02), m_steel, bevel=0.01)
    lid = add_box("LapLid", (0.66, 0.03, 0.44), (2.50, 1.33, 1.24), m_steel, bevel=0.01)
    lid.rotation_euler = (math.radians(-16), 0, 0)
    scr = add_box("LapScr", (0.58, 0.02, 0.36), (2.50, 1.31, 1.24), m_screen, bevel=0)
    scr.rotation_euler = (math.radians(-16), 0, 0)
    bpy.ops.mesh.primitive_cone_add(radius1=0.46, radius2=0.14, depth=0.34, location=(2.6, 1.05, 3.05))
    bpy.context.active_object.data.materials.append(m_dark)
    add_box("LampCord", (0.04, 0.04, 2.1), (2.6, 1.05, 4.15), m_dark, bevel=0)

    add_box("Counter", (3.2, 1.0, 1.25), (-3.8, 3.3, 0.625), m_wood, bevel=0.04)
    add_box("CounterTop", (3.4, 1.2, 0.12), (-3.8, 3.3, 1.31), m_table, bevel=0.03)
    bpy.ops.mesh.primitive_cylinder_add(radius=0.14, depth=0.30, location=(-2.7, 3.0, 1.52))
    bpy.context.active_object.data.materials.append(m_steam)
    add_plane("TipsLbl", 0.24, 0.12, (-2.7, 2.85, 1.52), (math.pi / 2, 0, 0), m_tips)
    return flame, lantern_pivs, bokeh_objs


def build_human(name, shirt, pants, hair, skin, shoe, faces_dict, kind="leo", height_scale=1.0):
    root = add_empty(f"{name}_Root", (0, 0, 0))
    root.scale = (height_scale, height_scale, height_scale)
    m_skin = make_vinyl_mat(f"{name}_Skin", skin, roughness=0.30, coat=0.70)
    m_shirt = make_vinyl_mat(f"{name}_Shirt", shirt, roughness=0.34, coat=0.55)
    m_pants = make_vinyl_mat(f"{name}_Pants", pants, roughness=0.42, coat=0.35)
    m_hair = make_vinyl_mat(f"{name}_Hair", hair, roughness=0.25, coat=0.84)
    m_shoe = make_vinyl_mat(f"{name}_Shoe", shoe, roughness=0.30, coat=0.65)
    m_gold = make_vinyl_mat(f"{name}_Gold", (0.82, 0.67, 0.34), roughness=0.32, coat=0.55)

    body = add_empty(f"{name}_Body", (0, 0, 0.88), parent=root)
    add_box(f"{name}_Torso", (0.78, 0.44, 0.84), (0, 0, 0.42), m_shirt, parent=body, bevel=0.06)

    tex_map = {"leo": "leo_jacket.png", "mom": "mom_apron.png", "grandma": "grandma_cardigan.png", "grandpa": "grandpa_tweed.png", "wu": "wu_suit.png"}
    mt = make_tex_mat(f"{name}_Outfit", tex_map[kind], roughness=0.34, coat=0.45)
    add_plane(f"{name}_Front", 0.72, 0.78, (0, -0.226, 0.42), (math.pi / 2, 0, 0), mt, parent=body)

    head = add_empty(f"{name}_Head", (0, 0, 0.86), parent=body)
    add_box(f"{name}_HeadBox", (0.64, 0.60, 0.58), (0, 0, 0.29), m_skin, parent=head, bevel=0.11)

    faces = {}
    for k, png in faces_dict.items():
        fm = make_tex_mat(f"{name}_F_{k}", png, roughness=0.30, coat=0.65, use_alpha=True)
        faces[k] = add_plane(f"{name}_FP_{k}", 0.52, 0.48, (0, -0.304, 0.29), (math.pi / 2, 0, 0), fm, parent=head, no_shadow=True)

    if kind == "leo":
        add_sphere(f"{name}_HCap", 0.36, (0, 0.04, 0.49), (1.03, 0.92, 0.56), m_hair, parent=head)
        for lx, ly, lz, r in ((-0.18, -0.15, 0.61, 0.16), (0.0, -0.19, 0.64, 0.19), (0.18, -0.15, 0.61, 0.16), (-0.16, 0.05, 0.66, 0.16), (0.16, 0.05, 0.66, 0.16)):
            add_sphere(f"{name}_HC_{lx}", r, (lx, ly, lz), (1.0, 1.0, 0.84), m_hair, parent=head)
        add_box(f"{name}_HBack", (0.66, 0.24, 0.42), (0, 0.21, 0.34), m_hair, parent=head, bevel=0.08)
    elif kind == "mom":
        add_sphere(f"{name}_HTop", 0.37, (0, 0.05, 0.53), (1.05, 0.95, 0.56), m_hair, parent=head)
        add_sphere(f"{name}_HSL", 0.20, (-0.21, -0.15, 0.57), (1.15, 0.68, 0.58), m_hair, parent=head)
        add_sphere(f"{name}_HSR", 0.20, (0.21, -0.15, 0.57), (1.15, 0.68, 0.58), m_hair, parent=head)
        add_sphere(f"{name}_HBun", 0.22, (0, 0.37, 0.36), (1.0, 0.85, 1.0), m_hair, parent=head)
    elif kind == "grandma":
        for k in range(8):
            a = k / 8 * math.tau
            add_sphere(f"{name}_Curl_{k}", 0.20, (math.cos(a) * 0.31, math.sin(a) * 0.14 + 0.08, 0.42 + (0.14 if math.sin(a) > 0 else 0.0)), (1.0, 1.0, 0.9), m_hair, parent=head)
        add_sphere(f"{name}_CTop", 0.24, (0, 0.02, 0.62), (1.25, 1.0, 0.72), m_hair, parent=head)
    elif kind == "grandpa":
        add_sphere(f"{name}_GTop", 0.36, (0, 0.06, 0.54), (1.04, 0.98, 0.58), m_hair, parent=head)
        add_sphere(f"{name}_GCrest", 0.22, (0, -0.12, 0.64), (1.40, 0.78, 0.62), m_hair, parent=head)
        add_sphere(f"{name}_GSL", 0.18, (-0.31, 0.04, 0.38), (0.65, 1.2, 0.95), m_hair, parent=head)
        add_sphere(f"{name}_GSR", 0.18, (0.31, 0.04, 0.38), (0.65, 1.2, 0.95), m_hair, parent=head)
    else:
        add_sphere(f"{name}_HL", 0.18, (-0.31, 0.06, 0.36), (0.65, 1.3, 0.9), m_hair, parent=head)
        add_sphere(f"{name}_HR", 0.18, (0.31, 0.06, 0.36), (0.65, 1.3, 0.9), m_hair, parent=head)
        add_box(f"{name}_HB", (0.64, 0.16, 0.30), (0, 0.25, 0.35), m_hair, parent=head, bevel=0.07)

    arms = {}
    for side, sx in (("L", -0.55), ("R", 0.55)):
        arm = add_empty(f"{name}_Arm{side}", (sx, 0, 0.74), parent=body)
        if kind == "mom":
            add_box(f"{name}_Slv{side}", (0.30, 0.34, 0.30), (0, 0, -0.12), m_shirt, parent=arm, bevel=0.05)
            add_box(f"{name}_FArm{side}", (0.27, 0.31, 0.44), (0, 0, -0.46), m_skin, parent=arm, bevel=0.05)
        elif kind == "leo":
            add_box(f"{name}_AB{side}", (0.29, 0.34, 0.68), (0, 0, -0.28), m_shirt, parent=arm, bevel=0.05)
            add_box(f"{name}_Cuff{side}", (0.30, 0.35, 0.10), (0, 0, -0.60), m_gold, parent=arm, bevel=0.02)
        else:
            add_box(f"{name}_AB{side}", (0.29, 0.34, 0.72), (0, 0, -0.30), m_shirt, parent=arm, bevel=0.05)
        add_c_hand(f"{name}_Hnd{side}", (0, 0, -0.72), m_skin, parent=arm)
        arms[side] = arm

    legs = {}
    for side, lx in (("L", -0.20), ("R", 0.20)):
        leg = add_empty(f"{name}_Leg{side}", (lx, 0, 0.88), parent=root)
        add_box(f"{name}_LB{side}", (0.35, 0.38, 0.78), (0, 0, -0.39), m_pants, parent=leg, bevel=0.05)
        add_box(f"{name}_Sh{side}", (0.36, 0.46, 0.16), (0, -0.05, -0.80), m_shoe, parent=leg, bevel=0.05)
        legs[side] = leg

    return {"root": root, "body": body, "head": head, "arm_l": arms["L"], "arm_r": arms["R"], "leg_l": legs["L"], "leg_r": legs["R"], "faces": faces}


def build_baobot():
    root = add_empty("BaoBot_Root", (0, 0, 0))
    m_white = make_vinyl_mat("BotWhite", (0.96, 0.96, 0.95), roughness=0.18, coat=0.92)
    m_grey = make_vinyl_mat("BotGrey", (0.58, 0.62, 0.66), roughness=0.30, metallic=0.55)
    m_red = make_vinyl_mat("BotRed", (0.78, 0.12, 0.16), roughness=0.22, coat=0.80)
    m_cyan = make_vinyl_mat("BotCyan", (0.31, 0.85, 1.0), roughness=0.1, emission=(0.31, 0.85, 1.0), emission_strength=6.8)
    m_green = make_vinyl_mat("BotGreen", (0.2, 0.92, 0.45), roughness=0.1, emission=(0.2, 0.92, 0.45), emission_strength=4.5)
    m_amber = make_vinyl_mat("BotAmber", (1.0, 0.72, 0.18), roughness=0.1, emission=(1.0, 0.72, 0.18), emission_strength=4.5)
    m_dark = make_vinyl_mat("BotDark", (0.12, 0.12, 0.14), roughness=0.35)
    m_steel = make_vinyl_mat("BotSteel", (0.78, 0.80, 0.84), roughness=0.20, metallic=0.88)
    m_steam = make_vinyl_mat("BotSteam", (0.95, 0.95, 0.97), roughness=0.8, emission=(0.9, 0.9, 0.94), emission_strength=0.32)

    add_box("BotBase", (0.68, 0.56, 0.36), (0, 0, 0.24), m_white, parent=root, bevel=0.10)
    for wx in (-0.26, 0.26):
        for wy in (-0.18, 0.18):
            bpy.ops.mesh.primitive_cylinder_add(radius=0.09, depth=0.08, location=(wx, wy, 0.09), rotation=(0, math.pi / 2, 0))
            w = bpy.context.active_object
            w.data.materials.append(m_dark)
            w.parent = root

    body = add_empty("BotBody", (0, 0, 0.42), parent=root)
    add_box("BotTorso", (0.66, 0.50, 0.62), (0, 0, 0.32), m_white, parent=body, bevel=0.12)
    add_box("BotBowL", (0.14, 0.06, 0.10), (-0.09, -0.26, 0.54), m_red, parent=body, bevel=0.02)
    add_box("BotBowR", (0.14, 0.06, 0.10), (0.09, -0.26, 0.54), m_red, parent=body, bevel=0.02)
    add_sphere("BotBowC", 0.045, (0, -0.27, 0.54), (1, 1, 1), m_red, parent=body)
    for dx, mat in ((-0.12, m_cyan), (0.0, m_green), (0.12, m_amber)):
        add_sphere(f"BotLED_{dx}", 0.032, (dx, -0.26, 0.34), (1, 1, 1), mat, parent=body)

    head = add_empty("BotHead", (0, 0, 0.66), parent=body)
    add_box("BotHeadBox", (0.86, 0.56, 0.58), (0, 0, 0.30), m_white, parent=head, bevel=0.12)
    for ex in (-0.45, 0.45):
        bpy.ops.mesh.primitive_cylinder_add(radius=0.13, depth=0.08, location=(ex, 0, 0.30), rotation=(0, math.pi / 2, 0))
        ear = bpy.context.active_object
        ear.data.materials.append(m_grey)
        ear.parent = head
        bpy.ops.mesh.primitive_cylinder_add(radius=0.08, depth=0.09, location=(ex, 0, 0.30), rotation=(0, math.pi / 2, 0))
        ring = bpy.context.active_object
        ring.data.materials.append(m_cyan)
        ring.parent = head

    m_snorm = make_tex_mat("BotScrNorm", "bot_normal.png", roughness=0.1, coat=0.9, emission_strength=4.8)
    m_shappy = make_tex_mat("BotScrHappy", "bot_happy.png", roughness=0.1, coat=0.9, emission_strength=4.8)
    scr_norm = add_plane("BotScrN", 0.66, 0.40, (0, -0.285, 0.30), (math.pi / 2, 0, 0), m_snorm, parent=head, no_shadow=True)
    scr_happy = add_plane("BotScrH", 0.66, 0.40, (0, -0.285, 0.30), (math.pi / 2, 0, 0), m_shappy, parent=head, no_shadow=True)

    for sx in (-0.40, 0.40):
        add_box(f"BotArm_{sx}", (0.14, 0.48, 0.14), (sx, -0.26, 0.34), m_grey, parent=body, bevel=0.04)
    bpy.ops.mesh.primitive_cylinder_add(radius=0.38, depth=0.04, location=(0, -0.52, 0.40))
    tray = bpy.context.active_object
    tray.data.materials.append(m_steel)
    tray.parent = body
    for bx, by in ((-0.12, -0.50), (0.12, -0.50), (0.0, -0.60)):
        add_sphere(f"BotBun_{bx}", 0.10, (bx, by, 0.48), (1.0, 1.0, 0.78), m_white, parent=body)
    # Smaller, subtler rising steam puffs tucked cleanly above tray
    steam = [add_sphere(f"BotSt_{i}", 0.032, ((i % 2 - 0.5) * 0.14, -0.58, 0.62 + i * 0.10), (1, 1, 1), m_steam, parent=body) for i in range(3)]
    return {"root": root, "body": body, "head": head, "scr_norm": scr_norm, "scr_happy": scr_happy, "steam": steam}


def setup_lights():
    w = bpy.data.worlds.new("World")
    bpy.context.scene.world = w
    bg = w.node_tree.nodes["Background"]
    bg.inputs["Color"].default_value = (0.04, 0.05, 0.10, 1.0)
    bg.inputs["Strength"].default_value = 0.42

    def pt(name, loc, col, en, sz=0.85):
        ld = bpy.data.lights.new(name, type="POINT")
        ld.color = col
        ld.energy = en
        ld.shadow_soft_size = sz
        lo = bpy.data.objects.new(name, ld)
        lo.location = loc
        bpy.context.collection.objects.link(lo)
        return lo

    pt("LanL", (-2.8, 1.2, 3.5), (1.0, 0.66, 0.34), 165)
    pt("LanC", (0.0, 2.3, 3.5), (1.0, 0.64, 0.32), 185)
    pt("LanR", (2.4, 1.0, 3.5), (1.0, 0.68, 0.36), 155)
    pt("Kitchen", (0.2, 6.2, 2.9), (1.0, 0.72, 0.40), 235)
    pt("LapBounce", (2.50, 1.02, 1.48), (0.28, 0.74, 1.0), 48, sz=0.55)
    pt("RimGold", (2.9, -0.3, 2.65), (1.0, 0.76, 0.40), 90, sz=0.6)
    pt("EldersWarm", (-2.6, 0.0, 2.55), (1.0, 0.74, 0.46), 145, sz=0.9)
    pt("EldersCorner", (-4.8, -4.6, 3.0), (1.0, 0.42, 0.66), 65, sz=1.1)  # Gentle warm-pink fill for Shot 4 corner!
    pt("WuAmber", (-2.6, 2.2, 2.4), (1.0, 0.66, 0.34), 155)
    pt("WuBlue", (-5.0, 3.8, 2.4), (0.34, 0.60, 1.0), 130)

    p_pink = pt("PulsePink", (-4.2, 4.6, 3.4), (1.0, 0.20, 0.58), 55, sz=1.2)
    p_cyan = pt("PulseCyan", (4.2, 4.5, 3.3), (0.14, 0.88, 1.0), 65, sz=1.2)
    p_gold = pt("PulseGold", (0.0, -3.5, 4.0), (1.0, 0.76, 0.22), 45, sz=1.3)
    for f in range(1, TOTAL_FRAMES + 1, 6):
        p_pink.data.energy = 30 + 75 * (0.5 + 0.5 * math.sin(f * 0.22))
        p_cyan.data.energy = 35 + 85 * (0.5 + 0.5 * math.cos(f * 0.26))
        p_gold.data.energy = 25 + 60 * (0.5 + 0.5 * math.sin(f * 0.18 + 1.2))
        p_pink.data.keyframe_insert("energy", frame=f)
        p_cyan.data.keyframe_insert("energy", frame=f)
        p_gold.data.keyframe_insert("energy", frame=f)


def cam_key(cam, frame, loc, target, fstop=2.8, lens=34):
    cam.location = loc
    d = Vector(target) - Vector(loc)
    cam.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
    cam.data.lens = lens
    cam.data.dof.use_dof = True
    cam.data.dof.focus_distance = d.length
    cam.data.dof.aperture_fstop = fstop
    cam.keyframe_insert("location", frame=frame)
    cam.keyframe_insert("rotation_euler", frame=frame)
    cam.data.keyframe_insert("lens", frame=frame)
    cam.data.dof.keyframe_insert("focus_distance", frame=frame)


def main():
    sc = reset_scene()
    flame, lan_pivs, bokeh_objs = build_set()
    setup_lights()

    leo = build_human("Leo", (0.14, 0.34, 0.76), (0.24, 0.37, 0.59), (0.05, 0.05, 0.06), (0.93, 0.72, 0.56), (0.95, 0.95, 0.96), {"smile": "leo_smile.png", "talk": "leo_talk.png", "groan": "leo_groan.png"}, kind="leo")
    mom = build_human("Mom", (0.97, 0.95, 0.92), (0.11, 0.11, 0.16), (0.05, 0.05, 0.06), (0.93, 0.72, 0.56), (0.08, 0.08, 0.08), {"angry": "mom_angry.png", "scream": "mom_scream.png"}, kind="mom")
    grandma = build_human("Grandma", (0.24, 0.54, 0.27), (0.12, 0.12, 0.12), (0.73, 0.73, 0.73), (0.91, 0.71, 0.55), (0.08, 0.08, 0.08), {"smile": "grandma_smile.png", "talk": "grandma_talk.png"}, kind="grandma", height_scale=0.88)
    grandpa = build_human("Grandpa", (0.48, 0.32, 0.20), (0.35, 0.24, 0.16), (0.94, 0.94, 0.94), (0.91, 0.71, 0.55), (0.16, 0.10, 0.06), {"smile": "grandpa_smile.png"}, kind="grandpa")
    wu = build_human("MrWu", (0.75, 0.64, 0.48), (0.66, 0.55, 0.39), (0.42, 0.29, 0.20), (0.91, 0.71, 0.55), (0.29, 0.18, 0.10), {"tired": "wu_tired.png", "talk": "wu_talk.png"}, kind="wu")
    bot = build_baobot()

    m_steel = make_vinyl_mat("Spat", (0.84, 0.86, 0.90), roughness=0.18, metallic=0.92)
    add_box("MomSpat", (0.09, 0.04, 0.78), (0, -0.08, -0.96), m_steel, parent=mom["arm_r"], bevel=0.01)
    m_bill = make_tex_mat("BillMat", "overdue_bill.png", roughness=0.5, coat=0.1)
    add_plane("WuBill", 0.46, 0.28, (0, -0.14, -0.82), (math.pi / 2 - 0.3, 0, 0), m_bill, parent=wu["arm_r"])

    # Lip-sync schedules (snappier 4-frame swaps!)
    leo_talk = [(f, f + 3) for f in range(B1_S + 2, B1_E - 4, 7)] + [(f, f + 3) for f in range(B3_S + 38, B3_E - 4, 7)]
    leo_groan = [(B3_S, B3_S + 36)]
    used = {x for a, b in leo_talk + leo_groan for x in range(a, b + 1)}
    leo_smile = []
    st = None
    for f in range(1, TOTAL_FRAMES + 1):
        if f not in used and st is None:
            st = f
        elif f in used and st is not None:
            leo_smile.append((st, f - 1))
            st = None
    if st is not None:
        leo_smile.append((st, TOTAL_FRAMES))
    set_vis(leo["faces"]["talk"], leo_talk)
    set_vis(leo["faces"]["groan"], leo_groan)
    set_vis(leo["faces"]["smile"], leo_smile)

    set_vis(mom["faces"]["scream"], [(f, f + 4) for f in range(B2_S, B2_E, 7)])
    set_vis(mom["faces"]["angry"], [(f + 5, min(B2_E, f + 6)) for f in range(B2_S, B2_E, 7)] + [(1, B2_S - 1), (B2_E + 1, TOTAL_FRAMES)])
    set_vis(grandma["faces"]["talk"], [(f, f + 4) for f in range(B4_S, B4_E, 8)])
    set_vis(grandma["faces"]["smile"], [(f + 5, min(B4_E, f + 7)) for f in range(B4_S, B4_E, 8)] + [(1, B4_S - 1), (B4_E + 1, TOTAL_FRAMES)])
    set_vis(wu["faces"]["talk"], [(f, f + 4) for f in range(B5_S, B5_E, 8)])
    set_vis(wu["faces"]["tired"], [(f + 5, min(B5_E, f + 7)) for f in range(B5_S, B5_E, 8)] + [(1, B5_S - 1), (B5_E + 1, TOTAL_FRAMES)])
    set_vis(bot["scr_happy"], [(B6_S, TOTAL_FRAMES)])
    set_vis(bot["scr_norm"], [(1, B6_S - 1)])

    # Ambient motion
    for i, p in enumerate(lan_pivs):
        for f in range(1, TOTAL_FRAMES + 1, 8):
            p.rotation_euler = (0.055 * math.sin(f * 0.055 + i), 0.075 * math.cos(f * 0.048 + i), 0)
            p.keyframe_insert("rotation_euler", frame=f)
    for i, b in enumerate(bokeh_objs):
        z0, x0 = b.location.z, b.location.x
        for f in range(1, TOTAL_FRAMES + 1, 10):
            b.location.z = z0 + 0.30 * math.sin(f * 0.045 + i)
            b.location.x = x0 + 0.22 * math.cos(f * 0.035 + i)
            b.keyframe_insert("location", frame=f)
    for f in range(1, TOTAL_FRAMES + 1, 3):
        flame.scale = (1.0 + 0.22 * math.sin(f * 0.8), 0.7, 1.52 + 0.48 * math.cos(f * 1.0))
        flame.keyframe_insert("scale", frame=f)
    for i, sp in enumerate(bot["steam"]):
        for f in range(1, TOTAL_FRAMES + 1, 4):
            t = ((f + i * 14) % 42) / 42.0
            sp.location.z = 0.60 + t * 0.38
            sp.scale = (1.0 - t * 0.6, 1.0 - t * 0.6, 1.0 - t * 0.6)
            sp.keyframe_insert("location", frame=f)
            sp.keyframe_insert("scale", frame=f)

    cam_d = bpy.data.cameras.new("Cam")
    cam_d.lens = 34
    cam = bpy.data.objects.new("Cam", cam_d)
    bpy.context.collection.objects.link(cam)
    sc.camera = cam

    # ============================================================
    # SHOT 1: Viral Hook — Leo energetic typing -> anticipation squash -> $14 POP!
    # ============================================================
    leo["root"].location = (2.6, 0.25, -0.32)
    leo["root"].rotation_euler = (0, 0, math.radians(180))
    leo["leg_l"].rotation_euler = (math.radians(-85), 0, 0)
    leo["leg_r"].rotation_euler = (math.radians(-85), 0, 0)
    for k in ("location", "rotation_euler"):
        leo["root"].keyframe_insert(k, frame=B1_S)
        leo["root"].keyframe_insert(k, frame=B1_E)
    leo["leg_l"].keyframe_insert("rotation_euler", frame=B1_S)
    leo["leg_r"].keyframe_insert("rotation_euler", frame=B1_S)

    b1_pop = B1_S + int((B1_E - B1_S) * 0.56)
    for f in range(B1_S, B1_E, 2):
        # Fast excited typing + head bounce matching speech rhythm
        if f < b1_pop - 4:
            leo["body"].location.z = 0.88 + 0.038 * abs(math.sin(f * 0.32))
            leo["body"].rotation_euler = (math.radians(-5 + 3 * math.sin(f * 0.28)), math.radians(3 * math.sin(f * 0.22)), 0)
            leo["arm_l"].rotation_euler = (math.radians(-62 + 16 * math.sin(f * 0.85)), 0, math.radians(-8))
            leo["arm_r"].rotation_euler = (math.radians(-62 + 16 * math.cos(f * 0.90)), 0, math.radians(8))
            leo["head"].rotation_euler = (math.radians(-10 + 7 * math.sin(f * 0.35)), math.radians(8 * math.sin(f * 0.20)), 0)
            squash_key(leo["body"], f, 1.0 + 0.04 * math.sin(f * 0.45))
        elif f < b1_pop:
            # Anticipation squash crouch right before "$14!"
            leo["body"].location.z = 0.82
            leo["body"].rotation_euler = (math.radians(-12), 0, 0)
            leo["head"].rotation_euler = (math.radians(-16), 0, 0)
            squash_key(leo["body"], f, 0.86)
        elif f < b1_pop + 10:
            # Overshoot stretch pop-up leaning right toward camera!
            leo["body"].location.z = 0.96 if f < b1_pop + 5 else 0.90
            leo["body"].rotation_euler = (math.radians(8), math.radians(-4), 0)
            leo["arm_l"].rotation_euler = (math.radians(-115), 0, math.radians(-22))
            leo["arm_r"].rotation_euler = (math.radians(-115), 0, math.radians(22))
            leo["head"].rotation_euler = (math.radians(6), math.radians(-6), 0)
            squash_key(leo["body"], f, 1.13 if f < b1_pop + 5 else 0.97)
        else:
            leo["body"].location.z = 0.88 + 0.03 * math.sin(f * 0.35)
            leo["body"].rotation_euler = (math.radians(3), math.radians(4 * math.sin(f * 0.25)), 0)
            leo["arm_l"].rotation_euler = (math.radians(-85 + 14 * math.sin(f * 0.45)), 0, math.radians(-16))
            leo["arm_r"].rotation_euler = (math.radians(-85 + 14 * math.cos(f * 0.45)), 0, math.radians(16))
            leo["head"].rotation_euler = (math.radians(-4 + 6 * math.sin(f * 0.32)), math.radians(7 * math.sin(f * 0.24)), 0)
            squash_key(leo["body"], f, 1.0 + 0.03 * math.sin(f * 0.35))
        leo["body"].keyframe_insert("location", frame=f)
        for k in ("body", "arm_l", "arm_r", "head"):
            leo[k].keyframe_insert("rotation_euler", frame=f)

    # Mid-shot punch-in cut right on "$14!" (goopie.yt style)
    cam_key(cam, B1_S, (0.65, 3.15, 1.92), (2.55, 0.45, 1.28), fstop=2.8, lens=30)
    cam_key(cam, b1_pop - 1, (0.95, 2.90, 1.86), (2.56, 0.45, 1.28), fstop=2.6, lens=32)
    cam_key(cam, b1_pop, (1.58, 2.28, 1.74), (2.60, 0.40, 1.32), fstop=2.3, lens=36)
    cam_key(cam, B1_E, (1.42, 2.40, 1.76), (2.60, 0.42, 1.30), fstop=2.4, lens=34)

    # ============================================================
    # SHOT 2: Mom — Snappy wind-up + overshoot spatula slams & squash bounce!
    # ============================================================
    mom["root"].location = (0.0, 5.6, 0.45)
    mom["root"].rotation_euler = (0, 0, 0)
    mom["root"].keyframe_insert("location", frame=B2_S)
    for f in range(B2_S, B2_E, 2):
        cyc = (f - B2_S) % 16
        if cyc < 4:
            # Anticipation pull back
            arm_r_x, body_x, sz, head_x = -158, 6, 1.10, -8
        elif cyc < 8:
            # Fast snap slam down!
            arm_r_x, body_x, sz, head_x = -72, -14, 0.87, 12
        elif cyc < 12:
            # Overshoot rebound
            arm_r_x, body_x, sz, head_x = -112, -4, 1.06, 2
        else:
            # Hold settle
            arm_r_x, body_x, sz, head_x = -126, -7, 0.99, 5
        mom["body"].rotation_euler = (math.radians(body_x), math.radians(5 * math.sin(f * 0.4)), math.radians(10 * math.sin(f * 0.35)))
        mom["arm_r"].rotation_euler = (math.radians(arm_r_x), 0, math.radians(-10 + 12 * math.sin(f * 0.4)))
        mom["arm_l"].rotation_euler = (math.radians(-62 + 34 * math.cos(f * 0.52)), 0, math.radians(14))
        mom["head"].rotation_euler = (math.radians(head_x), math.radians(12 * math.cos(f * 0.45)), math.radians(5 * math.sin(f * 0.5)))
        squash_key(mom["body"], f, sz)
        for k in ("body", "arm_r", "arm_l", "head"):
            mom[k].keyframe_insert("rotation_euler", frame=f)

    cam_key(cam, B2_S, (0.35, 2.20, 2.08), (0.0, 5.6, 2.30), fstop=2.6, lens=32)
    b2_punch = B2_S + int((B2_E - B2_S) * 0.65)
    cam_key(cam, b2_punch - 1, (0.12, 2.48, 2.10), (0.0, 5.6, 2.32), fstop=2.5, lens=34)
    cam_key(cam, b2_punch, (-0.18, 2.98, 2.14), (0.0, 5.6, 2.34), fstop=2.3, lens=39)
    cam_key(cam, B2_E, (-0.14, 2.82, 2.12), (0.0, 5.6, 2.32), fstop=2.4, lens=36)

    # ============================================================
    # SHOT 3: Leo Walk — Dynamic swagger + footstep squash + groan shrug!
    # ============================================================
    leo["root"].location = (0.0, -3.4, 0)
    leo["root"].rotation_euler = (0, 0, math.radians(180))
    leo["root"].keyframe_insert("location", frame=B3_S)
    leo["root"].keyframe_insert("rotation_euler", frame=B3_S)
    leo["root"].location = (0.0, 1.5, 0)
    leo["root"].keyframe_insert("location", frame=B3_E)

    for f in range(B3_S, B3_E + 1, 2):
        ph = (f - B3_S) * 0.30
        sw = math.sin(ph) * 0.68
        contact = abs(math.cos(ph))  # 1 at passing, 0 at contact
        bob = abs(math.sin(ph)) * 0.13
        sz = 0.91 + 0.14 * (1.0 - contact)  # snappy footstep squash/stretch!
        is_groan = f < B3_S + 38
        leo["leg_l"].rotation_euler = (sw, 0, 0)
        leo["leg_r"].rotation_euler = (-sw, 0, 0)
        if is_groan:
            # Exasperated shrug walk!
            leo["arm_l"].rotation_euler = (math.radians(-42) - sw * 0.5, 0, math.radians(-20))
            leo["arm_r"].rotation_euler = (math.radians(-42) + sw * 0.5, 0, math.radians(20))
            leo["body"].rotation_euler = (math.radians(8), math.sin(ph) * 0.08, math.sin(ph) * 0.09)
            leo["head"].rotation_euler = (math.radians(10), math.sin(ph * 0.8) * 0.18, 0)
        else:
            # Determined Ivy-League stride!
            leo["arm_l"].rotation_euler = (-sw * 1.08, 0, math.radians(-8))
            leo["arm_r"].rotation_euler = (sw * 1.08, 0, math.radians(8))
            leo["body"].rotation_euler = (math.radians(6), math.sin(ph) * 0.06, math.sin(ph) * 0.10)
            leo["head"].rotation_euler = (math.radians(-5), -math.sin(ph) * 0.07, 0)
        leo["body"].location.z = 0.88 + bob
        squash_key(leo["body"], f, sz)
        leo["body"].keyframe_insert("location", frame=f)
        for k in ("leg_l", "leg_r", "arm_l", "arm_r", "body", "head"):
            leo[k].keyframe_insert("rotation_euler", frame=f)

    cam_key(cam, B3_S, (0.0, 0.25, 1.84), (0.0, -3.4, 1.48), fstop=3.2, lens=30)
    cam_key(cam, B3_E, (0.0, 4.25, 1.86), (0.0, 1.3, 1.56), fstop=2.8, lens=33)

    # ============================================================
    # SHOT 4: Grandma & Grandpa — Lively warm banter & chuckle!
    # ============================================================
    grandma["root"].location = (-3.15, -2.45, -0.26)
    grandma["root"].rotation_euler = (0, 0, math.radians(180))
    grandma["leg_l"].rotation_euler = (math.radians(-85), 0, 0)
    grandma["leg_r"].rotation_euler = (math.radians(-85), 0, 0)
    grandma["root"].keyframe_insert("location", frame=B4_S)
    grandpa["root"].location = (-2.05, -2.45, -0.32)
    grandpa["root"].rotation_euler = (0, 0, math.radians(180))
    grandpa["leg_l"].rotation_euler = (math.radians(-85), 0, 0)
    grandpa["leg_r"].rotation_euler = (math.radians(-85), 0, 0)
    grandpa["root"].keyframe_insert("location", frame=B4_S)
    for f in range(B4_S, B4_E, 2):
        grandma["head"].rotation_euler = (math.radians(-6 + 9 * math.sin(f * 0.32)), math.radians(12 * math.cos(f * 0.20)), math.radians(4 * math.sin(f * 0.28)))
        grandma["arm_r"].rotation_euler = (math.radians(-52 + 26 * math.sin(f * 0.36)), 0, math.radians(-10))
        grandma["arm_l"].rotation_euler = (math.radians(-26 + 14 * math.cos(f * 0.28)), 0, math.radians(8))
        grandma["body"].rotation_euler = (math.radians(-4 + 4 * math.sin(f * 0.22)), 0, math.radians(5 * math.cos(f * 0.18)))
        squash_key(grandma["body"], f, 1.0 + 0.045 * math.sin(f * 0.32))
        # Grandpa nods & chuckles fondly toward Grandma!
        grandpa["head"].rotation_euler = (math.radians(4 + 6 * math.sin(f * 0.26)), math.radians(-18 + 8 * math.sin(f * 0.14)), 0)
        grandpa["body"].location.z = 0.88 + 0.024 * abs(math.sin(f * 0.28))
        squash_key(grandpa["body"], f, 1.0 + 0.03 * math.sin(f * 0.28))
        for k in ("head", "arm_r", "arm_l", "body"):
            grandma[k].keyframe_insert("rotation_euler", frame=f)
        grandpa["head"].keyframe_insert("rotation_euler", frame=f)
        grandpa["body"].keyframe_insert("location", frame=f)
    cam_key(cam, B4_S, (-0.15, -0.55, 1.88), (-2.60, -2.45, 1.32), fstop=2.8, lens=24)
    cam_key(cam, B4_E, (-0.52, -0.88, 1.80), (-2.60, -2.45, 1.30), fstop=2.6, lens=25)

    # ============================================================
    # SHOT 5: Mr. Wu — Dramatic OVERDUE bill wind-up + thrust snap!
    # ============================================================
    wu["root"].location = (-3.7, 2.8, 0)
    wu["root"].rotation_euler = (0, 0, math.radians(-18))
    wu["root"].keyframe_insert("location", frame=B5_S)
    b5_hit = B5_S + int((B5_E - B5_S) * 0.54)
    for f in range(B5_S, B5_E, 2):
        if f < b5_hit - 6:
            wu["body"].location.z = 0.88 + 0.02 * math.sin(f * 0.18)
            wu["body"].rotation_euler = (math.radians(2), 0, math.radians(3 * math.sin(f * 0.14)))
            wu["arm_r"].rotation_euler = (math.radians(-60 + 10 * math.sin(f * 0.20)), 0, 0)
            wu["head"].rotation_euler = (math.radians(-4 + 4 * math.sin(f * 0.16)), math.radians(10 * math.sin(f * 0.22)), 0)
            squash_key(wu["body"], f, 1.0)
        elif f < b5_hit:
            # Anticipation wind-up pulling bill back
            wu["body"].location.z = 0.84
            wu["body"].rotation_euler = (math.radians(8), 0, math.radians(-6))
            wu["arm_r"].rotation_euler = (math.radians(-28), 0, math.radians(-10))
            wu["head"].rotation_euler = (math.radians(-8), 0, 0)
            squash_key(wu["body"], f, 0.90)
        elif f < b5_hit + 8:
            # Dramatic thrust toward camera with overshoot!
            wu["body"].location.z = 0.92
            wu["body"].rotation_euler = (math.radians(-10), 0, math.radians(4))
            wu["arm_r"].rotation_euler = (math.radians(-102 if f < b5_hit + 4 else -88), 0, 0)
            wu["head"].rotation_euler = (math.radians(6), math.radians(6 * math.sin(f * 0.8)), 0)
            squash_key(wu["body"], f, 1.11 if f < b5_hit + 4 else 0.98)
        else:
            # Heavy tired head-shake holding bill out
            wu["body"].location.z = 0.88 + 0.015 * math.sin(f * 0.16)
            wu["body"].rotation_euler = (math.radians(-4), 0, 0)
            wu["arm_r"].rotation_euler = (math.radians(-88 + 5 * math.sin(f * 0.22)), 0, 0)
            wu["head"].rotation_euler = (math.radians(5), math.radians(14 * math.sin(f * 0.36)), 0)
            squash_key(wu["body"], f, 1.0)
        wu["body"].keyframe_insert("location", frame=f)
        for k in ("body", "arm_r", "head"):
            wu[k].keyframe_insert("rotation_euler", frame=f)

    # Punch-in cut right on "OVERDUE bills!"
    cam_key(cam, B5_S, (-2.6, -0.45, 1.85), (-3.7, 2.8, 1.70), fstop=2.6, lens=32)
    cam_key(cam, b5_hit - 1, (-2.85, -0.05, 1.86), (-3.7, 2.8, 1.71), fstop=2.5, lens=34)
    cam_key(cam, b5_hit, (-3.15, 0.52, 1.88), (-3.7, 2.8, 1.70), fstop=2.3, lens=38)
    cam_key(cam, B5_E, (-3.05, 0.38, 1.87), (-3.7, 2.8, 1.70), fstop=2.4, lens=36)

    # ============================================================
    # SHOT 6: Bao-Bot turbo roll-in + brake overshoot + Leo double-take wave!
    # ============================================================
    leo["root"].location = (2.6, 0.25, -0.32)
    leo["root"].rotation_euler = (0, 0, math.radians(180))
    leo["leg_l"].rotation_euler = (math.radians(-85), 0, 0)
    leo["leg_r"].rotation_euler = (math.radians(-85), 0, 0)
    for k in ("location", "rotation_euler"):
        leo["root"].keyframe_insert(k, frame=B6_S)
    leo["leg_l"].keyframe_insert("rotation_euler", frame=B6_S)
    leo["leg_r"].keyframe_insert("rotation_euler", frame=B6_S)
    for f in range(B6_S, B6_E, 2):
        if f < B6_S + 26:
            leo["head"].rotation_euler = (math.radians(-8), math.radians(-10), 0)
            leo["arm_l"].rotation_euler = (math.radians(-58), 0, 0)
            squash_key(leo["body"], f, 1.0)
        else:
            # Double-take & happy wave at Bao-Bot!
            leo["head"].rotation_euler = (math.radians(-4 + 5 * math.sin(f * 0.3)), math.radians(-24 + 5 * math.cos(f * 0.2)), 0)
            leo["arm_l"].rotation_euler = (math.radians(-128 + 20 * math.sin(f * 0.55)), 0, math.radians(-18))
            squash_key(leo["body"], f, 1.0 + 0.05 * math.sin(f * 0.35))
        leo["head"].keyframe_insert("rotation_euler", frame=f)
        leo["arm_l"].keyframe_insert("rotation_euler", frame=f)

    # Bao-Bot parked off-camera in Shots 1-5
    bot["root"].location = (12.0, 12.0, 0.0)
    bot["root"].keyframe_insert("location", frame=1)
    bot["root"].keyframe_insert("location", frame=B6_S - 1)
    # Fast turbo roll-in with overshoot past target, then settle!
    bot["root"].location = (0.15, 2.05, 0)
    bot["root"].rotation_euler = (0, 0, math.radians(-115))
    bot["root"].keyframe_insert("location", frame=B6_S)
    bot["root"].keyframe_insert("rotation_euler", frame=B6_S)
    bot["root"].location = (1.58, 1.04, 0)  # overshoot!
    bot["root"].keyframe_insert("location", frame=B6_S + 32)
    bot["root"].location = (1.42, 1.15, 0)  # settle back!
    bot["root"].keyframe_insert("location", frame=B6_S + 44)
    for f in range(B6_S, B6_E, 2):
        if f < B6_S + 30:
            pitch = -10  # leans forward zooming in!
            sz = 1.04
        elif f < B6_S + 40:
            pitch = 14  # brakes hard tilting back!
            sz = 0.87
        elif f < B6_S + 50:
            pitch = -5
            sz = 1.10
        else:
            pitch = 3 * math.sin(f * 0.35)
            sz = 1.0 + 0.04 * math.sin(f * 0.42)
        bot["body"].rotation_euler = (math.radians(pitch), 0, 0)
        bot["body"].location.z = 0.42 + 0.028 * abs(math.sin(f * 0.36))
        bot["head"].rotation_euler = (math.radians(5 * math.sin(f * 0.28)), math.radians(8 * math.cos(f * 0.22)), 0)
        squash_key(bot["body"], f, sz)
        bot["body"].keyframe_insert("rotation_euler", frame=f)
        bot["body"].keyframe_insert("location", frame=f)
        bot["head"].keyframe_insert("rotation_euler", frame=f)

    cam_key(cam, B6_S, (-0.15, 2.75, 1.85), (1.95, 0.78, 1.22), fstop=2.8, lens=32)
    cam_key(cam, B6_E, (0.38, 2.30, 1.74), (2.02, 0.75, 1.20), fstop=2.5, lens=35)

    # Smooth BEZIER everywhere, sharp CONSTANT cuts on beat boundaries + mid-shot punch-ins!
    smooth_all_curves(cam, const_frames=(B1_E, B2_E, B3_E, B4_E, B5_E, b1_pop - 1, b2_punch - 1, b5_hit - 1))
    smooth_all_curves(bot["root"], const_frames=(1, B6_S - 1))
    for rig in (leo, mom, grandma, grandpa, wu):
        for k in ("root", "body", "head", "arm_l", "arm_r", "leg_l", "leg_r"):
            smooth_all_curves(rig[k])

    blend_path = OUT / "antigravity_v4.blend"
    bpy.ops.wm.save_as_mainfile(filepath=str(blend_path))
    print(f"SAVED: {blend_path}")
    bpy.ops.render.render(animation=True)
    print("ANTIGRAVITY V4 RENDER COMPLETE")


if __name__ == "__main__":
    main()

"""Blender 5.3 Episode 1 v3 — Toy-vinyl Roblox style matching user's uploaded lineup:
  - Royal-blue zip-up jacket w/ gold/white cuffs, zipper, chest flap pockets (Kid)
  - White short-sleeve shirt + bare forearms + red bib apron (Mom)
  - Sculpted C-shaped claw hands & smooth bubbly hair on all characters
  - Clean minimal oval-eyed faces matching reference image
  - Balanced soft lighting (zero blown-out highlights on Beat 5)
"""

import math
import os
from pathlib import Path

import bpy
from mathutils import Vector

FPS = 30
RES_X = 720
RES_Y = 1280
SAMPLES = 16

BEAT_DURS = [6.98, 5.02, 9.14, 7.03, 7.87]
TOTAL_SEC = sum(BEAT_DURS)
TOTAL_FRAMES = int(round(TOTAL_SEC * FPS))

B1_END = int(round(BEAT_DURS[0] * FPS))
B2_END = B1_END + int(round(BEAT_DURS[1] * FPS))
B3_END = B2_END + int(round(BEAT_DURS[2] * FPS))
B4_END = B3_END + int(round(BEAT_DURS[3] * FPS))

TEX_DIR = Path(os.path.abspath("blender_ep1/textures_v3"))
OUT_DIR = Path(os.path.abspath("export/_work/blender_ep1_v3"))
OUT_DIR.mkdir(parents=True, exist_ok=True)


def reset_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.render.engine = "BLENDER_EEVEE"
    scene.render.resolution_x = RES_X
    scene.render.resolution_y = RES_Y
    scene.render.resolution_percentage = 100
    scene.render.fps = FPS
    scene.frame_start = 1
    scene.frame_end = TOTAL_FRAMES
    if hasattr(scene.eevee, "taa_render_samples"):
        scene.eevee.taa_render_samples = SAMPLES
    scene.view_settings.view_transform = "AgX"
    try:
        scene.view_settings.look = "AgX - Medium High Contrast"
    except Exception:
        pass
    scene.render.image_settings.file_format = "JPEG"
    scene.render.image_settings.quality = 94
    scene.render.filepath = str(OUT_DIR / "frame_")
    return scene


def make_mat(name, color, roughness=0.35, metallic=0.0, emission=None, emission_strength=0.0):
    if name in bpy.data.materials:
        return bpy.data.materials[name]
    mat = bpy.data.materials.new(name=name)
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (*color, 1.0)
    bsdf.inputs["Roughness"].default_value = roughness
    bsdf.inputs["Metallic"].default_value = metallic
    if "Specular IOR Level" in bsdf.inputs:
        bsdf.inputs["Specular IOR Level"].default_value = 0.45
    if emission is not None and "Emission Color" in bsdf.inputs:
        bsdf.inputs["Emission Color"].default_value = (*emission, 1.0)
        bsdf.inputs["Emission Strength"].default_value = emission_strength
    return mat


def make_tex_mat(name, png_name, roughness=0.36):
    if name in bpy.data.materials:
        return bpy.data.materials[name]
    mat = bpy.data.materials.new(name=name)
    nt = mat.node_tree
    bsdf = nt.nodes.get("Principled BSDF")
    tex = nt.nodes.new("ShaderNodeTexImage")
    tex.image = bpy.data.images.load(str(TEX_DIR / png_name))
    nt.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = roughness
    return mat


def add_box(name, size, loc, mat, parent=None, bevel=0.028):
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
    if parent is not None:
        obj.parent = parent
    return obj


def add_sphere(name, radius, loc, scale, mat, parent=None):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=radius, location=loc, segments=24, ring_count=16)
    obj = bpy.context.active_object
    obj.name = name
    obj.scale = scale
    bpy.ops.object.shade_smooth()
    obj.data.materials.append(mat)
    if parent is not None:
        obj.parent = parent
    return obj


def add_uv_plane(name, width, height, loc, rot_euler, mat, parent=None):
    bpy.ops.mesh.primitive_plane_add(size=1.0, location=loc, rotation=rot_euler)
    obj = bpy.context.active_object
    obj.name = name
    obj.scale = (width, height, 1.0)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    obj.data.materials.append(mat)
    if parent is not None:
        obj.parent = parent
    return obj


def add_empty(name, loc, parent=None):
    empty = bpy.data.objects.new(name, None)
    empty.location = loc
    bpy.context.collection.objects.link(empty)
    if parent is not None:
        empty.parent = parent
    return empty


def add_c_hand(name, loc, skin_mat, parent):
    """Smooth toy-vinyl C-shaped Roblox claw hand."""
    hand = add_empty(name, loc, parent=parent)
    add_box(f"{name}_Palm", (0.24, 0.20, 0.14), (0, 0, -0.02), skin_mat, parent=hand, bevel=0.04)
    add_box(f"{name}_ProngL", (0.075, 0.20, 0.16), (-0.09, 0, -0.13), skin_mat, parent=hand, bevel=0.03)
    add_box(f"{name}_ProngR", (0.075, 0.20, 0.16), (0.09, 0, -0.13), skin_mat, parent=hand, bevel=0.03)
    return hand


def set_vis_range(obj, show_ranges):
    def in_any(f):
        return any(a <= f <= b for a, b in show_ranges)

    obj.hide_render = True
    obj.hide_viewport = True
    obj.keyframe_insert(data_path="hide_render", frame=1)
    obj.keyframe_insert(data_path="hide_viewport", frame=1)

    events = set([1, TOTAL_FRAMES])
    for a, b in show_ranges:
        events.update([max(1, a - 1), max(1, a), min(TOTAL_FRAMES, b), min(TOTAL_FRAMES, b + 1)])

    for f in sorted(events):
        vis = in_any(f)
        obj.hide_render = not vis
        obj.hide_viewport = not vis
        obj.keyframe_insert(data_path="hide_render", frame=f)
        obj.keyframe_insert(data_path="hide_viewport", frame=f)


def build_restaurant():
    m_floor = make_mat("Floor", (0.30, 0.23, 0.18), roughness=0.52)
    m_wood = make_mat("WoodWall", (0.28, 0.14, 0.08), roughness=0.46)
    m_cream = make_mat("CreamWall", (0.74, 0.62, 0.48), roughness=0.68)
    m_booth = make_mat("RedBooth", (0.54, 0.07, 0.08), roughness=0.34)
    m_table = make_mat("TableTop", (0.60, 0.44, 0.28), roughness=0.30)
    m_counter = make_mat("Counter", (0.24, 0.12, 0.06), roughness=0.38)
    m_steel = make_mat("Steel", (0.76, 0.78, 0.82), roughness=0.22, metallic=0.85)
    m_lantern = make_mat(
        "Lantern", (0.96, 0.16, 0.06), roughness=0.32, emission=(1.0, 0.26, 0.08), emission_strength=4.8
    )
    m_gold = make_mat("Gold", (0.88, 0.68, 0.20), roughness=0.28, metallic=0.7)
    m_white = make_mat("White", (0.94, 0.94, 0.92), roughness=0.42)
    m_dark = make_mat("DarkMetal", (0.14, 0.15, 0.18), roughness=0.30, metallic=0.6)
    m_rain_win = make_mat(
        "RainWin", (0.07, 0.14, 0.26), roughness=0.18, emission=(0.08, 0.16, 0.30), emission_strength=1.2
    )
    m_flame = make_mat(
        "Flame", (1.0, 0.46, 0.06), roughness=0.2, emission=(1.0, 0.50, 0.08), emission_strength=9.0
    )
    m_steam = make_mat(
        "Steam", (0.94, 0.94, 0.96), roughness=0.8, emission=(0.9, 0.9, 0.92), emission_strength=0.45
    )
    m_laptop_screen = make_mat(
        "LaptopScreen", (0.25, 0.60, 1.0), roughness=0.1, emission=(0.35, 0.72, 1.0), emission_strength=5.0
    )

    m_yale_tex = make_tex_mat("YalePennantMat", "yale_pennant.png", roughness=0.48)
    m_tips_tex = make_tex_mat("TipsMat", "tips_label.png", roughness=0.45)

    add_box("Floor", (14.0, 14.0, 0.2), (0, 0, -0.1), m_floor, bevel=0)
    add_box("Ceiling", (14.0, 14.0, 0.2), (0, 0, 5.2), m_cream, bevel=0)

    add_box("BackWall_L", (4.8, 0.25, 5.2), (-4.6, 5.0, 2.6), m_wood, bevel=0)
    add_box("BackWall_R", (4.8, 0.25, 5.2), (4.6, 5.0, 2.6), m_wood, bevel=0)
    add_box("BackWall_Top", (4.4, 0.25, 1.8), (0.0, 5.0, 4.3), m_wood, bevel=0)
    add_box("BackWall_Bot", (4.4, 0.25, 1.4), (0.0, 5.0, 0.7), m_wood, bevel=0)
    add_box("PassThroughShelf", (4.6, 0.78, 0.12), (0.0, 4.85, 1.46), m_steel, bevel=0.02)

    add_box("KitchenBack", (8.0, 0.2, 5.2), (0.0, 7.6, 2.6), m_steel, bevel=0)
    add_box("WokStove", (2.6, 0.9, 1.0), (0.5, 6.8, 0.5), m_steel, bevel=0.02)
    flame = add_sphere("WokFlame", 0.42, (0.5, 6.75, 1.18), (1.1, 0.7, 1.7), m_flame)

    add_box("LeftWall", (0.25, 14.0, 5.2), (-6.8, 0, 2.6), m_cream, bevel=0)
    add_box("RightWall", (0.25, 14.0, 5.2), (6.8, 0, 2.6), m_wood, bevel=0)
    add_box("RainWindow", (0.14, 3.6, 2.6), (6.65, 0.1, 2.5), m_rain_win, bevel=0.02)

    add_box("FrontWall_L", (5.0, 0.25, 5.2), (-4.5, -5.0, 2.6), m_wood, bevel=0)
    add_box("FrontWall_R", (6.5, 0.25, 5.2), (3.5, -5.0, 2.6), m_wood, bevel=0)
    add_box("DoorTop", (2.4, 0.3, 1.6), (-0.9, -5.0, 4.4), m_dark, bevel=0)

    for idx, (lx, ly) in enumerate(((-2.8, 1.2), (0.0, 2.2), (2.4, 1.0))):
        add_sphere(f"Lantern_{idx}", 0.42, (lx, ly, 4.02), (1.16, 1.16, 0.86), m_lantern)
        add_box(f"LanCapTop_{idx}", (0.34, 0.34, 0.08), (lx, ly, 4.38), m_gold, bevel=0.01)
        add_box(f"LanCapBot_{idx}", (0.28, 0.28, 0.08), (lx, ly, 3.66), m_gold, bevel=0.01)
        add_box(f"LanTassel_{idx}", (0.08, 0.08, 0.36), (lx, ly, 3.44), m_gold, bevel=0.01)

    add_box("CounterBase", (3.3, 1.0, 1.25), (-2.9, 1.8, 0.625), m_counter, bevel=0.03)
    add_box("CounterTop", (3.5, 1.22, 0.12), (-2.9, 1.8, 1.31), m_table, bevel=0.02)
    add_box("Register", (0.55, 0.45, 0.35), (-3.55, 1.75, 1.54), m_dark, bevel=0.02)
    add_box("Phone", (0.32, 0.28, 0.14), (-2.25, 1.65, 1.44), m_white, bevel=0.02)
    bpy.ops.mesh.primitive_cylinder_add(radius=0.14, depth=0.30, location=(-1.72, 1.55, 1.52))
    tips_jar = bpy.context.active_object
    tips_jar.data.materials.append(m_steam)
    add_uv_plane("TipsLabel", 0.24, 0.12, (-1.72, 1.40, 1.52), (math.pi / 2, 0, 0), m_tips_tex)

    add_box("Pillar", (0.55, 0.55, 5.2), (1.35, 3.4, 2.6), m_wood, bevel=0.02)
    add_uv_plane("YalePennant", 1.30, 0.64, (1.35, 3.10, 2.72), (math.pi / 2, 0, 0), m_yale_tex)

    add_box("BoothSeat", (1.9, 1.0, 0.55), (4.2, -0.4, 0.275), m_booth, bevel=0.06)
    add_box("BoothBack", (1.9, 0.28, 1.40), (4.2, -0.95, 0.95), m_booth, bevel=0.06)
    add_box("BoothTable", (1.85, 1.05, 0.10), (4.2, 0.55, 0.95), m_table, bevel=0.02)
    add_box("BoothLeg", (0.18, 0.18, 0.95), (4.2, 0.55, 0.475), m_dark, bevel=0.01)

    bpy.ops.mesh.primitive_cone_add(radius1=0.45, radius2=0.14, depth=0.32, location=(4.2, 0.45, 2.95))
    bpy.context.active_object.data.materials.append(m_dark)
    add_box("LampCord", (0.04, 0.04, 2.2), (4.2, 0.45, 4.10), m_dark, bevel=0)

    add_box("LaptopBase", (0.64, 0.44, 0.04), (4.05, 0.52, 1.02), m_steel, bevel=0.01)
    lid = add_box("LaptopLid", (0.64, 0.03, 0.42), (4.05, 0.72, 1.23), m_steel, bevel=0.01)
    lid.rotation_euler = (math.radians(-16), 0, 0)
    scr = add_box("LaptopScreen", (0.56, 0.02, 0.35), (4.05, 0.70, 1.23), m_laptop_screen, bevel=0)
    scr.rotation_euler = (math.radians(-16), 0, 0)

    bpy.ops.mesh.primitive_cylinder_add(radius=0.24, depth=0.03, location=(4.78, 0.46, 1.015))
    bpy.context.active_object.data.materials.append(m_white)
    for bx, by in ((4.70, 0.43), (4.86, 0.44), (4.78, 0.54)):
        add_sphere(f"Bun_{bx}", 0.09, (bx, by, 1.08), (1.0, 1.0, 0.75), m_white)

    steam_puffs = []
    for i in range(4):
        sp = add_sphere(f"Steam_{i}", 0.045 + i * 0.010, (4.78 + (i % 2 - 0.5) * 0.07, 0.48, 1.22 + i * 0.13), (1, 1, 1), m_steam)
        steam_puffs.append(sp)

    return flame, steam_puffs


def build_character(
    name,
    shirt_color,
    pants_color,
    hair_color,
    skin_color,
    face_textures: dict,
    shoe_color=(0.90, 0.90, 0.92),
    kind="kid",  # kid | mom | dad
):
    root = add_empty(f"{name}_Root", (0, 0, 0))
    m_skin = make_mat(f"{name}_Skin", skin_color, roughness=0.34)
    m_shirt = make_mat(f"{name}_Shirt", shirt_color, roughness=0.36)
    m_pants = make_mat(f"{name}_Pants", pants_color, roughness=0.45)
    m_hair = make_mat(f"{name}_Hair", hair_color, roughness=0.38)
    m_shoe = make_mat(f"{name}_Shoe", shoe_color, roughness=0.36)
    m_pack = make_mat(f"{name}_Pack", (0.14, 0.16, 0.22), roughness=0.55)
    m_yale_roll = make_mat(f"{name}_YaleRoll", (0.06, 0.20, 0.50), roughness=0.45)
    m_gold = make_mat(f"{name}_GoldCuff", (0.80, 0.65, 0.34), roughness=0.38)

    body = add_empty(f"{name}_Body", (0, 0, 0.88), parent=root)
    add_box(f"{name}_Torso", (0.78, 0.44, 0.84), (0, 0, 0.42), m_shirt, parent=body, bevel=0.06)

    if kind == "kid":
        m_jfront = make_tex_mat("KidJacketFrontV3", "kid_jacket_front.png", roughness=0.36)
        add_uv_plane(f"{name}_JacketFront", 0.72, 0.78, (0, -0.226, 0.42), (math.pi / 2, 0, 0), m_jfront, parent=body)
        # Backpack + rolled Yale pennant
        add_box(f"{name}_Backpack", (0.56, 0.26, 0.64), (0, 0.34, 0.42), m_pack, parent=body, bevel=0.05)
        bpy.ops.mesh.primitive_cylinder_add(radius=0.075, depth=0.60, location=(-0.18, 0.38, 0.76), rotation=(0, 0.24, 0))
        roll = bpy.context.active_object
        roll.data.materials.append(m_yale_roll)
        roll.parent = body
    elif kind == "mom":
        m_afront = make_tex_mat("MomApronFrontV3", "mom_apron_front.png", roughness=0.38)
        add_uv_plane(f"{name}_ApronFront", 0.72, 0.78, (0, -0.226, 0.42), (math.pi / 2, 0, 0), m_afront, parent=body)

    # Head pivot
    head_piv = add_empty(f"{name}_Head", (0, 0, 0.86), parent=body)
    add_box(f"{name}_HeadBox", (0.64, 0.60, 0.58), (0, 0, 0.29), m_skin, parent=head_piv, bevel=0.09)

    faces = {}
    for expr_key, png_name in face_textures.items():
        fm = make_tex_mat(f"{name}_FaceV3_{expr_key}", png_name, roughness=0.34)
        plane = add_uv_plane(
            f"{name}_FacePlane_{expr_key}",
            0.52,
            0.48,
            (0, -0.305, 0.29),
            (math.pi / 2, 0, 0),
            fm,
            parent=head_piv,
        )
        faces[expr_key] = plane

    # Smooth sculpted bubbly Roblox hair (matching the uploaded reference image!)
    if kind == "kid":
        # Rounded pompadour curls on top & swept side hair
        add_sphere(f"{name}_HairCap", 0.36, (0, 0.04, 0.48), (1.02, 0.92, 0.55), m_hair, parent=head_piv)
        for lx, ly, lz, r in (
            (-0.18, -0.14, 0.60, 0.16),
            (0.0, -0.18, 0.62, 0.18),
            (0.18, -0.14, 0.60, 0.16),
            (-0.16, 0.06, 0.64, 0.15),
            (0.16, 0.06, 0.64, 0.15),
        ):
            add_sphere(f"{name}_Curl_{lx}", r, (lx, ly, lz), (1.0, 1.0, 0.82), m_hair, parent=head_piv)
        add_box(f"{name}_HairBack", (0.66, 0.24, 0.42), (0, 0.21, 0.34), m_hair, parent=head_piv, bevel=0.08)
    elif kind == "mom":
        # Smooth swept dark hair + low bun behind head (just like reference Mom!)
        add_sphere(f"{name}_HairTop", 0.37, (0, 0.04, 0.49), (1.04, 0.94, 0.58), m_hair, parent=head_piv)
        add_sphere(f"{name}_SideSweepL", 0.22, (-0.22, -0.16, 0.52), (1.2, 0.7, 0.65), m_hair, parent=head_piv)
        add_sphere(f"{name}_SideSweepR", 0.22, (0.22, -0.16, 0.52), (1.2, 0.7, 0.65), m_hair, parent=head_piv)
        add_sphere(f"{name}_HairBun", 0.21, (0, 0.36, 0.36), (1.0, 0.85, 1.0), m_hair, parent=head_piv)
    else:
        # Dad receding grey side tufts
        add_sphere(f"{name}_HairL", 0.18, (-0.31, 0.06, 0.36), (0.65, 1.3, 0.9), m_hair, parent=head_piv)
        add_sphere(f"{name}_HairR", 0.18, (0.31, 0.06, 0.36), (0.65, 1.3, 0.9), m_hair, parent=head_piv)
        add_box(f"{name}_HairB", (0.64, 0.16, 0.30), (0, 0.25, 0.35), m_hair, parent=head_piv, bevel=0.07)

    # Arms + sculpted C-shaped claw hands
    for side, sx in (("L", -0.55), ("R", 0.55)):
        arm = add_empty(f"{name}_Arm{side}", (sx, 0, 0.74), parent=body)
        if kind == "mom":
            # Short white sleeve + smooth bare skin forearm (exact match to reference!)
            add_box(f"{name}_Sleeve{side}", (0.30, 0.34, 0.30), (0, 0, -0.12), m_shirt, parent=arm, bevel=0.05)
            add_box(f"{name}_Forearm{side}", (0.27, 0.31, 0.44), (0, 0, -0.46), m_skin, parent=arm, bevel=0.05)
        elif kind == "kid":
            # Royal blue sleeve + gold/white cuff stripe band
            add_box(f"{name}_ArmBox{side}", (0.29, 0.34, 0.68), (0, 0, -0.28), m_shirt, parent=arm, bevel=0.05)
            add_box(f"{name}_Cuff{side}", (0.30, 0.35, 0.10), (0, 0, -0.60), m_gold, parent=arm, bevel=0.02)
        else:
            add_box(f"{name}_ArmBox{side}", (0.29, 0.34, 0.72), (0, 0, -0.30), m_shirt, parent=arm, bevel=0.05)
        add_c_hand(f"{name}_Hand{side}", (0, 0, -0.72), m_skin, parent=arm)
        if side == "L":
            arm_l = arm
        else:
            arm_r = arm

    # Legs + rounded shoes
    leg_l = add_empty(f"{name}_LegL", (-0.20, 0, 0.88), parent=root)
    add_box(f"{name}_LegLBox", (0.35, 0.38, 0.78), (0, 0, -0.39), m_pants, parent=leg_l, bevel=0.05)
    add_box(f"{name}_ShoeL", (0.36, 0.46, 0.16), (0, -0.05, -0.80), m_shoe, parent=leg_l, bevel=0.05)

    leg_r = add_empty(f"{name}_LegR", (0.20, 0, 0.88), parent=root)
    add_box(f"{name}_LegRBox", (0.35, 0.38, 0.78), (0, 0, -0.39), m_pants, parent=leg_r, bevel=0.05)
    add_box(f"{name}_ShoeR", (0.36, 0.46, 0.16), (0, -0.05, -0.80), m_shoe, parent=leg_r, bevel=0.05)

    return {"root": root, "body": body, "head": head_piv, "arm_l": arm_l, "arm_r": arm_r, "leg_l": leg_l, "leg_r": leg_r, "faces": faces}


def kf_walk(rig, start_f, end_f, stride=0.52):
    for f in range(start_f, end_f + 1, 6):
        ph = (f - start_f) * 0.28
        sw = math.sin(ph) * stride
        bob = abs(math.sin(ph)) * 0.08
        rig["leg_l"].rotation_euler = (sw, 0, 0)
        rig["leg_r"].rotation_euler = (-sw, 0, 0)
        rig["arm_l"].rotation_euler = (-sw * 0.85, 0, 0)
        rig["arm_r"].rotation_euler = (sw * 0.85, 0, 0)
        rig["body"].location.z = 0.88 + bob
        for k in ("leg_l", "leg_r", "arm_l", "arm_r"):
            rig[k].keyframe_insert(data_path="rotation_euler", frame=f)
        rig["body"].keyframe_insert(data_path="location", frame=f)


def setup_lighting():
    world = bpy.data.worlds.new("World")
    bpy.context.scene.world = world
    bg = world.node_tree.nodes["Background"]
    bg.inputs["Color"].default_value = (0.08, 0.09, 0.14, 1.0)
    bg.inputs["Strength"].default_value = 0.55

    def add_point(name, loc, color, energy, size=0.85):
        ld = bpy.data.lights.new(name, type="POINT")
        ld.color = color
        ld.energy = energy
        ld.shadow_soft_size = size
        lo = bpy.data.objects.new(name, ld)
        lo.location = loc
        bpy.context.collection.objects.link(lo)
        return lo

    # Balanced soft toy-studio + restaurant lighting (NO blown-out faces!)
    add_point("LanternLight_L", (-2.8, 1.2, 3.4), (1.0, 0.72, 0.44), 240)
    add_point("LanternLight_C", (0.0, 2.2, 3.4), (1.0, 0.70, 0.42), 270)
    add_point("LanternLight_R", (2.4, 1.0, 3.4), (1.0, 0.72, 0.44), 220)
    add_point("DawnDoorLight", (-0.9, -4.5, 2.5), (0.62, 0.78, 1.0), 300)
    add_point("KitchenLight", (0.2, 6.1, 2.8), (1.0, 0.76, 0.48), 380)
    # Softened Beat 5 booth lights so Kid's face stays warm & natural!
    add_point("PendantLight2AM", (4.2, 0.35, 2.75), (1.0, 0.80, 0.55), 85, size=1.0)
    add_point("LaptopGlow", (4.05, 0.45, 1.45), (0.45, 0.72, 1.0), 55, size=0.7)
    add_point("DadAmber", (-3.8, 2.8, 2.3), (1.0, 0.70, 0.42), 230)
    add_point("DadBlue", (-5.4, 4.1, 2.3), (0.40, 0.62, 1.0), 170)


def set_cam_key(cam, frame, loc, target_loc):
    cam.location = loc
    direction = Vector(target_loc) - Vector(loc)
    cam.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()
    cam.keyframe_insert(data_path="location", frame=frame)
    cam.keyframe_insert(data_path="rotation_euler", frame=frame)


def main():
    scene = reset_scene()
    flame, steam_puffs = build_restaurant()
    setup_lighting()

    kid = build_character(
        "Kid",
        shirt_color=(0.13, 0.38, 0.70),   # exact royal blue from reference!
        pants_color=(0.18, 0.30, 0.50),   # denim blue jeans
        hair_color=(0.06, 0.06, 0.07),
        skin_color=(0.93, 0.78, 0.64),
        shoe_color=(0.88, 0.90, 0.94),
        face_textures={"smile": "kid_smile.png", "talk": "kid_talk.png", "groan": "kid_groan.png"},
        kind="kid",
    )
    mom = build_character(
        "Mom",
        shirt_color=(0.95, 0.94, 0.92),   # crisp white short-sleeve shirt
        pants_color=(0.14, 0.16, 0.20),   # dark slate pants
        hair_color=(0.06, 0.06, 0.07),
        skin_color=(0.94, 0.79, 0.66),
        shoe_color=(0.12, 0.12, 0.14),    # black flats
        face_textures={"angry": "mom_angry.png", "scream": "mom_scream.png"},
        kind="mom",
    )
    dad = build_character(
        "Dad",
        shirt_color=(0.56, 0.45, 0.32),
        pants_color=(0.22, 0.18, 0.14),
        hair_color=(0.30, 0.28, 0.26),
        skin_color=(0.89, 0.73, 0.60),
        shoe_color=(0.14, 0.12, 0.10),
        face_textures={"tired": "dad_tired.png", "talk": "dad_talk.png"},
        kind="dad",
    )

    m_steel = make_mat("SpatulaSteel", (0.82, 0.84, 0.88), roughness=0.2, metallic=0.9)
    add_box("MomSpatula", (0.09, 0.04, 0.78), (0, -0.08, -0.96), m_steel, parent=mom["arm_r"], bevel=0.01)

    m_bill = make_tex_mat("OverdueBillMat", "overdue_bill.png", roughness=0.55)
    add_uv_plane("DadBill", 0.46, 0.28, (0, -0.14, -0.82), (math.pi / 2 - 0.3, 0, 0), m_bill, parent=dad["arm_r"])

    # Lip-sync face swaps
    kid_talk = [(f, f + 4) for f in range(8, B1_END - 10, 10)] + [(f, f + 4) for f in range(B2_END + 96, B3_END - 8, 10)]
    kid_groan = [(B2_END + 6, B2_END + 95)]
    used = set()
    for a, b in kid_talk + kid_groan:
        used.update(range(a, b + 1))
    kid_smile = []
    start = None
    for f in range(1, TOTAL_FRAMES + 1):
        if f not in used and start is None:
            start = f
        elif f in used and start is not None:
            kid_smile.append((start, f - 1))
            start = None
    if start is not None:
        kid_smile.append((start, TOTAL_FRAMES))
    set_vis_range(kid["faces"]["talk"], kid_talk)
    set_vis_range(kid["faces"]["groan"], kid_groan)
    set_vis_range(kid["faces"]["smile"], kid_smile)

    mom_scream = [(f, f + 5) for f in range(B1_END, B2_END, 10)]
    mom_angry = [(f + 6, min(B2_END, f + 9)) for f in range(B1_END, B2_END, 10)] + [(1, B1_END - 1), (B2_END + 1, TOTAL_FRAMES)]
    set_vis_range(mom["faces"]["scream"], mom_scream)
    set_vis_range(mom["faces"]["angry"], mom_angry)

    dad_talk = [(f, f + 5) for f in range(B3_END, B4_END, 11)]
    dad_tired = [(f + 6, min(B4_END, f + 10)) for f in range(B3_END, B4_END, 11)] + [(1, B3_END - 1), (B4_END + 1, TOTAL_FRAMES)]
    set_vis_range(dad["faces"]["talk"], dad_talk)
    set_vis_range(dad["faces"]["tired"], dad_tired)

    for f in range(1, TOTAL_FRAMES + 1, 5):
        flame.scale = (1.0 + 0.16 * math.sin(f * 0.7), 0.7, 1.45 + 0.38 * math.cos(f * 0.9))
        flame.keyframe_insert(data_path="scale", frame=f)
    for idx, sp in enumerate(steam_puffs):
        for f in range(B4_END, TOTAL_FRAMES + 1, 8):
            t = ((f - B4_END + idx * 14) % 56) / 56.0
            sp.location.z = 1.18 + t * 0.65
            sp.scale = (1.0 - t * 0.55, 1.0 - t * 0.55, 1.0 - t * 0.55)
            sp.keyframe_insert(data_path="location", frame=f)
            sp.keyframe_insert(data_path="scale", frame=f)

    cam_data = bpy.data.cameras.new("MainCam")
    cam_data.lens = 32
    cam = bpy.data.objects.new("MainCam", cam_data)
    bpy.context.collection.objects.link(cam)
    scene.camera = cam

    # BEAT 1: Kid walks in
    kid["root"].location = (-0.9, -4.1, 0)
    kid["root"].rotation_euler = (0, 0, math.radians(180))
    kid["root"].keyframe_insert(data_path="location", frame=1)
    kid["root"].keyframe_insert(data_path="rotation_euler", frame=1)
    kid["root"].location = (-0.8, 0.25, 0)
    kid["root"].keyframe_insert(data_path="location", frame=B1_END - 1)
    kf_walk(kid, 1, B1_END - 1, stride=0.55)
    set_cam_key(cam, 1, (-1.9, -0.5, 1.85), (-0.75, -3.5, 1.50))
    set_cam_key(cam, B1_END - 1, (-2.1, 3.2, 1.95), (-0.5, 0.4, 1.60))

    # BEAT 2: Mom at pass-through window
    mom["root"].location = (0.0, 5.45, 0.45)
    mom["root"].rotation_euler = (0, 0, 0)
    mom["root"].keyframe_insert(data_path="location", frame=B1_END)
    for f in range(B1_END, B2_END, 6):
        mom["arm_r"].rotation_euler = (math.radians(-125 + 24 * math.sin(f * 0.7)), 0, 0)
        mom["arm_l"].rotation_euler = (math.radians(-48 + 20 * math.cos(f * 0.6)), 0, 0)
        mom["head"].rotation_euler = (math.radians(6 * math.sin(f * 0.8)), math.radians(8 * math.cos(f * 0.5)), 0)
        mom["arm_r"].keyframe_insert(data_path="rotation_euler", frame=f)
        mom["arm_l"].keyframe_insert(data_path="rotation_euler", frame=f)
        mom["head"].keyframe_insert(data_path="rotation_euler", frame=f)
    set_cam_key(cam, B1_END, (0.35, 2.0, 2.05), (0.0, 5.45, 2.30))
    set_cam_key(cam, B2_END - 1, (-0.20, 2.75, 2.10), (0.0, 5.45, 2.32))

    # BEAT 3: Kid walks to counter, groans, talks
    kid["root"].location = (-0.8, 0.25, 0)
    kid["root"].rotation_euler = (0, 0, math.radians(130))
    kid["root"].keyframe_insert(data_path="location", frame=B2_END)
    kid["root"].keyframe_insert(data_path="rotation_euler", frame=B2_END)
    mid_b3 = B2_END + 85
    kid["root"].location = (-2.65, 2.65, 0)
    kid["root"].rotation_euler = (0, 0, math.radians(12))
    kid["root"].keyframe_insert(data_path="location", frame=mid_b3)
    kid["root"].keyframe_insert(data_path="rotation_euler", frame=mid_b3)
    kf_walk(kid, B2_END, mid_b3, stride=0.48)
    for f in range(mid_b3, B3_END, 8):
        kid["head"].rotation_euler = (math.radians(-6), math.radians(14 * math.sin((f - mid_b3) * 0.25)), 0)
        kid["head"].keyframe_insert(data_path="rotation_euler", frame=f)
    set_cam_key(cam, B2_END, (-1.0, -1.6, 1.85), (-1.4, 1.2, 1.60))
    set_cam_key(cam, B3_END - 1, (-2.65, -0.55, 1.85), (-2.55, 2.35, 1.65))

    # BEAT 4: Dad in hallway holding OVERDUE bill
    dad["root"].location = (-4.6, 3.6, 0)
    dad["root"].rotation_euler = (0, 0, math.radians(-14))
    dad["root"].keyframe_insert(data_path="location", frame=B3_END)
    for f in range(B3_END, B4_END, 12):
        dad["head"].rotation_euler = (math.radians(-4 + 4 * math.sin(f * 0.15)), 0, 0)
        dad["arm_r"].rotation_euler = (math.radians(-68 + 8 * math.sin(f * 0.2)), 0, 0)
        dad["head"].keyframe_insert(data_path="rotation_euler", frame=f)
        dad["arm_r"].keyframe_insert(data_path="rotation_euler", frame=f)
    set_cam_key(cam, B3_END, (-3.6, 0.0, 1.88), (-4.6, 3.6, 1.72))
    set_cam_key(cam, B4_END - 1, (-4.1, 0.9, 1.88), (-4.6, 3.6, 1.74))

    # BEAT 5: 2 AM booth (soft warm lighting!)
    kid["root"].location = (4.2, -0.35, -0.32)
    kid["root"].rotation_euler = (0, 0, math.radians(180))
    kid["root"].keyframe_insert(data_path="location", frame=B4_END)
    kid["root"].keyframe_insert(data_path="rotation_euler", frame=B4_END)
    kid["leg_l"].rotation_euler = (math.radians(-85), 0, 0)
    kid["leg_r"].rotation_euler = (math.radians(-85), 0, 0)
    kid["leg_l"].keyframe_insert(data_path="rotation_euler", frame=B4_END)
    kid["leg_r"].keyframe_insert(data_path="rotation_euler", frame=B4_END)
    for f in range(B4_END, TOTAL_FRAMES, 6):
        kid["arm_l"].rotation_euler = (math.radians(-58 + 7 * math.sin(f * 0.9)), 0, 0)
        kid["arm_r"].rotation_euler = (math.radians(-58 + 7 * math.cos(f * 1.0)), 0, 0)
        kid["head"].rotation_euler = (math.radians(-10 + 3 * math.sin(f * 0.15)), 0, 0)
        kid["arm_l"].keyframe_insert(data_path="rotation_euler", frame=f)
        kid["arm_r"].keyframe_insert(data_path="rotation_euler", frame=f)
        kid["head"].keyframe_insert(data_path="rotation_euler", frame=f)
    set_cam_key(cam, B4_END, (2.25, 2.85, 1.92), (4.25, 0.05, 1.28))
    set_cam_key(cam, TOTAL_FRAMES, (2.75, 2.35, 1.78), (4.30, 0.15, 1.25))

    if cam.animation_data and cam.animation_data.action:
        act = cam.animation_data.action
        fcurves = []
        if hasattr(act, "fcurves"):
            fcurves = list(act.fcurves)
        elif hasattr(act, "layers"):
            for layer in act.layers:
                for strip in layer.strips:
                    for cb in getattr(strip, "channelbags", []):
                        fcurves.extend(cb.fcurves)
        for fc in fcurves:
            for kp in fc.keyframe_points:
                f = int(round(kp.co.x))
                if f in (B1_END - 1, B2_END - 1, B3_END - 1, B4_END - 1):
                    kp.interpolation = "CONSTANT"

    blend_path = OUT_DIR / "episode_01_v3.blend"
    bpy.ops.wm.save_as_mainfile(filepath=str(blend_path))
    print(f"SAVED V3 BLEND: {blend_path}")
    bpy.ops.render.render(animation=True)
    print("BLENDER V3 RENDER COMPLETE")


if __name__ == "__main__":
    main()

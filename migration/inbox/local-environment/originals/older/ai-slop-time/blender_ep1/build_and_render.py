"""Procedural Blender 5.3 3D Episode 1 builder, animator, and EEVEE renderer.

Builds:
  - Reusable Jade Garden Chinese restaurant 3D set (walls, floor, booths, counter,
    pass-through kitchen window, glowing lanterns, Yale pennant, laptop, bao buns)
  - 3 articulated blocky Roblox-style characters (Kid, Mom, Dad) with pivots for
    walking legs, swinging arms, head turns, and animated talking mouths
  - 5 continuous, fluid 30fps camera-cut shots synced to ep1_full_vo.mp3 timings:
      1) Kid walks into the restaurant through the doorway
      2) Mom shouts from the kitchen pass-through window waving spatula
      3) Kid walks to the counter, sighs, and works at the register
      4) Dad speaks from the dim hallway holding overdue bills
      5) Late-night 2 AM booth with glowing laptop & bao buns
"""

import math
import os
import sys
from pathlib import Path

import bpy
from mathutils import Vector

# ---- Config ----
FPS = 30
RES_X = 720
RES_Y = 1280
SAMPLES = 12

# Exact durations from export/_work/ep1_seq/ (total 36.05s)
BEAT_DURS = [6.98, 5.02, 9.14, 7.03, 7.87]
TOTAL_SEC = sum(BEAT_DURS)
TOTAL_FRAMES = int(round(TOTAL_SEC * FPS))

B1_END = int(round(BEAT_DURS[0] * FPS))
B2_END = B1_END + int(round(BEAT_DURS[1] * FPS))
B3_END = B2_END + int(round(BEAT_DURS[2] * FPS))
B4_END = B3_END + int(round(BEAT_DURS[3] * FPS))

OUT_DIR = Path(os.path.abspath("export/_work/blender_ep1"))
OUT_DIR.mkdir(parents=True, exist_ok=True)
OUT_VIDEO = OUT_DIR / "ep1_blender_silent.mp4"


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

    # Configure EEVEE samples if available
    if hasattr(scene.eevee, "taa_render_samples"):
        scene.eevee.taa_render_samples = SAMPLES

    # Color management for rich cinematic lighting
    scene.view_settings.view_transform = "AgX"
    try:
        scene.view_settings.look = "AgX - Medium High Contrast"
    except Exception:
        pass

    # Output format: PNG sequence (super reliable across Blender 5.x builds; FFmpeg encodes MP4 cleanly)
    scene.render.image_settings.file_format = "JPEG"
    scene.render.image_settings.quality = 92
    scene.render.filepath = str(OUT_DIR / "frame_")
    return scene


def make_mat(name, color, roughness=0.45, metallic=0.0, emission=None, emission_strength=0.0):
    if name in bpy.data.materials:
        return bpy.data.materials[name]
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (*color, 1.0)
    bsdf.inputs["Roughness"].default_value = roughness
    bsdf.inputs["Metallic"].default_value = metallic
    if emission is not None and "Emission Color" in bsdf.inputs:
        bsdf.inputs["Emission Color"].default_value = (*emission, 1.0)
        bsdf.inputs["Emission Strength"].default_value = emission_strength
    return mat


def add_box(name, size, loc, mat, parent=None, bevel=0.02):
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=loc)
    obj = bpy.context.active_object
    obj.name = name
    obj.scale = size
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    if bevel > 0:
        mod = obj.modifiers.new("Bevel", "BEVEL")
        mod.width = bevel
        mod.segments = 2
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


def build_restaurant():
    m_floor = make_mat("Floor", (0.28, 0.22, 0.17), roughness=0.55)
    m_wood = make_mat("WoodWall", (0.26, 0.13, 0.07), roughness=0.55)
    m_cream = make_mat("CreamWall", (0.68, 0.56, 0.42), roughness=0.7)
    m_booth = make_mat("RedBooth", (0.48, 0.06, 0.06), roughness=0.4)
    m_table = make_mat("TableTop", (0.58, 0.42, 0.26), roughness=0.35)
    m_counter = make_mat("Counter", (0.24, 0.12, 0.06), roughness=0.4)
    m_steel = make_mat("Steel", (0.72, 0.75, 0.78), roughness=0.25, metallic=0.85)
    m_lantern = make_mat(
        "Lantern", (0.95, 0.14, 0.06), roughness=0.4, emission=(1.0, 0.22, 0.05), emission_strength=4.5
    )
    m_gold = make_mat("Gold", (0.85, 0.65, 0.15), roughness=0.3, metallic=0.7)
    m_yale = make_mat("YaleBlue", (0.04, 0.14, 0.38), roughness=0.6)
    m_white = make_mat("White", (0.92, 0.92, 0.90), roughness=0.5)
    m_glass = make_mat("DoorFrame", (0.14, 0.16, 0.18), roughness=0.3, metallic=0.6)
    m_flame = make_mat(
        "Flame", (1.0, 0.45, 0.05), roughness=0.2, emission=(1.0, 0.48, 0.06), emission_strength=9.0
    )
    m_laptop_screen = make_mat(
        "LaptopScreen", (0.2, 0.55, 1.0), roughness=0.1, emission=(0.35, 0.7, 1.0), emission_strength=6.0
    )

    # Floor & Ceiling
    add_box("Floor", (14.0, 14.0, 0.2), (0, 0, -0.1), m_floor, bevel=0)
    add_box("Ceiling", (14.0, 14.0, 0.2), (0, 0, 5.2), m_cream, bevel=0)

    # Back wall with kitchen pass-through opening (left & right + top & bottom)
    add_box("BackWall_L", (4.8, 0.25, 5.2), (-4.6, 5.0, 2.6), m_wood, bevel=0)
    add_box("BackWall_R", (4.8, 0.25, 5.2), (4.6, 5.0, 2.6), m_wood, bevel=0)
    add_box("BackWall_Top", (4.4, 0.25, 1.8), (0.0, 5.0, 4.3), m_wood, bevel=0)
    add_box("BackWall_Bot", (4.4, 0.25, 1.4), (0.0, 5.0, 0.7), m_wood, bevel=0)
    # Stainless steel pass-through shelf
    add_box("PassThroughShelf", (4.6, 0.75, 0.12), (0.0, 4.85, 1.46), m_steel, bevel=0.02)

    # Kitchen behind pass-through
    add_box("KitchenBack", (8.0, 0.2, 5.2), (0.0, 7.6, 2.6), m_steel, bevel=0)
    add_box("WokStove", (2.6, 0.9, 1.0), (0.2, 6.8, 0.5), m_steel, bevel=0.02)
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.42, location=(0.2, 6.75, 1.15))
    flame = bpy.context.active_object
    flame.name = "WokFlame"
    flame.scale = (1.1, 0.7, 1.6)
    flame.data.materials.append(m_flame)

    # Side walls
    add_box("LeftWall", (0.25, 14.0, 5.2), (-6.8, 0, 2.6), m_cream, bevel=0)
    add_box("RightWall", (0.25, 14.0, 5.2), (6.8, 0, 2.6), m_wood, bevel=0)

    # Front door frame (left/front area)
    add_box("FrontWall_L", (5.0, 0.25, 5.2), (-4.5, -5.0, 2.6), m_wood, bevel=0)
    add_box("FrontWall_R", (6.5, 0.25, 5.2), (3.5, -5.0, 2.6), m_wood, bevel=0)
    add_box("DoorTop", (2.4, 0.3, 1.6), (-0.9, -5.0, 4.4), m_glass, bevel=0)

    # Hanging red lanterns (3 across ceiling)
    for idx, lx in enumerate((-2.8, 0.0, 2.8)):
        bpy.ops.mesh.primitive_uv_sphere_add(radius=0.42, location=(lx, 1.2 + (idx % 2) * 0.8, 4.05))
        lan = bpy.context.active_object
        lan.name = f"Lantern_{idx}"
        lan.scale = (1.15, 1.15, 0.88)
        lan.data.materials.append(m_lantern)
        add_box(f"LanternCap_{idx}", (0.35, 0.35, 0.10), (lx, 1.2 + (idx % 2) * 0.8, 4.42), m_gold, bevel=0.01)

    # Cash register counter (left-middle)
    add_box("CounterBase", (3.2, 1.0, 1.25), (-2.9, 1.8, 0.625), m_counter, bevel=0.03)
    add_box("CounterTop", (3.4, 1.2, 0.12), (-2.9, 1.8, 1.31), m_table, bevel=0.02)
    add_box("Register", (0.55, 0.45, 0.35), (-3.5, 1.75, 1.54), m_glass, bevel=0.02)
    add_box("Phone", (0.32, 0.28, 0.14), (-2.3, 1.65, 1.44), m_white, bevel=0.02)

    # Yale pennant on right wooden pillar
    add_box("Pillar", (0.65, 0.65, 5.2), (3.4, 2.2, 2.6), m_wood, bevel=0.02)
    add_box("YalePennant", (1.25, 0.06, 0.55), (2.75, 1.88, 2.75), m_yale, bevel=0.01)

    # Red diner booth (right side, for 2 AM laptop scene)
    add_box("BoothSeat", (1.8, 1.0, 0.55), (3.8, -0.4, 0.275), m_booth, bevel=0.05)
    add_box("BoothBack", (1.8, 0.28, 1.35), (3.8, -0.95, 0.9), m_booth, bevel=0.05)
    add_box("BoothTable", (1.7, 1.0, 0.10), (3.8, 0.55, 0.95), m_table, bevel=0.02)
    add_box("BoothLeg", (0.18, 0.18, 0.95), (3.8, 0.55, 0.475), m_glass, bevel=0.01)

    # Laptop on booth table
    add_box("LaptopBase", (0.62, 0.42, 0.04), (3.65, 0.52, 1.02), m_steel, bevel=0.01)
    lid = add_box("LaptopLid", (0.62, 0.03, 0.40), (3.65, 0.72, 1.22), m_steel, bevel=0.01)
    lid.rotation_euler = (math.radians(-16), 0, 0)
    scr = add_box("LaptopScreen", (0.55, 0.02, 0.34), (3.65, 0.70, 1.22), m_laptop_screen, bevel=0)
    scr.rotation_euler = (math.radians(-16), 0, 0)

    # Plate with 3 bao buns
    bpy.ops.mesh.primitive_cylinder_add(radius=0.22, depth=0.03, location=(4.32, 0.48, 1.015))
    plate = bpy.context.active_object
    plate.data.materials.append(m_white)
    for bx, by in ((4.24, 0.45), (4.40, 0.46), (4.32, 0.56)):
        bpy.ops.mesh.primitive_uv_sphere_add(radius=0.085, location=(bx, by, 1.07))
        bun = bpy.context.active_object
        bun.scale = (1.0, 1.0, 0.75)
        bun.data.materials.append(m_white)

    return flame


def build_character(name, shirt_color, pants_color, hair_color, skin_color, apron=False, balding=False, backpack=False):
    root = add_empty(f"{name}_Root", (0, 0, 0))
    m_skin = make_mat(f"{name}_Skin", skin_color, roughness=0.45)
    m_shirt = make_mat(f"{name}_Shirt", shirt_color, roughness=0.5)
    m_pants = make_mat(f"{name}_Pants", pants_color, roughness=0.6)
    m_hair = make_mat(f"{name}_Hair", hair_color, roughness=0.55)
    m_eye = make_mat(f"{name}_Eye", (0.04, 0.04, 0.05), roughness=0.2)
    m_mouth = make_mat(f"{name}_Mouth", (0.28, 0.06, 0.06), roughness=0.35)
    m_shoe = make_mat(f"{name}_Shoe", (0.85, 0.85, 0.88), roughness=0.45)
    m_apron = make_mat(f"{name}_Apron", (0.68, 0.09, 0.09), roughness=0.5)
    m_pack = make_mat(f"{name}_Pack", (0.14, 0.16, 0.20), roughness=0.65)

    # Torso (waist at z=0.88, center at z=1.28)
    body = add_empty(f"{name}_Body", (0, 0, 0.88), parent=root)
    add_box(f"{name}_Torso", (0.76, 0.42, 0.82), (0, 0, 0.41), m_shirt, parent=body, bevel=0.04)
    if apron:
        add_box(f"{name}_ApronFront", (0.64, 0.06, 0.92), (0, -0.22, 0.32), m_apron, parent=body, bevel=0.02)
    if backpack:
        add_box(f"{name}_Backpack", (0.58, 0.28, 0.66), (0, 0.34, 0.40), m_pack, parent=body, bevel=0.05)

    # Head pivot (neck at z=0.84 relative to body)
    head_piv = add_empty(f"{name}_Head", (0, 0, 0.84), parent=body)
    add_box(f"{name}_HeadBox", (0.62, 0.60, 0.58), (0, 0, 0.29), m_skin, parent=head_piv, bevel=0.06)

    # Hair
    if balding:
        add_box(f"{name}_HairL", (0.12, 0.52, 0.28), (-0.31, 0.06, 0.36), m_hair, parent=head_piv, bevel=0.03)
        add_box(f"{name}_HairR", (0.12, 0.52, 0.28), (0.31, 0.06, 0.36), m_hair, parent=head_piv, bevel=0.03)
        add_box(f"{name}_HairB", (0.64, 0.14, 0.30), (0, 0.28, 0.36), m_hair, parent=head_piv, bevel=0.03)
    else:
        add_box(f"{name}_HairTop", (0.68, 0.66, 0.22), (0, 0.02, 0.56), m_hair, parent=head_piv, bevel=0.05)
        add_box(f"{name}_HairBack", (0.68, 0.22, 0.42), (0, 0.24, 0.34), m_hair, parent=head_piv, bevel=0.05)

    # Eyes & Eyebrows
    add_box(f"{name}_EyeL", (0.08, 0.04, 0.12), (-0.13, -0.30, 0.32), m_eye, parent=head_piv, bevel=0.01)
    add_box(f"{name}_EyeR", (0.08, 0.04, 0.12), (0.13, -0.30, 0.32), m_eye, parent=head_piv, bevel=0.01)
    brow_l = add_box(f"{name}_BrowL", (0.15, 0.04, 0.04), (-0.13, -0.31, 0.43), m_hair, parent=head_piv, bevel=0.005)
    brow_r = add_box(f"{name}_BrowR", (0.15, 0.04, 0.04), (0.13, -0.31, 0.43), m_hair, parent=head_piv, bevel=0.005)

    # Animated mouth (scales vertically when talking!)
    mouth = add_box(f"{name}_Mouth", (0.19, 0.04, 0.06), (0, -0.30, 0.16), m_mouth, parent=head_piv, bevel=0.01)

    # Arms pivoted at shoulders
    arm_l = add_empty(f"{name}_ArmL", (-0.54, 0, 0.72), parent=body)
    add_box(f"{name}_ArmLBox", (0.28, 0.32, 0.78), (0, 0, -0.32), m_shirt, parent=arm_l, bevel=0.03)
    add_box(f"{name}_HandL", (0.24, 0.24, 0.20), (0, 0, -0.76), m_skin, parent=arm_l, bevel=0.03)

    arm_r = add_empty(f"{name}_ArmR", (0.54, 0, 0.72), parent=body)
    add_box(f"{name}_ArmRBox", (0.28, 0.32, 0.78), (0, 0, -0.32), m_shirt, parent=arm_r, bevel=0.03)
    add_box(f"{name}_HandR", (0.24, 0.24, 0.20), (0, 0, -0.76), m_skin, parent=arm_r, bevel=0.03)

    # Legs pivoted at hips
    leg_l = add_empty(f"{name}_LegL", (-0.20, 0, 0.88), parent=root)
    add_box(f"{name}_LegLBox", (0.34, 0.36, 0.78), (0, 0, -0.39), m_pants, parent=leg_l, bevel=0.03)
    add_box(f"{name}_ShoeL", (0.35, 0.44, 0.16), (0, -0.05, -0.80), m_shoe, parent=leg_l, bevel=0.02)

    leg_r = add_empty(f"{name}_LegR", (0.20, 0, 0.88), parent=root)
    add_box(f"{name}_LegRBox", (0.34, 0.36, 0.78), (0, 0, -0.39), m_pants, parent=leg_r, bevel=0.03)
    add_box(f"{name}_ShoeR", (0.35, 0.44, 0.16), (0, -0.05, -0.80), m_shoe, parent=leg_r, bevel=0.02)

    return {
        "root": root,
        "body": body,
        "head": head_piv,
        "arm_l": arm_l,
        "arm_r": arm_r,
        "leg_l": leg_l,
        "leg_r": leg_r,
        "mouth": mouth,
        "brow_l": brow_l,
        "brow_r": brow_r,
    }


def kf_talk(mouth, start_f, end_f, intensity=2.2):
    step = 4
    for f in range(start_f, end_f, step):
        val = 1.0 + intensity * (0.5 + 0.5 * math.sin(f * 0.95))
        mouth.scale = (1.0, 1.0, val)
        mouth.keyframe_insert(data_path="scale", frame=f)
    mouth.scale = (1.0, 1.0, 1.0)
    mouth.keyframe_insert(data_path="scale", frame=end_f)


def kf_walk(rig, start_f, end_f, stride=0.52):
    step = 6
    for f in range(start_f, end_f + 1, step):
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
    # World ambient
    world = bpy.data.worlds.new("World")
    bpy.context.scene.world = world
    world.use_nodes = True
    bg = world.node_tree.nodes["Background"]
    bg.inputs["Color"].default_value = (0.06, 0.08, 0.14, 1.0)
    bg.inputs["Strength"].default_value = 0.45

    def add_point(name, loc, color, energy):
        ld = bpy.data.lights.new(name, type="POINT")
        ld.color = color
        ld.energy = energy
        ld.shadow_soft_size = 0.6
        lo = bpy.data.objects.new(name, ld)
        lo.location = loc
        bpy.context.collection.objects.link(lo)
        return lo

    # Warm lantern lights
    add_point("LanternLight_L", (-2.8, 1.2, 3.5), (1.0, 0.62, 0.30), 260)
    add_point("LanternLight_C", (0.0, 2.0, 3.5), (1.0, 0.58, 0.28), 320)
    add_point("LanternLight_R", (2.8, 1.2, 3.5), (1.0, 0.62, 0.30), 240)
    # Cool dawn light through front door
    add_point("DawnDoorLight", (-0.9, -4.6, 2.6), (0.45, 0.68, 1.0), 340)
    # Kitchen warm firelight
    add_point("KitchenLight", (0.0, 6.2, 2.8), (1.0, 0.68, 0.32), 450)
    # Moody laptop blue glow at 2 AM booth
    add_point("LaptopGlow", (3.65, 0.45, 1.45), (0.30, 0.65, 1.0), 95)


def set_cam_key(cam, frame, loc, target_loc):
    cam.location = loc
    direction = Vector(target_loc) - Vector(loc)
    rot_quat = direction.to_track_quat("-Z", "Y")
    cam.rotation_euler = rot_quat.to_euler()
    cam.keyframe_insert(data_path="location", frame=frame)
    cam.keyframe_insert(data_path="rotation_euler", frame=frame)


def main():
    scene = reset_scene()
    flame = build_restaurant()
    setup_lighting()

    # Build the 3 recurring Roblox-style characters
    kid = build_character(
        "Kid",
        shirt_color=(0.10, 0.28, 0.62),
        pants_color=(0.12, 0.16, 0.24),
        hair_color=(0.06, 0.06, 0.07),
        skin_color=(0.88, 0.72, 0.58),
        backpack=True,
    )
    mom = build_character(
        "Mom",
        shirt_color=(0.90, 0.90, 0.88),
        pants_color=(0.15, 0.15, 0.18),
        hair_color=(0.06, 0.05, 0.05),
        skin_color=(0.88, 0.73, 0.60),
        apron=True,
    )
    dad = build_character(
        "Dad",
        shirt_color=(0.56, 0.46, 0.33),
        pants_color=(0.18, 0.16, 0.14),
        hair_color=(0.24, 0.22, 0.20),
        skin_color=(0.82, 0.66, 0.53),
        balding=True,
    )

    # Spatula prop in Mom's right hand
    m_steel = make_mat("SpatulaSteel", (0.8, 0.82, 0.85), roughness=0.2, metallic=0.9)
    add_box("MomSpatula", (0.08, 0.04, 0.75), (0, -0.08, -0.95), m_steel, parent=mom["arm_r"], bevel=0.01)

    # Camera setup
    cam_data = bpy.data.cameras.new("MainCam")
    cam_data.lens = 35
    cam = bpy.data.objects.new("MainCam", cam_data)
    bpy.context.collection.objects.link(cam)
    scene.camera = cam

    # Subtle wok flame flicker across entire video
    for f in range(1, TOTAL_FRAMES + 1, 5):
        flame.scale = (1.0 + 0.15 * math.sin(f * 0.7), 0.7, 1.4 + 0.35 * math.cos(f * 0.9))
        flame.keyframe_insert(data_path="scale", frame=f)

    # ==========================================================
    # BEAT 1 (1..B1_END): Kid WALKS into the restaurant from door
    # ==========================================================
    kid["root"].location = (-0.9, -4.2, 0)
    kid["root"].rotation_euler = (0, 0, math.radians(180))  # facing +Y into shop
    kid["root"].keyframe_insert(data_path="location", frame=1)
    kid["root"].keyframe_insert(data_path="rotation_euler", frame=1)

    kid["root"].location = (-0.9, 0.3, 0)
    kid["root"].keyframe_insert(data_path="location", frame=B1_END - 1)
    kf_walk(kid, 1, B1_END - 1, stride=0.55)
    kf_talk(kid["mouth"], 5, B1_END - 8, intensity=2.0)

    # Smooth tracking camera following Kid walking in
    set_cam_key(cam, 1, (-1.8, -1.2, 1.9), (-0.9, -3.5, 1.4))
    set_cam_key(cam, B1_END - 1, (-2.6, 2.7, 1.85), (-0.9, 0.3, 1.5))

    # ==========================================================
    # BEAT 2 (B1_END..B2_END): Mom shouts at pass-through window
    # ==========================================================
    mom["root"].location = (0.0, 5.45, 0.45)
    mom["root"].rotation_euler = (0, 0, 0)  # facing -Y toward dining room
    mom["root"].keyframe_insert(data_path="location", frame=B1_END)
    mom["brow_l"].rotation_euler = (0, math.radians(-22), 0)
    mom["brow_r"].rotation_euler = (0, math.radians(22), 0)
    mom["brow_l"].keyframe_insert(data_path="rotation_euler", frame=B1_END)
    mom["brow_r"].keyframe_insert(data_path="rotation_euler", frame=B1_END)

    for f in range(B1_END, B2_END, 6):
        mom["arm_r"].rotation_euler = (math.radians(-125 + 22 * math.sin(f * 0.7)), 0, 0)
        mom["arm_l"].rotation_euler = (math.radians(-45 + 18 * math.cos(f * 0.6)), 0, 0)
        mom["head"].rotation_euler = (math.radians(6 * math.sin(f * 0.8)), math.radians(8 * math.cos(f * 0.5)), 0)
        mom["arm_r"].keyframe_insert(data_path="rotation_euler", frame=f)
        mom["arm_l"].keyframe_insert(data_path="rotation_euler", frame=f)
        mom["head"].keyframe_insert(data_path="rotation_euler", frame=f)
    kf_talk(mom["mouth"], B1_END + 2, B2_END - 4, intensity=3.2)

    set_cam_key(cam, B1_END, (0.35, 1.85, 1.95), (0.0, 5.45, 2.25))
    set_cam_key(cam, B2_END - 1, (-0.25, 2.65, 2.05), (0.0, 5.45, 2.28))

    # ==========================================================
    # BEAT 3 (B2_END..B3_END): Kid walks to counter, sighs, talks
    # ==========================================================
    kid["root"].location = (-0.9, 0.3, 0)
    kid["root"].rotation_euler = (0, 0, math.radians(130))
    kid["root"].keyframe_insert(data_path="location", frame=B2_END)
    kid["root"].keyframe_insert(data_path="rotation_euler", frame=B2_END)

    mid_b3 = B2_END + 85
    kid["root"].location = (-2.6, 2.6, 0)
    kid["root"].rotation_euler = (0, 0, math.radians(15))  # facing toward camera/front
    kid["root"].keyframe_insert(data_path="location", frame=mid_b3)
    kid["root"].keyframe_insert(data_path="rotation_euler", frame=mid_b3)
    kf_walk(kid, B2_END, mid_b3, stride=0.48)

    # Shakes head annoyed at the counter
    for f in range(mid_b3, B3_END, 8):
        kid["head"].rotation_euler = (math.radians(-6), math.radians(14 * math.sin((f - mid_b3) * 0.25)), 0)
        kid["head"].keyframe_insert(data_path="rotation_euler", frame=f)
    kf_talk(kid["mouth"], B2_END + 4, B3_END - 6, intensity=2.2)

    set_cam_key(cam, B2_END, (-1.1, -1.6, 1.85), (-1.5, 1.2, 1.55))
    set_cam_key(cam, B3_END - 1, (-2.8, -0.35, 1.85), (-2.7, 2.4, 1.68))

    # ==========================================================
    # BEAT 4 (B3_END..B4_END): Dad stands in dim area speaking
    # ==========================================================
    dad["root"].location = (-4.6, 3.6, 0)
    dad["root"].rotation_euler = (0, 0, math.radians(-18))
    dad["root"].keyframe_insert(data_path="location", frame=B3_END)
    dad["brow_l"].rotation_euler = (0, math.radians(14), 0)
    dad["brow_r"].rotation_euler = (0, math.radians(-14), 0)
    dad["brow_l"].keyframe_insert(data_path="rotation_euler", frame=B3_END)
    dad["brow_r"].keyframe_insert(data_path="rotation_euler", frame=B3_END)

    for f in range(B3_END, B4_END, 12):
        dad["head"].rotation_euler = (math.radians(-4 + 4 * math.sin(f * 0.15)), 0, 0)
        dad["arm_r"].rotation_euler = (math.radians(-35 + 8 * math.sin(f * 0.2)), 0, 0)
        dad["head"].keyframe_insert(data_path="rotation_euler", frame=f)
        dad["arm_r"].keyframe_insert(data_path="rotation_euler", frame=f)
    kf_talk(dad["mouth"], B3_END + 4, B4_END - 6, intensity=2.4)

    set_cam_key(cam, B3_END, (-3.6, -0.2, 1.85), (-4.6, 3.6, 1.72))
    set_cam_key(cam, B4_END - 1, (-4.0, 0.9, 1.88), (-4.6, 3.6, 1.78))

    # ==========================================================
    # BEAT 5 (B4_END..TOTAL_FRAMES): 2 AM booth laptop & bao buns
    # ==========================================================
    kid["root"].location = (3.8, -0.35, -0.32)
    kid["root"].rotation_euler = (0, 0, math.radians(180))  # facing +Y laptop
    kid["root"].keyframe_insert(data_path="location", frame=B4_END)
    kid["root"].keyframe_insert(data_path="rotation_euler", frame=B4_END)
    kid["leg_l"].rotation_euler = (math.radians(-85), 0, 0)
    kid["leg_r"].rotation_euler = (math.radians(-85), 0, 0)
    kid["leg_l"].keyframe_insert(data_path="rotation_euler", frame=B4_END)
    kid["leg_r"].keyframe_insert(data_path="rotation_euler", frame=B4_END)

    for f in range(B4_END, TOTAL_FRAMES, 6):
        kid["arm_l"].rotation_euler = (math.radians(-58 + 7 * math.sin(f * 0.9)), 0, 0)
        kid["arm_r"].rotation_euler = (math.radians(-58 + 7 * math.cos(f * 1.0)), 0, 0)
        kid["head"].rotation_euler = (math.radians(-14 + 3 * math.sin(f * 0.15)), 0, 0)
        kid["arm_l"].keyframe_insert(data_path="rotation_euler", frame=f)
        kid["arm_r"].keyframe_insert(data_path="rotation_euler", frame=f)
        kid["head"].keyframe_insert(data_path="rotation_euler", frame=f)
    kf_talk(kid["mouth"], B4_END + 4, TOTAL_FRAMES - 10, intensity=1.6)

    set_cam_key(cam, B4_END, (2.3, 1.9, 1.85), (3.8, 0.1, 1.15))
    set_cam_key(cam, TOTAL_FRAMES, (2.8, 1.5, 1.72), (3.8, 0.2, 1.12))

    # Make camera cuts sharp (CONSTANT interpolation on cut boundary frames)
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

    # Save reusable .blend project file so user can open/edit it anytime in Blender 5.3!
    blend_path = OUT_DIR / "episode_01_scene.blend"
    bpy.ops.wm.save_as_mainfile(filepath=str(blend_path))
    print(f"SAVED BLEND: {blend_path}")

    # Render full 30fps animation frames
    print(f"RENDERING {TOTAL_FRAMES} frames ({TOTAL_SEC:.2f}s @ {FPS}fps, {RES_X}x{RES_Y})...")
    bpy.ops.render.render(animation=True)
    print("BLENDER RENDER COMPLETE")


if __name__ == "__main__":
    main()

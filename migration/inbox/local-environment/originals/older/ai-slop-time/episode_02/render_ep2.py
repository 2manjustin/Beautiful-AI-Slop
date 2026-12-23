"""Episode 2 ('I Chose the Essay') — Blender 5.3 Render (24fps, Calm Natural Acting).

Reuses the locked-in v5 cast, Jade Garden set, lighting, and textures with:
- Exact Ep 2 8-beat shot list driven by episode_02/audio/beats.json
- Clean headroom on Shot 1 for the DEAD FREEZER / CHOSE: ESSAY badge
- Proper Bao-Bot start & end hold keyframes (never slides out early!)
- Calm, natural grounded gestures + gentle cinematic push-ins
"""

import json
import math
import os
from pathlib import Path

import bpy
from mathutils import Vector

FPS = 24
RES_X = 720
RES_Y = 1280
SAMPLES = 16

ROOT = Path(os.path.abspath("episode_02"))
TEX = Path(os.path.abspath("antigravity_studio_v3/textures"))
OUT = Path(os.path.abspath("export/_work/episode_02"))
OUT.mkdir(parents=True, exist_ok=True)

BEATS_DATA = json.loads((ROOT / "audio/beats.json").read_text(encoding="utf-8"))
BEATS = BEATS_DATA["beats"]
TOTAL_SEC = BEATS_DATA["total"]
TOTAL_FRAMES = int(round(TOTAL_SEC * FPS))

BR = []
cur = 1
for idx, b in enumerate(BEATS):
    ef = TOTAL_FRAMES if idx == len(BEATS) - 1 else min(TOTAL_FRAMES, int(round(b["end"] * FPS)))
    BR.append((cur, max(cur, ef), b))
    cur = ef + 1

# Reuse all builder helpers cleanly from antigravity_studio_v5/render_v5.py
import sys
sys.path.insert(0, os.path.abspath("antigravity_studio_v5"))
import render_v5 as base


def main():
    base.OUT = OUT
    base.TOTAL_FRAMES = TOTAL_FRAMES
    base.TOTAL_SEC = TOTAL_SEC
    base.FPS = FPS
    base.SAMPLES = SAMPLES
    base.TEX = TEX

    sc = base.reset_scene()
    sc.render.filepath = str(OUT / "frame_")
    flame, lan_pivs, bokeh_objs = base.build_set()
    base.setup_lights()

    leo = base.build_human("Leo", (0.14, 0.34, 0.76), (0.24, 0.37, 0.59), (0.05, 0.05, 0.06), (0.93, 0.72, 0.56), (0.95, 0.95, 0.96), {"smile": "leo_smile.png", "talk": "leo_talk.png", "groan": "leo_groan.png"}, kind="leo")
    mom = base.build_human("Mom", (0.97, 0.95, 0.92), (0.11, 0.11, 0.16), (0.05, 0.05, 0.06), (0.93, 0.72, 0.56), (0.08, 0.08, 0.08), {"angry": "mom_angry.png", "scream": "mom_scream.png"}, kind="mom")
    grandma = base.build_human("Grandma", (0.24, 0.54, 0.27), (0.12, 0.12, 0.12), (0.73, 0.73, 0.73), (0.91, 0.71, 0.55), (0.08, 0.08, 0.08), {"smile": "grandma_smile.png", "talk": "grandma_talk.png"}, kind="grandma", height_scale=0.88)
    grandpa = base.build_human("Grandpa", (0.48, 0.32, 0.20), (0.35, 0.24, 0.16), (0.94, 0.94, 0.94), (0.91, 0.71, 0.55), (0.16, 0.10, 0.06), {"smile": "grandpa_smile.png"}, kind="grandpa")
    wu = base.build_human("MrWu", (0.75, 0.64, 0.48), (0.66, 0.55, 0.39), (0.42, 0.29, 0.20), (0.91, 0.71, 0.55), (0.29, 0.18, 0.10), {"tired": "wu_tired.png", "talk": "wu_talk.png"}, kind="wu")
    bot = base.build_baobot()

    m_steel = base.make_vinyl_mat("Spat", (0.84, 0.86, 0.90), roughness=0.18, metallic=0.92)
    base.add_box("MomSpat", (0.09, 0.04, 0.78), (0, -0.08, -0.96), m_steel, parent=mom["arm_r"], bevel=0.01)
    m_bill = base.make_tex_mat("BillMat", "overdue_bill.png", roughness=0.5, coat=0.1)
    base.add_plane("WuBill", 0.46, 0.28, (0, -0.14, -0.82), (math.pi / 2 - 0.3, 0, 0), m_bill, parent=wu["arm_r"])

    # Gentle ambient motion
    for i, p in enumerate(lan_pivs):
        for f in range(1, TOTAL_FRAMES + 1, 16):
            p.rotation_euler = (0.03 * math.sin(f * 0.035 + i), 0.04 * math.cos(f * 0.03 + i), 0)
            p.keyframe_insert("rotation_euler", frame=f)
    for i, b in enumerate(bokeh_objs):
        z0, x0 = b.location.z, b.location.x
        for f in range(1, TOTAL_FRAMES + 1, 20):
            b.location.z = z0 + 0.18 * math.sin(f * 0.03 + i)
            b.location.x = x0 + 0.14 * math.cos(f * 0.025 + i)
            b.keyframe_insert("location", frame=f)
    for f in range(1, TOTAL_FRAMES + 1, 4):
        flame.scale = (1.0 + 0.14 * math.sin(f * 0.6), 0.7, 1.48 + 0.30 * math.cos(f * 0.7))
        flame.keyframe_insert("scale", frame=f)
    for i, sp in enumerate(bot["steam"]):
        for f in range(1, TOTAL_FRAMES + 1, 6):
            t = ((f + i * 12) % 42) / 42.0
            sp.location.z = 0.58 + t * 0.34
            sp.scale = (1.0 - t * 0.65, 1.0 - t * 0.65, 1.0 - t * 0.65)
            sp.keyframe_insert("location", frame=f)
            sp.keyframe_insert("scale", frame=f)

    cam_d = bpy.data.cameras.new("Cam")
    cam_d.lens = 32
    cam = bpy.data.objects.new("Cam", cam_d)
    bpy.context.collection.objects.link(cam)
    sc.camera = cam

    mom["root"].location = (0.0, 5.6, 0.45)
    mom["root"].rotation_euler = (0, 0, 0)
    wu["root"].location = (-3.7, 2.8, 0)
    wu["root"].rotation_euler = (0, 0, math.radians(-18))

    leo_talk_r, leo_groan_r = [], []
    mom_scr_r, grandma_talk_r, wu_talk_r, bot_happy_r = [], [], [], []
    cam_const, bot_ranges = [], []

    for idx, (s, e, b) in enumerate(BR):
        shot = b["shot"]
        spk = b["speaker"]
        if idx > 0:
            cam_const.append(s - 1)

        if spk == "LEO":
            if b["id"] == "s6_leo_shock":
                leo_groan_r.append((s, min(e, s + 22)))
                leo_talk_r.extend([(f, min(e, f + 4)) for f in range(s + 24, e - 3, 9)])
            else:
                leo_talk_r.extend([(f, min(e, f + 4)) for f in range(s + 2, e - 3, 9)])
        elif spk == "MOM":
            mom_scr_r.extend([(f, min(e, f + 4)) for f in range(s + 2, e - 3, 10)])
        elif spk == "GRANDMA":
            grandma_talk_r.extend([(f, min(e, f + 4)) for f in range(s + 2, e - 3, 10)])
        elif spk == "MR_WU":
            wu_talk_r.extend([(f, min(e, f + 4)) for f in range(s + 2, e - 3, 10)])
        elif spk == "BAOBOT":
            bot_happy_r.append((s, e))

        if shot == "leo_booth":
            base.kf_sit(leo, s, e, (2.6, 0.25, -0.32), 180)
            base.kf_calm_talk(leo, s, e, arm_l_x=-56, arm_r_x=-56, arm_amp=4.0, head_pitch=-6, head_yaw=2)
            base.cam_key(cam, s, (0.65, 3.25, 1.96), (2.55, 0.45, 1.44), fstop=2.8, lens=30)
            base.cam_key(cam, e, (0.98, 2.92, 1.90), (2.56, 0.45, 1.42), fstop=2.6, lens=32)

        elif shot == "mom_window":
            base.kf_calm_talk(mom, s, e, arm_l_x=-22, arm_r_x=-76, arm_amp=6.5, head_pitch=2, head_yaw=0, breathe=0.010)
            base.cam_key(cam, s, (0.28, 2.25, 2.08), (0.0, 5.6, 2.28), fstop=2.6, lens=32)
            base.cam_key(cam, e, (0.02, 2.66, 2.10), (0.0, 5.6, 2.30), fstop=2.5, lens=34)

        elif shot == "leo_booth_close":
            base.kf_sit(leo, s, e, (2.6, 0.25, -0.32), 180)
            base.kf_calm_talk(leo, s, e, arm_l_x=-52, arm_r_x=-52, arm_amp=3.5, head_pitch=-5, head_yaw=0, breathe=0.009)
            base.cam_key(cam, s, (1.28, 2.55, 1.78), (2.58, 0.42, 1.32), fstop=2.5, lens=34)
            base.cam_key(cam, e, (1.46, 2.38, 1.75), (2.58, 0.42, 1.32), fstop=2.4, lens=36)

        elif shot == "elders_booth":
            base.kf_sit(grandma, s, e, (-3.15, -2.45, -0.26), 180)
            base.kf_sit(grandpa, s, e, (-2.05, -2.45, -0.32), 180, head_yaw_base=-12)
            base.kf_calm_talk(grandma, s, e, arm_l_x=-24, arm_r_x=-40, arm_amp=6.0, head_pitch=-3, head_yaw=6, breathe=0.008)
            base.kf_calm_talk(grandpa, s, e, arm_l_x=-22, arm_r_x=-22, arm_amp=1.5, head_pitch=0, head_yaw=-14, breathe=0.007)
            base.cam_key(cam, s, (-0.15, -0.55, 1.88), (-2.60, -2.45, 1.32), fstop=2.8, lens=24)
            base.cam_key(cam, e, (-0.42, -0.78, 1.82), (-2.60, -2.45, 1.30), fstop=2.6, lens=25)

        elif shot == "wu_counter":
            base.kf_calm_talk(wu, s, e, arm_l_x=-14, arm_r_x=-68, arm_amp=4.5, head_pitch=-2, head_yaw=3, breathe=0.009)
            base.cam_key(cam, s, (-2.65, -0.35, 1.85), (-3.7, 2.8, 1.70), fstop=2.6, lens=32)
            base.cam_key(cam, e, (-2.95, 0.15, 1.86), (-3.7, 2.8, 1.70), fstop=2.4, lens=34)

        elif shot == "wu_counter_close":
            base.kf_calm_talk(wu, s, e, arm_l_x=-16, arm_r_x=-74, arm_amp=4.0, head_pitch=-1, head_yaw=2, breathe=0.008)
            base.cam_key(cam, s, (-3.02, 0.30, 1.86), (-3.7, 2.8, 1.70), fstop=2.4, lens=35)
            base.cam_key(cam, e, (-3.14, 0.56, 1.88), (-3.7, 2.8, 1.71), fstop=2.3, lens=37)

        elif shot == "leo_booth_warm":
            base.kf_sit(leo, s, e, (2.6, 0.25, -0.32), 180)
            base.kf_calm_talk(leo, s, e, arm_l_x=-50, arm_r_x=-50, arm_amp=3.5, head_pitch=-2, head_yaw=8, breathe=0.009)
            base.cam_key(cam, s, (1.05, 2.85, 1.82), (2.56, 0.44, 1.34), fstop=2.6, lens=32)
            base.cam_key(cam, e, (1.32, 2.58, 1.78), (2.57, 0.44, 1.34), fstop=2.5, lens=34)

        elif shot == "bot_leo":
            bot_ranges.append((s, e))
            base.kf_sit(leo, s, e, (2.6, 0.25, -0.32), 180)
            base.kf_calm_talk(leo, s, e, arm_l_x=-52, arm_r_x=-52, arm_amp=3.0, head_pitch=-4, head_yaw=-18, breathe=0.008)
            bot["root"].location = (0.45, 1.85, 0)
            bot["root"].rotation_euler = (0, 0, math.radians(-115))
            bot["root"].keyframe_insert("location", frame=s)
            bot["root"].keyframe_insert("rotation_euler", frame=s)
            bot["root"].location = (1.42, 1.15, 0)
            bot["root"].keyframe_insert("location", frame=min(e, s + 42))
            bot["root"].keyframe_insert("location", frame=e)  # Pinned hold keyframe!
            for f in range(s, e + 1, 6):
                t = (f - s) / FPS
                bot["body"].location.z = 0.42 + 0.010 * math.sin(t * 2.4)
                bot["head"].rotation_euler = (math.radians(2 * math.sin(t * 1.8)), math.radians(4 * math.cos(t * 1.5)), 0)
                bot["body"].keyframe_insert("location", frame=f)
                bot["head"].keyframe_insert("rotation_euler", frame=f)
            base.cam_key(cam, s, (-0.12, 2.72, 1.85), (1.95, 0.78, 1.22), fstop=2.8, lens=32)
            base.cam_key(cam, e, (0.28, 2.38, 1.76), (2.00, 0.76, 1.20), fstop=2.5, lens=34)

    # Park Bao-Bot off-camera everywhere else with pinned CONSTANT keyframes
    bot_frames_used = {x for a, b in bot_ranges for x in range(a, b + 1)}
    park_pts = []
    in_p = False
    for f in range(1, TOTAL_FRAMES + 1):
        if f not in bot_frames_used:
            if not in_p:
                park_pts.append(f)
                in_p = True
            if f == TOTAL_FRAMES or (f + 1) in bot_frames_used:
                park_pts.append(f)
        else:
            in_p = False
    for f in park_pts:
        bot["root"].location = (12.0, 12.0, 0.0)
        bot["root"].keyframe_insert("location", frame=f)

    def complement(ranges):
        used = {x for a, b in ranges for x in range(a, b + 1)}
        out, st = [], None
        for f in range(1, TOTAL_FRAMES + 1):
            if f not in used and st is None:
                st = f
            elif f in used and st is not None:
                out.append((st, f - 1))
                st = None
        if st is not None:
            out.append((st, TOTAL_FRAMES))
        return out

    base.set_vis(leo["faces"]["talk"], leo_talk_r)
    base.set_vis(leo["faces"]["groan"], leo_groan_r)
    base.set_vis(leo["faces"]["smile"], complement(leo_talk_r + leo_groan_r))
    base.set_vis(mom["faces"]["scream"], mom_scr_r)
    base.set_vis(mom["faces"]["angry"], complement(mom_scr_r))
    base.set_vis(grandma["faces"]["talk"], grandma_talk_r)
    base.set_vis(grandma["faces"]["smile"], complement(grandma_talk_r))
    base.set_vis(wu["faces"]["talk"], wu_talk_r)
    base.set_vis(wu["faces"]["tired"], complement(wu_talk_r))
    base.set_vis(bot["scr_happy"], bot_happy_r)
    base.set_vis(bot["scr_norm"], complement(bot_happy_r))

    base.smooth_all_curves(cam, const_frames=tuple(cam_const))
    base.smooth_all_curves(bot["root"], const_frames=tuple(park_pts + [a for a, _ in bot_ranges] + [b for _, b in bot_ranges]))
    for rig in (leo, mom, grandma, grandpa, wu):
        for k in ("root", "body", "head", "arm_l", "arm_r", "leg_l", "leg_r"):
            base.smooth_all_curves(rig[k])

    blend_path = OUT / "episode_02.blend"
    bpy.ops.wm.save_as_mainfile(filepath=str(blend_path))
    print(f"SAVED: {blend_path} ({TOTAL_FRAMES} frames @ {FPS}fps = {TOTAL_SEC:.2f}s)")
    bpy.ops.render.render(animation=True)
    print("EPISODE 2 RENDER COMPLETE")


if __name__ == "__main__":
    main()

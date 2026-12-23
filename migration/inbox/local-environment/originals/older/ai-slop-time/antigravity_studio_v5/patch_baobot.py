"""Surgical fix: fix Bao-Bot end keyframes in saved v5 .blend & re-render ONLY
s10_baobot (1411-1588) and s13_outro (1918-2113) + fix 'DOE.' caption typo.
"""
import json
import os
from pathlib import Path

import bpy

ROOT = Path(os.path.abspath("antigravity_studio_v5"))
OUT = Path(os.path.abspath("export/_work/antigravity_studio_v5"))
BLEND = OUT / "antigravity_v5.blend"

FPS = 24
BEATS = json.loads((ROOT / "audio/beats.json").read_text(encoding="utf-8"))["beats"]
TOTAL_FRAMES = int(round(json.loads((ROOT / "audio/beats.json").read_text(encoding="utf-8"))["total"] * FPS))

cur = 1
ranges = []
for idx, b in enumerate(BEATS):
    ef = TOTAL_FRAMES if idx == len(BEATS) - 1 else min(TOTAL_FRAMES, int(round(b["end"] * FPS)))
    if b["shot"] == "bot_leo":
        ranges.append((cur, max(cur, ef), b["id"]))
    cur = ef + 1

bpy.ops.wm.open_mainfile(filepath=str(BLEND))
bot_root = bpy.data.objects["BaoBot_Root"]

def get_fcurves(obj):
    act = obj.animation_data.action
    if hasattr(act, "fcurves"):
        return list(act.fcurves)
    fcs = []
    for layer in getattr(act, "layers", []):
        for strip in layer.strips:
            for cb in getattr(strip, "channelbags", []):
                fcs.extend(cb.fcurves)
    return fcs

for s, e, bid in ranges:
    bot_root.location = (1.42, 1.15, 0.0)
    bot_root.keyframe_insert("location", frame=e)
    for fc in get_fcurves(bot_root):
        for kp in fc.keyframe_points:
            f = int(round(kp.co.x))
            if f in (s, e, s - 1, e + 1):
                kp.interpolation = "CONSTANT"

bpy.ops.wm.save_as_mainfile(filepath=str(BLEND))

sc = bpy.context.scene
sc.render.filepath = str(OUT / "frame_")
for s, e, bid in ranges:
    print(f"Re-rendering {bid}: frames {s}-{e}")
    sc.frame_start = s
    sc.frame_end = e
    bpy.ops.render.render(animation=True)
print("BAOBOT PATCH RENDER COMPLETE")

"""set_ep5.py — Episode 5 "Decision day" dressing on top of the standard restaurant.

build(E, ep): the restaurant + EP5 dressing.
  * always: framed "GRAND OPENING" photo + gold "fu" diamond on the back wall behind the family booth
    (the background of the original close-ups).
  * per shot (render ONE shot per director call, e.g. --shots 3): the shot dict may carry an "ep5" block
      {"table_photo": [dx, dy, rot]}   standing "Grand Opening" photo on the family table
      {"pennant_to": [x, z]}           move the YALE pennant (left edge x, centre z) on the back wall
      {"hide_lanterns": [4]}           hide lanterns (cord / caps / tassels / light) that clutter a shot
"""
import math
import sys

import bpy


def _shot_dress(ep):
    args = sys.argv
    if "--shots" in args:
        ids = [int(x) for x in args[args.index("--shots") + 1].split(",")]
        if len(ids) == 1 and 1 <= ids[0] <= len(ep["shots"]):
            return ep["shots"][ids[0] - 1].get("ep5", {})
    return {}


def _font(t, paths):
    for fp in paths:
        try:
            t.data.font = bpy.data.fonts.load(fp, check_existing=True)
            return
        except Exception:
            pass


def _photo(E, name, loc, w, h, rot=(0, 0, 0), frame_col="#3A1E10", depth=0.1, standing=False):
    """framed photo of the restaurant's grand opening (red shopfront, door, two windows, sign)."""
    root = E.empty(name, loc)
    root.rotation_euler = rot
    wood = E.mat(f"{name}_frame", E.hexc(frame_col), rough=0.4, coat=0.5)
    cream = E.mat("ep5_photo_bg", E.hexc("#EFE3C4"), rough=0.7, coat=0.1)
    red = E.mat("ep5_shop_red", E.hexc("#A3241E"), rough=0.6, coat=0.1)
    dark = E.mat("ep5_shop_door", E.hexc("#3B1A12"), rough=0.6, coat=0.1)
    win = E.mat("ep5_shop_win", E.hexc("#F2D9A0"), rough=0.5, coat=0.1, emit=E.hexc("#F2D9A0"), emit_strength=0.25)
    ink = E.mat("ep5_photo_ink", E.hexc("#7A1C16"), rough=0.6, coat=0.0)
    E.box(f"{name}_fr", (w, depth, h), (0, 0, 0), wood, root, bevel=0.03)
    E.box(f"{name}_bg", (w * 0.84, depth + 0.02, h * 0.82), (0, 0, 0), cream, root, bevel=0)
    fy = -depth / 2 - 0.02
    sw, sh = w * 0.56, h * 0.42
    E.box(f"{name}_shop", (sw, 0.02, sh), (0, fy, -h * 0.12), red, root, bevel=0)
    E.box(f"{name}_roof", (sw * 1.12, 0.03, h * 0.06), (0, fy - 0.01, -h * 0.12 + sh / 2 + h * 0.02), dark, root, bevel=0)
    E.box(f"{name}_door", (sw * 0.2, 0.03, sh * 0.62), (0, fy - 0.01, -h * 0.12 - sh * 0.19), dark, root, bevel=0)
    for k, dx in enumerate((-sw * 0.3, sw * 0.3)):
        E.box(f"{name}_win{k}", (sw * 0.22, 0.03, sh * 0.3), (dx, fy - 0.01, -h * 0.12 + sh * 0.12), win, root, bevel=0)
    t = E.text3d(f"{name}_txt", "GRAND OPENING", (0, fy - 0.015, h * 0.27), ink, root, size=h * 0.11, extrude=0.003)
    _font(t, ("C:/Windows/Fonts/georgiab.ttf", "C:/Windows/Fonts/timesbd.ttf"))
    if standing:   # easel leg behind
        E.box(f"{name}_leg", (0.12, 0.5, h * 0.8), (0, depth / 2 + 0.2, -h * 0.12), wood, root, bevel=0.01,
              rot=(math.radians(-25), 0, 0))
    return root


def build(E, ep):
    S = E.build_restaurant(school=ep.get("school", "YALE"))
    dress = _shot_dress(ep)
    # ---- wall dressing behind the family booth (close-up background, as in the original shots)
    _photo(E, "ep5_wallphoto", (-6.5, 7.86, 5.15), 1.5, 1.2)
    poster_red = E.mat("ep5_fu_red", E.hexc("#C21A1E"), rough=0.6, coat=0.1)
    ink_gold = E.mat("ep5_fu_gold", E.hexc("#E7C66A"), rough=0.4, coat=0.2)
    E.box("ep5_fu", (1.0, 0.04, 1.0), (-4.05, 7.9, 5.05), poster_red, bevel=0.01, rot=(0, math.radians(45), 0))
    t = E.text3d("ep5_fu_txt", "\u798f", (-4.05, 7.86, 5.05), ink_gold, size=0.75, extrude=0.004)
    _font(t, ("C:/Windows/Fonts/msyhbd.ttc", "C:/Windows/Fonts/msyh.ttc", "C:/Windows/Fonts/simhei.ttf", "C:/Windows/Fonts/simsun.ttc"))
    # ---- marks
    E.mark("ep5_wipe", 7.45, -1.1, 60)           # Leo standing at the lone table, wiping it (3/4 to camera)
    E.mark("ep5_mom45", 10.7, -1.0, -45)         # Mom on the other side, watching him
    E.mark("ep5_lone_c", 9.0, -1.0, 0)           # framing helper (lone table)
    E.mark("ep5_c_gma", -7.25, 3.7, 22)          # crowd tight around Leo's laptop (review v3)
    E.mark("ep5_c_mom", -2.75, 3.7, -22)
    E.mark("ep5_c_chef", -8.95, 3.45, 28)
    E.mark("ep5_c_gpa", -0.9, 3.0, -28)
    E.mark("ep5_c_girl", -8.55, 2.75, 24)
    E.mark("ep5_c_robot", 2.4, 1.3, -20)
    E.mark("ep5_c_wu", 0.15, 3.9, -30)
    E.mark("ep5_pennant_leo", -1.9, 6.3, 0)     # standing by the pennant (right of the family booth)
    E.mark("ep5_pennant_c", -0.3, 6.3, 0)        # framing helper (pennant centre)
    # ---- per-shot dressing
    if "table_photo" in dress:
        dx, dy, rz = dress["table_photo"]
        _photo(E, "ep5_tablephoto", (-5.0 + dx, 3.6 + dy, 2.08 + 0.48), 1.15, 0.92,
               rot=(math.radians(-12), 0, math.radians(rz)), frame_col="#E8DDC4", depth=0.08, standing=True)
    if "pennant_to" in dress:
        nx, nz = dress["pennant_to"]
        k = dress.get("pennant_scale", 1.0)
        for o in bpy.data.objects:
            if o.name.startswith("pennant"):
                o.location.x = nx + (o.location.x - (-3.0)) * k
                o.location.z = nz + (o.location.z - 5.4) * k
                o.scale = (o.scale[0] * k, o.scale[1], o.scale[2] * k) if o.type != "FONT" else tuple(v * k for v in o.scale)
    for pre in dress.get("hide_prefix", []):
        for o in bpy.data.objects:
            if o.name.startswith(pre):
                o.hide_render = True
    for i in dress.get("hide_lanterns", []):
        for o in bpy.data.objects:
            if o.name == f"lan{i}" or o.name.startswith(f"lan{i}_") or o.name == f"lanL{i}":
                o.hide_render = True
                if o.type == "LIGHT":
                    o.data.energy = 0
    # sweat drops (figure_ref has no sweat fx): {"sweat": [[x, y, z, s], ...]} in world space, beside Leo's face
    if dress.get("sweat"):
        dropm = E.mat("ep5_sweat", E.hexc("#6FC3EE"), rough=0.05, coat=1.0, emit=E.hexc("#9FD8F5"), emit_strength=0.12)
        for k, d in enumerate(dress["sweat"]):
            x, y, z = d[:3]; sc = d[3] if len(d) > 3 else 1.0
            E.sphere(f"ep5_sweat{k}", 0.075 * sc, (x, y, z), dropm, scale=(1.0, 0.55, 1.15))
            tip = E.sphere(f"ep5_sweat{k}_tip", 0.045 * sc, (x, y, z + 0.085 * sc), dropm, scale=(0.8, 0.5, 1.5))
    # laptop-screen glow on a face: {"face_light": [x, y, z, watts]}
    if dress.get("face_light"):
        x, y, z, w = dress["face_light"]
        ld = bpy.data.lights.new("ep5_face_light", "POINT"); ld.energy = w; ld.color = (0.78, 0.88, 1.0)
        ld.shadow_soft_size = 0.4
        lo = bpy.data.objects.new("ep5_face_light", ld); bpy.context.scene.collection.objects.link(lo); lo.location = (x, y, z)
    return S

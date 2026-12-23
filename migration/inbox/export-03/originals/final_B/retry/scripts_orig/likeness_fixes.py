"""likeness_fixes.py - shared post-build fixes that bring figures closer to their reference sheets.
Called by director.py after the cast is built. Each fix is idempotent (episode set modules may call their own copies)."""
import math
import bpy


def _fix_chef(E):
    """(promoted from set_ep3 QA) CHEF's sheet-extruded hat/hair reads as a flat slab + black blocks from 3/4 views: swap in a modelled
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


def apply(E):
    _fix_chef(E)

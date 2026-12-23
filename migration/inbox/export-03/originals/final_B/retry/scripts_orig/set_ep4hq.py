"""set_ep4hq.py — EP4 HQ-rebuild set (segments 34-39, Mr. Whitfield / Grandpa tea interview).

Wraps set_ep4 (not modified): same restaurant + EP4 marks, plus
  * a standing mark for Leo pouring tea at the right end of the family table,
  * a pouring teapot (lid, knob, handle, tilt, tea stream) built onto the stock teapot prototype,
  * a large plate of six pleated bao replacing the stock five round buns,
  * per-shot dressing via a shot's "ep4hq" block (needs ONE shot per director call, e.g. --shots 4):
      face_light [x, y, z, W]  warm fill point light;   pennant_dx  shift the YALE pennant along x.
"""
import math
import sys

import set_ep4


def _shot_dress(ep):
    args = sys.argv
    if "--shots" in args:
        ids = [int(x) for x in args[args.index("--shots") + 1].split(",")]
        if len(ids) == 1 and 1 <= ids[0] <= len(ep["shots"]):
            return ep["shots"][ids[0] - 1].get("ep4hq", {})
    return {}


def build(E, ep):
    import bpy
    S = set_ep4.build(E, ep)
    dress = _shot_dress(ep)
    if dress.get("face_light"):
        x, y, z, w = dress["face_light"]
        ld = bpy.data.lights.new("ep4hq_face_light", "POINT"); ld.energy = w; ld.color = (1.0, 0.9, 0.8)
        ld.shadow_soft_size = 0.6
        lo = bpy.data.objects.new("ep4hq_face_light", ld); bpy.context.scene.collection.objects.link(lo)
        lo.location = (x, y, z)
    if dress.get("pennant_dx"):
        for o in bpy.data.objects:
            if o.name.startswith("pennant") and o.parent is None:
                o.location.x += float(dress["pennant_dx"])
    # hands-on-hips pose the engine has no act for: override arm + elbow after animation evaluation.
    # {"GRANDMA": [shoulder_splay_deg, shoulder_fwd_deg, elbow_inward_deg]}
    aki = ep.get("ep4hq_akimbo")
    if aki:
        def _akimbo(scene, *_):
            for who, (sp, fw, eb) in aki.items():
                for side, sg in (("L", 1), ("R", -1)):
                    a = bpy.data.objects.get(f"{who}_arm{side}")
                    e = bpy.data.objects.get(f"{who}_elbow{side}")
                    if a is not None:
                        a.rotation_euler = (math.radians(fw), math.radians(sg * sp), 0)
                    if e is not None:
                        e.rotation_euler = (0, math.radians(-sg * eb), 0)
        bpy.app.handlers.frame_change_post.append(_akimbo)
    st = ep.get("ep4hq_leo_stand", [-2.3, 4.3, -82])
    E.mark("ep4hq_leo_stand", st[0], st[1], st[2])
    E.mark("ep4hq_leo_seat2", -3.15, 5.35, -5, "sit")
    return S


def _mat_of(root, prefix):
    for o in root.children_recursive:
        if o.name.startswith(prefix) and getattr(o, "active_material", None):
            return o.active_material
    return None


def extra_props(E, P, ep):
    import bpy
    set_ep4.extra_props(E, P, ep)
    # ---- pouring teapot (stock = ball + spout only; origin at the hand, body at local y -0.3, spout +x)
    pour = ep.get("ep4hq_pour")
    if "teapot" in P and pour:
        g = P["teapot"]
        cer = _mat_of(g, "teapot_body")
        if not any(o.name.startswith("teapot_lid") for o in g.children_recursive):   # lk2: engine teapot has these now
            E.cyl("teapot_lid", 0.16, 0.05, (0, -0.3, 0.05 + 0.235), cer, g)
            E.sphere("teapot_knob", 0.055, (0, -0.3, 0.05 + 0.295), cer, g)
            # C-handle on the side opposite the spout
            E.box("teapot_handle_v", (0.06, 0.07, 0.3), (-0.44, -0.3, 0.06), cer, g, 0.025)
            E.box("teapot_handle_t", (0.16, 0.07, 0.06), (-0.37, -0.3, 0.2), cer, g, 0.02)
            E.box("teapot_handle_b", (0.16, 0.07, 0.06), (-0.37, -0.3, -0.08), cer, g, 0.02)
        tilt = float(pour.get("tilt", 0))
        L = float(pour.get("stream", 0))
        if L > 0:   # tea stream from the spout tip, vertical in the world once the pot is tilted
            tea = E.mat("ep4hq_tea", E.hexc(pour.get("tea", "#8A4B1C")), rough=0.15)
            tip = (0.32 + 0.175 * math.sin(math.radians(50)), -0.3, 0.12 + 0.175 * math.cos(math.radians(50)))
            t = math.radians(tilt)
            d = (-math.sin(t), 0.0, -math.cos(t))
            c = (tip[0] + d[0] * L / 2, tip[1], tip[2] + d[2] * L / 2)
            E.cyl("teapot_stream", 0.025, L, c, tea, g, rot=(0, -t, 0), seg=12)
        k = float(pour.get("scale", 1.0))
        g.scale = (k, k, k)
        g.rotation_euler = (0, math.radians(tilt), math.radians(float(pour.get("rz", 0))))
    # ---- six pleated bao on a large plate
    if "plate" in P and ep.get("ep4hq_bao"):
        g = P["plate"]
        dough = _mat_of(g, "pdump")
        cer = _mat_of(g, "plate_m")
        for o in list(g.children_recursive):
            bpy.data.objects.remove(o, do_unlink=True)
        E.cyl("bplate_m", 0.72, 0.05, (0, 0, 0.03), cer, g, bevel=0.02)
        E.cyl("bplate_rim", 0.6, 0.06, (0, 0, 0.045), cer, g, bevel=0.02)
        spots = [(-0.36, -0.2), (0.0, -0.24), (0.36, -0.2), (-0.36, 0.2), (0.0, 0.16), (0.36, 0.2)]   # 3 front + 3 back
        for n, (bx, by) in enumerate(spots):
            E.sphere(f"bao{n}", 0.17, (bx, by, 0.14), dough, g, scale=(1, 1, 0.75), seg=24)
            for p in range(12):   # crisp pleats: thin radial ridges swirling up to a pinched twist
                a = p / 12 * 2 * math.pi
                r = 0.075
                o = E.sphere(f"bao{n}_pl{p}", 0.04, (bx + math.cos(a) * r, by + math.sin(a) * r, 0.245), dough, g,
                             scale=(1.9, 0.32, 0.5), seg=10)
                o.rotation_euler = (0, math.radians(-22), a + math.radians(18))
            E.cone("bao%d_twist" % n, 0.045, 0.012, 0.06, (bx, by, 0.285), dough, g) if hasattr(E, "cone") else None
        k = float(ep.get("ep4hq_bao_scale", 1.0))
        g.scale = (k, k, k)

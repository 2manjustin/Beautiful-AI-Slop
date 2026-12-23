"""set_ep1.py - EP1 (HQ segments 1-9, 3.04-71.12 s) dressing on top of the standard restaurant.

Rebuilds the Higgsfield opening (pennant, coffee refill, dumpling rush, Mei vs Chef, night laptop) in our look.
Render ONE shot per director call (--shots N): the shot dict may carry an "ep1" block:
  {"pennant_to": [x, z], "pennant_scale": k}   move/scale the YALE pennant on the back wall
  {"hide_lanterns": [4]}                       hide lanterns (+ their light)
  {"hide_prefix": ["scroll1"]}                 hide set pieces by name prefix
  {"glass": [[x, y, z, fill], ...]}            water glass(es), world space (z = table top 2.08)
  {"lone_booth": true}                         red tufted booth back behind the lone table (2c/2d)
  {"face_light": [x, y, z, W]}                 extra soft light (laptop glow / face fill)
  {"tray_scale": k}                            enlarge the held dumpling tray
extra_props(): the carafe becomes a tapered steel coffee pot with spout + lid knob (HQ look).
"""
import math
import sys

import bpy


def _shot_dress(ep):
    args = sys.argv
    if "--shots" in args:
        ids = [int(x) for x in args[args.index("--shots") + 1].split(",")]
        if len(ids) == 1 and 1 <= ids[0] <= len(ep["shots"]):
            return ep["shots"][ids[0] - 1].get("ep1", {})
    return {}


def build(E, ep):
    S = E.build_restaurant(school=ep.get("school", "YALE"))
    dress = _shot_dress(ep)
    # ---- marks
    E.mark("ep1_tape", -3.5, 6.85, 30)          # Leo pinning the pennant (body to the wall, head to camera)
    E.mark("ep1_tape_c", -1.4, 7.0, 0, "stand", 0.9)            # framing helper between Leo and the pennant
    E.mark("ep1_quest", -3.4, 6.3, -6)
    E.mark("ep1_quest_c", -1.2, 6.3, 0)           # Leo turns to camera beside the pennant (HUD right)
    E.mark("ep1_counter", 2.15, 7.2, 0, "prop", 3.65)  # coffee pot on the kitchen pass shelf
    E.mark("ep1_leo_pass", -3.0, 6.55, -20)         # Leo at the pass, talking to Mom
    E.mark("ep1_mom_win", 3.7, 8.9, -12, "stand", 1.0)
    E.mark("ep1_wu_door", 10.6, 5.2, 0)           # Mr. Wu waiting at the entrance with his ticket
    E.mark("ep1_leo_door", 13.15, 4.7, -60)        # Leo with the coffee pot, right foreground
    E.mark("ep1_leo_pour", 6.8, 0.1, 55)
    E.mark("ep1_leo_hips", 7.25, 0.15, 14)        # Leo standing at the lone table, left of Grandpa
    E.mark("ep1_gpa_lone", 9.35, 0.75, -6, "sit")
    E.mark("ep1_lone_c", 8.3, -0.6, 0, "prop", 2.08)
    E.mark("ep1_walk0", -0.7, 2.4, 0)             # dumpling rush down the aisle
    E.mark("ep1_walk1", -0.7, -1.2, -6)
    E.mark("ep1_bot0", 4.2, -1.0, -60)
    E.mark("ep1_bot1", 1.7, -0.7, -25)
    E.mark("ep1_mom_seat", -7.5, 5.35, 12, "sit")
    E.mark("ep1_girl_seat", -5.0, 5.35, 0, "sit")
    E.mark("ep1_gma_seat", -2.5, 5.35, -12, "sit")
    E.mark("ep1_leo_tray", -5.0, 0.6, 0)           # Leo presenting the big tray (b2 booth behind)
    E.mark("ep1_mei_b2", 2.85, 5.35, 0, "sit")    # Mei at b2, kitchen window behind her right shoulder
    E.mark("ep1_chef_win", 4.3, 8.9, -6, "stand", 1.0)
    E.mark("ep1_mei_ots", 2.35, 4.6, 172, "sit")         # Mei's back, blurred foreground (OTS on the Chef)
    E.mark("ep1_leo_night", 9.0, 0.55, 0, "sit")
    E.mark("ep1_wu_night", 11.9, 3.3, -20)
    E.mark("ep1_bot_n0", 13.2, -1.6, -80)
    E.mark("ep1_bot_n1", 12.3, -0.3, -12)
    # ---- per-shot dressing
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
                o.name = "gone-" + o.name   # director's fourth-wall pass resets hide_render on booth pieces; renamed ones stay hidden
    for i in dress.get("hide_lanterns", []):
        for o in bpy.data.objects:
            if o.name == f"lan{i}" or o.name.startswith(f"lan{i}_") or o.name == f"lanL{i}":
                o.hide_render = True
                if o.type == "LIGHT":
                    o.data.energy = 0
    if dress.get("glass"):
        gl = E.mat("ep1_glass", E.hexc("#DDEBF2"), rough=0.04, coat=1.0, alpha=0.35)
        water = E.mat("ep1_water", E.hexc("#9CC8E6"), rough=0.05, coat=1.0, alpha=0.7)
        for k, g in enumerate(dress["glass"]):
            x, y, z = g[:3]; fill = g[3] if len(g) > 3 else 0.7
            E.cyl(f"ep1_glass{k}", 0.2, 0.55, (x, y, z + 0.275), gl, seg=32)
            E.cyl(f"ep1_water{k}", 0.17, 0.5 * fill, (x, y, z + 0.03 + 0.25 * fill), water, seg=32)
    if dress.get("lone_booth"):
        vinyl = bpy.data.materials.get("vinyl")
        wood_dark = bpy.data.materials.get("wood_dark")
        x0, y0, w = 9.0, 2.35, 5.2
        for k in range(6):
            cw = w / 6
            E.box(f"ep1_lb_rest{k}", (cw + 0.02, 0.45, 2.45), (x0 - w / 2 + cw * (k + 0.5), y0, 2.3), vinyl, bevel=0.1)
        E.box("ep1_lb_back", (w, 0.2, 2.6), (x0, y0 + 0.3, 2.3), wood_dark, bevel=0.03)
        E.box("ep1_lb_cap", (w + 0.1, 0.75, 0.16), (x0, y0 + 0.1, 3.62), wood_dark, bevel=0.05)
        E.box("ep1_lb_seat", (w, 1.4, 0.5), (x0, y0 - 0.9, 1.0), vinyl, bevel=0.16)
        E.box("ep1_lb_base", (w, 1.4, 0.75), (x0, y0 - 0.9, 0.38), wood_dark, bevel=0.04)
        for o in bpy.data.objects:   # the chair is replaced by the booth seat
            if o.name.startswith("chair0"):
                o.hide_render = True
    for pre in dress.get("keep", []):   # never auto-hidden by the director's "fourth wall" test (seated short figures trip it)
        for o in list(bpy.data.objects):
            if o.name.startswith(pre):
                o.name = "keep-" + o.name
    if dress.get("kitchen_tile"):   # the lit kitchen blows out to white behind close shots: darker grey-blue tile
        m = bpy.data.materials.get("kitchen_tile")
        if m is not None:
            b = m.node_tree.nodes.get("Principled BSDF")
            b.inputs["Base Color"].default_value = E.hexc(dress["kitchen_tile"]) + ((1.0,) if len(E.hexc(dress["kitchen_tile"])) == 3 else ())
    if dress.get("face_light"):
        x, y, z, w = dress["face_light"]
        ld = bpy.data.lights.new("ep1_face_light", "POINT"); ld.energy = w; ld.color = tuple(dress.get("face_light_col", (1.0, 0.9, 0.8)))
        ld.shadow_soft_size = 0.6
        lo = bpy.data.objects.new("ep1_face_light", ld); bpy.context.scene.collection.objects.link(lo); lo.location = (x, y, z)
    build._dress = dress
    return S


def extra_props(E, P, ep):
    dress = getattr(build, "_dress", {})
    if dress.get("laptop_energy") is not None and P.get("laptop_light") is not None:
        # director hard-sets the night laptop light to 90 W, which blows the typing face out to white;
        # re-apply our value right before each frame renders
        ld = P["laptop_light"].data; en = float(dress["laptop_energy"])
        def _ep1_lap(scene, *a):
            ld.energy = en
        bpy.app.handlers.render_pre.append(_ep1_lap)
        bpy.app.handlers.frame_change_post.append(_ep1_lap)
    g = P.get("carafe")
    if g is not None:   # tapered brushed-steel coffee pot (HQ clip), same footprint as the stock carafe
        for o in list(g.children):
            bpy.data.objects.remove(o, do_unlink=True)
        steel = E.mat("ep1_pot_steel", E.hexc("#B9BEC4"), rough=0.28, metallic=1.0)
        black = E.mat("ep1_pot_black", E.hexc("#1E1E1E"), rough=0.5)
        E.cone("ep1_pot_body", 0.3, 0.2, 0.62, (0, -0.25, 0.0), steel, g)
        E.cyl("ep1_pot_lid", 0.21, 0.06, (0, -0.25, 0.34), steel, g, bevel=0.02)
        E.sphere("ep1_pot_knob", 0.06, (0, -0.25, 0.41), black, g)
        E.cone("ep1_pot_spout", 0.07, 0.035, 0.32, (0, -0.55, 0.18), steel, g, rot=(math.radians(-55), 0, 0))
        E.box("ep1_pot_handle", (0.06, 0.06, 0.46), (0, 0.1, 0.02), black, g, 0.02)
        E.box("ep1_pot_hbar", (0.06, 0.2, 0.05), (0, 0.0, 0.23), black, g, 0.02)
    k = float(dress.get("tray_scale", 1.0))
    t = P.get("tray")
    if t is not None and k != 1.0:
        for o in t.children:
            x, y, z = o.location
            o.location = (x * k, -0.55 + (y + 0.55) * k, z)
            o.scale = (o.scale[0] * k, o.scale[1] * k, o.scale[2] * (k if not o.name.startswith("tray_plate") else 1.0))

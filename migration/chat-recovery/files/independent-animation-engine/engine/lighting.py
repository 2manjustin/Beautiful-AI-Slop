"""Lighting + render-quality presets. Presets are data (lighting/presets.json); this module applies them."""
import bpy, json, os, math
from . import util as U


def load_presets(root):
    return json.load(open(os.path.join(root, "lighting", "presets.json")))


def apply(preset_name, root, target=(0, 0, 1.0), coll=None):
    P = load_presets(root)["lighting"][preset_name]
    sc = bpy.context.scene
    w = bpy.data.worlds.new(f"world_{preset_name}"); w.use_nodes = True; sc.world = w
    bg = w.node_tree.nodes["Background"]; bg.inputs["Color"].default_value = U.hex_lin(P["world"]["color"])
    bg.inputs["Strength"].default_value = P["world"]["strength"]
    coll = coll or bpy.data.collections.new("LIGHTS_" + preset_name)
    if coll.name not in sc.collection.children: sc.collection.children.link(coll)
    tx, ty, tz = target
    # practicals baked into the environment (lanterns): dimmed/brightened per look
    ps, es = P.get("practical_scale", 1.0), P.get("practical_emission_scale", 1.0)
    for ob in sc.objects:
        if ob.type == 'LIGHT' and ob.name.lower().startswith(("lantern", "lamp", "practical")): ob.data.energy *= ps
    if es != 1.0:
        for m in bpy.data.materials:
            if m.use_nodes and any(k in m.name.lower() for k in ("lantern", "lamp")):
                for n in m.node_tree.nodes:
                    if n.type == 'EMISSION': n.inputs["Strength"].default_value *= es
                    elif n.type == 'BSDF_PRINCIPLED' and "Emission Strength" in n.inputs: n.inputs["Emission Strength"].default_value *= es
    for i, L in enumerate(P["lights"]):
        ld = bpy.data.lights.new(f"{preset_name}_{i}_{L['type']}", L["type"])
        ld.energy = L["energy"]; ld.color = U.hex_lin(L["color"])[:3]
        if L["type"] == "AREA": ld.size = L.get("size", 1.0); ld.shape = 'DISK' if L.get("disk") else 'SQUARE'
        if L["type"] == "SPOT": ld.spot_size = math.radians(L.get("spot_deg", 45)); ld.spot_blend = 0.6
        if L["type"] in ("POINT", "SPOT"): ld.shadow_soft_size = L.get("radius", 0.25)
        if L["type"] == "SUN": ld.angle = math.radians(L.get("angle_deg", 3))
        ld.use_shadow = L.get("shadow", True)
        ob = bpy.data.objects.new(ld.name, ld); coll.objects.link(ob)
        # positions are relative to the scene target; lights aim at target (+ optional aim offset)
        ob.location = (tx + L["pos"][0], ty + L["pos"][1], tz + L["pos"][2])
        if L["type"] != "POINT":
            aim = L.get("aim", [0, 0, 0])
            c = bpy.data.objects.new(ld.name + "_aim", None); coll.objects.link(c); c.location = (tx + aim[0], ty + aim[1], tz + aim[2])
            con = ob.constraints.new('TRACK_TO'); con.target = c; con.track_axis = 'TRACK_NEGATIVE_Z'; con.up_axis = 'UP_Y'
    g = P.get("grade", {})
    sc.view_settings.view_transform = g.get("view_transform", "AgX")
    try: sc.view_settings.look = g.get("look", "None")
    except TypeError: sc.view_settings.look = "None"
    sc.view_settings.exposure = g.get("exposure", 0.0)
    ee = sc.eevee
    ee.use_bloom = g.get("bloom", True); ee.bloom_intensity = g.get("bloom_intensity", 0.04); ee.bloom_threshold = g.get("bloom_threshold", 1.0)
    ee.use_gtao = True; ee.gtao_distance = 0.4; ee.gtao_factor = 1.0
    ee.use_soft_shadows = True; ee.shadow_cube_size = '1024'; ee.shadow_cascade_size = '2048'
    ee.use_ssr = g.get("ssr", True); ee.use_ssr_refraction = False
    if g.get("volumetric"):
        ee.use_volumetric_lights = True
        vol = bpy.data.materials.new("haze"); vol.use_nodes = True
        nt = vol.node_tree; nt.nodes.remove(nt.nodes["Principled BSDF"])
        pv = nt.nodes.new("ShaderNodeVolumePrincipled"); pv.inputs["Density"].default_value = g["volumetric"]
        nt.links.new(pv.outputs[0], nt.nodes["Material Output"].inputs["Volume"])
        w.node_tree.links.new(w.node_tree.nodes.new("ShaderNodeVolumePrincipled").outputs[0], w.node_tree.nodes["World Output"].inputs["Volume"])
        w.node_tree.nodes["Principled Volume"].inputs["Density"].default_value = g["volumetric"]
    return P


def quality(preset, root, orientation="horizontal"):
    Q = load_presets(root)["render"][preset]; sc = bpy.context.scene
    sc.render.engine = 'BLENDER_EEVEE'
    w, h = Q["resolution"]
    if orientation == "vertical": w, h = h, w
    sc.render.resolution_x, sc.render.resolution_y = w, h; sc.render.resolution_percentage = 100
    sc.eevee.taa_render_samples = Q["samples"]; sc.render.fps = Q.get("fps", 24)
    sc.render.film_transparent = False
    sc.eevee.use_motion_blur = Q.get("motion_blur", False); sc.eevee.motion_blur_shutter = 0.5
    return Q


def tune(Q):
    """Quality-dependent EEVEE cost settings, applied after apply().
    Practical lights (env lamps named lantern*/lamp*/practical*) lose shadows at draft/preview:
    many low-sample shadowed point lights are the main cost and cause blotchy walls."""
    sc = bpy.context.scene; ee = sc.eevee
    ee.shadow_cube_size = Q.get("shadow_cube", "1024"); ee.shadow_cascade_size = Q.get("shadow_cascade", "2048")
    if not Q.get("ssr", True): ee.use_ssr = False
    if not Q.get("practical_shadows", True):
        for ob in sc.objects:
            if ob.type == 'LIGHT' and ob.name.lower().startswith(("lantern", "lamp", "practical")):
                ob.data.use_shadow = False

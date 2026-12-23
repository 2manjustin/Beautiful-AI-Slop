"""set_ep4.py — EP4 ("Party member recruited") set hooks for vid_EP4.json.

build(E, ep): the standard restaurant + extra standing marks around the family booth.
extra_props(E, P, ep): gives the laptop prototype a real screen ("Your application is ready" / SUBMIT).
"""
import math
import os


def build(E, ep):
    S = E.build_restaurant(school=ep.get("school", "YALE"))
    # Nai Nai walks in from the left and stops at the left end of the family table (3/4 toward camera)
    E.mark("ep4_gma_off", -11.5, 1.6, 70)
    E.mark("ep4_gma_end", -8.3, 2.7, 30)
    # interview pair: Grandpa left / Leo right on the family back bench, a little wider apart than _l/_r
    E.mark("ep4_gpa_seat", -6.25, 5.35, 6, "sit")
    E.mark("ep4_leo_seat", -3.55, 5.35, -6, "sit")
    # celebration around the laptop: Nai Nai + Mom standing right behind the table, flanking seated Leo
    E.mark("ep4_gma_back", -7.9, 4.2, 20)
    E.mark("ep4_mom_back", -2.1, 4.2, -20)
    return S


def _screen_image(path, w=1024, h=620):
    from PIL import Image, ImageDraw, ImageFont
    im = Image.new("RGB", (w, h), (244, 246, 250))
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, w, 54], fill=(222, 228, 238))           # browser bar
    for i, c in enumerate(((236, 96, 90), (242, 190, 80), (98, 196, 102))):
        d.ellipse([18 + i * 30, 18, 36 + i * 30, 36], fill=c)
    d.rounded_rectangle([140, 14, w - 40, 40], 10, fill=(250, 251, 253))

    def font(size, bold=False):
        for fp in (("C:/Windows/Fonts/arialbd.ttf" if bold else "C:/Windows/Fonts/arial.ttf"),
                   "C:/Windows/Fonts/segoeui.ttf"):
            if os.path.exists(fp):
                return ImageFont.truetype(fp, size)
        return ImageFont.load_default()
    f1, f2 = font(66, True), font(66, True)
    t = "Your application is ready"
    tw = d.textlength(t, font=f1)
    d.text(((w - tw) / 2, 200), t, fill=(18, 28, 66), font=f1)
    bw, bh = 380, 120
    bx, by = (w - bw) / 2, 330
    d.rounded_rectangle([bx, by, bx + bw, by + bh], 10, fill=(22, 40, 100))
    tw = d.textlength("SUBMIT", font=f2)
    d.text(((w - tw) / 2, by + 24), "SUBMIT", fill=(255, 255, 255), font=f2)
    im.save(path)
    return path


def extra_props(E, P, ep):
    import bpy
    g = P.get("laptop")
    if g is None:
        return
    path = os.path.join(os.environ.get("TEMP", "."), "ep4_laptop_screen.png")
    _screen_image(path)
    m = bpy.data.materials.new("ep4_screen_img")
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes.get("Principled BSDF")
    tex = nt.nodes.new("ShaderNodeTexImage")
    tex.image = bpy.data.images.load(path, check_existing=True)
    nt.links.new(tex.outputs["Color"], b.inputs["Base Color"])
    for nm in ("Emission Color", "Emission"):
        if nm in b.inputs:
            nt.links.new(tex.outputs["Color"], b.inputs[nm])
            break
    b.inputs["Emission Strength"].default_value = float(ep.get("ep4_screen_emit", 0.85))
    b.inputs["Roughness"].default_value = 0.25
    hw, hh = 0.48, 0.29
    me = bpy.data.meshes.new("ep4_screen_m")
    me.from_pydata([(-hw, 0, -hh), (hw, 0, -hh), (hw, 0, hh), (-hw, 0, hh)], [], [(0, 1, 2, 3)])
    me.update()
    uv = me.uv_layers.new(name="UVMap")
    for li, (u, v) in enumerate(((0, 0), (1, 0), (1, 1), (0, 1))):
        uv.data[li].uv = (u, v)
    me.materials.append(m)
    o = bpy.data.objects.new("ep4_screen", me)
    bpy.context.scene.collection.objects.link(o)
    o.parent = g
    # screen box: centre (0, 0.345, 0.38), 0.01 thick, tilted -15 deg about X -> sit just in front of it
    th = math.radians(-15)
    o.location = (0, 0.345 - 0.007 * math.cos(th), 0.38 + 0.007 * math.sin(th))
    o.rotation_euler = (th, 0, 0)
    # keyboard deck + trackpad so the close-up laptop is not a blank slab
    kb = E.mat("ep4_keys", E.hexc("#2A2C30"), rough=0.5, coat=0.1)
    tp = E.mat("ep4_pad", E.hexc("#A9ADB2"), rough=0.35, metallic=0.6)
    E.box("ep4_kbd", (0.94, 0.36, 0.008), (0, 0.1, 0.058), kb, g, 0.0)
    for r in range(4):
        E.box(f"ep4_kgap{r}", (0.94, 0.012, 0.009), (0, 0.1 - 0.18 + 0.072 * (r + 1), 0.0585), E.mat("ep4_kgap", E.hexc("#4A4D52"), rough=0.4), g, 0.0)
    E.box("ep4_pad", (0.34, 0.2, 0.004), (0, -0.23, 0.057), tp, g, 0.0)


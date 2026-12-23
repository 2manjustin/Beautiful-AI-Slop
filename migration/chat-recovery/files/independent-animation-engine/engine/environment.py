"""Procedural, frozen environments + prop library.

The family restaurant is reverse-engineered from the Higgsfield clips: warm wood wainscot,
warm orange-red upper walls, red tufted leather booths with light wood tables, red paper
lanterns with gold tassels, a lit kitchen pass-through window, framed landscape paintings,
red hanging scrolls and the protagonist's college pennant over the hero booth.

Layout marks (assets/environments/<env>/layout.json) give every seat/standing spot a name,
position, heading and seat height so blocking stays identical across episodes.
"""
import bpy, math, json, os
from mathutils import Vector
from . import util as U

R = math.radians

PAL = {"wood_dark": "#3b2015", "wood": "#7a4526", "wood_light": "#c08a55", "wall": "#b5552e", "wall_paper": "#c4693b",
       "leather": "#b3201c", "leather_dark": "#7e1512", "floor": "#4a2c1e", "ceiling": "#2a170f", "lantern": "#e0301e",
       "gold": "#d9a441", "kitchen_light": "#fff1d6", "steel": "#9aa0a6", "white_ceramic": "#f1ece4", "navy": "#1d2a55",
       "bao": "#f4ebdc", "screen": "#cfe0ff", "laptop": "#b9bcc2", "paper": "#efe6d2", "tea": "#8a5a2b", "plant": "#3f7a3a"}


def M(name, kind="plastic", rough=0.5, **kw):
    col = PAL.get(name, name)
    if kind == "fabric": return U.mat_fabric("ENV_" + name, col, kw.get("fab", "cotton"), rough=rough, strength=kw.get("strength", 0.3))
    if kind == "emit": return U.mat_emission("ENV_" + name, col, kw.get("strength", 6))
    return U.mat_plastic("ENV_" + name, col, rough=rough, spec=kw.get("spec", 0.4), coat=kw.get("coat", 0))


def booth_bench(coll, x, y, facing, width=1.5, seat_h=0.45, name="bench"):
    """facing: +1 = occupant faces -Y (toward camera side), -1 = occupant faces +Y."""
    s = facing
    U.rbox(f"{name}_base", width, 0.55, seat_h - 0.1, (x, y, (seat_h - 0.1) / 2), bevel=0.02, mat=M("wood_dark", rough=0.6), coll=coll)
    U.rbox(f"{name}_seat", width, 0.58, 0.12, (x, y, seat_h - 0.06), bevel=0.05, mat=M("leather", rough=0.32, coat=0.3), coll=coll)
    U.rbox(f"{name}_backframe", width + 0.06, 0.14, 1.2, (x, y + s * 0.33, 0.6), bevel=0.03, mat=M("wood_dark", rough=0.6), coll=coll)
    n = int(width / 0.16)
    for i in range(n):   # vertical tufted channels
        cx = x - width / 2 + (i + 0.5) * width / n
        U.rbox(f"{name}_tuft{i}", width / n - 0.012, 0.12, 0.62, (cx, y + s * 0.25, seat_h + 0.38), bevel=0.05, mat=M("leather", rough=0.32, coat=0.3), coll=coll)
    U.rbox(f"{name}_cap", width + 0.08, 0.2, 0.06, (x, y + s * 0.32, seat_h + 0.74), bevel=0.02, mat=M("wood", rough=0.45), coll=coll)


def table(coll, x, y, w=1.2, d=0.8, h=0.78, name="table"):
    U.rbox(f"{name}_top", w, d, 0.05, (x, y, h - 0.025), bevel=0.012, mat=M("wood_light", rough=0.35, coat=0.25), coll=coll)
    U.cyl(f"{name}_post", 0.05, h - 0.05, (x, y, (h - 0.05) / 2), mat=M("wood_dark"), coll=coll)
    U.cyl(f"{name}_foot", 0.28, 0.03, (x, y, 0.015), mat=M("wood_dark"), coll=coll)


def lantern(coll, x, y, z, r=0.2, name="lantern", light=True, energy=35):
    U.sphere(f"{name}_body", r, (x, y, z), scale=(1, 1, 0.85), mat=M("lantern", "emit", strength=2.5), coll=coll)
    for k, dz in enumerate((-0.82, 0.82)):
        U.cyl(f"{name}_ring{k}", r * 0.55, 0.04, (x, y, z + dz * r * 0.85), mat=M("gold", rough=0.3, spec=0.8), coll=coll)
    for k in range(8):   # ribs
        a = k * math.pi / 8
        U.torus(f"{name}_rib{k}", r * 0.985, 0.005, (x, y, z), rot=(R(90), 0, a), mat=M("leather_dark"), coll=coll).scale = (1, 0.85, 1)
    U.cyl(f"{name}_tassel", 0.025, 0.28, (x, y, z - r * 0.85 - 0.16), mat=M("gold", rough=0.6), coll=coll, r2=0.05)
    U.cyl(f"{name}_cord", 0.006, 3.2 - z - r, (x, y, (3.2 + z + r) / 2), mat=M("wood_dark"), coll=coll)
    if light:
        ld = bpy.data.lights.new(f"{name}_light", 'POINT'); ld.energy = energy; ld.color = U.hex_lin("#ff7a3a")[:3]; ld.shadow_soft_size = r * 0.8
        ob = bpy.data.objects.new(f"{name}_light", ld); ob.location = (x, y, z); coll.objects.link(ob)


def text(coll, s, loc, size, mat, rot=(R(90), 0, 0), name="text", extrude=0.003):
    cu = bpy.data.curves.new(name, 'FONT'); cu.body = s; cu.size = size; cu.align_x = 'CENTER'; cu.align_y = 'CENTER'; cu.extrude = extrude
    ob = bpy.data.objects.new(name, cu); ob.location = loc; ob.rotation_euler = rot; coll.objects.link(ob)
    cu.materials.append(mat); return ob


def pennant(coll, x, y, z, label="YALE", name="pennant"):
    me = bpy.data.meshes.new(name)
    me.from_pydata([(-0.05, 0, 0.17), (0.55, 0, 0.0), (-0.05, 0, -0.17)], [], [(0, 1, 2)])
    ob = bpy.data.objects.new(name, me); ob.location = (x, y, z); coll.objects.link(ob); me.materials.append(M("navy", "fabric", rough=0.8))
    sol = ob.modifiers.new("t", 'SOLIDIFY'); sol.thickness = 0.008
    U.rbox(f"{name}_stripe", 0.03, 0.012, 0.36, (x - 0.06, y - 0.004, z), bevel=0.004, mat=M("#f3efe8"), coll=coll)
    text(coll, label, (x + 0.2, y - 0.01, z), 0.1, M("#f3efe8"), name=f"{name}_label")


def picture(coll, x, y, z, w, h, inner="#6b8a7a", name="painting", rot_z=0):
    fr = U.rbox(f"{name}_frame", w, 0.04, h, (x, y, z), bevel=0.008, mat=M("wood_dark", rough=0.4), coll=coll)
    pa = U.rbox(f"{name}_art", w - 0.1, 0.045, h - 0.1, (x, y - 0.003, z), bevel=0.0, mat=U.mat_fabric("ENV_art_" + name, inner, "cotton", strength=0.8), coll=coll)
    for o in (fr, pa): o.rotation_euler.z = rot_z


def scroll(coll, x, y, z, name="scroll", rot_z=0):
    a = U.rbox(f"{name}_paper", 0.28, 0.01, 0.8, (x, y, z), bevel=0.0, mat=M("lantern", rough=0.7), coll=coll)
    for k in range(3):   # abstract gold brush marks (no real text)
        b = U.rbox(f"{name}_mark{k}", 0.1 - 0.02 * k, 0.012, 0.09, (x, y - 0.002, z + 0.2 - k * 0.2), bevel=0.01, mat=M("gold", rough=0.5), coll=coll)
        b.rotation_euler.z = rot_z
    a.rotation_euler.z = rot_z


def build_restaurant(root, pennant_text="YALE"):
    coll = bpy.data.collections.new("ENV_restaurant"); bpy.context.scene.collection.children.link(coll)
    W, D, H = 9.0, 8.0, 3.2   # x from -4.5..4.5, y from -4..4 (back wall at y=+2.3 behind hero booth)
    back = 2.3
    # floor / ceiling / walls
    U.rbox("floor", W, D, 0.1, (0, -0.0, -0.05), bevel=0, mat=U.mat_fabric("ENV_floor", PAL["floor"], "denim", scale=0.05, rough=0.4, strength=0.15), coll=coll)
    U.rbox("ceiling", W, D, 0.1, (0, 0, H + 0.05), bevel=0, mat=M("ceiling", rough=0.8), coll=coll)
    for k in range(6): U.rbox(f"beam{k}", W, 0.16, 0.2, (0, -3.5 + k * 1.4, H - 0.1), bevel=0.01, mat=M("wood_dark", rough=0.6), coll=coll)
    for (name, loc, size) in (("wall_back", (0, back + 0.05, H / 2), (W, 0.1, H)), ("wall_left", (-W / 2, 0, H / 2), (0.1, D, H)),
                              ("wall_front", (0, -D / 2, H / 2), (W, 0.1, H))):
        U.rbox(name, *size, loc, bevel=0, mat=M("wall_paper", rough=0.85), coll=coll)
    # right wall = kitchen wall with pass-through window opening
    kx = 3.6; win = (0.2, 1.6, 1.05, 1.75)   # y0, y1, z0, z1
    for (nm, y0, y1, z0, z1) in (("kw_a", -D / 2, win[0], 0, H), ("kw_b", win[1], back + 0.1, 0, H), ("kw_c", win[0], win[1], 0, win[2]), ("kw_d", win[0], win[1], win[3], H)):
        U.rbox(nm, 0.12, y1 - y0, z1 - z0, (kx, (y0 + y1) / 2, (z0 + z1) / 2), bevel=0, mat=M("wall_paper", rough=0.85), coll=coll)
    U.rbox("pass_sill", 0.35, win[1] - win[0] + 0.1, 0.05, (kx - 0.08, (win[0] + win[1]) / 2, win[2]), bevel=0.01, mat=M("steel", rough=0.25, spec=0.8), coll=coll)
    U.rbox("pass_frame_top", 0.2, win[1] - win[0] + 0.12, 0.08, (kx - 0.05, (win[0] + win[1]) / 2, win[3]), bevel=0.01, mat=M("wood_dark"), coll=coll)
    # kitchen interior: bright, steamy, steel
    U.rbox("kitchen_back", 0.1, 3.0, 2.5, (kx + 1.6, 0.9, 1.25), bevel=0, mat=M("#e9e4da", rough=0.6), coll=coll)
    U.rbox("kitchen_floor", 1.7, 3.0, 0.05, (kx + 0.8, 0.9, 0.0), bevel=0, mat=M("steel", rough=0.5), coll=coll)
    U.rbox("kitchen_counter", 0.6, 2.4, 0.9, (kx + 1.2, 0.9, 0.45), bevel=0.01, mat=M("steel", rough=0.3, spec=0.8), coll=coll)
    for k in range(4): U.cyl(f"stack_bowl{k}", 0.08, 0.04, (kx + 1.3, 0.2 + k * 0.05, 0.92 + 0.04 * k), mat=M("white_ceramic", rough=0.2), coll=coll)
    kl = bpy.data.lights.new("kitchen_light", 'AREA'); kl.energy = 260; kl.size = 1.5; kl.color = U.hex_lin(PAL["kitchen_light"])[:3]
    ob = bpy.data.objects.new("kitchen_light", kl); ob.location = (kx + 1.0, 0.9, 2.4); coll.objects.link(ob)
    # wainscot (dark wood lower walls) + chair rail
    for (nm, loc, size) in (("wain_back", (0, back - 0.0, 0.55), (W, 0.06, 1.1)), ("wain_left", (-W / 2 + 0.05, 0, 0.55), (0.06, D, 1.1)),
                            ("rail_back", (0, back - 0.02, 1.12), (W, 0.09, 0.06)), ("rail_left", (-W / 2 + 0.07, 0, 1.12), (0.09, D, 0.06))):
        U.rbox(nm, *size, loc, bevel=0.01, mat=M("wood", rough=0.55), coll=coll)
    # hero booth A (against back wall) - the protagonist's study/work booth
    booth_bench(coll, 0.0, 1.85, 1, width=1.6, name="boothA_back")
    booth_bench(coll, 0.0, 0.25, -1, width=1.6, name="boothA_front")
    table(coll, 0.0, 1.05, w=1.3, d=0.85, name="tableA")
    # booth B (left) and C (right, near kitchen)
    booth_bench(coll, -2.6, 1.85, 1, width=1.6, name="boothB_back"); booth_bench(coll, -2.6, 0.25, -1, width=1.6, name="boothB_front"); table(coll, -2.6, 1.05, w=1.3, d=0.85, name="tableB")
    booth_bench(coll, 2.2, 1.85, 1, width=1.4, name="boothC_back"); table(coll, 2.2, 1.05, w=1.1, d=0.8, name="tableC")
    # front counter + register
    U.rbox("counter", 2.2, 0.6, 1.05, (2.4, -2.6, 0.525), bevel=0.02, mat=M("wood", rough=0.45), coll=coll)
    U.rbox("counter_top", 2.3, 0.7, 0.05, (2.4, -2.6, 1.07), bevel=0.01, mat=M("wood_light", rough=0.3, coat=0.3), coll=coll)
    U.rbox("register", 0.36, 0.32, 0.22, (2.9, -2.6, 1.2), bevel=0.03, mat=M("#2b2b2e", rough=0.4), coll=coll)
    # wall decor
    pennant(coll, 0.35, back - 0.02, 1.95, label=pennant_text)
    picture(coll, -0.95, back - 0.01, 1.85, 0.9, 0.55, name="painting_A")
    picture(coll, -2.6, back - 0.01, 1.85, 1.2, 0.6, inner="#7a6a50", name="painting_B")
    for k, x in enumerate((-1.75, 1.35, 3.0)): scroll(coll, x, back - 0.01, 1.8, name=f"scroll{k}")
    picture(coll, -W / 2 + 0.03, -1.0, 1.8, 1.0, 0.6, inner="#8a5a3a", name="painting_L", rot_z=R(90))
    # lanterns (red paper, gold caps + tassels) - practical lights
    for k, (x, y, z) in enumerate(((-0.6, 0.6, 2.35), (0.7, 1.4, 2.45), (-2.2, 0.8, 2.4), (-3.2, 1.6, 2.5), (2.0, 0.5, 2.4),
                                   (2.6, -1.6, 2.45), (-1.2, -1.4, 2.5), (0.6, -2.2, 2.4), (-3.0, -2.6, 2.5))):
        lantern(coll, x, y, z, r=0.2 if k % 3 else 0.24, name=f"lantern{k}", light=k < 6, energy=28)
    # entrance door (left/front)
    U.rbox("door", 0.1, 1.0, 2.2, (-W / 2 + 0.08, -2.8, 1.1), bevel=0.02, mat=M("wood_dark", rough=0.5), coll=coll)
    U.rbox("door_glass", 0.11, 0.6, 1.0, (-W / 2 + 0.08, -2.8, 1.5), bevel=0.01, mat=M("#20324a", rough=0.05, spec=1.0), coll=coll)
    # plant
    U.cyl("plant_pot", 0.18, 0.4, (-3.9, 2.0, 0.2), mat=M("white_ceramic", rough=0.3), coll=coll, r2=0.14)
    for k in range(9):
        U.sphere(f"plant_leaf{k}", 0.16, (-3.9 + 0.12 * math.cos(k * 2.4), 2.0 + 0.12 * math.sin(k * 2.4), 0.6 + 0.08 * (k % 3)), scale=(1, 1, 1.3), mat=M("plant", rough=0.5), coll=coll)
    layout = {
        "env_id": "restaurant", "version": "1.0.0-proposed", "pennant_text": pennant_text,
        "_doc": "Marks: position (x,y), heading in degrees (0 = facing -Y), seat_height for seated marks (top of cushion, m). back = how far the hips sit back from the mark.",
        "marks": {
            "boothA_back_center": {"pos": [0.0, 1.78], "heading": 0, "seat_height": 0.45, "back": 0.0},
            "boothA_back_left":   {"pos": [-0.42, 1.78], "heading": 0, "seat_height": 0.45, "back": 0.0},
            "boothA_back_right":  {"pos": [0.42, 1.78], "heading": 0, "seat_height": 0.45, "back": 0.0},
            "boothA_front_left":  {"pos": [-0.42, 0.32], "heading": 180, "seat_height": 0.45, "back": 0.0},
            "boothA_front_right": {"pos": [0.42, 0.32], "heading": 180, "seat_height": 0.45, "back": 0.0},
            "boothA_aisle_right": {"pos": [1.05, 0.95], "heading": 90, "_doc": "standing at the end of table A (server position)"},
            "boothA_aisle_left":  {"pos": [-1.05, 0.95], "heading": -90},
            "boothB_back_center": {"pos": [-2.6, 1.78], "heading": 0, "seat_height": 0.45, "back": 0.0},
            "boothC_back_center": {"pos": [2.2, 1.78], "heading": 0, "seat_height": 0.45, "back": 0.0},
            "kitchen_window":     {"pos": [4.05, 0.9], "heading": 90, "_doc": "behind the pass-through, facing into the dining room"},
            "counter_register":   {"pos": [2.9, -2.15], "heading": 0},
            "entrance":           {"pos": [-3.9, -2.8], "heading": -90},
            "floor_center":       {"pos": [0.0, -1.0], "heading": 0},
            "floor_aisle":        {"pos": [1.2, -0.6], "heading": 0}},
        "surfaces": {"tableA_top": [0.0, 1.05, 0.78], "tableB_top": [-2.6, 1.05, 0.78], "tableC_top": [2.2, 1.05, 0.78],
                     "counter_top": [2.4, -2.6, 1.095], "pass_sill": [3.52, 0.9, 1.08]},
        "lighting_target": [0.0, 1.4, 1.0],
        "camera_bounds": [[-4.3, 3.45], [-3.85, 2.2], [0.15, 3.05]]}
    return coll, layout


# ------------------------------------------------------------------ props
def build_props():
    """Each prop = its own collection, origin at its contact point (bottom centre / grip)."""
    made = {}
    def new(n):
        c = bpy.data.collections.new("PROP_" + n); bpy.context.scene.collection.children.link(c); made[n] = c; return c
    c = new("laptop")   # deliberately unbranded (QC flagged a fruit logo in clip 070050)
    U.rbox("laptop_base", 0.36, 0.25, 0.018, (0, 0, 0.009), bevel=0.006, mat=M("laptop", rough=0.3, spec=0.7), coll=c)
    lid = U.rbox("laptop_lid", 0.36, 0.012, 0.24, (0, 0.125, 0.13), bevel=0.006, mat=M("laptop", rough=0.3, spec=0.7), coll=c)
    lid.rotation_euler.x = R(-12)
    scr = U.rbox("laptop_screen", 0.33, 0.004, 0.21, (0, 0.117, 0.13), bevel=0.0, mat=M("screen", "emit", strength=3.0), coll=c)
    scr.rotation_euler.x = R(-12)
    c = new("tray_bao")
    U.cyl("tray", 0.21, 0.015, (0, 0, 0.0075), mat=M("steel", rough=0.2, spec=0.9), coll=c, seg=40)
    U.cyl("plate", 0.15, 0.012, (0, 0, 0.021), mat=M("white_ceramic", rough=0.2), coll=c, seg=36)
    for k, (x, y) in enumerate(((0, 0), (0.07, 0.04), (-0.07, 0.04), (0.0, -0.075), (0.07, -0.04), (-0.07, -0.04))):
        U.sphere(f"bao{k}", 0.045, (x, y, 0.045), scale=(1, 1, 0.75), mat=M("bao", rough=0.6), coll=c)
    c = new("plate_bao")
    U.cyl("pplate", 0.15, 0.012, (0, 0, 0.006), mat=M("white_ceramic", rough=0.2), coll=c, seg=36)
    for k, (x, y) in enumerate(((0, 0), (0.07, 0.04), (-0.07, 0.04), (0.0, -0.075))):
        U.sphere(f"pbao{k}", 0.045, (x, y, 0.035), scale=(1, 1, 0.75), mat=M("bao", rough=0.6), coll=c)
    c = new("teapot")
    U.sphere("pot_body", 0.09, (0, 0, 0.08), scale=(1, 1, 0.85), mat=M("white_ceramic", rough=0.15), coll=c)
    U.cyl("pot_lid", 0.045, 0.02, (0, 0, 0.16), mat=M("white_ceramic", rough=0.15), coll=c)
    s = U.cyl("pot_spout", 0.015, 0.1, (0.1, 0, 0.1), rot=(0, R(55), 0), mat=M("white_ceramic", rough=0.15), coll=c)
    U.torus("pot_handle", 0.045, 0.01, (-0.1, 0, 0.09), rot=(R(90), 0, 0), mat=M("white_ceramic", rough=0.15), coll=c)
    c = new("tea_cup")
    U.cyl("cup", 0.035, 0.06, (0, 0, 0.03), mat=M("white_ceramic", rough=0.15), coll=c, r2=0.04)
    U.cyl("cup_tea", 0.034, 0.003, (0, 0, 0.055), mat=M("tea", rough=0.05), coll=c)
    c = new("pitcher")
    U.cyl("pitcher_body", 0.075, 0.24, (0, 0, 0.12), mat=M("steel", rough=0.2, spec=0.9), coll=c, r2=0.065)
    U.torus("pitcher_handle", 0.06, 0.012, (-0.09, 0, 0.13), rot=(R(90), 0, 0), mat=M("steel", rough=0.2, spec=0.9), coll=c)
    c = new("menu")
    U.rbox("menu", 0.22, 0.008, 0.3, (0, 0, 0.15), bevel=0.003, mat=M("paper", rough=0.8), coll=c)
    c = new("envelope")
    U.rbox("envelope", 0.22, 0.004, 0.11, (0, 0, 0.055), bevel=0.002, mat=M("paper", rough=0.8), coll=c)
    c = new("backpack")
    U.rbox("bag", 0.3, 0.16, 0.4, (0, 0, 0.2), bevel=0.06, mat=M("navy", "fabric", rough=0.8), coll=c)
    c = new("book_stack")
    for k in range(3):
        U.rbox(f"book{k}", 0.22, 0.16, 0.035, (0.01 * k, 0, 0.018 + 0.036 * k), bevel=0.004, mat=M(["#7a2a2a", "#2a4a7a", "#3a6a3a"][k], rough=0.6), coll=c)
    return made

"""places_school.py: the HIGH SCHOOL of Episode 16: a hallway with lockers and the boys' bathroom.

    import places_school as PS
    S = PS.hallway()      x -5.4..5.4, floor z 0, looks along +y to the double doors at y 24 (S["doors"][0/1].rotation_euler.z, PS.swing(S, k) opens them away from the camera)
    S = PS.bathroom()     Leo stands behind the sink at S["marks"]["sink"]; the camera is the mirror
World: figures face -Y at rot 0, like in every other room. People are lit by SK.light(S, eye, at)."""
import zlib, math, os, random
import bpy
from PIL import Image, ImageDraw
from mathutils import Vector
import brick_engine as E, figure_sculpt as FS, set_kit as SK, props_kit as K, places_ep7 as P7
from brick_engine import empty
from figure_sculpt import pmat, block
rad = math.radians; TX = os.path.join(os.environ.get("BRICK_WORK", "/tmp"), "school_tex"); os.makedirs(TX, exist_ok=True)
HW, HH, YD, Y0 = 5.4, 7.6, 24., -13.      # half width, height, y of the double doors, near end
LOCK = "#B4482F"      # brick red, so that Leo's blue jacket stands out


def world(c, e):
    w = bpy.context.scene.world or bpy.data.worlds.new("w"); bpy.context.scene.world = w; w.use_nodes = True; b = w.node_tree.nodes.get("Background"); b.inputs[0].default_value = (*c, 1); b.inputs[1].default_value = e
def sign(name, text, w, h, bg, fg, at, rot=0, parent=None, glow=.35, sub=None, border=None):
    """flat sign, painted at 400 pixels per unit, readable from local -Y"""
    p = f"{TX}/{name}_{zlib.crc32(repr((text, sub, bg, fg, border, w, h)).encode()):08x}.png"      # one file per wording: two episodes built at once must not swap their signs
    W, H = int(w * 400), int(h * 400); im = Image.new("RGB", (W, H), bg); d = ImageDraw.Draw(im)
    if border: d.rectangle([H * .05, H * .05, W - H * .05, H * .95], outline=border, width=max(3, int(H * .035)))
    L = [text] + ([sub] if sub else [])
    for i, t in enumerate(L):
        s = int(H * (.62 if len(L) == 1 else (.50, .24)[i])); f = K.font("ariblk.ttf", s)
        while d.textlength(t, font=f) > W * .88: s = int(s * .94); f = K.font("ariblk.ttf", s)
        b = d.textbbox((0, 0), t, font=f); y = H * (.5 if len(L) == 1 else (.38, .78)[i]); d.text((W / 2 - (b[0] + b[2]) / 2, y - (b[1] + b[3]) / 2), t, font=f, fill=fg)
    im.save(f"{p}.{os.getpid()}.png"); os.replace(f"{p}.{os.getpid()}.png", p); g = empty(name, at, parent); g.rotation_euler.z = rad(rot); block(name + "_b", (w + .08, .06, h + .08), (0, .035, 0), pmat("sc_frame", "#6B4A33", .5, .1), g, .015)
    SK._mesh(name + "_f", [(-w / 2, 0, -h / 2), (w / 2, 0, -h / 2), (w / 2, 0, h / 2), (-w / 2, 0, h / 2)], [(0, 1, 2, 3)], K.pic(p, glow, .6), g, None, [(0, 0), (1, 0), (1, 1), (0, 1)]); return g
def lamps(g, L, e, col=(1, .95, .87)):
    """soft light from the ceiling lamps; nothing of the building throws a shadow, so the light on people may stand outside"""
    for i, (x, y, z) in enumerate(L): d = bpy.data.lights.new(f"sc_area{i}", "AREA"); d.energy = e; d.size = 3.; d.color = col; o = bpy.data.objects.new(f"sc_area{i}", d); o.location = (x, y, z); o.visible_camera = False; bpy.context.scene.collection.objects.link(o)
    for o in g.children_recursive: o.visible_shadow = False
def glowing(n, c, e): return P7.own_glow(n, c, e, c)


def locker_bank(name, y0, n, side, parent, w=1.12, h=5.9, seed=1):
    """n lockers along the wall at x = side * HW, their fronts look into the hall"""
    g = empty(name, (side * HW, y0, 0), parent); r = random.Random(seed); a, b = pmat("sc_lock", LOCK, .38, .25, mottle=.05), pmat("sc_lock2", "#A03E28", .38, .25, mottle=.05); dk = pmat("sc_dark", "#4A1F16", .7, 0); st = pmat("sc_steel", "#C9C2B4", .28, .3, metallic=.7); D = .78
    block(name + "_c", (D - .06, n * w, h + .24), (-side * (D / 2 - .03), n * w / 2, h / 2 + .12), dk, g, .02); block(name + "_t", (D + .08, n * w + .04, .16), (-side * D / 2, n * w / 2, h + .28), b, g, .04); block(name + "_k", (D - .02, n * w, .26), (-side * D / 2, n * w / 2, .13), dk, g, .01)
    for i in range(n):
        y = (i + .5) * w; x = -side * (D + .02); block(name + "_d", (.09, w - .07, h - .12), (x, y, h / 2 + .24), (a, b)[i % 2], g, .035)
        for k in range(4): block(name + "_v", (.03, w * .52, .055), (x - side * .045, y, h - .30 - .15 * k), dk, g, .01)
        block(name + "_h", (.09, .13, .42), (x - side * .07, y + w * .30, h * .50), st, g, .03); block(name + "_n", (.02, .34, .16), (x - side * .05, y, h - 1.02), st, g, .01)
        if r.random() < .45: c = r.choice(("#F2C94C", "#F6F1E4", "#5FA7B8", "#7FB26A")); block(name + "_s", (.015, .30, .30), (x - side * .055, y + r.uniform(-.15, .15), h * r.uniform(.60, .72)), pmat("sc_note" + c, c, .7, 0), g, .004).rotation_euler.x = rad(r.uniform(-12, 12))
    return g
def wood_door(name, parent, w=2.7, h=5.7, glass=True):
    """hinge at the empty, the leaf runs along +x, front looks to -y"""
    g = empty(name, (0, 0, 0), parent); wd = pmat("sc_door", "#A8683A", .5, .12, mottle=.10); d2 = pmat("sc_door2", "#8A5230", .5, .12); st = pmat("sc_steel", "#C9C2B4", .28, .3, metallic=.7); block(name + "_l", (w, .16, h), (w / 2, 0, h / 2), wd, g, .04)
    if glass:
        for s in (-1, 1): block(name + "_gf", (.92, .03, 2.1), (w * .60, s * .085, h * .66), d2, g, .02); block(name + "_g", (.72, .03, 1.9), (w * .60, s * .10, h * .66), glowing("sc_glass", "#FFE2AE", .55), g, .01)
    for s in (-1, 1): block(name + "_p", (w * .74, .03, 1.2), (w / 2, s * .085, 1.1), d2, g, .03); E.sphere(name + "_kn", .12, (w - .28, s * .20, h * .46), st, g, seg=16)
    return g


WARM, COOL = ("#E9D3A6", "#C98F5A", "#7A4A2E", "#EBDDBE"), ("#C6D2DE", "#7F93A8", "#4C5E72", "#DCE4EB")      # wall, lower wall, trim, light floor tile. COOL: school is blue-grey, the restaurant stays warm (user, 2026-12-26)
def shell(parent, hw, y0, y1, h, floor2="#D8C6A2", pal=WARM):
    wall = pmat("sc_wall", pal[0], .8, 0, mottle=.05); low = pmat("sc_low", pal[1], .7, .05, mottle=.05); tr = pmat("sc_trim", pal[2], .5, .1); L = y1 - y0; ym = (y0 + y1) / 2; O = []
    f1, f2 = pmat("sc_f1", pal[3], .22, .35, mottle=.05), pmat("sc_f2", floor2, .22, .35, mottle=.05); T = 1.35; nx, ny = int(math.ceil(2 * hw / T)), int(math.ceil(L / T))
    for k, m in ((0, f1), (1, f2)):
        vs, F = [], []
        for i in range(nx):
            for j in range(ny):
                if (i + j) % 2 != k: continue
                a, b = -hw + i * T, y0 + j * T; n = len(vs); vs += [(a, b, 0), (min(hw, a + T), b, 0), (min(hw, a + T), min(y1, b + T), 0), (a, min(y1, b + T), 0)]; F.append((n, n + 1, n + 2, n + 3))
        O.append(SK._mesh(f"sc_floor{k}", vs, F, m, parent))
    for s in (-1, 1): O += [block("sc_wall", (.2, L, h), (s * (hw + .1), ym, h / 2), wall, parent, 0), block("sc_low", (.06, L, 2.9), (s * (hw - .02), ym, 1.45), low, parent, 0), block("sc_rail", (.12, L, .16), (s * (hw - .05), ym, 2.95), tr, parent, .02), block("sc_base", (.14, L, .34), (s * (hw - .06), ym, .17), tr, parent, .02)]
    O.append(block("sc_ceil", (2 * hw, L, .1), (0, ym, h + .05), pmat("sc_ceil", "#F0E3C6", .9, 0), parent, 0)); g = pmat("sc_grid", "#CDB88F", .8, 0)
    for j in range(int(L / 2.4) + 1): O.append(block("sc_gr", (2 * hw, .07, .03), (0, y0 + j * 2.4, h - .01), g, parent, 0))
    for x in (-hw / 2, 0, hw / 2): O.append(block("sc_gr", (.07, L, .03), (x, ym, h - .01), g, parent, 0))
    return O
def hallway(room="ROOM 104", cool=False):      # cool: blue-grey school light, from Episode 15 on
    g = empty("school", (0, 0, 0)); world((.72, .80, .92) if cool else (.86, .80, .70), .85); S = dict(mood="day", obj=g, marks={}, doors=[], shell=shell(g, HW, Y0, YD, HH, *(("#9FB0C0", COOL) if cool else ())))
    for y in (-9, -3.5, 2, 7.5, 13, 18.5): block("sc_lf", (2.5, 1.35, .10), (0, y, HH - .05), pmat("sc_lfr", "#B9C6D2" if cool else "#CDB88F", .5, .1), g, .03); block("sc_lamp", (2.25, 1.12, .06), (0, y, HH - .11), glowing("sc_lamp", "#E4F0FF" if cool else "#FFF0CC", 1.7), g, .02)
    # left: lockers, the boys' bathroom at y 8..10.7, lockers. right: lockers, the classroom door at y 2..4.7, lockers
    locker_bank("lkA", -12.4, 17, -1, g, seed=1); locker_bank("lkB", 11.6, 10, -1, g, seed=2); locker_bank("lkC", -12.4, 12, 1, g, seed=3); locker_bank("lkD", 5.6, 16, 1, g, seed=4); tr = pmat("sc_trim", "#7A4A2E", .5, .1); hole = pmat("sc_hole", "#5A3A28", .9, 0)
    for nm, s, y, txt, bg in (("dr_boys", -1, 8.0, "BOYS", "#2F6FB5"), ("dr_room", 1, 2.0, room, "#2F6B4B")):
        x = s * HW; block(nm + "_h", (.1, 2.7, 5.7), (x - s * .03, y + 1.35, 2.85), hole, g, 0); [block(nm + "_f", (.34, .22, 5.95), (x - s * .05, yy, 2.97), tr, g, .03) for yy in (y - .11, y + 2.81)]; block(nm + "_f", (.34, 3.14, .24), (x - s * .05, y + 1.35, 5.86), tr, g, .03)
        d = wood_door(nm, g, glass=s > 0); d.location = (x - s * .16, y if s > 0 else y + 2.7, 0); d.rotation_euler.z = rad(90 if s > 0 else -90); S["doors_" + nm[3:]] = d
        q = sign(nm + "_s", txt, 1.9, .62, bg, "#FFFFFF", (x - s * .62, y + 1.35, 6.42), 0, g, .5); block(nm + "_a", (.62, .08, .08), (x - s * .3, y + 1.38, 6.78), tr, g, .01); q.location.x = x - s * 1.25
    # far end: double doors with bright windows, EXIT, banner
    block("sc_end", (2 * HW, .2, HH), (0, YD + .15, HH / 2), pmat("sc_wall", "#E9D3A6", .8, 0, mottle=.05), g, 0); block("sc_day", (5.6, .05, 5.7), (0, YD + .02, 2.85), glowing("sc_day", "#FFE9B8", 1.5), g, 0); [block("sc_df", (.26, .36, 6.0), (x, YD - .06, 3.0), tr, g, .03) for x in (-2.93, 2.93)]; block("sc_df", (6.12, .36, .26), (0, YD - .06, 5.86), tr, g, .03)
    for s in (-1, 1): d = wood_door(f"dbl{s}", g, 2.76); d.location = (s * 2.78, YD - .14, 0); d.rotation_euler.z = 0 if s < 0 else rad(180); S["doors"].append(d)
    sign("sc_exit", "EXIT", 1.15, .48, "#B3161C", "#FFFFFF", (0, YD - .22, 6.36), 0, g, .8); sign("sc_ban", "GO TIGERS", 3.6, .85, "#26315A", "#F2C94C", (0, 12.0, 6.85), 0, g, .45, border="#F2C94C")
    for y in (12.0,): [block("sc_bw", (.03, .03, .4), (x, y + .03, 7.4), tr, g, 0) for x in (-1.5, 1.5)]
    for i, (x, y, t, s2, bg, fg) in enumerate(((-1, 8.0, "PROM", "MAY 14", "#7A3F9A", "#FFFFFF"), (1, 2.0, "SAT PREP", "ROOM 104", "#F2C94C", "#26315A"))): p = sign(f"sc_po{i}", t, 1.3, 1.0, bg, fg, (x * (HW - .06), y - 1.0 if x > 0 else y + 3.35, 4.6), 90 if x < 0 else -90, g, .3, s2); 
    lamps(g, [(0, y, HH - .3) for y in (-3.5, 4., 11., 18.5)], 330, (.88, .94, 1.) if cool else (1, .95, .87)); S["marks"].update(mid=dict(pos=(0, 0, 0), rot=0, seated=False), locker=dict(pos=(-3.55, .5, 0), rot=0, seated=False), teacher=dict(pos=(2.6, 1.6, 0), rot=-30, seated=False)); return S
def swing(S, k):
    """double doors: 0 closed .. 1 thrown open into the hall"""
    a, b = S["doors"]; a.rotation_euler.z = rad(-104 * k); b.rotation_euler.z = rad(180 + 104 * k)
def bathroom():
    g = empty("bath", (0, 0, 0)); world((.86, .80, .70), .80); S = dict(mood="day", obj=g, marks={}); X, Y, H = 5.0, 6.2, 7.6; S["shell"] = shell(g, X, -5.5, Y, H, "#B9CBBE"); t1, gr = pmat("sc_tile", "#CFE0D2", .2, .4, mottle=.05), pmat("sc_grout", "#8FA79A", .8, 0)
    block("sc_bw", (2 * X, .2, H), (0, Y + .1, H / 2), pmat("sc_wall", "#E9D3A6", .8, 0, mottle=.05), g, 0); block("sc_gt", (2 * X, .05, 4.4), (0, Y - .02, 2.2), gr, g, 0)
    for i in range(12):
        for j in range(5): block("sc_tl", (.80, .05, .82), (-X + .42 + i * .84, Y - .05, .45 + j * .87), t1, g, .02)
    st = pmat("sc_stall", "#C9772B", .45, .15, mottle=.04); sl = pmat("sc_steel", "#C9C2B4", .28, .3, metallic=.7)
    for i, x in enumerate((-3.6, -1.2, 1.2, 3.6)): block("sc_sd", (2.0, .12, 4.5), (x, 3.2, 2.95), st, g, .04); block("sc_sk", (.10, .10, .34), (x + .78, 3.08, 3.0), sl, g, .03)
    for x in (-4.8, -2.4, 0, 2.4, 4.8): block("sc_sp", (.34, .22, 5.6), (x, 3.22, 2.8), pmat("sc_stall2", "#A85F20", .45, .15), g, .03)
    block("sc_srail", (2 * X, .16, .22), (0, 3.22, 5.5), sl, g, .03); [(block("sc_lf", (2.5, 1.35, .10), (x, .4, H - .05), pmat("sc_lfr", "#CDB88F", .5, .1), g, .03), block("sc_lamp", (2.25, 1.12, .06), (x, .4, H - .11), glowing("sc_lamp", "#FFF0CC", 1.7), g, .02)) for x in (-2.2, 2.2)]
    wh = pmat("sc_china", "#F6F3EA", .18, .5); block("sc_cnt", (6.4, 1.5, .24), (0, -1.55, 2.02), pmat("sc_ctop", "#7A4A2E", .4, .2), g, .05); block("sc_cnf", (6.4, .12, .6), (0, -.86, 1.7), pmat("sc_ctop", "#7A4A2E", .4, .2), g, .03)
    for x in (-1.5, 1.5): block("sc_sink", (1.5, .95, .16), (x, -1.55, 2.20), wh, g, .07); block("sc_basin", (1.15, .62, .04), (x, -1.55, 2.285), pmat("sc_bas", "#D5D2C6", .2, .4), g, .02); block("sc_tap", (.12, .12, .46), (x, -2.05, 2.48), sl, g, .04); block("sc_tap", (.12, .46, .12), (x, -1.85, 2.68), sl, g, .04)
    lamps(g, [(0, 1, H - .3)], 260); S["marks"]["sink"] = dict(pos=(0, .1, 0), rot=0, seated=False); return S


# ---------------------------------------------------------------- the classroom, made for What Page Are We On? and Question One (Episodes 17 and 18)
DESK_TOP = 1.84; DESK_Y = -1.18      # height of a desk; middle of the desk in front of the person who sits at it
def desk(name, x, y, parent=None, rot=0, w=2.0, d=1.25, chair=True):
    """school desk with a chair for somebody who sits at (x, y): mark dict(pos=(x, y, 0), rot, seated=True, seat=1.31, table=1.84)"""
    g = empty(name, (x, y, 0), parent); g.rotation_euler.z = rad(rot); wd = pmat("sc_desk", "#C58A4E", .35, .25, mottle=.08); st = pmat("sc_steel", "#C9C2B4", .28, .3, metallic=.7); sh = pmat("sc_seat", "#2F6FB5", .45, .2)
    block(name + "_top", (w, d, .12), (0, DESK_Y, DESK_TOP - .06), wd, g, .05); block(name + "_box", (w - .3, d - .25, .22), (0, DESK_Y, DESK_TOP - .25), pmat("sc_desk2", "#8F6136", .5, .1), g, .03)
    for sx in (-1, 1): [block(name + "_l", (.09, .09, 1.6), (sx * (w / 2 - .16), DESK_Y + sy * (d / 2 - .14), .80), st, g, .02) for sy in (-1, 1)]
    if not chair: return g
    block(name + "_seat", (1.25, 1.1, .12), (0, .06, 1.24), sh, g, .05); block(name + "_back", (1.25, .12, .95), (0, .68, 2.05), sh, g, .05); [block(name + "_cl", (.08, .08, 1.95), (sx * .50, .68, .98), st, g, .02) for sx in (-1, 1)]; [block(name + "_cf", (.08, .08, 1.2), (sx * .50, -.40, .60), st, g, .02) for sx in (-1, 1)]; return g
def mark(x, y, rot=0): return dict(pos=(x, y, 0), rot=rot, seated=True, seat=1.31, table=DESK_TOP)
def classroom(front=False, subject="AP ENGLISH", room="ROOM 104"):
    """x -6.2..6.2, looks along +y. front=False: the back of the room behind the students, posters and the door (S["doors_room"], hinge right, opens away with rotation_euler.z 0 .. rad(100)) at x 2.0..4.7.
    front=True: the front wall behind the teacher, a whiteboard 8.2 x 3.5 with its middle at S["board"]. Nobody sits here yet: desk() and mark()"""
    g = empty("class", (0, 0, 0)); world((.72, .80, .92), .50); X, Y, H = 6.2, 6.4, 7.6; S = dict(mood="day", obj=g, marks={}, shell=shell(g, X, -12., Y, H, "#9FB0C0", COOL)); tr = pmat("sc_trim", "#4C5E72", .5, .1)
    block("sc_cw", (2 * X, .2, H), (0, Y + .1, H / 2), pmat("sc_wall", "#C6D2DE", .8, 0, mottle=.05), g, 0); block("sc_cl", (2 * X, .06, 2.9), (0, Y - .02, 1.45), pmat("sc_low", "#7F93A8", .7, .05, mottle=.05), g, 0); block("sc_cr", (2 * X, .12, .16), (0, Y - .05, 2.95), tr, g, .02)
    for y in (-7, -1.8, 3.2):
        for x in (-2.9, 2.9): block("sc_lf", (2.5, 1.35, .10), (x, y, H - .05), pmat("sc_lfr", "#B9C6D2", .5, .1), g, .03); block("sc_lamp", (2.25, 1.12, .06), (x, y, H - .11), glowing("sc_lamp", "#E4F0FF", 1.5), g, .02)
    for y in (-4.6, -.6, 3.4):      # windows, left
        block("sc_wi", (.05, 2.7, 2.9), (-X + .03, y, 4.9), glowing("sc_day", "#CFE4FF", 1.1), g, 0); [block("sc_wf", (.16, .14, 3.1), (-X + .08, y + q, 4.9), tr, g, .02) for q in (-1.4, 0, 1.4)]; [block("sc_wf", (.16, 2.94, .14), (-X + .08, y, z), tr, g, .02) for z in (3.4, 6.4)]
    if front:
        S["board"] = (0, Y - .16, 4.75); block("sc_bf", (8.5, .10, 3.8), (0, Y - .06, 4.75), pmat("sc_steel", "#C9C2B4", .28, .3, metallic=.7), g, .04); block("sc_bb", (8.2, .04, 3.5), (0, Y - .13, 4.75), pmat("sc_white", "#F7F6F0", .25, .3), g, .01); block("sc_bt", (8.2, .28, .10), (0, Y - .22, 2.92), pmat("sc_steel", "#C9C2B4", .28, .3, metallic=.7), g, .02)
        [block("sc_mk", (.42, .08, .08), (x, Y - .28, 3.01), pmat("sc_mk" + c, c, .4, .2), g, .03) for x, c in ((-2.6, "#C01019"), (-2.0, "#2F6FB5"), (-1.4, "#12843F"))]
    else:
        d = wood_door("dr_class", g); d.location = (4.7, Y - .16, 0); d.rotation_euler.z = rad(180); d["prop"] = "door"; S["doors_room"] = d; hole = pmat("sc_hole", "#5A3A28", .9, 0); block("sc_dh", (2.7, .06, 5.7), (3.35, Y - .04, 2.85), glowing("sc_hall", "#DCE9FA", .9), g, 0)
        [block("sc_dfr", (.22, .34, 5.95), (x, Y - .05, 2.97), tr, g, .03) for x in (1.89, 4.81)]; block("sc_dfr", (3.14, .34, .24), (3.35, Y - .05, 5.86), tr, g, .03); sign("sc_rm", room, 1.9, .58, "#2F6B4B", "#FFFFFF", (3.35, Y - .14, 6.42), 0, g, .5)
        block("sc_cork", (4.7, .10, 2.3), (-1.6, Y - .06, 4.85), pmat("sc_corkf", "#4C5E72", .5, .1), g, .04); block("sc_corki", (4.45, .04, 2.05), (-1.6, Y - .13, 4.85), pmat("sc_corkm", "#8FA3B5", .9, 0, mottle=.15), g, .01); sign("sc_sub", subject, 3.0, .62, "#26315A", "#F2C94C", (-1.6, Y - .20, 5.45), 0, g, .4)
        r = random.Random(5)
        for i in range(7): c = ("#F6F1E4", "#F2C94C", "#7FB26A", "#5FA7B8", "#E2712B")[i % 5]; block("sc_pin", (.44, .02, .56), (-3.4 + i * .60, Y - .17, 4.55 + r.uniform(-.10, .10)), pmat("sc_note" + c, c, .7, 0), g, .004).rotation_euler.y = rad(r.uniform(-9, 9))
    lamps(g, [(0, y, H - .3) for y in (-7., -1., 4.)], 150, (.88, .94, 1.)); return S

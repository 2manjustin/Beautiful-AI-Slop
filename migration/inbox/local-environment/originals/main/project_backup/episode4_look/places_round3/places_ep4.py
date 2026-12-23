"""places_ep4.py - the PLACES of Episode 4, built on to the approved restaurant (set_kit). Nothing in kit, E2 or S5 is changed.
Import it after set_kit (as set_kit), room, figure_sculpt, brick_engine are on sys.path.

    import set_kit as SK, places_ep4 as PL
    PL.night_windows()                      # before SK.restaurant(): the painted street behind the windows is the night one
    S = SK.restaurant(mood="evening", focus="booth4_leo")
    B = PL.booth_two(S)                     # wall booth e2, seen from Booth Four. B["marks"]: parent_a, parent_b, highchair, leo_scoop; B["cam"], B["whip_from"]
    D = PL.front_door(S)                    # bell over the door. PL.door_open(S, 0..85); PL.bell_ring(D, degrees)
    X = PL.outside(S)                       # real front, sidewalk and street behind the real door (clip 6 can walk straight into clip 7). X["marks"], X["cams"]
    PL.night_light(S, cam, head)            # light on people out there (instead of SK.light) + blue night
    W = PL.waves(src, dst); PL.waves_at(W, t)           # red sound rings, t in seconds
    C = PL.crack_cup(loc=..); PL.crack_at(C, crack=0..1, split=0..1)
    P = PL.police(S); PL.police_at(P, t)                # toy patrol car + red and blue light through the windows
    K = PL.sky(); G = PL.space(); T = PL.trail(points); PL.trail_at(T, 0..1); PL.ting(loc, size, glint=0..1)
The *_at functions only set a state, so they can be keyed or called for every frame. World units as in set_kit; the street is -y of the south wall."""
import math, os, random
import bpy
from mathutils import Vector, Matrix
import brick_engine as E, figure_sculpt as FS, room as R, props_a as PA, set_kit as SK
from brick_engine import empty, hexc, _link
from figure_sculpt import pmat, block, plate, _finish
rad = math.radians; HERE = os.path.dirname(os.path.abspath(__file__)); TX = os.path.join(HERE, "tex"); os.makedirs(TX, exist_ok=True)
V = lambda *a: Vector(a)
Y0 = -13.0; FY = -13.42          # inside face of the south wall, outside face of the front


# ---------------------------------------------------------------- materials
def glow(name, col, e, alpha=1.0, base=None):
    """glowing plastic; never sampled as a lamp"""
    if name in FS._M: return FS._M[name]
    m = pmat(name, base or col, .4, .1); b = m.node_tree.nodes["Principled BSDF"]; b.inputs["Emission Color"].default_value = hexc(col) + (1,); b.inputs["Emission Strength"].default_value = e; b.inputs["Alpha"].default_value = alpha; m.cycles.emission_sampling = "NONE"; return m


def emis(name, build):
    """pure light material: build(N, L) returns (colour socket or rgb, strength socket or float, alpha socket or float)"""
    if name in FS._M: return FS._M[name]
    m = bpy.data.materials.new(name); m.use_nodes = True; N, L = m.node_tree.nodes, m.node_tree.links; N.remove(N["Principled BSDF"]); em, tr, mx = N.new("ShaderNodeEmission"), N.new("ShaderNodeBsdfTransparent"), N.new("ShaderNodeMixShader"); c, s, a = build(m.node_tree)
    for v, q in ((c, em.inputs[0]), (s, em.inputs[1]), (a, mx.inputs[0])):
        if isinstance(v, (int, float)): q.default_value = v
        elif isinstance(v, tuple): q.default_value = (*v[:3], 1)
        else: L.new(v, q)
    L.new(tr.outputs[0], mx.inputs[1]); L.new(em.outputs[0], mx.inputs[2]); L.new(mx.outputs[0], N["Material Output"].inputs[0]); m.cycles.emission_sampling = "NONE"; FS._M[name] = m; return m


def ramp(nt, fac, stops, mode="EASE"):
    r = nt.nodes.new("ShaderNodeValToRGB"); r.color_ramp.interpolation = mode; e = r.color_ramp.elements
    while len(e) < len(stops): e.new(.5)
    for q, (p, c) in zip(e, stops): q.position = p; q.color = (*(hexc(c) if isinstance(c, str) else (c,) * 3), 1)
    nt.links.new(fac, r.inputs[0]); return r.outputs[0]


def sign_mat(name, text, w=1500, h=330, bg=(86, 20, 14), fg=(246, 204, 112), e=.55, f="georgiab.ttf", border=True):
    from PIL import Image, ImageDraw, ImageFont
    import hashlib
    p = os.path.join(TX, f"{name}_{hashlib.md5(repr((text, w, h, bg, fg)).encode()).hexdigest()[:8]}.png")
    if not os.path.exists(p):
        im = Image.new("RGB", (w, h), bg); d = ImageDraw.Draw(im); s = h
        while True:
            F = ImageFont.truetype("C:/Windows/Fonts/" + f, s); b = d.textbbox((0, 0), text, font=F)
            if b[2] - b[0] < w * .86 and b[3] - b[1] < h * .56: break
            s -= 4
        if border: d.rounded_rectangle([h * .07, h * .07, w - h * .07, h - h * .07], h * .1, outline=fg, width=max(3, h // 40))
        d.text(((w - b[2] - b[0]) / 2, (h - b[3] - b[1]) / 2), text, font=F, fill=fg); im.save(p)
    return FS.imgmat("pp_" + name, p, .5, False, .1, e)


def balls(name, B, mat, parent, loc=(0, 0, 0), voxel=.05, smooth=4): return FS.blob(name, [(*p, r, r, r) for p, r in B], mat, parent, loc, voxel, smooth)


def quad(name, w, h, loc, mat, parent=None, rot=0):
    o = SK._mesh(name, [(-w / 2, 0, -h / 2), (w / 2, 0, -h / 2), (w / 2, 0, h / 2), (-w / 2, 0, h / 2)], [(0, 1, 2, 3)], mat, parent, None, [(0, 0), (1, 0), (1, 1), (0, 1)]); o.location = loc; o.rotation_euler = (0, 0, rad(rot)); return o


def lamp(name, kind, loc, e, col, size=.4, at=None, cone=60, parent=None):
    l = bpy.data.lights.new(name, kind); l.energy = e; l.color = col; o = bpy.data.objects.new(name, l); o.location = loc
    if kind == "AREA": l.size = size
    else: l.shadow_soft_size = size
    if kind == "SPOT": l.spot_size = rad(cone); l.spot_blend = .7
    if at is not None: o.rotation_euler = (Vector(at) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    _link(o, parent); o.visible_camera = o.visible_glossy = False; return o


def mk(S, name, x, y, rot, z=0.0, **k): S["marks"][name] = dict(pos=(x, y, z), rot=(rot + 180) % 360 - 180, seated=z > 0, **k); return S["marks"][name]


# ---------------------------------------------------------------- Booth Two
# factors on the room's own rig (set_kit.MOOD[mood]["rig"]) so that skin stays under the reviewer's .79:  SK.light(S, eye, head, **PL.rig(S, "booth_two"))
RIG = dict(booth_two=(.50, .55, .8), door=(.56, .68, .36), booth_four=(.90, .92, 1.0), walk=(.68, .72, .9), room=(.57, .80, .9))
def rig(S, place): k, f, r, *_ = SK.MOOD[S["mood"]]["rig"]; a, b, c = RIG[place]; return dict(key=k * a, fill=f * b, rim=r * c)


def door_light(S, cam, head):
    """Leo in the open door, seen from inside: neutral night light on his skin and no lantern glow straight on to his hair. Take it instead of SK.light"""
    for o in bpy.data.objects:
        if o.name.startswith("spill_door"): o.data.energy = 6; o.data.color = (1, .86, .72)
    return SK.light(S, cam, head, tint=(.80, .98, 1.30), **rig(S, "door"))


def night_windows(): SK.STREET = {**SK.STREET, "evening": "night"}


def booth_two(S, cups=True):
    """wall booth e2 under the east window: what the whip-pan from Booth Four lands on. The parents sit opposite each other, the high chair stands at the table's open end and is turned to the room"""
    t = S["tables"]["e2"]; x, y, _ = t["pos"]; z = t["z"]; M = {}
    if t.get("laid"):      # pot and sauces give way to a parents' table
        for o in [t["laid"], *t["laid"].children_recursive]: o.hide_render = True
    M["parent_a"] = mk(S, "ep4_parent_a", 11.75, y + 1.50, -48, SK.SEAT, seat=SK.SEAT, table=z); M["parent_b"] = mk(S, "ep4_parent_b", 11.75, y - 1.50, 228, SK.SEAT, seat=SK.SEAT, table=z)
    M["highchair"] = mk(S, "ep4_highchair", 9.35, y, -90); M["leo_scoop"] = mk(S, "ep4_leo_scoop", 7.55, y - .15, 90); g = empty("booth2")
    P = {}
    if cups:
        for i, (cx, cy) in enumerate(((12.55, y + .42), (12.45, y - .42))): c = P[f"cup{i}"] = PA.cup(f"b2_cup{i}", g, .62); c.location = (cx, cy, z + .002)
        pl = P["plate"] = empty("b2_plate", (12.95, y + .02, z + .002), g); PA.lathe("b2_pl", [(0, 0), (.30, 0), (.50, .07), (.52, .085), (.49, .09), (.29, .03), (0, .03)], PA.china(), pl)
        for i in range(3): b = PA.bao(f"b2_bao{i}", pl, .40, i * 2.1); b.location = (.19 * math.cos(i * 2.1), .19 * math.sin(i * 2.1), .035)
        n = empty("b2_nap", (10.75, y + .02, z + .002), g); block("b2_napk", (.34, .30, .012), (0, 0, .008), pmat("b2_napkin", "#D8D0C2", .85, 0), n, .004, rot=(0, 0, .35)); P["napkin"] = n
    # the booth's number, small brass plate on the bench end that faces the room
    br = pmat("b2_brass", "#B98A3E", .32, .2, metallic=.7); m = sign_mat("b2", "2", 300, 300, (60, 24, 14), (244, 206, 120), .35)
    for q in (-1, 1): block("b2_no", (.05, .46, .46), (10.03, y + q * 2.46, 2.0), br, g, .04); o = quad("b2_no_img", .38, .38, (10.0, y + q * 2.46, 2.0), m, g, -90)
    S["hide"].append(g); return dict(marks=M, props=P, obj=g, focus=(9.6, y, 3.0), cam=dict(eye=(2.4, y - .25, 5.15), at=(11.0, y + .02, 3.0), lens=37), whip_from=dict(eye=(1.75, y - .75, 4.55), at=(.4, 2.6, 3.9), lens=37), over_leo=dict(eye=(-1.55, 3.0, 4.75), at=(10.5, y, 2.75), lens=40))


# ---------------------------------------------------------------- the front door, inside
def front_door(S):
    """a brass bell over the real street door, a mat, marks. The door leaf is S["doors"]["street"]"""
    g = empty("doorbell", (-6.70, Y0 + .10, 5.42)); br = pmat("b2_brass", "#B98A3E", .32, .2, metallic=.7); PA.tube("bell_arm", [(0, 0, .05), (0, .18, .16), (0, .38, .15), (0, .46, .04)], [.018] * 4, br, g, 24, 10); s = empty("bell_swing", (0, .46, .04), g)
    PA.lathe("bell", [(0, -.02), (.05, -.03), (.09, -.10), (.105, -.20), (.15, -.28), (.155, -.30), (.13, -.30), (.09, -.20), (0, -.08)], br, s); E.sphere("bell_cl", .032, (0, 0, -.31), pmat("steel_dark", "#4A4744", .35, .2, metallic=.7), s)
    m = block("doormat", (2.3, 1.25, .035), (-6.7, Y0 + .95, .02), pmat("doormat", "#4A2A20", .95, 0, bump=.5, bscale=40), None, .01); mk(S, "ep4_door_kick", -6.75, -11.35, 0 + 0); S["marks"]["ep4_door_kick"]["rot"] = 0
    return dict(bell=g, swing=s, mat=m, cam=dict(eye=(-6.05, -4.1, 4.0), at=(-6.65, -13.0, 3.05), lens=36), hinge=S["doors"]["street"])


def door_open(S, deg): S["doors"]["street"].rotation_euler.z = rad(min(112, deg))
def bell_ring(D, deg): D["swing"].rotation_euler = (0, rad(deg), 0)


# ---------------------------------------------------------------- the front, outside
def holed(name, x0, x1, z0, z1, holes, y, mat, parent):
    U = sorted({x0, x1, *[h[i] for h in holes for i in (0, 1)]}); Z = sorted({z0, z1, *[h[i] for h in holes for i in (2, 3)]}); n = len(U); F = []
    for j in range(len(Z) - 1):
        for i in range(n - 1):
            if not any(h[0] < (U[i] + U[i + 1]) / 2 < h[1] and h[2] < (Z[j] + Z[j + 1]) / 2 < h[3] for h in holes): F.append((j * n + i, j * n + i + 1, (j + 1) * n + i + 1, (j + 1) * n + i))
    return SK._mesh(name, [(u, y, z) for z in Z for u in U], F, mat, parent)


def brick(name="front_brick", a="#8A4330", b="#743626", line="#4C2A22"): return R.grid_mat(name, a, b, (.66, .27), .022, line, "brick", .75, .03, (0, 2))


def lit_window(name, x, z, w, h, y, parent, on=True, seed=0, frame="#2C1A14"):
    """an upstairs or neighbour's window: warm room glow behind a curtain, or dark"""
    r = random.Random(seed); fr = pmat("win_" + frame, frame, .5, .1); quad(f"{name}_g", w, h, (x, y - .02, z), glow("win_on%d" % (seed % 3), ("#E9A552", "#F0B970", "#D98C46")[seed % 3], .62) if on else pmat("win_off", "#1B2338", .12, .3), parent)
    if on:
        cu = glow("win_curt", "#B4552E", .30)
        for q in (-1, 1): k = w * r.uniform(.14, .24); block(f"{name}_c", (k, .03, h), (x + q * (w - k) / 2, y - .045, z), cu, parent, .01)
    for q in (-1, 1): block(f"{name}_f", (.12, .16, h + .2), (x + q * w / 2, y - .06, z), fr, parent, .02); block(f"{name}_h", (w + .24, .16, .12), (x, y - .06, z + q * h / 2), fr, parent, .02)
    block(f"{name}_m", (.07, .10, h), (x, y - .07, z), fr, parent, .01); block(f"{name}_s", (w + .40, .34, .13), (x, y - .15, z - h / 2 - .10), pmat("win_sill", "#8D7A6A", .7, .05), parent, .02)


def awning(name, x0, x1, z, y, parent, out=1.9, drop=.85, stripes=("#A5231B", "#E5D7BE")):
    """toy canvas awning: round ribs, scalloped edge"""
    n = max(4, round((x1 - x0) / .46)); w = (x1 - x0) / n; L = math.hypot(out, drop); a = math.atan2(drop, out); g = empty(name, (0, y, z), parent)
    for i in range(n):
        m = pmat("awn_" + stripes[i % 2], stripes[i % 2], .55, .12, spec=.3); x = x0 + w * (i + .5); E.cyl(f"{name}_r{i}", w * .54, L, (x, -out / 2, -drop / 2), m, g, rot=(rad(90) + a, 0, 0), seg=20, scale=(1, .34, 1), bevel=.0); block(f"{name}_v{i}", (w * .97, .07, .42), (x, -out - .01, -drop - .17), m, g, .03); E.cyl(f"{name}_s{i}", w * .485, .07, (x, -out - .01, -drop - .37), m, g, rot=(rad(90), 0, 0), seg=24, bevel=.02)
    return g


def lantern_out(name, loc, r, light=60):
    g = R.lantern(name, loc, r, glow=1.0, light=light); [setattr(o, "visible_shadow", False) for o in g.children_recursive if o.type != "LIGHT"]
    for o in g.children:
        if o.name.endswith("_wire"): o.hide_render = True
    return g


def building(name, x0, x1, h, y, parent, kind=0, seed=0, face=1):
    """a simple neighbour with lit windows. face 1 = towards the street from the north side, -1 = from the far side"""
    c = (("#6E4A3E", "#5C3D34", "#3C2A26"), ("#5A5560", "#4C4852", "#33303A"), ("#7A5A44", "#694C39", "#42322A"), ("#4E5A64", "#424D56", "#2C343C"))[kind % 4]; g = empty(name, (0, y, 0), parent); g.rotation_euler = (0, 0, 0 if face > 0 else rad(180)); g.location.x = (x0 + x1) / 2; W = x1 - x0; r = random.Random(seed)
    o = block(f"{name}_b", (W, 5, h), (0, 2.5, h / 2 - .1), R.grid_mat(f"nb{kind % 4}", c[0], c[1], (.66, .27), .022, c[2], "brick", .8, .02, (0, 2)), g, 0); st = pmat("stone_trim", "#9A8876", .75, .04); block(f"{name}_cor", (W + .3, .7, .42), (0, -.12, h), st, g, .05); block(f"{name}_band", (W + .1, .3, .26), (0, -.06, 5.5), st, g, .04); block(f"{name}_base", (W + .05, .24, .7), (0, -.05, .25), st, g, .03)
    n = max(1, round(W / 2.9)); k = 0
    for i in range(n):
        for j in range(int((h - 6.4) / 3.1)): k += 1; lit_window(f"{name}_w{k}", -W / 2 + W * (i + .5) / n, 7.4 + j * 3.1, 1.25, 1.75, 0, g, r.random() < .5, seed + k)
    # shop front
    m = pmat("shop%d" % (kind % 3), ("#28443E", "#2E3554", "#59301F")[kind % 3], .5, .15); block(f"{name}_shop", (W - .8, .22, 4.6), (0, -.09, 2.4), m, g, .03); quad(f"{name}_sw", W * .52, 2.5, (-W * .14, -.215, 2.75), glow("shopglow%d" % (kind % 2), ("#8C6A44", "#54658A")[kind % 2], .42), g); block(f"{name}_sd", (1.35, .08, 3.6), (W * .30, -.23, 1.85), pmat("shopdoor", "#231A18", .4, .2), g, .03)
    for q in (-1, 0, 1): block(f"{name}_sb", (.12, .08, 2.6), (-W * .14 + q * W * .26, -.25, 2.75), m, g, .02)
    return g


def lamp_post(name, x, y, parent, e=150):
    g = empty(name, (x, y, 0), parent); ir = pmat("iron", "#22282C", .45, .2, metallic=.4); PA.lathe(f"{name}_p", [(0, 0), (.34, 0), (.34, .16), (.22, .26), (.20, .9), (.13, 1.05), (.085, 1.2), (.075, 6.0), (.14, 6.1), (.18, 6.25), (0, 6.25)], ir, g, n=28); E.sphere(f"{name}_g", .40, (0, 0, 6.62), glow("lampglobe", "#FFD9A0", 1.35), g); PA.lathe(f"{name}_h", [(0, 7.12), (.06, 7.10), (.10, 6.99), (.30, 6.92), (.30, 6.88), (0, 6.88)], ir, g, n=28); lamp(f"{name}_l", "POINT", (0, 0, 6.6), e, (1, .74, .46), .4, parent=g); return g


def hydrant(name, x, y, parent):
    g = empty(name, (x, y, 0), parent); r = pmat("hydrant", "#B8321F", .4, .25); PA.lathe(f"{name}_b", [(0, 0), (.30, 0), (.30, .10), (.21, .13), (.21, .88), (.27, .90), (.27, .98), (.22, 1.0), (.19, 1.14), (.09, 1.22), (.07, 1.32), (0, 1.33)], r, g, n=36)
    for q in (-1, 1): E.cyl(f"{name}_c{q}", .11, .16, (q * .27, 0, .66), r, g, rot=(0, rad(90), 0), seg=20, bevel=.02)
    E.cyl(f"{name}_f", .14, .16, (0, -.26, .62), r, g, rot=(rad(90), 0, 0), seg=20, bevel=.02); return g


def night_sky(parent=None, r=95):
    """what the camera sees above the roofs: night blue, a paler glow over the town, a few stars"""
    def b(nt):
        N, L = nt.nodes, nt.links; tc = N.new("ShaderNodeTexCoord"); sp = N.new("ShaderNodeSeparateXYZ"); nv = N.new("ShaderNodeVectorMath"); nv.operation = "NORMALIZE"; L.new(tc.outputs["Object"], nv.inputs[0]); L.new(nv.outputs[0], sp.inputs[0]); c = ramp(nt, sp.outputs[2], [(0, "#4A3F5C"), (.16, "#33365C"), (.45, "#1C2750"), (1, "#101A3C")]); v = N.new("ShaderNodeTexVoronoi"); v.inputs["Scale"].default_value = 26; L.new(nv.outputs[0], v.inputs["Vector"]); s = ramp(nt, v.outputs["Distance"], [(0, 1.0), (.035, .9), (.075, 0.0)], "LINEAR"); a = N.new("ShaderNodeMix"); a.data_type = "RGBA"; a.blend_type = "ADD"; a.inputs["Factor"].default_value = .75; L.new(c, a.inputs[6]); L.new(s, a.inputs[7]); return a.outputs[2], 1.0, 1.0
    o = E.sphere("night_sky", r, (-4, -16, -2), emis("paint_nightsky", b), parent, seg=64); o.visible_shadow = o.visible_diffuse = o.visible_glossy = False; return o


def outside(S, sign="Golden Lantern", sky=True):
    """the restaurant's front, sidewalk, kerb, road and neighbours, attached to the real south wall: its door and window are the real ones"""
    g = empty("outside"); W = S["walls"]["s"]; bm_ = __import__("bmesh")
    for o in bpy.data.objects:      # the painted street behind door and window gives way to the real one; the checker floor ends at the threshold
        if o.name.startswith("wall_s_street"): o.hide_render = True
    f = bpy.data.objects["floor"]; bpy.context.view_layer.update(); bm = bm_.new(); bm.from_mesh(f.data); Mi = f.matrix_world.inverted(); bm_.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=Mi @ V(0, FY + .05, 0), plane_no=Mi.to_3x3() @ V(0, -1, 0), clear_outer=True); bm.to_mesh(f.data); bm.free()
    X0, X1 = -14.4, 14.4; DX = (-8.0, -5.4); WX = (-.6, 4.4); H = [(DX[0] - .16, DX[1] + .16, -.5, 5.16), (WX[0] - .16, WX[1] + .16, 2.76, 5.26)]
    wd = pmat("front_wood", "#5E1812", .45, .2, spec=.35); gd = pmat("front_gold", "#C08C3C", .38, .2, metallic=.55); st = pmat("stone_trim", "#9A8876", .75, .04); dk = pmat("front_dark", "#2E1712", .5, .15)
    holed("front_wall", X0, X1, -.4, 13.6, H, FY, brick(), g)
    # lacquered shop front up to the awning, with panels and gold beads
    P = [(X0, H[0][0]), (H[0][1], H[1][0]), (H[1][1], X1)]
    for i, (a, b) in enumerate(P):
        w, m = b - a, (a + b) / 2; block("front_low", (w, .14, 2.60), (m, FY - .06, 1.30), wd, g, .02); block("front_cap", (w, .30, .15), (m, FY - .12, 2.66), dk, g, .03); block("front_foot", (w, .26, .34), (m, FY - .11, .15), st, g, .03); n = max(1, round(w / 1.35))
        for j in range(n): c = a + w * (j + .5) / n; block("front_pan", (w / n - .30, .06, 1.62), (c, FY - .145, 1.42), dk, g, .02); block("front_pan2", (w / n - .44, .06, 1.48), (c, FY - .165, 1.42), wd, g, .02)
    for a, b, c, d in H:      # reveals
        for u in (a, b): block("front_rev", (.18, .62, d - max(c, 0)), (u, FY + .12, (d + max(c, 0)) / 2), dk, g, .03)
        block("front_rev", (b - a + .3, .62, .18), ((a + b) / 2, FY + .12, d), dk, g, .03)
    block("front_sill", (WX[1] - WX[0] + .7, .52, .15), (1.9, FY - .10, 2.72), dk, g, .03); block("front_step", (3.3, 1.0, .10), (-6.7, FY - .42, .03), st, g, .03); block("front_thr", (2.7, .7, .06), (-6.7, FY + .22, -.012), dk, g, .015)
    for x in (-9.0, -4.25, -1.55, 5.6): block("front_pil", (.52, .30, 6.0), (x, FY - .13, 3.0), wd, g, .04); block("front_pilc", (.66, .42, .22), (x, FY - .16, 5.95), gd, g, .04); block("front_pilb", (.64, .40, .5), (x, FY - .15, .25), dk, g, .03)
    # the unlit half of the front: menu case left, curtained window right
    mc = quad("front_menu", 1.25, 1.75, (-11.3, FY - .10, 3.75), sign_mat("menu", "MENU", 500, 700, (236, 222, 190), (112, 26, 18), .42), g); [block("front_mf", s, (-11.3 + dx, FY - .08, 3.75 + dz), gd, g, .02) for s, dx, dz in (((.1, .14, 1.95), -.67, 0), ((.1, .14, 1.95), .67, 0), ((1.44, .14, .1), 0, .92), ((1.44, .14, .1), 0, -.92))]
    lit_window("front_w2", 9.6, 4.0, 4.4, 2.2, FY, g, True, 1)
    A = [awning("awn_door", -9.0, -4.35, 6.55, FY - .05, g), awning("awn_win", -1.55, 5.35, 6.55, FY - .05, g)]
    # name board, gooseneck lamps, upstairs
    block("front_name", (8.6, .24, 1.62), (-3.4, FY - .16, 7.75), dk, g, .05); quad("front_name_img", 8.3, 1.36, (-3.4, FY - .295, 7.75), sign_mat("front", sign, 2400, 393, (92, 20, 14), (250, 208, 116), .62), g)
    for x in (-6.4, -3.4, -.4): PA.tube(f"goose{x}", [(x, FY, 9.05), (x, FY - .5, 9.35), (x, FY - 1.05, 9.25), (x, FY - 1.15, 8.95)], [.035] * 4, gd, g, 20, 10); PA.lathe(f"goosec{x}", [(.05, .16), (.10, .10), (.24, -.08), (.22, -.08), (0, .02)], gd, g, (x, FY - 1.15, 8.86), 28)
    lamp("name_l", "AREA", (-3.4, FY - 1.7, 9.0), 95, (1, .78, .5), 3, (-3.4, FY, 7.7), parent=g); block("front_cor", (X1 - X0 + .3, .7, .45), (0, FY - .2, 13.6), st, g, .05); block("front_band", (X1 - X0, .3, .2), (0, FY - .08, 9.75), st, g, .04)
    for i, x in enumerate((-11.6, -7.6, -3.6, .4, 4.4, 8.4, 12.2)): lit_window(f"front_u{i}", x, 11.5, 1.35, 1.9, FY, g, i in (0, 3, 4), i)
    LN = [lantern_out("front_lanA", (-8.75, FY - 1.15, 4.75), .40, 60), lantern_out("front_lanB", (-4.62, FY - 1.15, 4.75), .40, 60)]
    for q in LN: E.cyl("front_lanw", .014, .9, (q.location.x, q.location.y, 5.62), dk, g, seg=8)
    # warm light falling out of window and door on to the pavement
    lamp("spill_win", "AREA", (1.9, FY - .35, 4.6), 480, (1, .66, .36), 3.4, (1.9, -18.5, 0), parent=g); lamp("spill_door", "AREA", (-6.7, FY - .4, 4.6), 45, (1, .68, .40), 2, (-6.7, -17, 0), parent=g)
    # ground
    pv = R.grid_mat("pavement", "#8A8078", "#7C736C", (2.35, 2.35), .05, "#4E4844", True, .8, .03, (0, 1)); block("sidewalk", (70, 7.3, .4), (0, FY - 3.60, -.22), pv, g, 0); block("kerb", (70, .42, .46), (0, FY - 7.45, -.24), pmat("kerb", "#A89B8C", .75, .04, mottle=.10), g, .05)
    block("road", (70, 13.4, .3), (0, FY - 14.3, -.58), pmat("asphalt", "#34343C", .72, .06, bump=.35, bscale=26, mottle=.10), g, 0); block("walk_far", (70, 5, .4), (0, FY - 23.4, -.22), pv, g, 0); block("kerb_far", (70, .42, .46), (0, FY - 21.0, -.24), pmat("kerb", "#A89B8C"), g, .05)
    for i in range(-8, 9): block("lane", (2.0, .20, .02), (i * 4.1, FY - 14.3, -.425), pmat("lane", "#D8C68C", .7, 0), g, .004)
    lamp("street_l", "AREA", (1.0, FY - 15, 13), 1100, (.62, .74, 1.0), 10, (1.0, FY - 15, 0), parent=g)
    # neighbours on both sides and across the street
    building("nbL", -26.5, -14.45, 12.2, FY + .1, g, 1, 3); building("nbL2", -37, -26.6, 15.5, FY + .1, g, 2, 9); building("nbR", 14.45, 26, 15, FY + .1, g, 3, 5); x = -34
    for i, (w, h) in enumerate(((11, 13), (9, 16.5), (12, 11.5), (10, 15), (11, 12.5), (12, 17))): building(f"far{i}", x, x + w - .05, h, FY - 25.8, g, i + 1, 20 + 7 * i, -1); x += w
    lamp_post("post1", -12.2, FY - 6.7, g); lamp_post("post2", 6.6, FY - 6.7, g); lamp_post("post3", -4, FY - 22.2, g, 700); lamp_post("post4", 9.5, FY - 22.2, g, 700); hydrant("hyd", 9.0, FY - 6.5, g)
    for i, x in enumerate((-9.75, -3.45)):      # box trees beside the door
        b = empty(f"plant{i}", (x, FY - .75, 0), g); block(f"plant{i}_b", (.86, .86, .82), (0, 0, .41), dk, b, .05, taper=(1.12, 1.12)); block(f"plant{i}_e", (.72, .72, .06), (0, 0, .82), pmat("soil", "#2A1A12", .95, 0), b, .01)
        for k, (q, r) in enumerate(((1.20, .52), (1.86, .40), (2.36, .27))): balls(f"plant{i}_l{k}", [((r * .62 * math.cos(a * 1.05) * (1 if a < 6 else 0), r * .62 * math.sin(a * 1.05) * (1 if a < 6 else 0), .10 * ((a * 5) % 3 - 1)), r * .72) for a in range(7)], pmat("leaf", "#2F5A34", .7, .08, bump=.6, bscale=9), b, (0, 0, q), voxel=.05)
    if sky: night_sky(g); m = E.sphere("moon", 2.3, (16, 62, 52), glow("moon", "#F3E6C4", .95), g, seg=40); m.visible_shadow = False
    for nm, x, y, r in (("ep4_out_door", -6.7, -15.0, 0), ("ep4_punt", -6.9, -17.3, 58), ("ep4_punt_side", -3.4, -17.3, 90), ("ep4_punt_runup", -9.8, -17.6, 80), ("ep4_out_right", -2.4, -16.6, -25)): mk(S, nm, x, y, r)
    for o in g.children_recursive:
        if o.type == "LIGHT": o.visible_camera = False
    return dict(obj=g, awnings=A, marks={k: v for k, v in S["marks"].items() if k.startswith("ep4_")}, cams=dict(wide=dict(eye=(-1.9, -32.5, 3.6), at=(-3.7, -13, 5.2), lens=34), hero=dict(eye=(1.6, -19.3, .62), at=(-6.4, -17.5, 4.35), lens=27), arc_side=dict(eye=(-1.25, -31.8, 1.7), at=(-1.2, -17.5, 5.3), lens=25), hero_arc=dict(eye=(1.6, -17.0, .62), at=(-6.4, -18.9, 4.35), lens=24), hero_front=dict(eye=(-3.7, -22.6, .75), at=(-6.6, -15.4, 3.9), lens=30), door=dict(eye=(-9.4, -21.5, 3.6), at=(-6.2, -13, 3.4), lens=36)))


def night_light(S, cam, head, key=400, fill=250, rim=420, side=-1):
    """people outside: soft cool key, warm rim from the shop front, blue night all round. Take it instead of set_kit.light()"""
    L = SK.light(S, cam, head, key=key, fill=fill, rim=rim, side=side)
    for o, c in zip(L, ((1.0, .90, .80), (.62, .74, 1.0), (1, .66, .38))): o.data.color = c
    b = bpy.context.scene.world.node_tree.nodes["Background"]; b.inputs[0].default_value = (.20, .26, .48, 1); b.inputs[1].default_value = .42; return L


# ---------------------------------------------------------------- sound rings
def waves(src, dst, kind="arcs", n=6, every=.21, speed=9.0, r0=.35, grow=.36, spread=58, thick=.075):
    """the baby's scream as red sound rings. kind "arcs": big curved fronts ))) that sweep across the picture from src to dst (seen from the side, clip 1; keep src and dst in one upright plane in front of the actor).
    kind "rings": full rings that fly from src to dst and grow (seen head-on, clip 2: dst = beside the camera). waves_at(W, seconds) sets them.
    W["hit"](t, point) = 0..1, how strongly a front passes a point at that moment (for hopping cups, hair, pennant)"""
    s, d = Vector(src), Vector(dst); ax = (d - s).normalized(); g = empty("waves", s); W = dict(obj=g, rings=[], n=n, every=every, speed=speed, r0=r0, grow=grow, len=(d - s).length, kind=kind, thick=thick)
    if kind == "arcs":
        x, y = ax, Vector((0, 0, 1)).cross(ax).normalized(); z = x.cross(y); g.matrix_world = Matrix.Translation(s) @ Matrix((x, y, z)).transposed().to_4x4()
        cu = bpy.data.curves.new("wave_tp", "CURVE"); cu.dimensions = "2D"; sp = cu.splines.new("BEZIER"); sp.bezier_points.add(4)
        for b, (u, v) in zip(sp.bezier_points, ((0, .02), (.18, .70), (.5, 1), (.82, .70), (1, .02))): b.co = (u, v, 0); b.handle_left_type = b.handle_right_type = "AUTO"
        tp = bpy.data.objects.new("wave_taper", cu); _link(tp, g); tp.hide_render = True
    else: g.rotation_euler = ax.to_track_quat("Y", "Z").to_euler()
    for i in range(n):
        m = pmat(f"wave{i}", "#C8140C", .35, .3); b = m.node_tree.nodes["Principled BSDF"]; b.inputs["Emission Color"].default_value = hexc("#F01408") + (1,); b.inputs["Emission Strength"].default_value = .6; m.cycles.emission_sampling = "NONE"; q = []
        for j in range(2):      # a bold line and a thin echo behind it
            if kind == "arcs": k = 1.0; A = [rad(spread) * (.94 if j else 1) * (2 * u / 80 - 1) for u in range(81)]; P = [(math.cos(a), 0, math.sin(a)) for a in A]
            else: k = (1, .86)[j]; P = [(k * math.cos(a), 0, k * math.sin(a)) for a in [2 * math.pi * u / 120 for u in range(120)]]
            o = FS.stroke(f"wave{i}_{j}", P, .05, m, g, kind != "arcs"); o.visible_shadow = False; q.append(o)
            if kind == "arcs": o.data.taper_object = tp
        W["rings"].append((q, b))
    W["hit"] = lambda t, p: max([0] + [math.exp(-(((Vector(p) - s).dot(ax) - (t - i * every) * speed) / .5) ** 2) for i in range(n) if t > i * every]); return W


def waves_at(W, t):
    for i, (q, b) in enumerate(W["rings"]):
        x = (t - i * W["every"]) * W["speed"]; end = W["len"] * 1.15; on = .05 < x < end; f = min(1, max(0, x) / .8) * min(1, max(0, end - x) / 2.5)
        for j, o in enumerate(q):
            if W["kind"] == "arcs": k = max(.05, x - .34 * j); o.location = (0, 0, 0)
            else: k = W["r0"] + W["grow"] * max(0, x); o.location = (0, x, 0)
            o.scale = (k,) * 3; o.hide_render = not on; o.data.bevel_depth = W["thick"] * (1, .42)[j] / k * min(1, .45 + x / 9)
        b.inputs["Alpha"].default_value = .88 * f; b.inputs["Emission Strength"].default_value = .35 + .35 * f


# ---------------------------------------------------------------- the teacup that cracks
PROF = [(0, 0), (.235, 0), (.24, .02), (.24, .11), (.30, .13), (.315, .17), (.317, .28), (.319, .39), (.32, .50), (.32, .60), (.31, .625), (.285, .62), (.28, .58), (.277, .47), (.274, .35), (.27, .22), (0, .2)]
def _jag(z, k):
    P = ((0, 0), (.09, .10), (.17, -.13), (.26, .12), (.35, -.10), (.44, .15), (.53, -.05), (.63, .06)); z = max(0, min(.63, z))
    for (a, u), (b, v) in zip(P, P[1:]):
        if z <= b: return (u + (v - u) * (z - a) / (b - a)) * k
def crack_cup(name="ccup", loc=(0, 0, 0), s=1.0, face=-90, parent=None):
    """the porcelain teacup of the restaurant, made of two halves that fit along a jagged line. face = direction (degrees, world) in which the crack shows"""
    g = empty(name, loc, parent); g.scale = (s,) * 3; g.rotation_euler = (0, 0, rad(face)); ch = PA.china(); H = []; HM = []; a0 = (0.0, math.pi + .35)
    Q = []      # finer profile so that the broken edge zigzags
    for (r, z), (r2, z2) in zip(PROF, PROF[1:]):
        n = max(1, math.ceil(max(abs(z2 - z), abs(r2 - r) * .35) / .03)); Q += [(r + (r2 - r) * i / n, z + (z2 - z) * i / n) for i in range(n)]
    Q.append(PROF[-1]); KN = (.09, .17, .26, .35, .44, .53); Q2 = []
    for (r, z), (r2, z2) in zip(Q, Q[1:]):      # corners of the zigzag are corners of the mesh, so the line lies exactly on the seam
        Q2 += [(r, z)] + [(r + (r2 - r) * (k - z) / (z2 - z), k) for k in sorted(KN, reverse=z2 < z) if min(z, z2) + 1e-4 < k < max(z, z2) - 1e-4]
    Q = Q2 + [Q[-1]]; edge = lambda e, z: a0[e] + _jag(z, 1.0 if e == 0 else -.8)
    raw = pmat("china_raw", "#E9E2D4", .9, 0)
    for h in (0, 1):
        n = 44; V_, F = [], []; m = len(Q)
        for i in range(n + 1):
            for r, z in Q:
                A, B = (edge(0, z), edge(1, z)) if h == 0 else (edge(1, z), edge(0, z) + 2 * math.pi); a = A + (B - A) * i / n; V_.append((r * math.cos(a), r * math.sin(a), z))
        for i in range(n):
            for j in range(m - 1): F.append((i * m + j, (i + 1) * m + j, (i + 1) * m + j + 1, i * m + j + 1))
        nf = len(F); F += [tuple(range(m)), tuple(n * m + j for j in range(m))[::-1]]; me = bpy.data.meshes.new(f"{name}_h{h}"); me.from_pydata(V_, [], F); me.update(); p = empty(f"{name}_half{h}", (0, 0, 0), g); o = _finish(f"{name}_h{h}", me, ch, p); me.materials.append(raw)
        for f in me.polygons[nf:]: f.material_index = 1; f.use_smooth = False
        H.append(p); o["half"] = 1; HM.append(o)
    # the crack: dark hairlines lying on the glaze; each knows from which progress on it is drawn
    dk = pmat("crackline", "#2A1A12", .9, 0); R_ = lambda z: next(r + (r2 - r) * (z - z1) / max(1e-6, z2 - z1) for (r, z1), (r2, z2) in zip(PROF[:11], PROF[1:11]) if z1 <= z <= z2); L = []
    at = lambda a, z: (((R_(z) + .0022) * math.cos(a)), ((R_(z) + .0022) * math.sin(a)), z)
    main = [at(_jag(z, 1.0), z) for z in [.615 - .575 * i / 70 for i in range(71)]]; L.append((0.0, .72, main, .0062))
    for t0, z0, sg, ln, dz in ((.16, .53, 1, .52, -.10), (.30, .44, -1, .62, .07), (.42, .35, 1, .70, .05), (.55, .26, -1, .55, -.06), (.62, .44, 1, .34, .10), (.36, .49, 1, .30, .06)):
        rs = random.Random(int(t0 * 100)); a, z = _jag(z0, 1.0), z0; P = [at(a, z)]
        for i in range(5):
            na, nz = a + sg * ln / 5, max(.14, min(.60, z + dz / 5 + rs.uniform(-.035, .035)))
            P += [at(a + (na - a) * u / 6, z + (nz - z) * u / 6) for u in range(1, 7)]; a, z = na, nz
        L.append((t0, min(1, t0 + .34), P, .0042))
    whole = PA.lathe(f"{name}_whole", PROF, ch, g)      # one seamless cup until it breaks: no seam to see before the crack gets there
    lines = []
    for i, (t0, t1, P, r) in enumerate(L):
        o = FS.stroke(f"{name}_ln{i}", P, r, dk, H[0 if i in (0, 1, 3, 5, 6) else 1]); o.data.use_fill_caps = True; o.visible_shadow = False; lines.append((o, t0, t1))
    tea = PA.lathe(f"{name}_tea", [(0, .50), (.277, .50)], pmat("tea_top", "#6B2E10", .1, .5), g); pu = balls(f"{name}_puddle", [((0, 0, 0), .20), ((.26, .05, 0), .17), ((.45, -.07, 0), .13), ((-.05, .22, 0), .13), ((.18, -.20, 0), .12), ((.62, .02, 0), .07)], pmat("tea_wet", "#6E3612", .10, .5), g, (.12, 0, .0), voxel=.02); pu.scale = (1, 1, .07)
    C = dict(obj=g, whole=whole, half_meshes=HM, halves=H, lines=lines, tea=tea, puddle=pu); crack_at(C, 0, 0); return C


def crack_at(C, crack, split=0.0):
    """crack 0..1 = the lines run down the cup; split 0..1 = the halves fall apart and the tea runs out"""
    for i, (o, a, b) in enumerate(C["lines"]):      # once it splits only the four strokes that start on the broken edge stay, thinner; the main line has become the edge itself
        t = max(0, min(1, (crack - a) / (b - a))); o.hide_render = t <= .01 or (split > 0 and i not in (1, 2, 3, 4)); o.data.bevel_factor_end = max(.001, t); w = o.data.get("w") or o.data.bevel_depth; o.data["w"] = w; o.data.bevel_depth = w * (.55 if split > 0 else 1)
    C["whole"].hide_render = split > 0
    for o in C["half_meshes"]: o.hide_render = split <= 0
    e = split * split * (3 - 2 * split); mid = math.pi / 2 + .17
    for h, q in ((0, 1), (1, -1)):
        p = C["halves"][h]; a = rad(34) * e * (1 if h == 0 else .8); ax = V(-math.sin(mid), math.cos(mid), 0) * 1.0; dr = V(math.cos(mid), math.sin(mid), 0) * q; piv = dr * .235
        axis = V(0, 0, 1).cross(dr); M = Matrix.Translation(piv + dr * .10 * e) @ Matrix.Rotation(a, 4, axis) @ Matrix.Translation(-piv); p.matrix_local = M
    C["tea"].hide_render = split > .04; C["puddle"].hide_render = split < .04; k = max(.05, min(1, split * 1.25)); C["puddle"].scale = (k, k, .07)


# ---------------------------------------------------------------- police light
def patrol_car(name="patrol", loc=(0, 0, 0), rot=0):
    """a plain toy patrol car, no real marque or badge. nose towards -x, 7.4 long, 3.7 high"""
    g = empty(name, loc); g.rotation_euler = (0, 0, rad(rot)); wh = pmat("car_white", "#D9D6CE", .28, .5); bk = pmat("car_black", "#2A3140", .24, .6); gl = pmat("car_glass", "#1C2836", .08, .6); ty = pmat("car_tyre", "#17171A", .7, .1); hb = pmat("steel", "#9A9B9C", .3, .1, metallic=.8)
    block(f"{name}_low", (7.4, 3.1, .95), (0, 0, 1.02), bk, g, .22, 6); block(f"{name}_mid", (3.5, 3.14, .92), (.25, 0, 1.06), wh, g, .10); block(f"{name}_hood", (7.1, 2.95, .34), (0, 0, 1.55), bk, g, .15, 5); block(f"{name}_cab", (3.9, 2.7, 1.25), (.45, 0, 2.2), gl, g, .20, 5, taper=(.76, .86)); block(f"{name}_roof", (2.95, 2.36, .20), (.45, 0, 2.86), wh, g, .09)
    for q in (-1, 1): quad(f"{name}_t{q}", 1.9, .42, (.25, q * 1.578, 1.12), sign_mat("carword", "POLICE", 760, 168, (217, 214, 206), (22, 28, 48), .12, "arialbd.ttf", False), g, 0 if q < 0 else 180); block(f"{name}_post{q}", (.14, .08, 1.12), (.45, q * 1.27, 2.22), wh, g, .02)
    for x in (-2.3, 2.35):
        for q in (-1, 1): E.cyl(f"{name}_w", .66, .42, (x, q * 1.42, .30), ty, g, rot=(rad(90), 0, 0), seg=40, bevel=.08); E.cyl(f"{name}_wh", .36, .44, (x, q * 1.43, .30), hb, g, rot=(rad(90), 0, 0), seg=28, bevel=.04)
    for q in (-1, 1): E.cyl(f"{name}_hl", .24, .10, (-3.68, q * 1.05, 1.22), glow("headlamp", "#FFF0CC", 1.6), g, rot=(0, rad(90), 0), seg=24, bevel=.02); block(f"{name}_tl", (.08, .5, .22), (3.69, q * 1.05, 1.25), glow("taillamp", "#D8241A", .8), g, .02)
    # toy-size light bar along the roof, so the window sees red and blue side by side
    block(f"{name}_bar", (2.50, .74, .14), (.45, 0, 3.02), pmat("steel", "#9A9B9C", .3, .1, metallic=.8), g, .04); block(f"{name}_barm", (.16, .66, .60), (.45, 0, 3.36), wh, g, .05); B = {}
    for k, q, c in (("red", -1, "#FF1E10"), ("blue", 1, "#1E50FF")): m = pmat("beacon_" + k, c, .2, .5); b = m.node_tree.nodes["Principled BSDF"]; b.inputs["Emission Color"].default_value = hexc(c) + (1,); m.cycles.emission_sampling = "NONE"; block(f"{name}_{k}", (1.02, .66, .66), (.45 + q * .62, 0, 3.40), m, g, .16, 5); B[k] = b
    return g, B


def police(S, car=True, e=1.0, aim=(.35, 2.2, 4.1), x=1.9):
    """patrol car at the kerb and its red and blue light: through the street window on to Booth Four, on the pavement and on the front. police_at(P, t) flashes"""
    P = dict(L=[], B={}, e=e)
    if car: P["car"], P["B"] = patrol_car("patrol", (x, FY - 9.2, -.42), 0)
    if car:      # a cool edge along roof, bonnet and boot, from the lamps across the street
        lamp("pol_edge_back", "AREA", (x + .4, FY - 14.5, 6.2), 900, (.70, .82, 1.0), 5, (x, FY - 9, 2.4)); lamp("pol_edge_front", "AREA", (x + 3.5, FY - 4.8, 6.4), 170, (.86, .90, 1.0), 3, (x, FY - 9, 1.6))
    for k, dx, c in (("red", -1.6, (1, .05, .03)), ("blue", 1.6, (.06, .20, 1))):      # from the window's own place, so walls and pennant are swept from its side
        P["L"] += [(k, lamp(f"pol_{k}_in", "SPOT", (x + dx, -12.4, 4.6), 1, c, .35, aim, 64), 6500 if k == "red" else 14000), (k, lamp(f"pol_{k}_out", "POINT", (x + dx * .3, FY - 9.4, 3.6), 1, c, .3), 700), (k, lamp(f"pol_{k}_sill", "AREA", (x + dx, -12.75, 4.0), 1, c, 1.4, (x + dx, -8, 1.0)), 45)]
    police_at(P, 0); return P


def police_at(P, t, rate=.9):
    """t in seconds: red, blue, red, blue; soft edges, never both at full"""
    f = (t * rate) % 1.0; w = lambda c: max(0.0, math.cos((f - c) * 2 * math.pi)) ** .7; v = dict(red=w(.25), blue=w(.75)); P["now"] = v
    for k, o, e in P["L"]: o.data.energy = e * P["e"] * v[k]
    for k, b in P["B"].items(): b.inputs["Emission Strength"].default_value = .12 + (.38 if k == "red" else 2.6) * v[k]      # red turns pink when it is brighter


def police_key(P, f0, f1, fps=24, rate=.9, t0=0.0):
    """keys the flashing on every frame f0..f1"""
    for f in range(f0, f1 + 1):
        police_at(P, t0 + (f - f0) / fps, rate); [o.data.keyframe_insert("energy", frame=f) for _, o, _ in P["L"]]; [b.inputs["Emission Strength"].keyframe_insert("default_value", frame=f) for b in P["B"].values()]


# ---------------------------------------------------------------- sky, space, sun
def cloud(name, loc, s, seed, parent, mat=None):
    r = random.Random(seed); n = r.randint(6, 8); B = [((r.uniform(-.25, .25) + (i - (n - 1) / 2) * .62, r.uniform(-.28, .28), r.uniform(-.05, .10) + .42 * math.exp(-((i - (n - 1) / 2) / 1.8) ** 2)), r.uniform(.44, .60) + .30 * math.exp(-((i - (n - 1) / 2) / 1.6) ** 2)) for i in range(n)]
    o = balls(name, B, mat or pmat("cloud", "#BFC6E0", .85, .04, sss=.0), parent, (0, 0, 0), voxel=.09, smooth=6); o.location = loc; o.scale = (s, s * .8, s * .78); return o


def sky(at=(300, 0, 0)):
    """a tall column of night sky over the street. The camera climbs along its axis: town glow (z 0), clouds (z 24-62), then the blue thins out to space (z 100+). Trail and baby fly up through the gap in the middle"""
    g = empty("sky", at)
    def b(nt):
        N, L = nt.nodes, nt.links; tc = N.new("ShaderNodeTexCoord"); sp = N.new("ShaderNodeSeparateXYZ"); L.new(tc.outputs["Object"], sp.inputs[0]); q = N.new("ShaderNodeMapRange"); q.inputs["From Min"].default_value = -30; q.inputs["From Max"].default_value = 170; L.new(sp.outputs[2], q.inputs[0]); c = ramp(nt, q.outputs[0], [(0, "#5A4A6C"), (.16, "#38427A"), (.42, "#24377A"), (.62, "#141F4C"), (.80, "#080B20"), (1, "#04050E")]); v = N.new("ShaderNodeTexVoronoi"); v.inputs["Scale"].default_value = .22; L.new(tc.outputs["Object"], v.inputs["Vector"]); s = ramp(nt, v.outputs["Distance"], [(0, 1.0), (.045, .85), (.085, 0.0)], "LINEAR"); k = N.new("ShaderNodeMapRange"); k.inputs["From Min"].default_value = .28; k.inputs["From Max"].default_value = .75; L.new(q.outputs[0], k.inputs[0]); a = N.new("ShaderNodeMix"); a.data_type = "RGBA"; a.blend_type = "ADD"; L.new(k.outputs[0], a.inputs["Factor"]); L.new(c, a.inputs[6]); L.new(s, a.inputs[7]); return a.outputs[2], 1.0, 1.0
    o = E.cyl("sky_col", 60, 200, (0, 0, 70), emis("paint_skycol", b), g, seg=96); o.data.transform(Matrix.Translation((0, 0, 70))); o.location.z = 0; o.visible_shadow = o.visible_diffuse = o.visible_glossy = False; r = random.Random(6); C = []
    for i, (x, y, z, s) in enumerate(((-7.5, 9, 26, 4.2), (8.2, 13, 31, 5.0), (-10, 18, 38, 6.0), (6.0, 5, 41, 2.9), (11, 22, 47, 6.6), (-6.2, 10, 50, 3.9), (-13, 26, 57, 7.0), (7.2, 11, 58, 4.0), (1.5, 34, 34, 7.5), (-2.5, 38, 52, 6.5), (-5.2, 2.5, 33, 1.9), (5.0, 1.5, 53, 1.7))): C.append(cloud(f"cloud{i}", (x, y, z), s, 11 + i, g))
    p = Vector(at); lamp("sky_moon", "AREA", (-14, -14, 78), 26000, (.80, .88, 1.0), 14, tuple(p + V(2, 14, 42)), parent=g); lamp("sky_warm", "AREA", (16, -8, 8), 11000, (1, .60, .40), 12, tuple(p + V(0, 14, 44)), parent=g)
    for q in g.children:
        if q.type == "LIGHT": q.rotation_euler = (V(2, 14, 42) - q.location).to_track_quat("-Z", "Y").to_euler()
    return dict(obj=g, clouds=C, path=[tuple(p + V(*q)) for q in ((3.4, -2, 2), (3.3, -1.5, 14), (1.9, 0, 27), (-.9, 3, 38), (-1.6, 7, 50), (.6, 11, 66), (2.0, 14, 100))], cam=dict(eye=tuple(p + V(0, -17, 30)), at=tuple(p + V(0, 12, 44)), lens=30))


def sky_light():
    b = bpy.context.scene.world.node_tree.nodes["Background"]; b.inputs[0].default_value = (.20, .27, .55, 1); b.inputs[1].default_value = .55


def toy_sun(name, loc, r, parent=None):
    """glowing toy sun: a warm ball with chunky rays that can be turned (S["rays"].rotation_euler.y)"""
    g = empty(name, loc, parent)
    def b(nt):
        N = nt.nodes; w = N.new("ShaderNodeLayerWeight"); w.inputs[0].default_value = .35; return ramp(nt, w.outputs["Facing"], [(0, "#FFE58A"), (.45, "#FFC23C"), (.85, "#FF8A1E"), (1, "#F2600F")]), 1.15, 1.0
    E.sphere(f"{name}_b", r, (0, 0, 0), emis("paint_sun", b), g, seg=64); ry = empty(f"{name}_rays", (0, .1 * r, 0), g); m1, m2 = glow("ray1", "#FFB52E", .85), glow("ray2", "#FF8420", .80)
    for i in range(16): k = empty(f"{name}_r{i}", (0, 0, 0), ry); k.rotation_euler = (0, i * math.pi / 8, 0); L = (.62, .40)[i % 2] * r; o = block(f"{name}_ray{i}", (.27 * r, .20 * r, L), (0, 0, 1.17 * r + L / 2), (m1, m2)[i % 2], k, .07 * r, 5, taper=(.40, .8))
    def h(nt):
        N, L_ = nt.nodes, nt.links; tc = N.new("ShaderNodeTexCoord"); ln = N.new("ShaderNodeVectorMath"); ln.operation = "LENGTH"; L_.new(tc.outputs["Object"], ln.inputs[0]); q = N.new("ShaderNodeMapRange"); q.inputs["From Min"].default_value = .9 * r; q.inputs["From Max"].default_value = 4.2 * r; L_.new(ln.outputs["Value"], q.inputs[0]); a = ramp(nt, q.outputs[0], [(0, .55), (.25, .26), (.6, .07), (1, 0.0)]); return (1, .42, .10), 1.0, a
    o = quad(f"{name}_halo", 8.4 * r, 8.4 * r, (0, .9 * r, 0), emis(f"paint_halo_{name}", h), g); o.visible_shadow = o.visible_diffuse = False; return dict(obj=g, rays=ry, r=r)


def space(at=(600, 0, 0)):
    """outer space, one upright picture: toy Earth below, sun above right. The trail runs from one to the other"""
    g = empty("space", at)
    def b(nt):
        N, L = nt.nodes, nt.links; tc = N.new("ShaderNodeTexCoord"); nv = N.new("ShaderNodeVectorMath"); nv.operation = "NORMALIZE"; L.new(tc.outputs["Object"], nv.inputs[0]); nz = N.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 1.7; nz.inputs["Detail"].default_value = 4; L.new(nv.outputs[0], nz.inputs["Vector"]); c = ramp(nt, nz.outputs["Fac"], [(.34, "#05060F"), (.52, "#0B0D26"), (.66, "#1D1742"), (.80, "#33205A")]); out = c
        for sc, w, k in ((34, .055, 1.0), (75, .05, .55)): v = N.new("ShaderNodeTexVoronoi"); v.inputs["Scale"].default_value = sc; L.new(nv.outputs[0], v.inputs["Vector"]); s = ramp(nt, v.outputs["Distance"], [(0, 1.0), (w, .8), (w * 1.9, 0.0)], "LINEAR"); a = N.new("ShaderNodeMix"); a.data_type = "RGBA"; a.blend_type = "ADD"; a.inputs["Factor"].default_value = k; L.new(out, a.inputs[6]); L.new(s, a.inputs[7]); out = a.outputs[2]
        return out, 1.0, 1.0
    o = E.sphere("space_sky", 140, (0, 0, 0), emis("paint_space", b), g, seg=64); o.visible_shadow = o.visible_diffuse = o.visible_glossy = False
    er = 13.5; ec = V(-3.5, 34, -21.5); e = empty("earth", ec, g); m = pmat("earth", "#2A62B8", .35, .35); N, L = m.node_tree.nodes, m.node_tree.links; bs = N["Principled BSDF"]; tc = N.new("ShaderNodeTexCoord"); nz = N.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = .115; nz.inputs["Detail"].default_value = 3; nz.inputs["Roughness"].default_value = .45; L.new(tc.outputs["Object"], nz.inputs["Vector"]); c = ramp(m.node_tree, nz.outputs["Fac"], [(0, "#1E4FA6"), (.515, "#2D74C8"), (.53, "#D9C48A"), (.545, "#4E9A4C"), (.72, "#3C7E3E")], "CONSTANT"); L.new(c, bs.inputs["Base Color"]); L.new(c, bs.inputs["Emission Color"]); bs.inputs["Emission Strength"].default_value = .10
    E.sphere("earth_b", er, (0, 0, 0), m, e, seg=96); r = random.Random(4); wc = pmat("cloud_day", "#EDEFF4", .8, .05)
    for i, (lo, la) in enumerate(((-104, 58), (-78, 44), (-62, 66), (-112, 30), (-88, 74), (-52, 38))):
        d = V(math.cos(rad(la)) * math.cos(rad(lo)), math.cos(rad(la)) * math.sin(rad(lo)), math.sin(rad(la))); q = cloud(f"ecloud{i}", tuple(d * (er + .25)), r.uniform(.9, 1.5), 40 + i, e, wc); q.rotation_euler = d.to_track_quat("Z", "Y").to_euler(); q.scale.z *= .5
    def h(nt):
        N, L = nt.nodes, nt.links; w = N.new("ShaderNodeLayerWeight"); w.inputs[0].default_value = .5; f = ramp(nt, w.outputs["Facing"], [(0, 0.0), (.55, .05), (.80, .42), (.93, .30), (1, 0.0)]); return (.25, .52, 1.0), 1.0, f
    o = E.sphere("earth_air", er * 1.045, (0, 0, 0), emis("paint_air", h), e, seg=96); o.visible_shadow = o.visible_diffuse = False
    sn = toy_sun("sun", (3.9, 34, 11.6), 4.1, g); p = Vector(at); lamp("space_sun", "AREA", (16, 4, 16), 34000, (1, .80, .56), 8, parent=g).rotation_euler = (ec - V(16, 4, 16)).to_track_quat("-Z", "Y").to_euler(); lamp("space_fill", "AREA", (-20, 2, -6), 7000, (.40, .55, 1.0), 10, parent=g).rotation_euler = (ec - V(-20, 2, -6)).to_track_quat("-Z", "Y").to_euler()
    return dict(obj=g, earth=e, sun=sn, hit=tuple(p + V(1.7, 30.4, 9.3)), path=[tuple(p + V(*q)) for q in ((-4.2, 27, -11.0), (-6.4, 27, -5.0), (-6.0, 27.5, 1.2), (-4.2, 28.5, 5.6), (-1.6, 29.5, 8.3), (1.7, 30.4, 9.3))], cam=dict(eye=tuple(p + V(0, -14, 0)), at=tuple(p + V(0, 30, -.6)), lens=40))


def space_light():
    b = bpy.context.scene.world.node_tree.nodes["Background"]; b.inputs[0].default_value = (.16, .18, .36, 1); b.inputs[1].default_value = .30


def smooth_path(P, n=40):
    """Catmull-Rom through P, evenly spaced points"""
    P = [Vector(p) for p in P]; Q = [P[0] * 2 - P[1], *P, P[-1] * 2 - P[-2]]; o = []
    for i in range(1, len(Q) - 2):
        a, b, c, d = Q[i - 1:i + 3]
        for k in range(n): t = k / n; o.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    o.append(P[-1]); S = [0]
    for a, b in zip(o, o[1:]): S.append(S[-1] + (b - a).length)
    N, out, j = 220, [], 0
    for i in range(N + 1):
        s = S[-1] * i / N
        while j < len(S) - 2 and S[j + 1] < s: j += 1
        out.append(o[j].lerp(o[j + 1], (s - S[j]) / max(1e-9, S[j + 1] - S[j])))
    return out


def trail(P, r=.16, name="trail"):
    """a comet's tail along a smooth curve through P: white core, gold, soft orange glow and a bright head. trail_at(T, head 0..1, length 0..1). T["path"] = 221 even points (fly the baby on them)"""
    g = empty(name); out = []; Q = smooth_path(P)
    cu = bpy.data.curves.new(name + "_tp", "CURVE"); cu.dimensions = "2D"; s = cu.splines.new("BEZIER"); s.bezier_points.add(2)
    for b, (x, y) in zip(s.bezier_points, ((0, .02), (.6, .40), (1, 1))): b.co = (x, y, 0); b.handle_left_type = b.handle_right_type = "AUTO"
    tp = bpy.data.objects.new(name + "_taper", cu); _link(tp, g); tp.hide_render = True; hd = empty(f"{name}_head", Q[-1], g)
    def soft(c, e, a, k):      # brightest in the middle, nothing at the rim: no hard edge
        def b(nt):
            w = nt.nodes.new("ShaderNodeLayerWeight"); w.inputs[0].default_value = .5; m = nt.nodes.new("ShaderNodeMath"); m.operation = "SUBTRACT"; m.inputs[0].default_value = 1; nt.links.new(w.outputs["Facing"], m.inputs[1]); q = nt.nodes.new("ShaderNodeMath"); q.operation = "POWER"; q.inputs[1].default_value = k; nt.links.new(m.outputs[0], q.inputs[0]); z = nt.nodes.new("ShaderNodeMath"); z.operation = "MULTIPLY"; z.inputs[1].default_value = a; nt.links.new(q.outputs[0], z.inputs[0]); return hexc(c), e, z.outputs[0]
        return b
    for i, (k, c, e, a, p) in enumerate(((1, "#FFF3D0", 1.5, 1, .5), (2.6, "#FFB02E", 1.1, .75, 1.6), (6.5, "#FF6A1E", .9, .38, 2.6))):
        m = emis(f"paint_{name}{i}", soft(c, e, a, p)); cv = bpy.data.curves.new(f"{name}{i}", "CURVE"); cv.dimensions = "3D"; cv.bevel_depth = r * k; cv.bevel_resolution = 8; cv.taper_object = tp; cv.use_map_taper = True; sp = cv.splines.new("POLY"); sp.points.add(len(Q) - 1)
        for b, q in zip(sp.points, Q): b.co = (*q, 1)
        cv.materials.append(m); o = bpy.data.objects.new(f"{name}{i}", cv); _link(o, g); h = E.sphere(f"{name}_h{i}", r * k * 1.25, (0, 0, 0), m, hd, seg=40); out.append(o)
        for u in (o, h): u.visible_shadow = u.visible_diffuse = False
    T = dict(obj=g, tubes=out, head=hd, path=Q); trail_at(T, 1, 1); return T


def trail_at(T, head, length=.6):
    q = max(0, min(1, head)) * (len(T["path"]) - 1); i = min(int(q), len(T["path"]) - 2); T["head"].location = T["path"][i].lerp(T["path"][i + 1], q - i)
    for o in T["tubes"]: o.data.bevel_factor_mapping_start = o.data.bevel_factor_mapping_end = "SPLINE"; o.data.bevel_factor_start = max(0, head - length); o.data.bevel_factor_end = max(.002, head); o.hide_render = head <= .003
    for o in T["head"].children: o.hide_render = head <= .003


def ting(loc, s=1.0, face=(0, -1, 0), name="ting"):
    """the little glint: a four-pointed star. Scale and turn the returned object"""
    P = []
    for i in range(32): a = i * math.pi / 16; r = (1 if i % 16 == 0 else .72 if i % 8 == 0 else 0) or .10 + .06 * abs(math.cos(2 * a)) ** 8; P.append((r * math.sin(a), r * math.cos(a)))
    g = empty(name, loc); g.scale = (s,) * 3; g.rotation_euler = Vector(face).to_track_quat("-Y", "Z").to_euler(); a = plate(f"{name}_a", P, -.02, .04, emis("paint_ting", lambda nt: ((1, .97, .88), 1.8, 1.0)), g, 0)
    def h(nt):
        N, L_ = nt.nodes, nt.links; tc = N.new("ShaderNodeTexCoord"); ln = N.new("ShaderNodeVectorMath"); ln.operation = "LENGTH"; L_.new(tc.outputs["Object"], ln.inputs[0]); return (1, .90, .62), 1.2, ramp(nt, ln.outputs["Value"], [(0, .85), (.22, .35), (.6, .06), (.8, 0.0)])
    b = quad(f"{name}_h", 1.7, 1.7, (0, .03, 0), emis("paint_tingh", h), g)
    for o in (a, b): o.visible_shadow = o.visible_diffuse = False
    return g


# ---------------------------------------------------------------- clip 6: the way from Booth Two to the front door, filmed side-on
WALK = ((7.55, .65), (6.9, -2.1), (4.9, -4.3), (2.4, -4.75), (-.6, -4.80), (-2.7, -5.7), (-4.2, -7.7), (-5.7, -9.4), (-7.1, -10.2), (-7.7, -11.0))
KICK = 50      # he turns his face this far towards the camera when he kicks
def walk_path(S):
    """returns at(u 0..1) = mark for A.place (even speed), cam(u) = camera that keeps Leo and the baby in profile and swings behind him only for the last steps, so that the door can be seen.
    length = world units. pinned to the floor; Leo goes right to left, straight past Booth Four and the pennant"""
    Q = smooth_path([(x, y, 0) for x, y in WALK]); n = len(Q) - 1; sm = lambda x: max(0, min(1, x)) ** 2 * (3 - 2 * max(0, min(1, x)))
    def pos(u): q = max(0, min(1, u)) * n; i = min(int(q), n - 1); return Q[i].lerp(Q[i + 1], q - i)
    def at(u):
        d = pos(min(1, u + .02)) - pos(max(0, u - .02)); yaw = math.degrees(math.atan2(d.x, -d.y))
        if u > .9: yaw += (KICK - yaw + 180) % 360 * sm((u - .9) / .1) - 180 * sm((u - .9) / .1)
        p = pos(u); return dict(pos=(p.x, p.y, 0), rot=yaw, seated=False)
    def cam(u):
        p = pos(u); d = V(*[math.sin(rad(at(u)["rot"])), -math.cos(rad(at(u)["rot"])), 0]); k = sm((u - .74) / .24); side = V(p.x - .4, p.y - 11.2, 3.9); back = V(-1.3, -9.2, 4.0)
        return dict(eye=tuple(side.lerp(back, k)), at=tuple((V(p.x, p.y, 3.05) + d * .75 + V(2.3, 0, 0) * (1 - sm(u / .12))).lerp(V(-6.65, -11.75, 2.9), k)), lens=36 - 9 * k)
    return dict(at=at, cam=cam, length=sum((b - a).length for a, b in zip(Q, Q[1:])), points=Q)


WALK_CLEAR = ("bench", "table_w1", "table_w2", "laid_w1", "laid_w2")      # stand between that camera and Leo
def walk_clear(S):
    for o in S["hide"]:
        if o.name.startswith(WALK_CLEAR): [setattr(q, "visible_camera", False) for q in SK._tree(o)]
    for g in S["lanterns"].values():      # the lantern that hangs right before the camera at the door
        if (g.location.xy - Vector((-3.0, -9.6))).length < 2.2: [setattr(q, "visible_camera", False) for q in SK._tree(g) if q.type != "LIGHT"]


def path_room(S, W, half=.95, reach=2.4):
    """measures the free way: smallest flat distance from Leo's middle line (and from the baby, `reach` ahead) to tables, chairs and benches"""
    bpy.context.view_layer.update(); out = []; Q = [W["at"](i / 60) for i in range(61)]
    for o in S["hide"]:
        if o.hide_render: continue
        lo, hi = SK._box(o); best = 99
        for m in Q:
            x, y, _ = m["pos"]; a = rad(m["rot"])
            for k in (0, reach): px, py = x + k * math.sin(a), y - k * math.cos(a); best = min(best, math.hypot(max(lo[0] - px, 0, px - hi[0]), max(lo[1] - py, 0, py - hi[1])))
        out.append((round(best, 2), o.name))
    return sorted(out)[:6]


# ---------------------------------------------------------------- clip 7: physics-book marks in the air
def arc_marks(start, heading=90, angle=67, reach=10.4, dots=17, r=.12, r1=.25, w=1.7, name="arc"):
    """dotted flight path, dashed ground line, angle wedge and launch arrow, chalk white; no words, no numbers. start = the point of the kick, heading = floor direction (0 = -Y, 90 = +X).
    dots grow from r to r1 on the way, w = thickness of the lines. arc_at(M, p) draws them: ground line (starts outside the baby), wedge, arrow, then dot after dot (first one past the arrow). M["path"](u) = point of the flight, u 0..1"""
    s0 = Vector(start); d = V(math.sin(rad(heading)), -math.cos(rad(heading)), 0); tn = math.tan(rad(angle)); g = empty(name); up = V(0, 0, 1); m = emis("paint_chalk", lambda nt: (hexc("#FFF4DA"), 1.0, 1.0)); path = lambda u: s0 + d * (reach * u) + up * (tn * reach * u * (1 - u)); parts = []
    def add(o, t): o.visible_shadow = o.visible_diffuse = False; parts.append((o, t)); return o
    line = lambda k, P, q, t: add(FS.stroke(f"{name}_{k}", [tuple(p) for p in P], q * w, m, g), t)
    for i in range(5): a = s0 + d * (1.60 + .62 * i); line(f"base{i}", [a, a + d * .36], .034, .02 + .02 * i)
    c = lambda a, q=1.75: s0 + (d * math.cos(rad(a)) + up * math.sin(rad(a))) * q
    for j, q in enumerate((1.75, 1.95)): line(f"wedge{j}", [c(angle * i / 24, q) for i in range(25)], .038, .20 + .05 * j)
    e = c(angle, 3.0); line("arrow", [c(angle, 1.1), e], .050, .30); [line(f"tip{q}", [e, e - (c(angle + q * 24, 1) - s0) * .50], .050, .34) for q in (-1, 1)]
    ev = [path(i / 400) for i in range(401)]; L = [0]
    for a, b in zip(ev, ev[1:]): L.append(L[-1] + (b - a).length)
    for i in range(dots):
        k = next(j for j, x in enumerate(L) if x >= L[-1] * (i + .5) / dots)
        if (ev[k] - s0).length < 3.0 + r1 + .15: continue      # the arrow already shows this part: no dot on it or on its tip
        add(E.sphere(f"{name}_dot{i}", r + (r1 - r) * min(1, 1.5 * i / dots), tuple(ev[k]), m, g, seg=20), .40 + .60 * i / dots)
    M = dict(obj=g, parts=parts, path=path); arc_at(M, 1); return M


def arc_at(M, p):
    for o, t in M["parts"]: k = max(0, min(1, (p - t) / .05)); o.hide_render = p <= t; o.scale = (max(.01, k),) * 3 if "_dot" in o.name else (1, 1, 1)


# ---------------------------------------------------------------- clip 8: the full room
# who, mark or (x, y, rot), table, seconds after the first clap
GUESTS = (("clapper", (3.05, -2.85, -104), None, 0.0), ("customer2", "e1_a_out", "e1", 1.8), ("angry1", (7.0, -4.05, 0), None, 1.4), ("angry2", (2.80, .78, -50), None, 1.2), ("angry3", (8.3, 5.35, 0), None, 1.3),
          ("professor", "e3_a_out", "e3", 1.6), ("riya", "e3_b_in", "e3", 1.9), ("banker", "n3_a_out", "n3", 2.0), ("zara", "n3_b_in", "n3", 2.1), ("mechanic", "n1_a_out", "n1", 2.2), ("gardener", "n1_b_in", "n1", 2.3))
def full_room(S, C4, A, B=None, look=(.15, 2.0, 3.6), who=GUESTS, parents=True, baby=False):
    """fills the room with guests of cast_ep4 (C4) posed by act_kit (A). The high chair at Booth Two stands empty (baby=True seats the baby). guests_at(G, t) = frozen (t < 0) or applauding"""
    mk(S, "ep4_t4_e", 5.72, 1.25, -90, SK.SEAT, seat=SK.SEAT, table=SK.TABLE_Z); mk(S, "ep4_t4_s", 4.40, -.07, 180, SK.SEAT, seat=SK.SEAT, table=SK.TABLE_Z); B = B or booth_two(S); [setattr(o, "hide_render", True) for t in ("table4", "e1", "e3", "n1", "n3") if S["tables"][t].get("laid") for o in SK._tree(S["tables"][t]["laid"]) if "_pot" in o.name or ("_cup" in o.name or "_nap" in o.name or "_soy" in o.name) and t != "table4"]; G = dict(guests=[], look=Vector(look), C4=C4, A=A, booth=B)
    for n, m, t, dl in who:
        m0 = m
        f = C4.make(n, lite=n not in ("clapper", "angry1", "angry2", "angry3")); tb = S["tables"][t]["obj"] if t else None
        if not isinstance(m, str): x, y, q = m; m = dict(pos=(x, y), rot=q or math.degrees(math.atan2(look[0] - x, y - look[1])))
        else: m = S["marks"][m]
        A.place(f, m, table=tb) if tb else A.place(f, m); G["guests"].append(dict(f=f, table=tb, delay=dl, seated=bool(tb), name=n, side=str(m0).split("_")[1:2]))
    if parents:
        G["parents"] = []
        for n, k in (("mum4", "parent_a"), ("dad4", "parent_b")): G["parents"].append(phone_parent(S, C4, A, n, B["marks"][k]))
    h = B["marks"]["highchair"]; G["chair"] = C4.highchair(h["pos"], h["rot"])
    lamp("chair_pool", "SPOT", (8.3, .1, 6.4), 520, (1, .90, .76), .5, (9.35, .8, 2.2), 34)      # a quiet pool of light: the empty chair must be seen
    if baby: G["baby"] = b = C4.baby(); C4.sit_baby(b, G["chair"]); C4.scream(b)
    guests_at(G, -1); return G


def phone_parent(S, C4, A, n, mark):
    """mum4 / dad4 in Booth Two with the phone high in the far hand, face and phone both visible"""
    tb = S["tables"]["e2"]["obj"]; f = C4.make(n); A.place(f, mark, table=tb); p = C4.feed_phone(n); far, near = ("R", "L") if n == "dad4" else ("L", "R"); A.pose(f, "arms_on_table", table=tb, hands=near, reach=-.4, wide=.30 if n == "mum4" else 1.30); A._hold(f, p, far, "chest", face="in", tilt=18, table=tb, dz=.42); A.look_at(f, p, .8, body_=0); f.show("scroll"); return dict(f=f, phone=p, name=n)


FROZEN = dict(clapper="worried", angry1="worried", professor="worried")      # for people with a moustache the kit paints "shock" as a laugh
def guests_at(G, t, only=None):
    """t < 0: everybody frozen, staring at Leo. t >= 0: the old man claps alone (1.2 claps a second), then the wave spreads with the distance from him (2.6 claps a second). The parents never look up"""
    A, C4 = G["A"], G["C4"]
    for g in G["guests"]:
        if only and g["name"] not in only: continue
        f, on = g["f"], t - g["delay"]
        if on < 0:
            if g.get("state") == "still": continue
            A.zero(f); A.pose(f, "arms_on_table", table=g["table"], reach=-.4, wide=.45 if g["side"] == ["a"] else 1.2) if g["table"] is not None else [A.hang(f, A.M(f), s) for s in "RL"]; f.show(FROZEN.get(g["name"], "shock")); g["state"] = "still"
        else: hz = 1.2 if g["delay"] == 0 and t < 1.3 else 2.6; C4.slow_clap(f, ({"mechanic": .12, "gardener": .12, "angry2": .5}.get(g["name"], .30 if g["seated"] else 1)) * (.5 - .5 * math.cos(2 * math.pi * hz * on))); f.show("proud" if g["delay"] == 0 else "smile"); g["state"] = "clap"
        A.look_at(f, G["look"])


FULL = dict(room=dict(eye=(-5.2, -2.7, 4.6), at=(3.36, .02, 2.75), lens=19.5))
def room_clear(S):
    """the free table beside that camera is left out of the picture"""
    for o in S["hide"]:
        if o.name in ("table_table3", "laid_table3", "chair_w", "chair", "chair_e", "chair_s"): [setattr(q, "visible_camera", False) for q in SK._tree(o)]


def _surface(o, step=.07):
    """points spread evenly over an object's real (evaluated) surface, world space"""
    import numpy as np
    e = o.evaluated_get(bpy.context.evaluated_depsgraph_get()); me = e.to_mesh(); me.calc_loop_triangles(); n = len(me.vertices); a = np.empty(n * 3, np.float32); me.vertices.foreach_get("co", a); m = np.array(o.matrix_world); a = a.reshape(-1, 3) @ m[:3, :3].T + m[:3, 3]
    t = np.empty(len(me.loop_triangles) * 3, np.int32); me.loop_triangles.foreach_get("vertices", t); e.to_mesh_clear(); T = a[t.reshape(-1, 3)]; ar = np.linalg.norm(np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]), axis=1) / 2
    k = np.repeat(np.arange(len(T)), np.maximum(1, np.ceil(ar / step ** 2)).astype(int)); g = np.random.default_rng(1); u, v = np.sqrt(g.random(len(k))), g.random(len(k)); return np.concatenate([a, T[k, 0] * (1 - u)[:, None] + T[k, 1] * (u * (1 - v))[:, None] + T[k, 2] * (u * v)[:, None]])


def bodies(G, extra=(), over=.01):
    """clip 8: every person against every other person and against all furniture, whole surface both ways. Returns [(depth, a, part, b, part)] deeper than `over`, and the number of pairs measured"""
    import numpy as np
    A = G["A"]; bpy.context.view_layer.update(); Q = {g["name"]: A.meshes(g["f"]) for g in G["guests"] + G.get("parents", [])}; Q.update({n: A.meshes(o) for n, o in extra}); people = set(Q); mine = {o.name for v in Q.values() for o in v}
    for o in bpy.data.objects:
        if o.type != "MESH" or o.hide_render or o.name in mine or not o.visible_shadow: continue
        root = o
        while root.parent: root = root.parent
        if any(o.name.startswith(k) or root.name.startswith(k) for k in ("floor", "wall", "ceil", "beam", "lan", "can", "column", "pennant", "PH_", "sign", "glow", "div_rail_g")): continue
        c = [o.matrix_world @ Vector(v) for v in o.bound_box]
        if min(p.z for p in c) < 4.2: Q.setdefault("set:" + (root.name if root is not o else o.name), []).append(o)
    D = {}
    for n, L in Q.items():
        D[n] = []
        for o in L: p = _surface(o); D[n].append((o.name, p, p.min(0), p.max(0), A.Solid([o])))
    out, cnt = [], 0; names = list(Q)
    for i, a in enumerate(names):
        for b in names[i + 1:]:
            if a not in people and b not in people: continue
            cnt += 1; best = (0, "", "")
            for na, pa, la, ha, sa in D[a]:
                for nb, pb, lb, hb, sb in D[b]:
                    if (la > hb).any() or (lb > ha).any(): continue
                    for pts, sol in ((pa, sb), (pb, sa)):
                        w = pts[((pts > sol.lo) & (pts < sol.hi)).all(1)]
                        for j in range(0, len(w), 450): d = sol.depth(w[j:j + 450])[0]; best = max(best, (d, na, nb))
            if best[0] > over: out.append((round(best[0], 3), a, best[1], b, best[2]))
    return sorted(out, reverse=True), cnt

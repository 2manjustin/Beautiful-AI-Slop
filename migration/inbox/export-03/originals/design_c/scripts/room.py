"""room.py - design C restaurant, rebuilt after the original video. build_room(E) builds two zones of one restaurant:
'booth' (x~0: curved red booth, partition rail, wood column + pennant, plaster far wall) and 'kitchen' (x~60: open kitchen).
set_zone(S, zone) switches lights. Props: bao_plate, teapot, cup, test_sheet."""
import math, os, random
import bpy, bmesh
from mathutils import Vector, Matrix
import brick_engine as E
from brick_engine import empty, cyl, hexc, _link
from figure_hq import rbox
TEX = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "tex")
KX = 60.0
_M = {}


def pm(name, col, rough=0.5, coat=0.0, emit=0.0, noise=0.0, nscale=(3, 3, 3), dark=None, bump=0.0, emitcol=None):
    if name in _M: return _M[name]
    m = bpy.data.materials.new(name); m.use_nodes = True; N, L = m.node_tree.nodes, m.node_tree.links; b = N["Principled BSDF"]
    b.inputs["Base Color"].default_value = hexc(col) + (1,); b.inputs["Roughness"].default_value = rough
    b.inputs["Coat Weight"].default_value = coat; b.inputs["Coat Roughness"].default_value = 0.3
    if emit: b.inputs["Emission Color"].default_value = hexc(emitcol or col) + (1,); b.inputs["Emission Strength"].default_value = emit
    if noise or bump:
        tc = N.new("ShaderNodeTexCoord"); mp = N.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = nscale
        nz = N.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 1; nz.inputs["Detail"].default_value = 5; nz.inputs["Distortion"].default_value = 0.4
        L.new(tc.outputs["Object"], mp.inputs[0]); L.new(mp.outputs[0], nz.inputs["Vector"])
        if noise:
            r = N.new("ShaderNodeValToRGB"); e = r.color_ramp.elements
            e[0].position, e[1].position = 0.32, 0.68; e[0].color = hexc(dark or col) + (1,); e[1].color = hexc(col) + (1,)
            L.new(nz.outputs["Fac"], r.inputs[0]); L.new(r.outputs[0], b.inputs["Base Color"])
        if bump:
            bp = N.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = bump; bp.inputs["Distance"].default_value = 0.03
            L.new(nz.outputs["Fac"], bp.inputs["Height"]); L.new(bp.outputs[0], b.inputs["Normal"])
    _M[name] = m; return m


def im(name, f, emit=0.0, rough=0.7):
    if name in _M: return _M[name]
    m = bpy.data.materials.new(name); m.use_nodes = True; N, L = m.node_tree.nodes, m.node_tree.links; b = N["Principled BSDF"]
    t = N.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(os.path.abspath(os.path.join(TEX, f)), check_existing=True)
    L.new(t.outputs[0], b.inputs["Base Color"]); b.inputs["Roughness"].default_value = rough
    if emit: L.new(t.outputs[0], b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = emit
    _M[name] = m; return m


def mesh(name, V, F, m, parent=None, loc=(0, 0, 0), smooth=True, uv=None):
    me = bpy.data.meshes.new(name); me.from_pydata([tuple(v) for v in V], [], F); me.update()
    if uv:
        l = me.uv_layers.new(name="UV")
        for i, lp in enumerate(me.loops): l.data[i].uv = uv[lp.vertex_index]
    for p in me.polygons: p.use_smooth = smooth
    o = bpy.data.objects.new(name, me); me.materials.append(m); o.location = loc; _link(o, parent); return o


def quad(name, w, h, loc, m, parent=None, rot=0.0):
    o = mesh(name, [(-w/2, 0, -h/2), (w/2, 0, -h/2), (w/2, 0, h/2), (-w/2, 0, h/2)], [(0, 1, 2, 3)], m, parent, loc, False, [(0, 0), (1, 0), (1, 1), (0, 1)])
    o.rotation_euler = (0, rot, 0); return o


def lathe(name, prof, m, parent=None, loc=(0, 0, 0), seg=64, fn=None):
    """prof: [(r, z)]; fn(r, z, a) -> r lets the radius vary around the axis (pleats, ribs)."""
    V = [((fn(r, z, 2*math.pi*j/seg) if fn else r) * math.cos(2*math.pi*j/seg), (fn(r, z, 2*math.pi*j/seg) if fn else r) * math.sin(2*math.pi*j/seg), z) for r, z in prof for j in range(seg)]
    F = [(i*seg+j, i*seg+(j+1) % seg, (i+1)*seg+(j+1) % seg, (i+1)*seg+j) for i in range(len(prof)-1) for j in range(seg)]
    return mesh(name, V, F, m, parent, loc)


def tube(name, pts, rad, m, parent=None, seg=16):
    c = bpy.data.curves.new(name, "CURVE"); c.dimensions = "3D"; c.bevel_depth = 1.0; c.bevel_resolution = 5; c.use_fill_caps = True
    s = c.splines.new("BEZIER"); s.bezier_points.add(len(pts) - 1)
    for i, p in enumerate(pts):
        q = s.bezier_points[i]; q.co = p; q.handle_left_type = q.handle_right_type = "AUTO"; q.radius = rad[i] if isinstance(rad, (list, tuple)) else rad
    o = bpy.data.objects.new(name, c); c.materials.append(m); _link(o, parent); return o


# ---------------------------------------------------------------- lanterns / pennant / booth
def lantern_paper():
    if "paper" in _M: return _M["paper"]
    m = pm("paper", "#8E1A0C", 0.7); N, L = m.node_tree.nodes, m.node_tree.links; b = N["Principled BSDF"]
    lw = N.new("ShaderNodeLayerWeight"); lw.inputs[0].default_value = 0.42; r = N.new("ShaderNodeValToRGB"); e = r.color_ramp.elements
    e[0].position = 0.0; e[0].color = hexc("#FF9038") + (1,); e[1].position = 0.75; e[1].color = hexc("#B01208") + (1,)
    k = r.color_ramp.elements.new(0.28); k.color = hexc("#F03414") + (1,)
    L.new(lw.outputs["Facing"], r.inputs[0]); L.new(r.outputs[0], b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = 0.62
    return m


def lantern(i, x, y, z, r, S, zone, ceil):
    P = empty(f"lan{i}", (x, y, z)); gold = pm("lgold", "#D9A233", 0.35, 0.3); rib = pm("lrib", "#7A1408", 0.6)
    n = 16; prof = [(max(0.02, r*math.sin(math.pi*k/28)**0.8), -0.78*r*math.cos(math.pi*k/28)) for k in range(29)]
    lathe(f"lan{i}_b", prof, lantern_paper(), P, seg=n*6, fn=lambda q, h, a: q*(1-0.045*(1-abs(math.sin(a*n/2))**0.6)))
    for s in (-1, 1): cyl(f"lan{i}_c{s}", r*0.36, r*0.12, (0, 0, s*0.8*r), gold, P, seg=32, bevel=0.02)
    fr = pm("lfringe", "#E0A42A", 0.5, emit=0.35, emitcol="#E08A18"); rng = random.Random(i); V, F = [], []
    for k in range(44):
        a = 2*math.pi*k/44; ca, sa = math.cos(a), math.sin(a); q = r*0.33; h = r*(0.52+rng.uniform(-.04, .04)); w = r*0.019; b = len(V)
        for zz in (-0.84*r, -0.84*r-h): V += [(q*ca-w*sa, q*sa+w*ca, zz), (q*ca+w*sa, q*sa-w*ca, zz), ((q-w*2)*ca, (q-w*2)*sa, zz)]
        F += [(b, b+1, b+4, b+3), (b+1, b+2, b+5, b+4), (b+2, b, b+3, b+5)]
    mesh(f"lan{i}_f", V, F, fr, P, smooth=False)
    for k in range(4):   # dark filigree scrolls around the lower cap
        a = k*math.pi/2 + 0.4
        def on(t, u): zz = -0.78*r*math.cos(t); q = r*math.sin(t)**0.8*1.01; return (q*math.cos(a+u), q*math.sin(a+u), zz)
        for s in (-1, 1): tube(f"lan{i}_s{k}{s}", [on(0.62, 0), on(0.80, s*0.10), on(0.86, s*0.26), on(0.76, s*0.34), on(0.70, s*0.24)], r*0.018, rib, P)
    cyl(f"lan{i}_cord", 0.02, ceil-z-r*0.8, (0, 0, (ceil-z+r*0.8)/2), pm("cord", "#2A1A10"), P)
    ld = bpy.data.lights.new(f"lanL{i}", "POINT"); ld.color = (1, 0.5, 0.26); ld.shadow_soft_size = r; ld.energy = 28*r*r
    lo = bpy.data.objects.new(f"lanL{i}", ld); lo.location = (0, 0, -r*1.5); _link(lo, P); S["zl"][zone].append(lo)
    return P


def pennant(name, w, loc, rot=0.0):
    P = empty(name, loc); P.rotation_euler = (0, math.radians(rot), 0); s = w/1125
    fm = im("pennant_tex", "pennant_src.png", rough=0.85)
    def poly(nm, pts, y, th=0.03):
        n = len(pts); f = lambda p: ((p[0]-145)*s - w/2, (375-p[1])*s)
        V = [(f(p)[0], y, f(p)[1]) for p in pts] + [(f(p)[0], y+th, f(p)[1]) for p in pts]
        F = [tuple(range(n))[::-1]] + [(i, (i+1) % n, (i+1) % n+n, i+n) for i in range(n)]
        mesh(nm, V, F, fm, P, smooth=False, uv=[(p[0]/1344, 1-p[1]/720) for p in pts]*2)
    poly(name+"_felt", [(196, 142), (245, 86), (1312, 252), (1312, 298), (196, 676)], 0)
    poly(name+"_strip", [(148, 68), (185, 66), (187, 686), (148, 688)], -0.02)
    for k, q in enumerate(([(22, 142), (140, 155), (140, 180), (22, 172)], [(24, 212), (112, 186), (130, 200), (24, 238)], [(22, 553), (140, 562), (140, 588), (22, 582)], [(24, 622), (118, 594), (136, 605), (24, 650)])): poly(f"{name}_t{k}", q, -0.01)
    return P


def sweep(name, path, prof, m, panel=1.75, puff=0.10):
    """cushion: path [(x, y)] seen from above, prof [(out, z, puffweight)]; soft vertical channels every `panel`."""
    P = [Vector(p) for p in path]; V, F = [], []; acc = 0; n = len(prof)
    for i, p in enumerate(P):
        d = (P[min(i+1, len(P)-1)] - P[max(i-1, 0)]).normalized(); nr = Vector((-d.y, d.x)); acc += (p-P[i-1]).length if i else 0
        b = abs(math.sin(math.pi*acc/panel))**0.35
        for o, z, k in prof: V.append((p.x + nr.x*(o - puff*k*b), p.y + nr.y*(o - puff*k*b), z))
    for i in range(len(P)-1):
        for j in range(n-1): F.append((i*n+j, (i+1)*n+j, (i+1)*n+j+1, i*n+j+1))
    F += [tuple(range(n)), tuple((len(P)-1)*n+j for j in range(n))[::-1]]
    return mesh(name, V, F, m)


def booth(name, pts, top=2.5):
    red = pm("booth_red", "#961C17", 0.48, 0.08, noise=1, nscale=(1.3, 1.3, 1.3), dark="#7E1511", bump=0.12)
    path = []   # densify
    for a, b in zip(pts, pts[1:]):
        k = max(1, int((Vector(b)-Vector(a)).length/0.05)); path += [tuple(Vector(a).lerp(Vector(b), i/k)) for i in range(k)]
    path.append(pts[-1])
    arc = [(0.25+0.25*math.cos(t), top-0.25+0.25*math.sin(t), 0.6) for t in [math.pi - i*math.pi/8 for i in range(9)]]
    sweep(name+"_back", path, [(0.0, 1.0, 1), (0.0, 1.35, 1), (0.0, 1.8, 1), (0.0, top-0.4, 1)] + arc + [(0.5, 0.0, 0)], red)
    sweep(name+"_seat", path, [(-1.5, 0.0, 0), (-1.5, 0.95, 0), (-1.45, 1.12, .3), (-1.3, 1.22, -.5), (-0.7, 1.25, -.5), (0.1, 1.22, 0), (0.1, 0.0, 0)], red)


def U(hw, yb, yf, r, left=True, right=True):
    p = [(-hw, yf)] if left else []
    if left: p += [(-hw+r-r*math.cos(t), yb-r+r*math.sin(t)) for t in [i/14*math.pi/2 for i in range(15)]]
    else: p += [(-hw-1.0, yb)]
    if right: p += [(hw-r+r*math.sin(t), yb-r+r*math.cos(t)) for t in [i/14*math.pi/2 for i in range(15)]] + [(hw, yf)]
    else: p += [(hw+1.0, yb)]
    return p


def table(name, w, d, loc, col="#C99C6E", rot=0.0, box=False):
    T = empty(name, (loc[0], loc[1], 0)); T.rotation_euler = (0, 0, math.radians(rot)); m = pm("tabletop"+col, col, 0.5, 0.08)
    r = 0.22; V = []; cs = [(w/2-r, d/2-r, 0), (-w/2+r, d/2-r, 90), (-w/2+r, -d/2+r, 180), (w/2-r, -d/2+r, 270)]
    O = [(cx+r*math.cos(math.radians(a+t*11.25)), cy+r*math.sin(math.radians(a+t*11.25))) for cx, cy, a in cs for t in range(9)]; n = len(O); th = 0.34 if box else 0.2
    o = mesh(name+"_top", [(x, y, loc[2]-th) for x, y in O]+[(x, y, loc[2]) for x, y in O], [tuple(range(n))[::-1], tuple(range(n, 2*n))]+[(i, (i+1) % n, (i+1) % n+n, i+n) for i in range(n)], m, T, smooth=False)
    b = o.modifiers.new("b", "BEVEL"); b.width = 0.03; b.segments = 3; b.limit_method = "ANGLE"
    if box: rbox(name+"_base", (w*0.94, d*0.9, loc[2]-th), (0, 0, (loc[2]-th)/2), pm("tbase", "#5A3220", 0.5, 0.1), T, 0.04)
    else:
        cyl(name+"_leg", 0.16, loc[2]-.1, (0, 0, loc[2]/2-.05), pm("tleg", "#26201D", 0.4, 0.2), T); cyl(name+"_foot", 0.8, 0.08, (0, 0, 0.04), pm("tleg", "#26201D"), T)
    return T


# ---------------------------------------------------------------- props
def bao(name, r, parent, loc, seed=0):
    m = pm("dough", "#EFE3C8", 0.4, 0.12); m.node_tree.nodes["Principled BSDF"].inputs["Subsurface Weight"].default_value = 0.12
    prof = []
    for k in range(31):
        t = k/30; a = -1.2 + t*2.55; q = math.cos(a)*(1.0 if a < 0 else 1.0); prof.append((max(0.05, q)*r, (math.sin(a)*0.72+0.62)*r))
    prof = [(p[0]*(1-0.42*(k/30)**2.2), p[1]) for k, p in enumerate(prof)] + [(0.21*r, 1.33*r), (0.26*r, 1.40*r), (0.20*r, 1.45*r), (0.02*r, 1.38*r)]
    top = 1.45*r
    return lathe(name, prof, m, parent, loc, 96, lambda q, z, a: q*(1-0.30*max(0, z/top-0.22)**0.8*(1-abs(math.sin(7*a+seed+1.6*z/top))**0.8)))


def bao_plate(name, n, loc, R=0.85, r=0.27):
    P = empty(name, loc); w = pm("china", "#ECE8E0", 0.25, 0.4)
    lathe(name+"_p", [(0.0, 0.03), (R*0.55, 0.03), (R*0.62, 0.0), (R*0.72, 0.03), (R*0.97, 0.11), (R, 0.135), (R*0.97, 0.15), (R*0.72, 0.085), (0.0, 0.075)], w, P)
    lay = {2: [(-.29, 0), (.29, -.03)], 3: [(-.40, -.1), (.12, .22), (.42, -.12)], 4: [(-.42, .0), (.02, -.24), (.46, .1), (-.02, .34)]}[n]
    for k, (x, y) in enumerate(lay): bao(f"{name}_b{k}", r, P, (x*R/0.85, y*R/0.85, 0.05), k*1.3)
    return P


def cup(name, loc, r=0.27):
    P = empty(name, loc); w = pm("china", "#ECE8E0")
    lathe(name+"_c", [(0, 0), (r*.72, 0), (r*.74, .02), (r*.74, r*.42), (r*.97, r*.5), (r, r*.56), (r, r*1.75), (r*.96, r*1.8), (r*.88, r*1.75), (r*.86, r*.8), (0, r*.7)], w, P)
    lathe(name+"_t", [(0, r*1.45), (r*.87, r*1.45)], pm("tea", "#6B3312", 0.1, 0.5), P); return P


def teapot(name, loc, tilt=0.0, s=1.0):
    """big white diner teapot; spout to -X. origin = body centre."""
    P = empty(name, loc); P.rotation_euler = (0, math.radians(tilt), 0); P.scale = (s, s, s); w = pm("china", "#ECE8E0")
    lathe(name+"_b", [(0, -.62), (.5, -.62), (.52, -.6), (.52, -.5), (.68, -.47), (.70, -.42), (.56, .42), (.53, .48), (.40, .50), (0, .5)], w, P)
    lathe(name+"_l", [(.45, .49), (.44, .53), (.34, .60), (.14, .66), (.10, .70), (.13, .76), (.13, .82), (.08, .87), (0, .88)], w, P)
    tube(name+"_s", [(-.50, 0, -.32), (-.86, 0, -.22), (-1.0, 0, .12), (-1.2, 0, .30)], [.2, .15, .105, .085], w, P)
    tube(name+"_h", [(.60, 0, .28), (.95, 0, .30), (.98, 0, -.12), (.66, 0, -.28)], .07, w, P); return P


def test_sheet(name, parent, loc=(0, 0, 0)):
    from PIL import Image, ImageDraw, ImageFont
    p = os.path.join(TEX, "test_sheet.png"); i = Image.new("RGB", (300, 440), "#F3EFC0"); d = ImageDraw.Draw(i)
    f = lambda k: ImageFont.truetype("C:/Windows/Fonts/comicbd.ttf", k)
    d.text((40, 40), "Test", font=f(80), fill="#15130F"); d.line((30, 150, 270, 142), fill="#15130F", width=6)
    for y, x in ((190, 150), (245, 200), (300, 130)): d.line((40, y, x, y-3), fill="#15130F", width=6)
    d.text((185, 280), "A+", font=f(58), fill="#B3201A"); d.text((40, 370), "* * * * *", font=f(44), fill="#15130F"); i.save(p)
    _M.pop("sheet", None); return quad(name, 0.62, 0.9, loc, im("sheet", "test_sheet.png", rough=0.8), parent)


# ---------------------------------------------------------------- room shell
def shell(S, zone, x0, CE=8.6, Y=12.0):
    plaster = pm("plaster", "#CB9670", 0.85, noise=1, nscale=(.5, .5, .5), dark="#BE8A64", bump=0.05); dark = pm("darkwood", "#4A2818", 0.45, 0.2, noise=1, nscale=(1.2, 6, 6), dark="#371C10")
    red = pm("colwood", "#7A4630", 0.5, 0.12, noise=1, nscale=(7, 7, .3), dark="#5E3322", bump=0.06)
    W = 30
    quad(f"wall_{zone}", W, CE, (x0, Y, CE/2), plaster); rbox(f"wains_{zone}", (W, .2, 2.6), (x0, Y-.1, 1.3), dark, None, .03); rbox(f"wrail_{zone}", (W, .35, .25), (x0, Y-.2, 2.7), dark, None, .04); rbox(f"crown_{zone}", (W, .4, .5), (x0, Y-.2, CE-.6), dark, None, .05)
    # tiled ceiling
    c = mesh(f"ceil_{zone}", [(x0-W/2, -14, CE), (x0+W/2, -14, CE), (x0+W/2, Y, CE), (x0-W/2, Y, CE)], [(3, 2, 1, 0)], pm("ceil", "#D8B486", 0.9), smooth=False); c.visible_shadow = False
    V, F = [], []
    def bar(a0, b0, a1, b1):
        k = len(V); V.extend([(a0, b0, CE-.05), (a1, b0, CE-.05), (a1, b1, CE-.05), (a0, b1, CE-.05)]); F.append((k+3, k+2, k+1, k))
    for i in range(12): bar(x0-W/2+i*2.6, -14, x0-W/2+i*2.6+.09, Y)
    for i in range(18): bar(x0-W/2, -14+i*1.5, x0+W/2, -14+i*1.5+.09)
    g = mesh(f"cgrid_{zone}", V, F, pm("cgrid", "#A97C50", 0.8), smooth=False); g.visible_shadow = False
    # check floor
    fm = pm("floor", "#E3CFA4", 0.3, 0.2); N, L = fm.node_tree.nodes, fm.node_tree.links
    if "Checker Texture" not in N:
        ch = N.new("ShaderNodeTexChecker"); ch.inputs["Scale"].default_value = 1/1.3; ch.inputs[1].default_value = hexc("#E3CFA4")+(1,); ch.inputs[2].default_value = hexc("#3A302B")+(1,)
        tc = N.new("ShaderNodeTexCoord"); L.new(tc.outputs["Object"], ch.inputs[0]); L.new(ch.outputs[0], N["Principled BSDF"].inputs["Base Color"])
    mesh(f"floor_{zone}", [(x0-W/2, -14, -.001), (x0+W/2, -14, -.001), (x0+W/2, Y, -.001), (x0-W/2, Y, -.001)], [(0, 1, 2, 3)], fm, smooth=False)
    return plaster, dark, red


def build_room(E_=None):
    S = {"zl": {"booth": [], "kitchen": []}, "groups": {}}
    CE, Y = 7.2, 12.0
    # ---- booth zone
    pl, dark, colw = shell(S, "booth", 0, CE, Y)
    rbox("part_b", (18, .3, 2.5), (0, 2.75, 1.25), dark, None, .03); rbox("rail_b", (18, .55, .5), (0, 2.75, 2.72), dark, None, .05)
    rbox("column_b", (3.3, .9, CE), (.25, 3.1, CE/2), colw, None, .06); S["pennant"] = pennant("pennantA", 2.7, (.40, 2.60, 4.35))
    before = set(bpy.data.objects); booth("boothU", U(4.3, 2.4, -3.2, 1.7)); mid = set(bpy.data.objects); booth("boothS", U(7, 2.4, -3, 1, False, False)); after = set(bpy.data.objects)
    S["groups"]["U"] = list(mid-before); S["groups"]["straight"] = list(after-mid)
    for k, (f, w, h, x, z) in enumerate((("scroll_red.png", .95, 2.6, -8.0, 5.1), ("scroll1.png", .8, 1.2, -9.4, 4.4), ("scroll1.png", 1.0, 1.5, 6.3, 4.9), ("scroll1.png", .8, 1.2, 4.6, 5.6), ("scroll_red.png", .9, 2.5, 10.5, 5.2), ("scroll1.png", .7, 1.1, -3.2, 5.0))): quad(f"scr{k}", w, h, (x, Y-.05, z), im("t_"+f, f), rot=0)
    for k, x in enumerate((-5.9, 8.4)): rbox(f"pf{k}", (2.3, .15, 3.1), (x, Y-.1, 4.8), dark, None, .04); quad(f"pi{k}", 1.95, 2.7, (x, Y-.2, 4.8), im("t_pic", "picture_clean.png"))
    # low beam across the far room + a second booth row at depth
    rbox("beam_b", (30, .5, .45), (0, 8, CE-.25), dark, None, .05)
    for k, (x, y, z, r) in enumerate(((-2.75, .9, 5.35, .72), (-4.6, 7.2, 4.9, .78), (-1.75, 5.0, 5.2, .70), (6.9, 5.5, 5.4, .72), (3.1, 6.0, 5.6, .8), (-9.0, 8.5, 5.7, .8), (10, 9, 5.7, .8))): lantern(k, x, y, z, r, S, "booth", CE)
    # ---- kitchen zone
    X = KX; shell(S, "kitchen", X, CE, Y)
    rbox("part_k", (12, .3, 2.6), (X+4.3, 2.75, 1.3), dark, None, .03); rbox("rail_k", (12, .55, .5), (X+4.3, 2.75, 2.82), dark, None, .05)
    booth("boothK", [(X-1.7, 2.4), (X+10, 2.4)], 2.6)
    rbox("column_k", (2.7, .9, CE), (X+4.0, 3.1, CE/2), colw, None, .06); pennant("pennantK", 2.5, (X+3.95, 2.6, 5.15), 3)
    rbox("column_k2", (.9, .9, CE), (X+2.0, 8.2, CE/2), colw, None, .06)
    # open kitchen: opening in front of the far wall
    tile = pm("ktile", "#E9E4DA", 0.25, 0.4); N, L = tile.node_tree.nodes, tile.node_tree.links; br = N.new("ShaderNodeTexBrick"); br.inputs["Scale"].default_value = 1.6; br.inputs["Color1"].default_value = hexc("#EDE8DE")+(1,); br.inputs["Color2"].default_value = hexc("#E2DCD0")+(1,); br.inputs["Mortar"].default_value = hexc("#B9AE9C")+(1,)
    tc = N.new("ShaderNodeTexCoord"); mp = N.new("ShaderNodeMapping"); mp.inputs["Rotation"].default_value = (math.radians(90), 0, 0); L.new(tc.outputs["Object"], mp.inputs[0]); L.new(mp.outputs[0], br.inputs[0]); L.new(br.outputs[0], N["Principled BSDF"].inputs["Base Color"])
    kx = X-3.2; quad("kback", 9.4, 3.2, (kx, Y-.3, 4.2), tile); steel = pm("steel", "#9A9C9E", 0.3, 0.1); steel.node_tree.nodes["Principled BSDF"].inputs["Metallic"].default_value = .7
    rbox("counter", (9.6, 1.4, 2.8), (kx, 9.3, 1.4), pm("counterb", "#5A3220", 0.5, .1), None, .05); rbox("ctop", (9.9, 1.6, .16), (kx, 9.3, 2.88), pm("ctop", "#C48A55", 0.35, .2), None, .04)
    rbox("hood", (3.2, 1.0, 1.1), (kx-2.9, Y-.8, 4.9), steel, None, .1); rbox("stove", (3.0, .9, .9), (kx-2.9, 10.6, 3.2), steel, None, .05); rbox("shelf", (3.6, .5, .08), (kx+2.2, Y-.6, 3.95), pm("shelfm", "#6F8790", .4), None, .02)
    for k, c in enumerate(("#D8B422", "#5D7080", "#B53222", "#6E7F88", "#C9C3B8", "#52606A")): cyl(f"bot{k}", .15, .55, (kx+.8+k*.55, Y-.6, 4.27), pm(f"botm{k}", c, .35, .3)); cyl(f"botc{k}", .06, .2, (kx+.8+k*.55, Y-.6, 4.62), pm(f"botm{k}c", "#B53222" if k % 2 == 0 else "#33302E"))
    rbox("machine", (.9, .7, .9), (kx+2.6, 9.6, 3.4), pm("mach", "#211F1E", .3, .3), None, .06)
    # background cook: simple bust (black hair, red apron)
    cy = 10.4; rbox("cookb", (1.05, .6, 1.3), (kx+1.5, cy, 3.1), pm("cookw", "#E8E1D4", .6), None, .08); rbox("cooka", (.7, .1, 1.1), (kx+1.4, cy-.32, 3.0), pm("cookr", "#A8201C", .6), None, .03); rbox("cookh", (.8, .7, .75), (kx+1.4, cy, 4.1), pm("cooks", "#EDB98F", .45), None, .12)
    for k in range(14): E.sphere(f"cookhair{k}", .24, (kx+1.55+.42*math.cos(k*2.4)*(.4+.6*(k % 3)/2), cy+.1+.3*math.sin(k*2.4), 4.35+.12*(k % 4)), pm("cookk", "#1C1A1C", .5))
    # awning + menu boards
    aw = pm("awn", "#6E1610", .65, noise=1, nscale=(1, 1, 1), dark="#5C110C")
    for k in range(27):
        x = kx-4.9+k*.375; o = rbox(f"awn{k}", (.385 if k % 3 else .24, 2.1, .16 if k % 3 else .26), (x, 8.3, 6.45), aw, None, .05); o.rotation_euler = (math.radians(33), 0, 0)
    rbox("awnlip", (10.3, .2, .22), (kx, 7.45, 5.85), aw, None, .04)
    for k in range(6):
        x = kx-4.1+k*1.62; rbox(f"mb{k}", (1.58, .16, 1.2), (x, 8.55, 5.15), pm("mbred", "#C3281E", .4, emit=.25), None, .04); quad(f"mi{k}", 1.4, 1.02, (x, 8.45, 5.15), im(f"menu{k % 3}", f"menu{k % 3}.png", emit=1.0))
    for k, (f, w, h, x, z) in enumerate((("scroll1.png", .75, 1.7, -9.0, 5.0), ("scroll_red.png", .9, 2.0, 4.0, 4.7), ("scroll1.png", .7, 1.0, 3.0, 4.2), ("scroll1.png", .7, 1.0, 5.0, 4.0))): quad(f"kscr{k}", w, h, (X+x, Y-.05, z), im("t_"+f, f))
    booth("boothFar", [(X-12, 7.5), (X-7.6, 7.5)], 3.0); table("tabFar", 2.6, 2.0, (X-9.3, 5.4, 2.1), "#B98A5C")
    for k, (x, y, z, r) in enumerate(((1.0, 1.6, 5.55, .72), (.55, 5.0, 5.35, .78), (.1, 8.6, 5.2, .8), (-6.6, 4.8, 5.15, .72), (-7.2, 2.0, 5.3, .62), (7.4, 6, 5.0, .7))): lantern(20+k, X+x, y, z, r, S, "kitchen", CE)
    # ---- lights
    def light(zone, nm, kind, loc, rot, e, col, size=1):
        ld = bpy.data.lights.new(nm, kind); ld.energy = e; ld.color = col
        if kind == "AREA": ld.size = size
        else: ld.angle = math.radians(size)
        lo = bpy.data.objects.new(nm, ld); lo.location = loc; lo.rotation_euler = [math.radians(a) for a in rot]; _link(lo); S["zl"][zone].append(lo); return lo
    for zone, x in (("booth", 0), ("kitchen", X)):
        light(zone, "key_"+zone, "SUN", (x-5, -8, 12), (48, 0, -32), 2.2, (1, .92, .84), 28)
        light(zone, "top_"+zone, "AREA", (x, 1.0, CE-.3), (0, 0, 0), 260, (1, .82, .62), 8)
        light(zone, "far_"+zone, "AREA", (x, 7.6, CE-.4), (14, 0, 0), 520, (1, .78, .55), 9)
    light("kitchen", "kitch", "AREA", (kx, 10.2, 5.9), (15, 0, 0), 260, (1, .95, .88), 5)
    w = bpy.context.scene.world.node_tree.nodes["Background"]; w.inputs[0].default_value = (.95, .74, .58, 1); w.inputs[1].default_value = .25
    return S


def set_zone(S, zone, booth_kind="U"):
    for z, ls in S["zl"].items():
        for l in ls: l.hide_render = z != zone
    for k, os_ in S["groups"].items():
        for o in os_: o.hide_render = k != booth_kind

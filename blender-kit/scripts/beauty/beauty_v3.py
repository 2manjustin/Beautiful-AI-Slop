"""beauty_v3.py - copy of BEAUTY/beauty.py for Episode 2 V3. Differences to the locked file:
  1. the warm outline light (rim) no longer mirrors in the clothes and stands lower: it burnt the top of Leo's shoulder to white (measured: on that patch this lamp alone gave 1.35 red, everything together 1.27)
  2. booth leather: broader, weaker sheen, so the blue jacket no longer shows as a violet patch on the red back
beauty.py - look upgrades as switches on a FINISHED scene file (figures, faces, poses, cameras and timing are never touched).
  python beauty.py "SHOT:LEVEL[:tag[:off=a,b or only=a,b]] ..."        scenes/SHOT/<code>.blend -> build/SHOT_<tag>/pack + built.json
LEVEL: base (nothing, for the 'before' picture) | richer | allout
Switches: rig (shaped key, less flat fill, rim and cool edge on the figures only)   pools (room paint falls dark away from the lanterns, bright near them)
  gloss (floor, table, leather, steel, hair: sharper sheen, faint wear)   halo (soft glow round lanterns)   pool (warm lamp over the table)   beam (visible soft shaft)
  dust   steam   sway (lanterns swing 1 degree)   dof   dress (tea, stickers on the laptop lid; tickets, soap, tools in the kitchen)   kitchen (colder tiles, warm back light, steam)
Everything visible is shading or plain geometry without random light, so it cannot flicker by itself; all motion is a sum of slow sines of the frame number."""
import sys, os, json, math, glob, time
import bpy
from mathutils import Vector, Matrix, Euler
from bpy_extras.object_utils import world_to_camera_view as WCV
H = os.path.dirname(os.path.dirname(os.path.abspath(__file__))).replace("\\", "/") + "/BEAUTY"; V = lambda *a: Vector(a); FPS = 24
ALL = "rig pools gloss halo pool beam dust steam sway dof dress kitchen".split()
#               richer  allout
P = dict(fill=(0.62, 0.42, 0.5), key=(1.12, 1.22, 1.2), keysize=(3.4, 2.6, 4.4), rim=(2.0, 3.0, 2.3), edge=(170, 300, 270), amb=(0.8, 0.62, 0.8), base=(0.62, 0.46, 0.37), gain=(0.62, 0.85, 1.0), reach=(2.7, 2.5, 2.6), wood=(0.62, 0.42, 0.55), paper=(0.85, 0.72, 0.72), lan=(2.0, 3.0, 3.2), halo=(0.16, 0.27, 0), lamp=(260, 420, 640), beam=(0.035, 0.065, 0.0), dust=(0, 46, 0), steam=(0.2, 0.3, 0.24), sway=(0.7, 1.1, 0.9), fst=(0.8, 0.6, 0.7), tile=((0.8, 0.92, 0.96), (0.62, 0.82, 0.9), (0.80, 0.85, 0.93)), back=(330, 560, 420), soft=(1.0, 1.0, 1.0))
GLOSS = {'k_floor': ((0.24, 0.3), (0.17, 0.42), (0.17, 0.42)), 'table_tan': ((0.32, 0.25), (0.25, 0.35), (0.24, 0.36)), 'tabletop_': ((0.36, 0.2), (0.3, 0.3), (0.32, 0.28)), 'table_brown': ((0.3, 0.28), (0.24, 0.38), (0.24, 0.38)), 'booth_leather': ((0.33, 0.32), (0.28, 0.42), (0.43, 0.15)), 'hair_black': ((0.42, 0.1), (0.37, 0.18), (0.5, 0.0)), 'kit_silver': ((0.28, 0.15), (0.24, 0.2), (0.22, 0.25)), 'sink_steel': ((0.25, 0.15), (0.2, 0.22), (0.22, 0.2)), 'k2_tile': ((0.3, 0.25), (0.22, 0.38), (0.25, 0.32)), 'plate': ((0.22, 0.4), (0.16, 0.55), (0.2, 0.45)), 'k_column': ((0.46, 0.14), (0.4, 0.22), (0.4, 0.22)), 'k2_redband': ((0.35, 0.25), (0.28, 0.35), (0.3, 0.3)), 'kit_wok': ((0.3, 0.2), (0.24, 0.3), (0.27, 0.25)), 'door_red': ((0.4, 0.2), (0.34, 0.3), (0.36, 0.25))}
SHOT = {"8": dict(fill=.95, key=1.45, base=.60, wood=.8), "2b": dict(fill=.70, key=1.40)}      # level "look": shots far from the lanterns need more
RIM = tuple(float(x) for x in os.environ.get("RIM", "1.5,.8").split(",")); EDGE = tuple(float(x) for x in os.environ.get("EDGE", "1.5,1.0").split(","))      # height over the faces, strength against the locked look
WEAR = ("k_floor", "table_tan", "sink_steel", "kit_silver")


def bsdf(m): return next((n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED"), None) if m and m.use_nodes else None
def link(o, parent=None): bpy.context.scene.collection.objects.link(o); o.parent = parent; return o
def math_(nt, op, a, b=None, c=None):
    n = nt.nodes.new("ShaderNodeMath"); n.operation = op
    for i, x in enumerate((a, b, c)):
        if x is None: continue
        if isinstance(x, (int, float)): n.inputs[i].default_value = x
        else: nt.links.new(x, n.inputs[i])
    return n.outputs[0]
def times(nt, sock, k):
    """whatever feeds a colour input, multiplied by k (tuple, number or value socket)"""
    n = nt.nodes.new("ShaderNodeVectorMath"); n.operation = "MULTIPLY"
    if sock.links: nt.links.new(sock.links[0].from_socket, n.inputs[0])
    else: n.inputs[0].default_value = sock.default_value[:3]
    if isinstance(k, tuple): n.inputs[1].default_value = k
    elif isinstance(k, (int, float)): n.inputs[1].default_value = (k,) * 3
    else: nt.links.new(k, n.inputs[1])
    nt.links.new(n.outputs[0], sock)
def camera_only(o): o.visible_shadow = o.visible_diffuse = o.visible_glossy = o.visible_transmission = o.visible_volume_scatter = False; return o
def tree(o): return [o, *o.children_recursive]
def glow_mat(name, col, build):
    """adds light on top of what is behind it: no shading, no noise. build(nt) -> strength socket"""
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); out = nt.nodes.new("ShaderNodeOutputMaterial"); add = nt.nodes.new("ShaderNodeAddShader"); e = nt.nodes.new("ShaderNodeEmission"); t = nt.nodes.new("ShaderNodeBsdfTransparent")
    e.inputs[0].default_value = (*col, 1); nt.links.new(build(nt), e.inputs[1]); nt.links.new(e.outputs[0], add.inputs[0]); nt.links.new(t.outputs[0], add.inputs[1]); nt.links.new(add.outputs[0], out.inputs[0]); m.cycles.emission_sampling = "NONE"; return m
def facing(nt, power):
    """1 in the middle of a round shape, 0 at its outline; nothing on back faces"""
    g = nt.nodes.new("ShaderNodeNewGeometry"); d = nt.nodes.new("ShaderNodeVectorMath"); d.operation = "DOT_PRODUCT"; nt.links.new(g.outputs["Normal"], d.inputs[0]); nt.links.new(g.outputs["Incoming"], d.inputs[1]); return math_(nt, "MULTIPLY", math_(nt, "POWER", math_(nt, "MAXIMUM", d.outputs["Value"], 0.), power), math_(nt, "SUBTRACT", 1., g.outputs["Backfacing"]))
def mesh(name, verts, faces, mat, smooth=True, uv=None):
    me = bpy.data.meshes.new(name); me.from_pydata([tuple(v) for v in verts], [], faces); me.update(); me.materials.append(mat); [setattr(p, "use_smooth", smooth) for p in me.polygons]
    if uv:
        u = me.uv_layers.new(name="UVMap").data
        for l in me.loops: u[l.index].uv = uv[l.vertex_index]
    return link(bpy.data.objects.new(name, me))
def ball(name, r, mat, seg=48, rings=24):
    vs = [V(0, 0, r)] + [V(r * math.sin(math.pi * i / rings) * math.cos(2 * math.pi * j / seg), r * math.sin(math.pi * i / rings) * math.sin(2 * math.pi * j / seg), r * math.cos(math.pi * i / rings)) for i in range(1, rings) for j in range(seg)] + [V(0, 0, -r)]; n = len(vs) - 1
    fs = [(0, 1 + j, 1 + (j + 1) % seg) for j in range(seg)] + [(1 + (i - 1) * seg + j, 1 + i * seg + j, 1 + i * seg + (j + 1) % seg, 1 + (i - 1) * seg + (j + 1) % seg) for i in range(1, rings - 1) for j in range(seg)] + [(n, 1 + (rings - 2) * seg + (j + 1) % seg, 1 + (rings - 2) * seg + j) for j in range(seg)]; return mesh(name, vs, fs, mat)
def spot(name, loc, at, e, deg, col, size=.35, blend=1.):
    l = bpy.data.lights.new(name, "SPOT"); l.energy = e; l.spot_size = math.radians(deg); l.spot_blend = blend; l.shadow_soft_size = size; l.color = col; o = link(bpy.data.objects.new(name, l)); o.location = loc; o.rotation_euler = (Vector(at) - Vector(loc)).to_track_quat("-Z", "Y").to_euler(); o.visible_camera = False; return o
def area(name, loc, at, e, size, col):
    l = bpy.data.lights.new(name, "AREA"); l.energy = e; l.size = size; l.color = col; o = link(bpy.data.objects.new(name, l)); o.location = loc; o.rotation_euler = (Vector(at) - Vector(loc)).to_track_quat("-Z", "Y").to_euler(); o.visible_camera = o.visible_glossy = False; return o


class Look:
    def __init__(s, shot, level, on):
        s.shot, s.on, s.i = shot, on, {"richer": 0, "allout": 1, "look": 2}[level]; s.sc = bpy.context.scene; s.N = s.sc.frame_end; s.cam = s.sc.camera; s.log = {}; s.kitchen_shot = shot == "6"
        s.sc.frame_set(s.N // 2); bpy.context.view_layer.update(); s.figs = [o for o in s.sc.objects if o.name.endswith("_root") and o.name.split("_")[0] in ("TEEN", "MOM", "GRANDPA", "GRANDMA", "GIRL")]
        s.heads = [(lambda b: sum(b, V(0, 0, 0)) / len(b))([o.matrix_world @ Vector(c) for c in o.bound_box]) for o in s.sc.objects if o.name.endswith("_headm")]; s.eye = s.cam.matrix_world.translation.copy(); s.mid = sum(s.heads, V(0, 0, 0)) / len(s.heads) if s.heads else s.eye + s.cam.matrix_world.to_quaternion() @ V(0, 0, -5)
        s.lans = [o for o in s.sc.objects if o.type == "EMPTY" and o.name[:3] == "lan" and o.name[3:].isdigit()]
    def p(s, k): return SHOT.get(s.shot, {}).get(k, P[k][s.i]) if s.i == 2 else P[k][s.i]
    def lan_ball(s, l):
        q = next(o for o in l.children_recursive if o.name.endswith("_paper")); b = [q.matrix_world @ Vector(c) for c in q.bound_box]; c = sum(b, V(0, 0, 0)) / 8; return c, max(abs(x.x - c.x) for x in b), q
    def seen(s, w, m=.25):
        """inside the picture (with a margin) at the first, middle or last frame"""
        for f in (1, s.N // 2, s.N):
            s.sc.frame_set(f); v = WCV(s.sc, s.cam, w)
            if -m < v.x < 1 + m and -m < v.y < 1 + m and v.z > .3: return True
        return False
    def frame_axes(s): f = s.mid - s.eye; f.z = 0; f.normalize(); return f, V(f.y, -f.x, 0)

    def rig(s):
        """key stays where it was approved but harder and stronger, flat fill goes down; rim and a cool edge light touch figures and what they hold only (light linking), so the room keeps its own light"""
        L = {n: s.sc.objects[n] for n in ("key", "fill", "rim")}; L["key"].data.energy *= s.p("key"); L["key"].data.size = s.p("keysize"); L["fill"].data.energy *= s.p("fill"); L["rim"].data.energy *= s.p("rim"); L["rim"].data.size = 1.8
        c = bpy.data.collections.new("beauty_figures"); hr = s.hair = bpy.data.collections.new("beauty_hair"); names = ("essay_laptop0", "sponge0", "plate0", "plate_stack0", "plate_stack1", "foam0")
        for r in [*s.figs, *[o for o in s.sc.objects if o.name in names]]:
            for o in tree(r):
                q = hr if s.i == 2 and "_hair" in o.name else c
                if o.type == "MESH" and o.name not in q.objects: q.objects.link(o)
        if not len(c.objects): s.sc.world.node_tree.nodes["Background"].inputs[1].default_value *= s.p("amb"); s.log["rig"] = "nobody in the picture"; return
        f, r = s.frame_axes(); e = area("edge_cool", s.mid + f * 4.6 + r * -4.2 + V(0, 0, 2.6), s.mid + V(0, 0, -.5), s.p("edge"), 1.8, (.56, .74, 1.0))
        for o in (L["rim"], e): o.light_linking.receiver_collection = c
        if s.i == 2:
            both = bpy.data.collections.new("beauty_blockers"); [both.objects.link(o) for q in (c, hr) for o in q.objects]      # walls and pennant column must not cut these lights off
            for o in (L["rim"], e): o.light_linking.blocker_collection = both
            L["rim"].data.color = (1., .66, .38)
            for o, side, z, k in ((L["rim"], 1, RIM[0], (.45 if s.kitchen_shot else 1.) * RIM[1]), (e, -1, EDGE[0], (.7 if s.kitchen_shot else 1.15) * EDGE[1])):      # from the side and a little behind, so the light draws the outline the camera sees
                o.location = s.mid + f * 2.5 + r * side * 4.6 + V(0, 0, z); o.rotation_euler = (s.mid - o.location).to_track_quat("-Z", "Y").to_euler(); o.data.energy *= k
            L["rim"].visible_glossy = False
            for n, src, k, col in (("hair_warm", L["rim"], .30 / RIM[1], (1., .80, .62)), ("hair_cool", e, .28 / EDGE[1], (.78, .87, 1.))): q = area(n, src.location + V(0, 0, {"hair_warm": 3.0 - RIM[0], "hair_cool": 2.2 - EDGE[0]}[n]), s.mid, src.data.energy * k, 5.0, col); q.visible_glossy = True; q.light_linking.receiver_collection = hr; q.light_linking.blocker_collection = both
        w = s.sc.world.node_tree.nodes["Background"]; w.inputs[1].default_value *= s.p("amb"); s.log["rig"] = f"{len(c.objects)} linked meshes"
    def not_hair(s, *lamps):
        """these lamps light everything except hair"""
        if s.i != 2 or not getattr(s, "hair", None) or not len(s.hair.objects): return
        x = bpy.data.collections.new("beauty_not_hair"); [x.objects.link(o) for o in s.hair.objects]
        for q in x.collection_objects: q.light_linking.link_state = "EXCLUDE"
        for l in lamps: l.light_linking.receiver_collection = x
    def pools(s):
        """the room is painted light: multiply the paint by (dark base + glow round every lantern), in one shared node group"""
        g = bpy.data.node_groups.new("beauty_pools", "ShaderNodeTree"); g.interface.new_socket("k", in_out="OUTPUT", socket_type="NodeSocketVector"); out = g.nodes.new("NodeGroupOutput"); geo = g.nodes.new("ShaderNodeNewGeometry"); tot = None; near = sorted((s.lan_ball(l) for l in s.lans), key=lambda q: (q[0] - s.mid).length)[:12]
        for c, r, _ in near:
            d = g.nodes.new("ShaderNodeVectorMath"); d.operation = "DISTANCE"; g.links.new(geo.outputs["Position"], d.inputs[0]); d.inputs[1].default_value = c; R = s.p("reach") * (.6 + r); x = math_(g, "DIVIDE", d.outputs["Value"], R); x = math_(g, "EXPONENT", math_(g, "MULTIPLY", math_(g, "MULTIPLY", x, x), -1.)); tot = x if tot is None else math_(g, "ADD", tot, x)
        tot = math_(g, "MINIMUM", tot, 1.15); mx = g.nodes.new("ShaderNodeMix"); mx.data_type = "VECTOR"; mx.clamp_factor = False; g.links.new(tot, mx.inputs[0]); b = s.p("base"); k = b + s.p("gain"); mx.inputs[4].default_value = (b, b * .90, b * (.84 if s.i < 2 else 1.25)); mx.inputs[5].default_value = (k, k * .97, k * .90); g.links.new(mx.outputs[1], out.inputs[0]); n = 0
        for m in bpy.data.materials:
            q = bsdf(m)
            if not q: continue
            if m.name.startswith(("paint_wall", "paint_ceil")) or (m.name.startswith("k_") and m.name[:7] not in ("k_floor", "k_chair")):
                u = m.node_tree.nodes.new("ShaderNodeGroup"); u.node_tree = g; times(m.node_tree, q.inputs["Emission Color"], u.outputs[0]); times(m.node_tree, q.inputs["Base Color"], u.outputs[0]) if m.name.startswith("paint_") else None; n += 1
                if m.name.startswith("k_"): q.inputs["Emission Strength"].default_value *= (s.p("wood") + 1) / 1.6
            elif m.name.startswith("paper_kit") : q.inputs["Emission Strength"].default_value *= s.p("paper")
        for o in s.sc.objects:
            if o.type == "LIGHT" and o.name.startswith("lan"): o.data.energy *= s.p("lan"); o.data.shadow_soft_size = max(o.data.shadow_soft_size, .3)
            if s.i == 2 and o.type == "LIGHT" and o.data.type == "SPOT" and o.name.startswith("down"): o.visible_glossy = False; o.data.energy *= .62      # ceiling spots light the floor softly and never mirror as a white dot
        if s.i == 2:
            for o in s.sc.objects:
                if "glow" in o.keys() and o.type == "MESH" and o.name.startswith("lan"): o["glow"] = o["glow"] * 1.18
        s.log["pools"] = f"{n} materials, {len(near)} lanterns"
    def gloss(s):
        n = []
        for m in bpy.data.materials:
            q = bsdf(m); k = next((k for k in GLOSS if m.name.startswith(k)), None)
            if not q or not k: continue
            r, c = GLOSS[k][s.i]; q.inputs["Coat Weight"].default_value = c; q.inputs["Coat Roughness"].default_value = .16 if k in ("k_floor", "plate", "k2_tile") else .24; n.append(m.name)
            if s.i == 2 and k == "k_floor": q.inputs["Coat Weight"].default_value = .45; q.inputs["Coat IOR"].default_value = 1.5; q.inputs["Coat Roughness"].default_value = .38; r = .40      # soft, broad sheen: no separate coloured spots
            if k in WEAR:      # broad smears and fine scratches in the polish, fixed to the object
                nt = m.node_tree; tc = nt.nodes.new("ShaderNodeTexCoord"); a = nt.nodes.new("ShaderNodeTexNoise"); a.inputs["Scale"].default_value = 1.7; a.inputs["Detail"].default_value = 3; nt.links.new(tc.outputs["Object"], a.inputs["Vector"]); mr = nt.nodes.new("ShaderNodeMapRange"); mr.inputs["From Min"].default_value, mr.inputs["From Max"].default_value = .35, .65; mr.inputs["To Min"].default_value, mr.inputs["To Max"].default_value = r * .82, r * 1.45; nt.links.new(a.outputs["Fac"], mr.inputs["Value"]); nt.links.new(mr.outputs[0], q.inputs["Roughness"])
            elif not q.inputs["Roughness"].links: q.inputs["Roughness"].default_value = r
        s.log["gloss"] = n
    def halo(s):
        if not s.p("halo"): return
        m = glow_mat("beauty_halo", (1., .36, .12), lambda nt: math_(nt, "MULTIPLY", facing(nt, 3.2), s.p("halo"))); n = 0
        for l in s.lans:
            c, r, q = s.lan_ball(l)
            if not s.seen(c) or q.hide_render or not q.visible_camera: continue
            o = camera_only(ball("halo_" + l.name, r * 2.7, m)); w = o.matrix_world.copy(); o.location = c; bpy.context.view_layer.update(); o.parent = l; o.matrix_parent_inverse = l.matrix_world.inverted(); n += 1
        s.sc.cycles.transparent_max_bounces = max(16, s.sc.cycles.transparent_max_bounces); s.log["halo"] = n
    def lamp_place(s):
        if s.kitchen_shot: return V(-40.1, .9, 6.9), V(-40.0, .1, 2.2)
        t = s.sc.objects["table_hero_top"]; b = [t.matrix_world @ Vector(c) for c in t.bound_box]; c = sum(b, V(0, 0, 0)) / 8; return V(c.x - .5, c.y + .9, 6.9), V(c.x, c.y - .1, 2.0)
    def pool(s):
        a, b = s.lamp_place(); q = spot("table_lamp", a, b, s.p("lamp"), 46, (1., .80, .56), .30); q.visible_glossy = s.i < 2; s.not_hair(q); s.log["pool"] = [round(x, 2) for x in a]
        if s.i == 2 and not s.kitchen_shot: q = spot("sign_washer", (.45, 1.75, 6.8), (.45, 3.34, 4.7), 230, 74, (1., .74, .46), .3); q.visible_glossy = False; s.not_hair(q)      # warm pool on the wood round the pennant
        if s.i == 2 and s.shot == "8": f, r = s.frame_axes(); q = spot("door_washer", s.eye + f * 2.0 + V(0, 0, 2.6), s.mid - f * 2.0 + V(0, 0, 1.6), 170, 80, (1., .72, .42), .4); q.visible_glossy = False; s.not_hair(q)      # warm pool on the wall over the door
    def beam(s):
        if not s.p("beam"): return
        """a cone of lit air: bright in its middle, nothing at its edge, fading towards the floor"""
        a, b = s.lamp_place(); L = (b - a).length; r0, r1 = .22, 1.75; n = 64
        def k(nt): tc = nt.nodes.new("ShaderNodeUVMap"); sp = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(tc.outputs[0], sp.inputs[0]); v = sp.outputs[1]; return math_(nt, "MULTIPLY", math_(nt, "MULTIPLY", facing(nt, 2.4), math_(nt, "POWER", math_(nt, "SUBTRACT", 1., v), 1.3)), s.p("beam"))
        m = glow_mat("beauty_beam", (1., .78, .50), k); vs, uv, fs = [], [], []; R = 14
        for i in range(R + 1):
            for j in range(n): q = i / R; r = r0 + (r1 - r0) * q; vs.append(V(r * math.cos(2 * math.pi * j / n), r * math.sin(2 * math.pi * j / n), -L * q)); uv.append((j / n, q))
        fs = [(i * n + j, (i + 1) * n + j, (i + 1) * n + (j + 1) % n, i * n + (j + 1) % n) for i in range(R) for j in range(n)]; o = camera_only(mesh("beam_cone", vs, fs, m, uv=uv)); o.location = a; o.rotation_euler = (b - a).to_track_quat("-Z", "Y").to_euler(); s.log["beam"] = "cone"
    def dust(s):
        n = s.p("dust")
        if not n: return
        import random; R = random.Random(5); m = glow_mat("beauty_dust", (1., .82, .58), lambda nt: math_(nt, "MULTIPLY", facing(nt, 1.5), .34)); a, b = s.lamp_place(); src = ball("dust0", 1., m, 12, 6); src.hide_render = src.hide_viewport = True
        for i in range(n):
            o = camera_only(link(bpy.data.objects.new(f"dust{i + 1}", src.data))); q = R.random() ** .7; c = a.lerp(b, .12 + .80 * q); w = .3 + 1.5 * q; c += V(R.uniform(-w, w), R.uniform(-w, w), 0); o.scale = (R.uniform(.010, .020),) * 3; ph = [R.uniform(0, 6.28) for _ in range(3)]; am = [R.uniform(.08, .22) for _ in range(3)]; T = [R.uniform(5, 9) for _ in range(3)]; up = R.uniform(-.02, .035)
            if any((c - h).length < 1.0 for h in s.heads): c.x += 1.6      # never in front of a face
            for f in range(1, s.N + 13, 12): t = f / FPS; o.location = c + V(*[am[k] * math.sin(6.283 * t / T[k] + ph[k]) for k in range(3)]) + V(0, 0, up * t); o.keyframe_insert("location", frame=f)
        s.log["dust"] = n
    def steam_card(s, name, loc, w, h, k, seed=0, speed=.55):
        """a plane towards the camera: soft moving wisps, thin at the edges"""
        def b(nt):
            uv = nt.nodes.new("ShaderNodeUVMap"); sp = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(uv.outputs[0], sp.inputs[0]); mp = nt.nodes.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (1.9, 1.15 * h / w, 1); nt.links.new(uv.outputs[0], mp.inputs[0]); z = nt.nodes.new("ShaderNodeTexNoise"); z.noise_dimensions = "4D"; z.inputs["Scale"].default_value = 1.35; z.inputs["Detail"].default_value = 2.2; z.inputs["Distortion"].default_value = .7; nt.links.new(mp.outputs[0], z.inputs["Vector"])
            for f in (1, s.N): t = f / FPS; mp.inputs["Location"].default_value = (seed * 3.1, seed * 1.7 - speed * t, 0); mp.inputs["Location"].keyframe_insert("default_value", frame=f); z.inputs["W"].default_value = seed + .16 * t; z.inputs["W"].keyframe_insert("default_value", frame=f)
            for fc in fcurves(nt): [setattr(q, "interpolation", "LINEAR") for q in fc.keyframe_points]
            mr = nt.nodes.new("ShaderNodeMapRange"); mr.interpolation_type = "SMOOTHSTEP"; mr.inputs["From Min"].default_value, mr.inputs["From Max"].default_value = .44, .74; nt.links.new(z.outputs["Fac"], mr.inputs["Value"]); u, v = sp.outputs[0], sp.outputs[1]
            ex = math_(nt, "POWER", math_(nt, "MULTIPLY", math_(nt, "MULTIPLY", u, math_(nt, "SUBTRACT", 1., u)), 4.), 1.6); ey = math_(nt, "MULTIPLY", math_(nt, "MINIMUM", math_(nt, "MULTIPLY", v, 7.), 1.), math_(nt, "POWER", math_(nt, "SUBTRACT", 1., v), 1.4)); return math_(nt, "MULTIPLY", math_(nt, "MULTIPLY", mr.outputs[0], math_(nt, "MULTIPLY", ex, ey)), k)
        o = camera_only(mesh(name, [V(-w / 2, 0, 0), V(w / 2, 0, 0), V(w / 2, 0, h), V(-w / 2, 0, h)], [(0, 1, 2, 3)], glow_mat(name, (1., .93, .84), b), uv=[(0, 0), (1, 0), (1, 1), (0, 1)])); d = s.eye - Vector(loc); o.location = loc; o.rotation_euler.z = math.atan2(d.x, -d.y); return o
    def steam(s):
        if s.kitchen_shot: s.steam_card("steam_k1", (-41.9, 1.9, 2.3), 2.2, 3.4, s.p("steam") * .9, 1); s.steam_card("steam_k2", (-38.4, 2.2, 2.3), 2.4, 3.6, s.p("steam") * .7, 2); s.steam_card("steam_k3", (-40.0, .35, 2.1), 2.2, 1.5, s.p("steam") * .55, 3, .8); s.log["steam"] = 3
        elif getattr(s, "tea", None) is not None: s.steam_card("steam_tea", s.tea + V(0, .02, .26), .62, 1.15, s.p("steam") * 1.5, 4); s.log["steam"] = 1
    def sway(s):
        n = 0
        for i, l in enumerate(s.lans):
            c, r, _ = s.lan_ball(l)
            if not s.seen(c): continue
            w = next((o for o in l.children_recursive if o.name.endswith("_wire")), None); top = max((w.matrix_world @ Vector(q)).z for q in w.bound_box) if w else c.z + 1.; L = max(.5, top - l.location.z); l0, r0 = l.location.copy(), l.rotation_euler.copy(); T = 2.9 + .35 * math.sin(i * 2.3); A_ = math.radians(s.p("sway"))
            for f in range(1, s.N + 7, 6): t = f / FPS; a = A_ * math.sin(6.283 * t / T + i * 1.7); b = A_ * .5 * math.sin(6.283 * t / (T * 1.13) + i * 2.9); l.rotation_euler = (r0.x + b, r0.y + a, r0.z); l.location = l0 + V(-L * math.sin(a), L * math.sin(b), L * (1 - math.cos(a))); l.keyframe_insert("rotation_euler", frame=f); l.keyframe_insert("location", frame=f)
            n += 1
        s.log["sway"] = n
    def dof(s): a = s.cam.data.dof.aperture_fstop; s.cam.data.dof.aperture_fstop = max(a * s.p("fst"), min(a, .72)); s.log["dof"] = round(s.cam.data.dof.aperture_fstop, 2)
    def kitchen(s):
        if not s.kitchen_shot: return
        for m in bpy.data.materials:
            q = bsdf(m)
            if q and m.name.startswith("k2_tile"): times(m.node_tree, q.inputs["Base Color"], s.p("tile"))
        s.sc.objects["k2_light"].data.energy *= .75; s.not_hair(spot("kitchen_back", (-37.6, 2.6, 6.4), (-40.0, .9, 3.6), s.p("back"), 60, (1., .74, .46), .4)); area("kitchen_hood", (-42.7, 2.0, 4.2), (-42.7, 2.4, 2.2), (45, 80, 38)[s.i], 1.2, (1., .72, .42)); s.log["kitchen"] = 1
    def dress(s):
        import dress; s.log["dress"] = dress.run(s)
    def go(s):
        for k in ALL:
            if k == "steam" or k not in s.on: continue
            if k == "dress": s.dress(); s.steam() if "steam" in s.on else None; continue
            getattr(s, k)()
        if "dress" not in s.on and "steam" in s.on: s.steam()
        s.sc.frame_set(1); bpy.context.view_layer.update(); return s.log


def fcurves(idb):
    """Blender 5: curves live in the layers of the action"""
    ad = idb.animation_data; a = ad and ad.action
    if not a: return []
    if hasattr(a, "fcurves"): return list(a.fcurves)
    return [c for ly in a.layers for st in ly.strips for bag in st.channelbags for c in bag.fcurves]


def finish(sc, shot, level="look"):
    """for E2_v2/look.py: run on the finished shot"""
    print("SOUNDS beauty:", json.dumps(Look(shot, level, ALL).go()), flush=True)


def make(shot, level, tag, on):
    """-> build/SHOT_TAG/pack/<10 hex>.blend (with its face pictures beside it) and built.json, the form the render farm takes"""
    import hashlib, shutil
    t = time.time(); src = f"{H}/scenes/{shot}"; src = f"{H}/scenes_v2/{shot}" if os.path.isdir(f"{H}/scenes_v2/{shot}") else src; code = json.load(open(src + "/built.json"))["code"]; d = f"{H}/build/{shot}_{tag}"; shutil.rmtree(d, ignore_errors=True); os.makedirs(d + "/pack"); os.path.isdir(f"{src}/{code}_seq") and shutil.copytree(f"{src}/{code}_seq", f"{d}/pack/{code}_seq"); bpy.ops.wm.open_mainfile(filepath=f"{src}/{code}.blend"); bpy.context.preferences.filepaths.save_version = 0; N = bpy.context.scene.frame_end
    log = Look(shot, level, on).go() if level != "base" else {}; new = hashlib.md5(f"{shot}{tag}{time.time()}".encode()).hexdigest()[:10]; bpy.ops.wm.save_as_mainfile(filepath=f"{d}/pack/{new}.blend", relative_remap=False); json.dump(dict(code=new, frames=N, shot=shot, level=level, on=on if log else [], log=log), open(d + "/built.json", "w"), indent=1); print("BEAUTY", shot, tag, new, round(time.time() - t), "s", json.dumps(log), flush=True)


if __name__ == "__main__":      # beauty.py "1:richer 1:allout 4:richer:tag:off=dust,beam"
    sys.path.insert(0, H); import traceback
    for q in sys.argv[1].split():
        x = q.split(":"); shot, level = x[:2]; tag = x[2] if len(x) > 2 and x[2] else level; sw = dict([x[3].split("=")]) if len(x) > 3 else {}; on = [k for k in ALL if (k in sw["only"].split(",") if "only" in sw else k not in sw.get("off", "").split(","))]
        try: make(shot, level, tag, on)
        except Exception: traceback.print_exc()

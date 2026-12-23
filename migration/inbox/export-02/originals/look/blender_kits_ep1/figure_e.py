"""figure_e.py - DESIGN E cast: B's printed faces, glasses, sheet clothing (figure_b/texb) on A's one-piece bending arms, new fused
C-mitts and hairshell hair. Rig interface = figure_ref.Figure (root, hips, hips_z, legs, torso, arms, elbows, props, head, face, faces..)
plus B's reach()/orient_hand()/place() and show_face()/expr()."""
import math, random
import bpy, numpy as np
from mathutils import Vector, Matrix
import brick_engine as E
from brick_engine import empty, _link
import figure_b as FB, figure_sculpt as FS, hairshell as HS
from figure_b import loft, tex, pbr, lathe, tube, K
rad = math.radians
SKIN = (.847, .497, .301)      # linear
TONE = {"GRANDPA": (1.00, 1.09, 1.17), "GRANDMA": (1.00, .94, .97), "MOM": (1.13, 1.08, 1.12), "GIRL": (1.15, 1.10, 1.16), "TEEN": (.97, .99, 1.06)}      # per character, measured on the original frames
ROUND = {"TEEN": (.22, .22), "GRANDPA": (.25, .22), "GRANDMA": (.26, .23), "MOM": (.24, .24), "GIRL": (.27, .26)}      # head corner radius: vertical edges, chin edge
HAIR = {"TEEN": "#2A2E34", "MOM": "#23272C", "GIRL": "#23272C", "GRANDPA": "#DCEBEC", "GRANDMA": "#BEC6CC"}


def hmat(cid):
    """hair plastic: crease colour from AO; the light heads also go from `HAIR` on top to `LOW` on upright sides, like the originals"""
    n = "e_hair_" + cid; low = {"GRANDPA": "#A9B4B6", "GRANDMA": "#878F97"}[cid]; new = n not in FS._M
    m = FS.pmat(n, HAIR[cid], .50 if cid == "GRANDPA" else .33, .0 if cid == "GRANDPA" else .18, ao=({"GRANDPA": "#7A878E", "GRANDMA": "#3C444D"}[cid], .08), spec=.38)
    if new:
        N, L = m.node_tree.nodes, m.node_tree.links; r = next(q for q in N if q.type == "VALTORGB"); g = N.new("ShaderNodeNewGeometry"); x = N.new("ShaderNodeSeparateXYZ"); L.new(g.outputs["Normal"], x.inputs[0]); mr = N.new("ShaderNodeMapRange"); mr.interpolation_type = "SMOOTHSTEP"; mr.inputs["From Min"].default_value = -.6; mr.inputs["From Max"].default_value = .55; L.new(x.outputs["Z"], mr.inputs["Value"])
        k = N.new("ShaderNodeMix"); k.data_type = "RGBA"; lin = lambda h: tuple(E.hexc(h)) + (1,); hi, lo = lin(HAIR[cid]), lin(low); k.inputs[6].default_value = tuple(p / q for p, q in zip(lo, hi)); k.inputs[7].default_value = (1, 1, 1, 1); L.new(mr.outputs[0], k.inputs[0])
        v = N.new("ShaderNodeVectorMath"); v.operation = "MULTIPLY"; L.new(r.outputs["Color"], v.inputs[0]); L.new(k.outputs[2], v.inputs[1]); L.new(v.outputs[0], N["Principled BSDF"].inputs["Base Color"])
    return m


FLAT, SLAB, ARCH, CUP = "flat", "slab", "arch", "cup"      # hand kinds, all cut from the same thick C-block (see HOLE)
HOLE = {"cup": (.190, .160, 8, 0, -.62, .490, -.985), "flat": (.095, .070, 90, .12, -.52, .465, -1.12), "arch": (.265, .235, 90, .06, -.66, .500, -1.24)}      # hole radius, slot half width, slot direction (deg from the front to the thumb side), hole centre y z, half thickness, flat front end z


def _rmax(a, b, k):
    """intersection of two fields with a rounded edge of radius k"""
    return np.minimum(np.maximum(a, b), -k) + np.hypot(np.maximum(a + k, 0), np.maximum(b + k, 0))


def _hand2(kind, y, z):
    """2D field of a hand seen side-on, hand width = 1: thumb side +y, fingers towards -z. A block as thick as the wrist with one round hole and
    one straight slot, blunt flat ends; the wrist end is a half disc round the joint, so a bent wrist never shows a corner at the cuff"""
    if not isinstance(kind, str): return np.maximum(np.minimum(NH().BLACK.poly2(y, z, [(a, min(b, 0)) for a, b in kind]) - .02, np.hypot(y, z) - .455), z - .455)      # an own outline (act_kit's pointing fist)
    slab = kind == "slab"; r0, w0, t, cy, cz, R, end = HOLE["cup" if slab else kind]; q = np.clip(-z / .5, 0, 1); q = np.clip(-z / .8, 0, 1) if slab else q * q * (3 - 2 * q)
    if slab: R, end = .350, -1.08      # closed low roll that lies on a table
    body = np.maximum(_rmax(np.abs(y + (0 * q if slab else 0)) - (.455 + (R - .455) * q), end - z, {"slab": .31, "cup": .33, "arch": .26, "flat": .17}[kind]), z); body = np.minimum(body, np.hypot(y, z) - .455)
    if slab: return body
    t = rad(t); u, v = (y - cy) * math.cos(t) + (z - cz) * math.sin(t), (y - cy) * math.sin(t) - (z - cz) * math.cos(t); return _rmax(body, -np.minimum(np.hypot(u, v) - r0, np.maximum(np.abs(u) - w0, -v)), .05)


def NH(): import newhair; return newhair


def mitt(name, w, d, mat, parent, P=None, edge=.13, wrist=0):
    """thick rounded hand: a side-on outline (polygon or the CUP field) extruded along X with soft edges; points along -Z, back of hand -Y.
    One light mesh per size, shared by both sides"""
    P = P or CUP; edge = .11 if P == SLAB else .075; key = f"hand_{mat.name}_{P if isinstance(P, str) else abs(hash(tuple(P))) % 10 ** 8}_{w:.3f}_{d:.3f}_{wrist}"; me = bpy.data.meshes.get(key)
    if me is None:
        G = NH().GREY; s = .022; ax = [np.arange(a, b, s) for a, b in ((-d / w / 2 - .06, d / w / 2 + .06), (-.62, .62), (-1.44, .16))]; y, z = np.meshgrid(ax[1], ax[2], indexing="ij"); f = _hand2(P, y, z)
        a = f[None] + edge; b = np.abs(ax[0])[:, None, None] - (d / w / 2 - edge) + ((d / w / 2) * (1 - np.sqrt(np.clip(1 - (np.clip(z, 0, 1) / .455) ** 2, 0, 1)) + wrist * np.clip(1 + z / .40, 0, 1) ** 1.5))[None];      # wrist a little narrower, so a bent hand stays inside the cuff
        f3 = np.sqrt(np.maximum(a, 0) ** 2 + np.maximum(b, 0) ** 2) + np.minimum(np.maximum(a, b), 0) - edge
        V, F = G.decimate(*G.nets(f3, [q[0] for q in ax], s), .22); me = bpy.data.meshes.new(key); me.from_pydata((V * w).tolist(), [], F.tolist()); me.update(); me.materials.append(mat)
    return FS._finish(name, me, None, parent)


class Figure(FB.Figure):
    def __init__(self, name, spec=None, cid=None):
        self.name = n = name; self.cid = c = cid or name; S = self.S = FB.SPEC[c]; self.scale = 1.0; self.robot = False
        self.mouths, self.brows, self.props, self.extra_toggle, self.faces, self.legs, self.arms, self.elbows, self.hands = {}, {}, {}, {}, {}, {}, {}, {}, {}
        self.skin = FS.pmat("e_skin_" + c, tuple(a * b for a, b in zip(SKIN, TONE[c])), .56, .0, bump=.035, bscale=9, sss=.22, spec=.32, mottle=.035); self.root = empty(f"{n}_root"); self.hips_z = S["hips"]
        self.hips = empty(f"{n}_hips", (0, 0, S["hips"]), self.root); sl, rib = self._sleeve(S["sleeve"]); self.sl = sl
        lm = pbr(f"e_leg_{c}", S["leg"], .6, .02); sm = pbr(f"e_shoe_{c}", S["shoe"], .4, .15); prof = [(z * K, w * K, S["Dt"]) for z, w in S["torso"]]; th = self.th = S["tz"] * K; w0 = prof[0][1]
        loft(f"{n}_pelvis", [(-.24, w0 * .97, S["Dt"] * .95), (.03, w0 * .97, S["Dt"] * .95)], lm, self.hips, .06, .02, .04)
        for s, sx in (("L", -1), ("R", 1)):
            pv = empty(f"{n}_leg{s}", (sx * w0 * .243, 0, -.12), self.hips); ll = S["hips"] - .12; sk = {"GIRL": .55, "MOM": .42}.get(c)
            if sk: loft(f"{n}_legm{s}", [(-ll + (.42 if c == "MOM" else ll - .55), w0 * .455, .74), (.0, w0 * .455, .74)], lm, pv, .08, .1, .04); loft(f"{n}_shin{s}", [(-ll + .2, w0 * .44, .68), (-ll + .45 if c == "MOM" else -.5, w0 * .44, .68)], self.skin, pv, .08, .02, .02)
            else: loft(f"{n}_legm{s}", [(-ll + .2, w0 * .48, .78), (.0, w0 * .47, .74)], lm, pv, .08, .1, .04)
            loft(f"{n}_shoe{s}", [(-ll, w0 * .5, 1.0), (-ll + .30, w0 * .47, .92)], sm, pv, .12, .14, .03, loc=(0, -.08, 0)); self.legs[s] = pv
        self.torso = empty(f"{n}_torso", (0, 0, 0), self.hips); fr = tex(f"e_torso_{c}", f"torso_{c}.png", uv=True, rough=.7, bump=.06, gain=1.12 if c in ("GRANDMA", "GIRL") else .92)
        loft(f"{n}_torso_m", prof, [fr, sl], self.torso, .10 if c != "GRANDMA" else .16, .09, .03, front=0, box=True)
        bands = lambda zs, w, d, par, r, z0=0, y=0: [loft(f"{n}_bd{par.name}{z}", [(z0 + z - h / 2, w, d), (z0 + z + h / 2, w, d)], pbr("e_h" + q, q, .7, 0), par, r, .006, .006, loc=(0, y, 0)) for z, h, q in zs]
        if c == "TEEN": bands(((.15, .145, "#B07C2E"),), w0 + .020, S["Dt"] - .020, self.torso, .05, y=.020); bands(((.151, .055, "#E9E3D7"),), w0 + .030, S["Dt"] + .008, self.torso, .05, y=.014)      # white ring nested over one gold ring, never flush
        if c == "MOM":
            ap = pbr("e_apron", "#9E2430", .75, 0, bump=.1, bscale=4); self.apron = fl = empty(f"{n}_apron", (0, -S["Dt"] / 2 - .012, .04), self.hips)      # hangs from the hips: a turning torso must not push it into the legs
            loft(f"{n}_flap", [(-.80, 1.28, .05), (0, 1.12, .05)], ap, fl, .02, .02, .02); loft(f"{n}_tie", [(.40, 1.335, S["Dt"] + .03), (.52, 1.335, S["Dt"] + .03)], ap, self.torso, .07, .02, .02, loc=(0, .025, 0))
            d = fl.driver_add("rotation_euler", 0).driver; v = d.variables.new(); v.name = "a"; v.type = "TRANSFORMS"; v.targets[0].id = self.legs["L"]; v.targets[0].transform_type = "ROT_X"; v.targets[0].transform_space = "LOCAL_SPACE"; d.expression = "min(0, a*0.93)"
        if c == "GRANDPA": self._bow(); bpy.data.objects[[o.name for o in self.torso.children if o.name.startswith("gp_bow")][0]].location.y += .020
        if c in ("GRANDMA", "GIRL"): loft(f"{n}_hemrib", [(-.008, w0 + .022, S["Dt"]), (.15, w0 * .992 + .022, S["Dt"])], rib, self.torso, .09, .01, .03, loc=(0, .016, 0), box=True)
        # arms: A's one-piece mitred block, B's proportions
        self.L1, self.L2 = L1, L2 = S["L"]; aw = sum(S["aw"]) / 2 + (.03 if c in ("TEEN", "GRANDPA") else 0); ad = min(S["ad"], S["Dt"] * .97); aw, ad = {"MOM": (.60, .62), "GIRL": (.37, .38), "GRANDMA": (.53, .56), "TEEN": (.65, .79)}.get(c, (aw, ad)); tw = prof[-1][1]; soft = c in ("GRANDMA", "GIRL"); bv = {"GIRL": .125, "GRANDMA": .16}.get(c, .085); self.aw = aw
        for s, sx in (("L", -1), ("R", 1)):
            r = ad * .42; pv = empty(f"{n}_arm{s}", (sx * (tw / 2 + aw / 2 - (.03 if soft else -.005)), 0, th - r - (.05 if soft else .01)), self.torso); eb = empty(f"{n}_elbow{s}", (0, 0, -L1), pv); sh = c == "MOM"
            FS.Figure._arm(self, f"{n}_armm{s}", aw - (.05 if sh else 0), ad - (.05 if sh else 0), r - (.12 if sh else 0), L1, -L2 + .02, self.skin if sh else sl, pv, eb, bv); self._taper(f"{n}_armm{s}", {"MOM": .86, "GIRL": .92, "GRANDMA": .94}.get(c, 1))
            if sh: loft(f"{n}_sleeve{s}", [(-.34, aw + .13, ad + .07), (r, aw + .01, ad + .0)], sl, pv, .10, .09, .025)
            if c == "TEEN": bands(((.084, .163, "#B07C2E"),), aw + .030, ad + .030, eb, .09, -L2); bands(((.085, .062, "#ECE6DA"),), aw + .042, ad + .042, eb, .096, -L2)
            if c == "TEEN": loft(f"{n}_cap{s}", [(-L2 - .014, aw - .035, ad - .035), (-L2 + .03, aw - .035, ad - .035)], self.skin, eb, .09, .01, .012)
            if c == "GRANDPA": loft(f"{n}_cf{s}", [(-L2 - .012, aw - .02, ad - .02), (-L2 + .03, aw - .012, ad - .012)], pbr("e_white", "#DEDAD2", .7, 0), eb, .09, .02, .02)
            if soft: loft(f"{n}_cf{s}", [(-L2 - .02, aw + .01, ad + .01), (-L2 + .13, aw + .015, ad + .015)], rib, eb, .16, .03, .03, box=True)
            h = empty(f"{n}_hand{s}", (0, 0, -L2), eb); self.arms[s] = pv; self.elbows[s] = eb; self.props["hand" + s] = h
            hw = aw * {"MOM": .92, "GRANDMA": 1.04, "GIRL": 1.0}.get(c, .93); hz = max(hw, ad * .90); self.hands[s] = {"mitt": mitt(f"{n}_mitt{s}", hz, hw * .92, self.skin, h, wrist=.20), "flat": mitt(f"{n}_flat{s}", hz, hw * .98, self.skin, h, FLAT, wrist=.20), "slab": mitt(f"{n}_slab{s}", hz, hw * 1.0, self.skin, h, SLAB, wrist=.20), "arch": mitt(f"{n}_arch{s}", hz, hw * .96, self.skin, h, ARCH, wrist=.20), "cup": mitt(f"{n}_cup{s}", hz, hw * .88, self.skin, h, wrist=.20)}; self.set_hand(s, "mitt")
        self.shoulders()
        # head
        self.CH = .02; hw, hh, hd = [q * K for q in S["head"]]; self.hw, self.hh, self.hd = hw, hh, hd; self.head = empty(f"{n}_head", (0, 0, th - {"GIRL": .16, "GRANDPA": .03}.get(c, .05)), self.torso); self.head_x = 0      # chin sits on the collar
        lathe(f"{n}_neck", [(min(hw * .35, S["Dt"] / 2 - .11), -.06), (min(hw * .35, S["Dt"] / 2 - .11), .20)], self.skin, self.head, n=32)
        self.er, self.eb_ = ROUND[c]; loft(f"{n}_headm", [(0, hw * .985, hd * .985), (hh * .35, hw, hd), (hh, hw * .985, hd * .985)], self.skin, self.head, self.er, .12, self.eb_, loc=(0, 0, self.CH), k=8)
        self.head.scale = {"GIRL": (.99,) * 3, "TEEN": (1.12, 1.10, 1.06), "GRANDPA": (1.08, 1.07, 1.09), "GRANDMA": (1.09, 1.07, 1.09), "MOM": (1.02,) * 3}[c]
        self.head_z = S["hips"] + th + self.CH + hh / 2; self.face = empty(f"{n}_face", (0, -hd / 2, self.CH + hh / 2), self.head); self.hp = empty(f"{n}_hairp", (0, 0, self.CH), self.head)
        nm = self.name; self.name = c; self._decals(); self.name = nm; self.HB = (hw / 2, hd / 2, hh, .19); getattr(self, "_h_" + c)(); self.show_face("smile")

    def _sleeve(self, kind):
        if kind == "blue": m = FS.pmat("e_blue", "#3265C8", .62, 0, bump=.10, bscale=2.6, mottle=.06, spec=.3); return m, m
        if kind == "white": m = pbr("e_shirt", "#DDD8CE", .75, 0, bump=.08, bscale=4); return m, m
        if kind == "tweed": m = tex("e_tweed", "tweed.png", uv=True, size=(.70, .34), rough=.9, bump=.12, gain=.86, spec=.15); return m, m
        c = kind.split("_")[1]; g = 1.12; return tex(f"e_{kind}", kind + ".png", uv=True, size=(.392, .36) if c == "green" else (.40, .36), rough=.7, bump=.06, gain=g), tex(f"e_rib_{c}", f"rib_{c}.png", uv=True, size=(.62, 9), rough=.75, bump=.4, gain=g)

    SHOULDER = {"MOM": dict(free=(30, 72), slim=.315), "GRANDPA": dict(round=.30, up=.030, proud=.024), "TEEN": dict(up=.030, proud=.024)}      # slim = the hem closes round a lifted arm; per body: lap = how far the sleeve runs over the torso, drop = slope to the outside, up = how proud it lies
    SIP = {"GRANDPA": (.03, .15)}      # where a cup meets the lips: how far in front of the face, height as a part of the head; under his moustache, so eyes, moustache and cup all show
    def shoulders(self, lap=.20, drop=.15, up=.014, free=(55, 120)):
        """sleeve and torso as one garment: the top of every sleeve is held by the torso and slopes outwards, while the elbow moves freely.
        Beyond free[0] degrees of lift the hold lets go, gone at free[1]. Call once after the arms exist; long sleeves (`_armm`) and short ones (`_sleeve`)"""
        k = dict(lap=lap, drop=drop, up=up, proud=.012); k.update(self.SHOULDER.get(self.cid, {})); free = k.get("free", free)
        for s, sx in (("L", -1), ("R", 1)):
            pv = self.arms[s]; kids = {o.name.split("_")[-1]: o for o in pv.children if o.type == "MESH"}; o = kids.get("sleeve" + s) or kids.get("armm" + s)
            if o is None: continue
            if o.name.endswith("sleeve" + s):
                o = self._short(o, pv); b = kids.get("armm" + s)      # the bare arm starts well inside the sleeve, or skin shows through a lifted shoulder
                for q in ([b.data.vertices] + ([w.data for w in b.data.shape_keys.key_blocks] if b.data.shape_keys else [])) if b else []:
                    for i in range(4): q[i].co = (q[i].co.x * .72, q[i].co.y * .72, -.14 * self.L1 / .72)
            V = o.data.vertices; hx = max(abs(V[i].co.x) for i in range(4)); hy = max(abs(V[i].co.y) for i in range(4)); z = self.th - pv.location.z
            for q in [V] + ([b.data for b in o.data.shape_keys.key_blocks] if o.data.shape_keys else []):
                for i in range(4):
                    inner = q[i].co.x * sx < 0; y = q[i].co.y; yi = math.copysign(self.S["Dt"] / 2 + k["proud"], y); q[i].co = (-sx * (hx + k["lap"]), yi, z + k["up"]) if inner else (sx * (hx - .015), y * .97, z - k["drop"])
            g = o.vertex_groups.new(name="cap"); g.add([0, 1, 2, 3], 1., "REPLACE"); h = o.modifiers.new("cap", "HOOK"); h.object = self.torso; h.vertex_group = "cap"; h.falloff_type = "NONE"; bpy.context.view_layer.update(); h.matrix_inverse = self.torso.matrix_world.inverted() @ o.matrix_world
            with bpy.context.temp_override(object=o, active_object=o): bpy.ops.object.modifier_move_to_index(modifier="cap", index=0)
            d = h.driver_add("strength").driver; v = d.variables.new(); v.name = "a"; v.type = "ROTATION_DIFF"; v.targets[0].id = self.torso; v.targets[1].id = pv; a, b = rad(free[0]), rad(free[1]); d.expression = f"max(0, min(1, ({b:.4f} - a)/{b - a:.4f}))"
            if k.get("slim") and o.name.endswith("sleeve" + s):      # a lifted short sleeve must not stand up in a point: its back hem sinks to the arm
                o.shape_key_add(name="Basis", from_mix=False); q = o.shape_key_add(name="slim", from_mix=False)      # ... it turns into a plain square sleeve round the arm
                for i in range(8):
                    c = V[i].co; q.data[i].co = (math.copysign(hx * (.97 if i < 4 else 1), c.x), math.copysign(k["slim"], c.y), .33 if i < 4 else c.z)
                d = q.driver_add("value").driver; v = d.variables.new(); v.name = "a"; v.type = "ROTATION_DIFF"; v.targets[0].id = self.torso; v.targets[1].id = pv; d.expression = f"max(0, min(1, (a - {rad(free[0]):.4f})/{rad(free[1] - free[0]):.4f}))"
            if k.get("round") and o.data.shape_keys:      # a sharply bent elbow is cut to a blunt end instead of running out into a point
                q = o.shape_key_add(name="blunt", from_mix=False)
                for i in range(4, 8):
                    y = q.data[i].co.y
                    if y > 0: q.data[i].co.z += y; q.data[i].co.y = y * (1 - k["round"])
                d = q.driver_add("value").driver; v = d.variables.new(); v.name = "a"; v.type = "TRANSFORMS"; v.targets[0].id = self.elbows[s]; v.targets[0].transform_type = "ROT_X"; v.targets[0].transform_space = "LOCAL_SPACE"; d.expression = "max(0, min(1.2, tan(min(1.3, -a/2)) - .62))"

    def _short(self, o, pv):
        """a short sleeve as an open block: hem ring stays with the arm, top ring is free for the shoulder"""
        v = np.empty(3 * len(o.data.vertices)); o.data.vertices.foreach_get("co", v); v = v.reshape(-1, 3); lo, hi = v[:, 2].min(), v[:, 2].max(); a = np.abs(v[v[:, 2] < lo + .1]).max(0); b = np.abs(v[v[:, 2] > hi - .15]).max(0); R4 = ((-1, -1), (1, -1), (1, 1), (-1, 1))
        V = [(x * b[0], y * b[1], hi) for x, y in R4] + [(x * a[0], y * a[1], lo) for x, y in R4]; F = [(0, 1, 2, 3), (7, 6, 5, 4)] + [(4 + i, 4 + (i + 1) % 4, (i + 1) % 4, i) for i in range(4)]; nm = o.name; mt = o.data.materials[0]; bpy.data.objects.remove(o)
        me = bpy.data.meshes.new(nm); me.from_pydata(V, [], F); me.update(); FS._uvbox(me); me.materials.append(mt); w = me.attributes.new("bevel_weight_edge", "FLOAT", "EDGE")
        for e in me.edges: w.data[e.index].value = .35 if min(e.vertices) >= 4 else 1.
        q = bpy.data.objects.new(nm, me); _link(q, pv); m = q.modifiers.new("bev", "BEVEL"); m.width = .10; m.segments = 5; m.limit_method = "WEIGHT"; m.use_clamp_overlap = False
        for p in me.polygons: p.use_smooth = True
        q.modifiers.new("wn", "WEIGHTED_NORMAL"); return q

    def sit(self, deg=62, spread=0, knee=None):
        """legs forward by `deg` (0 = standing); the hip joint sinks with the angle so the lap stays under the hem. spread = knees apart, degrees.
        knee: None = the old one-piece legs; True = shins vertical, soles flat down; a number = degrees the shin folds back from the thigh.
        For a move between standing and sitting use knee= from the start (knee=0 stands exactly like the one-piece legs) and key legs + knees"""
        self.use_knees(knee is not None)
        for s, sx in (("L", -1), ("R", 1)):
            self.legs[s].rotation_euler = (rad(-deg), 0, rad(sx * spread)); self.legs[s].location.z = -.12 - .16 * min(1, deg / 62)
            if knee is not None: self.knees[s].rotation_euler = (rad(deg if knee is True else knee), 0, 0)

    def sit_on(self, seat, floor=0.0, spread=4, deg=None, knee=True):
        """sit with bent knees on a surface at world height `seat`: sets the root height, puts the soles on `floor` when the legs are long enough
        (a low seat lifts the knees, a high one lets short legs hang). Place x, y and the turn yourself. Returns the thigh angle"""
        self.use_knees(True); k = self.root.scale.x; g = getattr(self, "knee_geo", None)
        if g is None: self.root.location.z = seat; return 0      # wheels, rockets: just stands there
        under = g["half"] - g["h"]; gap = (seat - floor) / k + under - g["shin"]
        if deg is None: deg = 90 + math.degrees(math.asin(max(-.17, min(.62, -gap / g["T"]))))
        self.sit(deg, spread, knee); self.root.location.z = seat + k * (.28 + g["half"] - self.hips_z); return deg

    def use_knees(self, on=True):
        """show the jointed legs (built on first use from the leg meshes this body has) or the one-piece ones"""
        if on and not getattr(self, "knees", None): self._knees()
        if not getattr(self, "knees", None): return
        for o in self._leg1: o.hide_render = o.hide_viewport = on
        for o in self._leg2: o.hide_render = o.hide_viewport = not on
        for o in self.hips.children:
            if o.name.startswith(f"{self.name}_pelvis"): o.scale = (.91, .92, 1) if on else (1, 1, 1)      # stays clear of the thighs
        a = getattr(self, "apron", None)
        if a and a.animation_data:
            for d in list(a.animation_data.drivers):
                if d.data_path == "location": a.driver_remove("location", 2)
                else: d.driver.expression = "min(0, a*0.95)" if on else "min(0, a*0.93)"
            a.location.z = .04
            if on:      # the hinge of the flap rides on top of the lap
                Y, H = self.S["Dt"] / 2 + .012, self.knee_geo["half"]; d = a.driver_add("location", 2).driver
                for n, t in (("a", "ROT_X"), ("b", "LOC_Z")): v = d.variables.new(); v.name = n; v.type = "TRANSFORMS"; v.targets[0].id = self.legs["L"]; v.targets[0].transform_type = t; v.targets[0].transform_space = "LOCAL_SPACE"
                d.expression = f"max(.04, b - {H:.4f}*sin(a) + ({Y:.4f} - {H:.4f}*cos(a))/sin(a)*cos(a) + .05) if a < -.5 else .04"

    def _knees(self):
        """thigh + shin as one bent block per leg with a true mitre at the knee (same construction as the arms). Hem parts stay on the thigh, shoes, socks and boots go to the shin"""
        self.knees = {}; self._leg1, self._leg2 = [], []; bpy.context.view_layer.update()
        for s in "LR":
            pv = self.legs[s]; part = {}
            for o in pv.children:
                if o.type == "MESH":
                    v = np.empty(3 * len(o.data.vertices)); o.data.vertices.foreach_get("co", v); v = v.reshape(-1, 3) + np.array(o.location); part[next((k for k in ("legm", "shin", "sock", "tail", "boot", "shoe") if "_" + k + s in o.name), o.name)] = (o, v)
            if "legm" not in part: self.knees[s] = empty(f"{self.name}_knee{s}", (0, 0, -.5), pv); continue      # wheels, rockets..
            sz = lambda q, lo: (lambda b: (np.ptp(b[:, 0]), np.ptp(b[:, 1]), (b[:, 0].max() + b[:, 0].min()) / 2))(q[1][q[1][:, 2] < q[1][:, 2].min() + .25] if lo else q[1][q[1][:, 2] > q[1][:, 2].max() - .25])
            lm = part["legm"]; ll = -part["shoe"][1][:, 2].min(); T = ll * .48; half = sz(lm, 0)[1] / 2; zb = lm[1][:, 2].min(); h = min(half, max(.10, half - (ll - T - .37), half - T + .12)); g = self.knee_geo = dict(T=T, h=h, half=half, shin=ll - T, ll=ll)
            kn = self.knees[s] = empty(f"{self.name}_knee{s}", (0, h, -T), pv); lim = -T - (half - h) - .015; mt = lambda q: q[0].data.materials[0]; new = []
            if zb < -T - .20: new.append(self._bend(f"{self.name}_kleg{s}", sz(lm, 0), sz(lm, 1), 0, min(zb, lim - .05), T, h, mt(lm), pv, kn))
            else:
                sk = part["shin"]; new.append(self._bend(f"{self.name}_kleg{s}", sz(sk, 0), sz(sk, 1), -.04, min(sk[1][:, 2].min(), lim - .03), T, h, mt(sk), pv, kn)); part.pop("shin")
                new.append(self._cover(f"{self.name}_khem{s}", lm, T, h, half, pv, kn))
            if "tail" in part: new.append(self._cover(f"{self.name}_ktail{s}", part["tail"], T, h, half, pv, kn))
            for k, (o, v) in part.items():
                if k in ("legm", "tail"): continue
                c = bpy.data.objects.new(o.name + "_k", o.data); _link(c, kn); c.location = o.location - kn.location; c.rotation_euler = o.rotation_euler; new.append(c); top = v[:, 2].max()
                if top > lim and k != "shoe": lo = v[:, 2].min(); q = (lim - lo) / (top - lo); c.scale.z = q; c.location.z = lo - kn.location.z - q * (lo - o.location.z)
                for m in o.modifiers: n = c.modifiers.new(m.name, m.type); [setattr(n, a.identifier, getattr(m, a.identifier)) for a in m.bl_rna.properties if not a.is_readonly and a.identifier not in ("name",)]
            self._leg1 += [q[0] for q in part.values()] + ([] if any(o.name.startswith(f"{self.name}_kleg{s}") and zb < -T - .20 for o in new) else [o for o in pv.children if f"_shin{s}" in o.name and "_k" not in o.name]); self._leg2 += new

    def _block(self, name, V, mat, pv, kn, key, seat=False):
        """box rings (4 corners each, top to bottom) with bevelled edges and a shape key `mitre` = tan(knee / 2)"""
        n = len(V) // 4; F = [(0, 1, 2, 3), tuple(4 * n - 1 - i for i in range(4))] + [(k + 4 + i, k + 4 + (i + 1) % 4, k + (i + 1) % 4, k + i) for k in range(0, 4 * n - 4, 4) for i in range(4)]; me = bpy.data.meshes.new(name); me.from_pydata(V, [], F); me.update(); FS._uvbox(me); bw = me.attributes.new("bevel_weight_edge", "FLOAT", "EDGE")
        for e in me.edges: i, j = sorted(e.vertices); bw.data[e.index].value = 0. if n == 3 and 4 <= i and j < 8 and (V[i][1] < 0) != (V[j][1] < 0) else 1.
        o = bpy.data.objects.new(name, me); me.materials.append(mat); _link(o, pv); o.shape_key_add(name="Basis"); k = o.shape_key_add(name="mitre"); k.slider_min, k.slider_max = -10, 10
        for i, dz in key.items(): k.data[i].co.z += dz
        d = k.driver_add("value").driver; q = d.variables.new(); q.name = "a"; q.type = "TRANSFORMS"; q.targets[0].id = kn; q.targets[0].transform_type = "ROT_X"; q.targets[0].transform_space = "LOCAL_SPACE"; d.expression = "tan(a/2)"
        if seat:      # sitting: the thigh reaches back under the pelvis
            k = o.shape_key_add(name="seat", from_mix=False); [setattr(k.data[i].co, "z", k.data[i].co.z + self.S["Dt"] / 2 - .05) for i in range(4)]; d = k.driver_add("value").driver; q = d.variables.new(); q.name = "a"; q.type = "TRANSFORMS"; q.targets[0].id = pv; q.targets[0].transform_type = "ROT_X"; q.targets[0].transform_space = "LOCAL_SPACE"; d.expression = "max(0, min(1, -a*.75))"
        if n == 3:
            vg = o.vertex_groups.new(name="fore"); vg.add([8, 9, 10, 11], 1., "REPLACE"); hk = o.modifiers.new("fore", "HOOK"); hk.object = kn; hk.vertex_group = "fore"; hk.falloff_type = "NONE"; r = kn.rotation_euler.copy(); kn.rotation_euler = (0, 0, 0); bpy.context.view_layer.update(); hk.matrix_inverse = kn.matrix_world.inverted() @ o.matrix_world; kn.rotation_euler = r
        md = o.modifiers.new("bev", "BEVEL"); md.width = .085; md.segments = 5; md.limit_method = "WEIGHT"; md.use_clamp_overlap = False
        for p in me.polygons: p.use_smooth = True
        o.modifiers.new("wn", "WEIGHTED_NORMAL"); return o

    def _bend(self, name, a, b, zt, zb, T, h, mat, pv, kn):
        R = lambda q, z: [(q[2] + x * q[0] / 2, y * q[1] / 2, z) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; m = tuple((p + q) / 2 for p, q in zip(a, b)); V = R(a, zt) + R(m, -T) + R(b, zb)
        return self._block(name, V, mat, pv, kn, {i: V[i][1] - h for i in range(4, 8)}, zt == 0)

    def _cover(self, name, q, T, h, half, pv, kn):
        """skirt, shorts or coat tail: stays on the thigh; its back edge draws up as the knee folds so it never cuts into the calf"""
        o, v = q; lo, hi = v[:, 2].min(), v[:, 2].max(); R = lambda b, z: [(x, y, z) for x, y in ((b[:, 0].min(), b[:, 1].min()), (b[:, 0].max(), b[:, 1].min()), (b[:, 0].max(), b[:, 1].max()), (b[:, 0].min(), b[:, 1].max()))]
        V = R(v[v[:, 2] > hi - .2], hi) + R(v[v[:, 2] < lo + .2], lo); up = max(0, -lo - T + V[6][1] - h + .015); return self._block(name, V, o.data.materials[min(1, len(o.data.materials) - 1)], pv, kn, {6: up, 7: up}, "_khem" in name)

    def bake(self, f0, f1): return bake(self, f0, f1)

    def _taper(self, name, k):
        """narrow the wrist end of an arm block (its last four corners, in every shape key)"""
        o = bpy.data.objects[name]
        for q in [o.data.vertices] + [b.data for b in o.data.shape_keys.key_blocks]:
            for i in range(8, 12): q[i].co.x *= k; q[i].co.y *= k

    def set_hand(self, side, kind):
        for k, o in self.hands[side].items(): o.hide_render = o.hide_viewport = k != kind
    BROW = {"angry": (-17, -.030), "worried": (14, .012), "sad": (16, .004), "frown": (6, -.008), "shock": (0, .045), "open": (0, .024), "grin": (0, .014)}      # inner-end tilt (deg), lift of the sculpted brows
    def show_face(self, e, talk=False):
        super().show_face(e, talk); t, dz = self.BROW.get(e, (0, 0))
        for s, o, z in getattr(self, "brow3d", ()): o.rotation_euler = (0, rad(s * t), 0); o.location.z = z + dz

    def expr(self, e, talk=False): self.show_face(e, talk)

    # ---------------------------------------------------------------- hair
    def _shell(self, outer, line, locks, **k):
        me = HS.to_mesh(f"{self.name}_hair", *HS.shell(self.cid, self.HB, outer, line, locks, **k)); return FS._finish(f"{self.name}_hair", me, hmat(self.cid), self.hp)

    def _h_TEEN(self):
        import newhair as NH; o = NH.black("TEEN", self, self.hp); q = [0.] * (3 * len(o.data.vertices)); o.data.vertices.foreach_get("co", q); z0 = .90
        for i in range(0, len(q), 3): q[i] *= .94; q[i + 1] *= .95; q[i + 2] += .20 * max(0, q[i + 2] - z0)      # the head is wide, the hair sits close at the sides and rises on top
        o.data.vertices.foreach_set("co", q); o.data.update()

    def _h_GRANDPA(self):
        import newhair as NH; NH.grandpa(self, self.hp, hmat("GRANDPA"))
        mw = .96      # moustache width
        self.brow3d = []; q = FS.Locks((0, .4, .6)); f = lambda x, z: self.front_y(x, z)            # flat brows + moustache
        for s in (-1, 1):
            b = FS.Locks((0, .4, .6)); o = Vector((s * .21, f(.21, .80), .79)); b.add([tuple(Vector(p) - o) for p in ((s * .080, f(.08, .78) + .004, .770), (s * .15, f(.15, .82) - .004, .800), (s * .25, f(.25, .80) - .002, .800), (s * .345, f(.34, .74) + .006, .755))], .046, .021, strands=2, groove=.10, tip=.5)
            e = empty(f"{self.name}_brow{s}", tuple(o), self.hp); b.build(f"{self.name}_browm{s}", FS.pmat("e_tash", "#CBD6DC", .5, .0, ao=("#6F7C86", .045)), e, fuse=.0085, smooth=2); self.brow3d.append((s, e, o.z))
            for k, (dz, w, dy) in enumerate(((.010, .052, 0), (-.026, .050, .010), (-.058, .034, .004))): q.add([(mw * x, y - .012 * (abs(x) > .2), z) for x, y, z in [(s * -.012, f(0, .4) - .016 - dy, .362 + dz), (s * .085, f(.10, .40) - .042 - dy, .376 + dz), (s * .18, f(.20, .34) - .036 - dy, .352 + dz * .85), (s * .265, f(.28, .31) - .018, .322 + dz * .55), (s * (.340 - .025 * k), f(.34, .31) - .004, .340 + dz * .3)]], w * .90, .056, strands=3, groove=.42, tip=.12, root=.78)
        q.build(f"{self.name}_tash", FS.pmat("e_tash", "#CBD6DC", .5, .0, ao=("#6F7C86", .045)), self.hp, fuse=.0085, smooth=2)

    def _h_GRANDMA(self):
        import newhair as NH; NH.nainai(self, self.hp, hmat("GRANDMA")).scale = (.95, .95, .98)
        w = pbr("e_wire", "#A39D97", .38, .1, metal=.3); g = empty(f"{self.name}_glasses", (0, 0, 0), self.hp); zc = 61 * K; cx = .245; Rr = .200; yy = -self.hd / 2 - .055; n = self.name
        for s in (-1, 1):
            tube(f"{n}_rim{s}", [(s * cx + Rr * math.cos(t), yy, zc + Rr * math.sin(t)) for t in [i / 24 * 2 * math.pi for i in range(26)]], .0125, w, g, 72, 10)
            tube(f"{n}_tmp{s}", [(s * (cx + Rr), yy, zc + .02), *[(s * (self.hw / 2 - self.er + (self.er + .022) * math.sin(a)), -self.hd / 2 + self.er - (self.er + .022) * math.cos(a), zc + .03) for a in (rad(35), rad(55), rad(75), rad(90))], (s * (self.hw / 2 + .022), .1, zc + .04)], .0125, w, g, 24, 10)
        tube(f"{n}_bridge", [(-cx + Rr, yy, zc + .01), (0, yy - .012, zc + .04), (cx - Rr, yy, zc + .01)], .0125, w, g, 12, 10)

    def _h_MOM(self): import newhair as NH; NH.black("MOM", self, self.hp)

    def _h_GIRL(self): import newhair as NH; NH.black("GIRL", self, self.hp)


def bake(figs, f0, f1):
    """turn every driver of one figure (or a list: much faster together) into plain keyframes for f0..f1, or into a fixed value where nothing moves.
    Call it last, after all animation is keyed. Works for elbows, knees, aprons and any other driver below fig.root. Returns (keyed, fixed)"""
    sc = bpy.context.scene; figs = figs if isinstance(figs, (list, tuple)) else [figs]; L = []; seen = set()
    for f in figs:
        for o in [f.root] + list(f.root.children_recursive):
            for idb in (o, getattr(o.data, "shape_keys", None) if o.type == "MESH" else None):
                if idb is None or idb.as_pointer() in seen or not idb.animation_data: continue
                seen.add(idb.as_pointer()); L += [(idb, d.data_path, d.array_index) for d in idb.animation_data.drivers]
    def get(idb, p, i): v = idb.path_resolve(p); return v if isinstance(v, (int, float)) else v[i]
    now = sc.frame_current; vals = []
    for fr in range(f0, f1 + 1): sc.frame_set(fr); dg = bpy.context.evaluated_depsgraph_get(); vals.append([get(idb.evaluated_get(dg), p, i) for idb, p, i in L])
    ed = bpy.context.preferences.edit; old = ed.keyframe_new_interpolation_type; ed.keyframe_new_interpolation_type = "LINEAR"; nk = 0
    for (idb, p, i), v in zip(L, zip(*vals)):
        cur = idb.path_resolve(p); arr = not isinstance(cur, (int, float)); idb.driver_remove(p, i) if arr else idb.driver_remove(p); own, _, prop = p.rpartition("."); own = idb.path_resolve(own) if own else idb
        def put(x):
            if arr: getattr(own, prop)[i] = x
            else: setattr(own, prop, x)
        if max(v) - min(v) < 1e-6: put(v[0]); continue
        nk += 1
        for n, x in enumerate(v):
            if 0 < n < len(v) - 1 and abs(v[n - 1] - x) < 1e-7 and abs(v[n + 1] - x) < 1e-7: continue
            put(x); own.keyframe_insert(prop, index=i, frame=f0 + n) if arr else own.keyframe_insert(prop, frame=f0 + n)
    ed.keyframe_new_interpolation_type = old; sc.frame_set(now); return nk, len(L) - nk

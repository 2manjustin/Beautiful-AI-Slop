"""figure_ref.py — reference-textured minifigure (approach C).

Every part is built at the size/position it has on the approved lineup sheet (ref_specs.py) and the sheet itself is
front-projected onto it (characters/<ID>/tex/body.png from ref_prep.py). Sides/backs fall back to colours sampled from
the sheet. Hair / hats are the sheet's own hair silhouette extruded into a rounded solid. Faces are decal planes
(one per expression x talking), painted from the sheet's own eyes / brows / mouth.

Rig interface = figure_hq.Figure (root, hips, hips_z, legs, torso, arms, head, head_z, face, props hand*, mouths,
brows, extra_toggle, robot, scale) plus .faces {(expr, talking): [objs]} used by director.py.
"""
import json, math, os
import numpy as np
import bpy, bmesh
from mathutils import Matrix, Vector
import brick_engine as E
from brick_engine import empty, cyl, disc, arc_ribbon, hexc, _link
from figure_hq import rbox, torus_arc, tmat
from ref_specs import SPECS, K

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EXPRS = ["smile", "grin", "open", "frown", "flat", "smirk", "worried", "sad", "shock", "angry"]


def lin(c):
    return tuple(((v + 0.055) / 1.055) ** 2.4 if v > 0.04045 else v / 12.92 for v in c[:3])


def proj_material(name, img_path):
    """one material per figure: base = mix(object colour, front-projected sheet, alpha * frontness).
    Per-object projection comes from object custom props pu, pv, po (affine local->uv), pf (local front dir),
    side (1 = ignore frontness: extruded silhouettes), rough."""
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; N = nt.nodes; L = nt.links
    b = N["Principled BSDF"]
    tc = N.new("ShaderNodeTexCoord")
    def attr(nm):
        a = N.new("ShaderNodeAttribute"); a.attribute_type = "OBJECT"; a.attribute_name = nm; return a
    pu, pv, po, pf, side, rough = attr("pu"), attr("pv"), attr("po"), attr("pf"), attr("side"), attr("rough")
    du = N.new("ShaderNodeVectorMath"); du.operation = "DOT_PRODUCT"
    dv = N.new("ShaderNodeVectorMath"); dv.operation = "DOT_PRODUCT"
    L.new(tc.outputs["Object"], du.inputs[0]); L.new(pu.outputs["Vector"], du.inputs[1])
    L.new(tc.outputs["Object"], dv.inputs[0]); L.new(pv.outputs["Vector"], dv.inputs[1])
    uvc = N.new("ShaderNodeCombineXYZ")
    L.new(du.outputs["Value"], uvc.inputs[0]); L.new(dv.outputs["Value"], uvc.inputs[1])
    add = N.new("ShaderNodeVectorMath"); add.operation = "ADD"
    L.new(uvc.outputs[0], add.inputs[0]); L.new(po.outputs["Vector"], add.inputs[1])
    img = N.new("ShaderNodeTexImage"); img.image = bpy.data.images.load(img_path, check_existing=True)
    img.extension = "CLIP"; img.interpolation = "Cubic"
    L.new(add.outputs[0], img.inputs[0])
    fr = N.new("ShaderNodeVectorMath"); fr.operation = "DOT_PRODUCT"
    L.new(tc.outputs["Normal"], fr.inputs[0]); L.new(pf.outputs["Vector"], fr.inputs[1])
    mr = N.new("ShaderNodeMapRange"); mr.inputs["From Min"].default_value = 0.35; mr.inputs["From Max"].default_value = 0.75
    L.new(fr.outputs["Value"], mr.inputs["Value"])
    mx = N.new("ShaderNodeMath"); mx.operation = "MAXIMUM"
    L.new(mr.outputs["Result"], mx.inputs[0]); L.new(side.outputs["Fac"], mx.inputs[1])
    fac = N.new("ShaderNodeMath"); fac.operation = "MULTIPLY"
    L.new(mx.outputs[0], fac.inputs[0]); L.new(img.outputs["Alpha"], fac.inputs[1])
    oi = N.new("ShaderNodeObjectInfo")
    # side texture (hair): the front image re-sampled with depth (local y) driving u -> sculpted locks on the sides
    ps, st = attr("ps"), attr("sidetex")
    ds = N.new("ShaderNodeVectorMath"); ds.operation = "DOT_PRODUCT"
    L.new(tc.outputs["Object"], ds.inputs[0]); L.new(ps.outputs["Vector"], ds.inputs[1])
    uvs = N.new("ShaderNodeCombineXYZ")
    L.new(ds.outputs["Value"], uvs.inputs[0]); L.new(add.outputs[0], uvs.inputs[1])   # v from the front mapping
    sep = N.new("ShaderNodeSeparateXYZ"); L.new(add.outputs[0], sep.inputs[0])
    L.new(sep.outputs["Y"], uvs.inputs[1])
    adds = N.new("ShaderNodeVectorMath"); adds.operation = "ADD"
    ps0 = attr("ps0")
    L.new(uvs.outputs[0], adds.inputs[0]); L.new(ps0.outputs["Vector"], adds.inputs[1])
    img2 = N.new("ShaderNodeTexImage"); img2.image = bpy.data.images.load(img_path.replace("body.png", "hairtex.png"), check_existing=True); img2.extension = "CLIP"; img2.interpolation = "Cubic"
    L.new(adds.outputs[0], img2.inputs[0])
    sfac = N.new("ShaderNodeMath"); sfac.operation = "MULTIPLY"
    L.new(st.outputs["Fac"], sfac.inputs[0]); L.new(img2.outputs["Alpha"], sfac.inputs[1])
    smix = N.new("ShaderNodeMix"); smix.data_type = "RGBA"
    L.new(sfac.outputs[0], smix.inputs["Factor"]); L.new(oi.outputs["Color"], smix.inputs[6]); L.new(img2.outputs["Color"], smix.inputs[7])
    mix = N.new("ShaderNodeMix"); mix.data_type = "RGBA"
    L.new(fac.outputs[0], mix.inputs["Factor"]); L.new(smix.outputs[2], mix.inputs[6]); L.new(img.outputs["Color"], mix.inputs[7])
    tint = attr("tint"); tm = N.new("ShaderNodeMix"); tm.data_type = "RGBA"; tm.blend_type = "MULTIPLY"
    tm.inputs["Factor"].default_value = 1.0
    L.new(mix.outputs[2], tm.inputs[6]); L.new(tint.outputs["Color"], tm.inputs[7])
    L.new(tm.outputs[2], b.inputs["Base Color"])
    L.new(rough.outputs["Fac"], b.inputs["Roughness"])
    b.inputs["Coat Roughness"].default_value = 0.15
    cw_, sp_ = attr("coat"), attr("spec")
    L.new(cw_.outputs["Fac"], b.inputs["Coat Weight"]); L.new(sp_.outputs["Fac"], b.inputs["Specular IOR Level"])
    # sculpted-strand bump for the sides/back of extruded hair (per-object strength "bump")
    wv = N.new("ShaderNodeTexWave"); wv.wave_type = "BANDS"; wv.bands_direction = "Z"
    wv.inputs["Scale"].default_value = 7; wv.inputs["Distortion"].default_value = 5; wv.inputs["Detail"].default_value = 3
    L.new(tc.outputs["Object"], wv.inputs["Vector"])
    bump = N.new("ShaderNodeBump"); bs = attr("bump")
    L.new(bs.outputs["Fac"], bump.inputs["Strength"]); L.new(wv.outputs["Fac"], bump.inputs["Height"])
    L.new(bump.outputs["Normal"], b.inputs["Normal"])
    return m


def decal_material(name, path):
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; b = nt.nodes["Principled BSDF"]
    t = nt.nodes.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(path, check_existing=True)
    t.extension = "CLIP"; t.interpolation = "Cubic"
    nt.links.new(t.outputs["Color"], b.inputs["Base Color"]); nt.links.new(t.outputs["Alpha"], b.inputs["Alpha"])
    b.inputs["Roughness"].default_value = 0.35; b.inputs["Coat Weight"].default_value = 0.25
    b.inputs["Specular IOR Level"].default_value = 0.4
    try:
        m.surface_render_method = "BLENDED"
    except Exception:
        pass
    return m


def _claw(name, w, d, h, style, material, parent, loc):
    """Open brick hand, extruded along Y, opening away from the wrist (-Z). Top edge at z=0."""
    pts = []
    def arc(cx, cz, r, a0, a1, k):
        for q in range(k + 1):
            a = math.radians(a0 + (a1 - a0) * q / k); pts.append((cx + r * math.cos(a), cz + r * math.sin(a)))
    if style == "round":
        ro = w * 0.56; ri = ro * 0.50; cz = -h * 0.52; g = 38
        arc(0, cz, ro, -90 + g, 270 - g, 28)
        arc(0, cz, ri, 270 - g * 1.15, -90 + g * 1.15, 20)
    else:
        c = w * 0.19; n0 = w * 0.16; top = -h * 0.46
        arc(w / 2 - c, -c, c, 0, 90, 4); arc(-w / 2 + c, -c, c, 90, 180, 4)
        arc(-w / 2 + c, -h + c, c, 180, 270, 4); arc(-n0 - c * 0.6, -h + c * 0.6, c * 0.6, 270, 360, 3)
        arc(0, top - n0, n0, 180, 0, 8)
        arc(n0 + c * 0.6, -h + c * 0.6, c * 0.6, 180, 270, 3); arc(w / 2 - c, -h + c, c, 270, 360, 4)
    me = bpy.data.meshes.new(name); m = len(pts)
    v = [(x, -d / 2, z) for x, z in pts] + [(x, d / 2, z) for x, z in pts]
    f = [tuple(range(m)), tuple(range(2 * m - 1, m - 1, -1))] + [(q, q + m, (q + 1) % m + m, (q + 1) % m) for q in range(m)]
    me.from_pydata(v, [], f)
    bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); o.location = loc; o.data.materials.append(material); _link(o, parent)
    b = o.modifiers.new("bev", "BEVEL"); b.width = w * 0.13; b.segments = 5; b.limit_method = "ANGLE"; b.angle_limit = math.radians(50)
    for pl in me.polygons: pl.use_smooth = True
    o.modifiers.new("wn", "WEIGHTED_NORMAL")
    if style == "round":   # wrist stub joining the claw to the sleeve
        cyl(f"{name}_wrist", w * 0.32, 0.1, (loc[0], loc[1], loc[2] - 0.01), material, parent, seg=24)
    return o


class Figure:
    def __init__(self, name, spec=None):
        self.name = name; self.S = S = SPECS[name]
        self.scale = 1.0; self.robot = bool(S.get("robot"))
        self.mouths, self.brows, self.props, self.extra_toggle, self.faces = {}, {}, {}, {}, {}
        self.legs, self.arms = {}, {}
        d = os.path.join(ROOT, "characters", name, "tex")
        self.texdir = d
        self.cols = {k: (lin(v) if v else None) for k, v in json.load(open(os.path.join(d, "colors.json"))).items()}
        for k, h in S.get("cols", {}).items():   # hand-picked overrides (hex, sRGB)
            self.cols[k] = hexc(h)
        self.skin_tint = None
        if name in self.SKINFIX:   # lk2: sheet skin reads tan/ruddy under the warm lanterns -> the cast's light yellow-beige
            src = self.cols["skin"]; dst = hexc(self.SKINFIX[name])
            self.skin_tint = [max(0.5, min(2.0, d / max(1e-4, s_))) for d, s_ in zip(dst, src)]
            for k in ("skin", "head", "handL", "handR"):
                self.cols[k] = dst
        self.mat = proj_material(f"{name}_proj", os.path.join(d, "body.png"))
        if name in self.CLEAN_HAIR:
            self._clean_painted_hair()
        self.root = empty(f"{name}_root")
        self.textured = []   # (obj, fallback colour, rough, side)
        if self.robot:
            self._robot()
        else:
            self._human()
        self._bind()

    # sheet px -> root space
    def X(self, px):
        return (px - self.S["cx"]) * K

    def Z(self, py):
        return (self.S["ground"] - py) * K

    def col(self, key, default=(0.5, 0.5, 0.5)):
        c = self.cols.get(key)
        return c if c else default

    def part(self, name, size, loc, parent, colour, rough=0.45, bevel=0.06, seg=3, rot=(0, 0, 0), taper=None, side=0.0, tex=True):
        o = rbox(name, size, loc, self.mat, parent, bevel, seg=seg, rot=rot, taper=taper)
        self.textured.append((o, colour, rough, side, tex))
        return o

    def _bind(self):
        """bake per-object projection params from the rest pose."""
        bpy.context.view_layer.update()
        S = self.S; cx0, cy0, cw, ch = S["crop"]
        rinv = self.root.matrix_world.inverted()
        for o, colour, rough, side, tex in self.textured:
            M = rinv @ o.matrix_world
            o["pu"] = [M[0][0] / (K * cw), M[0][1] / (K * cw), M[0][2] / (K * cw)]
            o["pv"] = [M[2][0] / (K * ch), M[2][1] / (K * ch), M[2][2] / (K * ch)]
            o["po"] = [M[0][3] / (K * cw) + (S["cx"] - cx0) / cw, M[2][3] / (K * ch) + 1 - (S["ground"] - cy0) / ch, 0.0]
            if not tex:   # push uv far outside the image -> alpha 0 -> fallback colour
                o["po"] = [5.0, 5.0, 0.0]
            R = M.to_3x3().normalized()
            f = R.transposed() @ Vector((0, -1, 0))
            o["pf"] = list(f.normalized())
            t_ = float(o.get("tintv", 1.0)); o["tint"] = list(o["tintc"]) if "tintc" in o else [t_, t_, t_]
            o["coat"] = float(o.get("coatv", 0.25)); o["spec"] = float(o.get("specv", 0.4))
            o["side"] = float(side); o["rough"] = float(rough); o["bump"] = float(o.get("bump", 0.0))
            o.color = tuple(colour) + (1.0,)
            if o.get("sidetex"):   # local y (depth) -> u across the hair, centred on the head
                o["ps"] = [0.0, 0.85 / (K * cw), 0.0]
                hx0, hx1 = S["head"][0], S["head"][1]
                o["ps0"] = [((hx0 + hx1) / 2 - cx0) / cw, 0.0, 0.0]
            else:
                o["sidetex"] = 0.0; o["ps"] = [0.0, 0.0, 0.0]; o["ps0"] = [0.0, 0.0, 0.0]

    # ------------------------------------------------------------------ human
    def _human(self):
        S, n = self.S, self.name
        X, Z = self.X, self.Z
        tx0, tx1, ty0, ty1 = S["torso"]
        tw = (tx1 - tx0) * K; th = (ty1 - ty0) * K
        Dt = max(0.62, tw * 0.5)
        lx0, lx1, ly0, ly1 = S["legs"]
        hips_z = Z(ly0); self.hips_z = hips_z
        self.hips = empty(f"{n}_hips", (0, 0, hips_z), self.root)
        skin = self.col("skin")
        # legs
        sy, sx0, sx1 = S["shoe"]
        mid = (lx0 + lx1) / 2; gap = S.get("gap", 8)
        rbox_pel = self.part(f"{n}_pelvis", ((lx1 - lx0) * K * 0.96, Dt * 0.92, 0.22), (X(mid), 0, -0.1), self.hips, self.col("legs"), 0.55, 0.04)
        for side, a, b_ in (("L", lx0, mid - gap / 2), ("R", mid + gap / 2, lx1)):
            cxp = (a + b_) / 2
            piv = empty(f"{n}_leg{side}", (X(cxp), 0, -0.05), self.hips)
            leg_len = (sy - ly0) * K - 0.05
            self.part(f"{n}_leg{side}_m", ((b_ - a) * K, Dt * 0.92, leg_len), (0, 0, -leg_len / 2), piv, self.col("legs"), 0.55, 0.05)
            sw = (sx1 - sx0) / 2 * K
            shoe_h = (S["ground"] - sy) * K
            scx = (sx0 + (sx1 - sx0) / 4) if side == "L" else (sx1 - (sx1 - sx0) / 4)
            self.part(f"{n}_shoe{side}", (sw * 0.98, Dt * 1.12, shoe_h), (X(scx) - X(cxp), -Dt * 0.08, -(hips_z - 0.05) + shoe_h / 2), piv,
                      self.col("shoe", (0.05, 0.05, 0.05)), 0.35, 0.06, seg=4)
            self.legs[side] = piv
        # torso (origin at its bottom centre)
        tcx = (tx0 + tx1) / 2
        self.torso = empty(f"{n}_torso", (X(tcx), 0, Z(ty1) - hips_z), self.hips)
        taper = S.get("taper", 1.0)
        self.part(f"{n}_torso_m", (tw, Dt, th), (0, 0, th / 2), self.torso, self.col("torso"), 0.6, 0.07, seg=4,
                  taper=(taper, 1.0) if taper != 1.0 else None)
        # arms (lk2): modelled minifig arms instead of sheet-projected slabs. Each arm = rounded shoulder ball at a
        # pivot INSIDE the arm top (stays attached in any pose) + sleeve + (skin forearm for short sleeves) + elbow
        # joint + forearm + flat-coloured hand. Colours/materials per ARMS (sampled from the sheet), so the backs and
        # sides of raised arms are never skin slabs or ghosted sheet pixels.
        st = self.ARMS.get(n, {})
        skin_c = self.col("skin")
        sleeve_c = hexc(st["sleeve"]) if st.get("sleeve") else self.col("armR", self.col("torso"))
        sleeve_m = tmat(f"{n}_sleeveA", sleeve_c, st.get("kind", "fabric"))
        if st.get("tweed_box"):   # lk3: the sheet's own herringbone tweed, cut from the sleeve and box-projected on the arm parts
            sleeve_m = self._sheet_tweed_mat(st["tweed_box"])
        skin_m = tmat(f"{n}_skinA", skin_c, "skin")
        frac = st.get("frac", 1.0)
        self.elbows = {}
        for side in ("L", "R"):
            tcx_, ty_, bcx, by_, w = S[f"arm{side}"]
            if S.get("arm_tex") == "mirror" and side != S.get("mirror_from", "R"):
                o_t = S[f"arm{S['mirror_from']}"]
                tcx_, ty_, bcx, by_, w = 2 * S["cx"] - o_t[0], o_t[1], 2 * S["cx"] - o_t[2], o_t[3], o_t[4]
            aw = w * K * st.get("w", 1.0); ad = min(Dt * 0.92, w * K * st.get("d", 0.98))
            inward = (w * K - aw) / 2 * (1 if X(tcx_) < X(tcx) else -1)   # keep the slimmer arm flush with the torso
            dx, dz = (bcx - tcx_) * K, -(by_ - ty_) * K
            Lr = math.hypot(dx, dz); theta = -math.asin(max(-1, min(1, dx / Lr))) * st.get("splay", 0.6)
            r = aw * 0.5
            px0, pz0 = X(tcx_) - X(tcx) + inward, Z(ty_) - Z(ty1) - 0.02
            piv = empty(f"{n}_arm{side}", (px0 - r * math.sin(theta), 0, pz0 - r * math.cos(theta)), self.torso)
            geo = empty(f"{n}_armgeo{side}", (0, 0, 0), piv); geo.rotation_euler = (0, theta, 0)
            ze = r - Lr * 0.5            # elbow height (geo frame)
            zw = r - Lr                  # wrist
            # shoulder ball (sleeve colour) centred on the pivot
            rbox(f"{n}_shoulder{side}", (aw * 0.99, ad * 0.99, aw * 1.0), (0, 0, 0), sleeve_m, geo, aw * 0.3, seg=4)
            zs = r - frac * Lr           # sleeve end
            up_end = max(zs, ze) if frac < 0.5 else ze
            rbox(f"{n}_armm{side}", (aw, ad, r - up_end + 0.02), (0, 0, (r + up_end) / 2 - 0.01), sleeve_m, geo, 0.05, seg=3)
            if frac < 0.5:   # short sleeve: hem band + bare upper arm down to the elbow
                rbox(f"{n}_hem{side}", (aw * 1.05, ad * 1.05, 0.08), (0, 0, zs + 0.03), sleeve_m, geo, 0.03, seg=2)
                rbox(f"{n}_upskin{side}", (aw * 0.9, ad * 0.9, zs - ze + 0.06), (0, 0, (zs + ze) / 2), skin_m, geo, 0.04, seg=3)
            elb = empty(f"{n}_elbow{side}", (0, 0, ze), geo)
            fore_m = sleeve_m if frac >= 0.5 else skin_m
            fw = 0.94 if frac >= 0.5 else 0.9
            rbox(f"{n}_elbj{side}", (aw * fw * 0.99, ad * fw * 0.99, aw * fw * 0.9), (0, 0, 0), fore_m, elb, aw * fw * 0.3, seg=3)
            zs_e = zs - ze   # sleeve end relative to the elbow (negative = below the elbow)
            if frac >= 0.5 and zs_e > zw - ze:
                rbox(f"{n}_fore{side}", (aw * fw, ad * fw, -zs_e + 0.02), (0, 0, zs_e / 2), sleeve_m, elb, 0.05, seg=3)
            else:
                rbox(f"{n}_fore{side}", (aw * fw, ad * fw, ze - zw + 0.02), (0, 0, (zw - ze) / 2), fore_m, elb, 0.03, seg=3)
            if st.get("cuff3"):   # gold / white / gold trim like the sheet's jacket cuff
                gm = tmat(f"{n}_cuffA", hexc(st["cuff"]), "fabric"); wm = tmat(f"{n}_cuffW", hexc("#EFEAE0"), "fabric")
                for zz, hh_, mm, ww in ((0.17, 0.045, gm, 1.05), (0.125, 0.05, wm, 1.045), (0.08, 0.045, gm, 1.05)):
                    rbox(f"{n}_cuff{side}{zz}", (aw * fw * ww, ad * fw * ww, hh_), (0, 0, zw - ze + zz), mm, elb, 0.012, seg=2)
            elif st.get("cuff"):   # ONE cuff band just above the wrist
                cm = tmat(f"{n}_cuffA", hexc(st["cuff"]), "plastic")
                rbox(f"{n}_cuff{side}", (aw * fw * 1.05, ad * fw * 1.05, st.get("cuff_h", 0.06)), (0, 0, zw - ze + st.get("cuff_z", 0.13)), cm, elb, 0.02, seg=2)
            hx0, hx1, hy0, hy1 = S[f"hand{side}"]
            if S.get("arm_tex") == "mirror" and side != S.get("mirror_from", "R"):
                o_h = S[f"hand{S['mirror_from']}"]
                hx0, hx1, hy0, hy1 = 2 * S["cx"] - o_h[1], 2 * S["cx"] - o_h[0], o_h[2], o_h[3]
            hcx = (hx0 + hx1) / 2
            # hand: old position (pivot-at-top frame) -> elbow frame
            hand = empty(f"{n}_hand{side}", (0, -0.04, zw - ze), elb)   # wrist, aligned with the forearm
            hw, hh = (hx1 - hx0) * K, (hy1 - hy0) * K
            hz = (Z(hy0) - Z(by_))
            hscale = st.get("hand", 0.72)
            # open C-hand like the reference sheets: square block with a U notch (TEEN/MOM/GRANDPA) or a round claw (GRANDMA)
            cw_ = aw * fw * st.get("hand_w", 1.0); cd_ = ad * 0.8
            _claw(f"{n}_handm{side}", cw_, cd_, cw_ * st.get("hand_h", 0.86), st.get("claw", "square"), skin_m, hand, (0, 0.04, 0.03))
            self.arms[side] = piv; self.props[f"hand{side}"] = hand; self.elbows[side] = elb
        # head (origin = torso top centre)
        hx0, hx1, hy0, hy1 = S["head"]
        hw, hh = (hx1 - hx0) * K, (hy1 - hy0) * K
        self.Dh = Dh = hw * 0.9
        self.head = empty(f"{n}_head", (0, 0, th), self.torso)
        hcx = (hx0 + hx1) / 2
        self.head_x = X(hcx) - X(tcx)
        neck_z = Z(hy1) - Z(ty0)
        cyl(f"{n}_neck", hw * 0.28, max(0.06, neck_z + 0.06), (self.head_x, 0, max(0.03, neck_z / 2)), E.mat(f"{n}_neckm", skin, rough=0.4, coat=0.2), self.head, seg=24)
        hc_z = (Z(hy0) + Z(hy1)) / 2 - Z(ty0)
        hm_ = self.part(f"{n}_headm", (hw, Dh, hh), (self.head_x, 0, hc_z), self.head, skin, 0.4, min(hw, hh) * 0.16, seg=5)
        self.head_z = (Z(hy0) + Z(hy1)) / 2
        self.face = empty(f"{n}_face", (self.head_x, -Dh / 2, hc_z), self.head)
        self._hair()
        self._faces()

    def _faces(self):
        S, n = self.S, self.name
        fx0, fx1, fy0, fy1 = S["face"]
        w, h = (fx1 - fx0) * K, (fy1 - fy0) * K
        hx0, hx1, hy0, hy1 = S["head"]
        cx = self.X((fx0 + fx1) / 2) - self.X((hx0 + hx1) / 2)
        cz = self.Z((fy0 + fy1) / 2) - (self.Z(hy0) + self.Z(hy1)) / 2
        if n in ("GRANDMA", "GRANDPA"):   # soft forehead wrinkles
            wm_ = tmat(f"{n}_wr", hexc("#D79A72"), "print")
            for q, (ww, zz) in enumerate(((0.21, 0.0), (0.17, 0.055))):
                arc_ribbon(f"{n}_wr{q}", ww * 2.4, 67, 113, 0.012, wm_, self.face, (cx, -0.006, cz + h * (0.52 if n == "GRANDPA" else 0.50) + zz - ww * 2.4))
        if n in ("GIRL", "TEEN"):   # clean modelled brows (the printed ones carry scraps of painted hair)
            ink = tmat("brow_ink", hexc("#1A1512"), "print"); k_ = w / {"GIRL": 496.0, "TEEN": 480.0}[n]; W_ = w / k_
            self.browobj = []
            for sx, bx, by in ((-1, 45, 21), (1, 204, 21)) if n == "TEEN" else ((-1, 158, 50), (1, 354, 50)):
                if n == "TEEN": o_ = rbox(f"{n}_brow{sx}", (84 * k_, 0.012, 17 * k_), (cx + (bx - W_ / 2) * k_, -0.006, cz + h / 2 - by * k_), ink, self.face, 0.005, rot=(0, math.radians(-4 * sx), 0))
                else: o_ = arc_ribbon(f"{n}_brow{sx}", 0.17, 58, 122, 0.03, ink, self.face, (cx + (bx - W_ / 2) * k_, -0.006, cz + h / 2 - by * k_ - 0.17))
        if n == "GRANDMA":
            self._glasses(cx, cz, w)
        me = bpy.data.meshes.new(f"{n}_decal")
        me.from_pydata([(-w / 2, 0, -h / 2), (w / 2, 0, -h / 2), (w / 2, 0, h / 2), (-w / 2, 0, h / 2)], [], [(0, 1, 2, 3)])
        uv = me.uv_layers.new(name="UV")
        for i, l in enumerate(me.loops):
            uv.data[i].uv = [(0, 0), (1, 0), (1, 1), (0, 1)][l.vertex_index]
        for e in EXPRS:
            for talk in (False, True):
                p = os.path.join(self.texdir, f"face_{e}{'_talk' if talk else ''}.png")
                o = bpy.data.objects.new(f"{n}_face_{e}{'_t' if talk else ''}", me)
                dm = decal_material(f"{n}_fm_{e}{talk}", p)
                if n in ("GRANDMA", "TEEN", "GIRL", "MOM"):
                    self._mirror_brow(dm)
                elif n in self.DECAL_CLIP:   # lk2: drop a painted hair strand baked into the face decal (x0,x1,y0,y1 px from top-left)
                    self._clip_decal(dm, self.DECAL_CLIP[n])
                o.data = me.copy(); o.data.materials.append(dm)
                o.location = (cx, -0.004, cz); _link(o, self.face)
                o.visible_shadow = False
                o.hide_render = not (e == "smile" and not talk)
                self.faces[(e, talk)] = [o]

    # lk2 arm styles (sleeve colour sampled from the sheet, sRGB hex). frac = sleeve length (1 = long sleeve).
    ARMS = {"TEEN": dict(sleeve="#2C63AC", kind="denim", cuff="#C08A2E", cuff3=True),
            "MOM": dict(sleeve="#E9E3D8", kind="fabric", frac=0.40, w=1.0, d=0.96),
            "GRANDMA": dict(sleeve="#3F6B3C", kind="knit", skinfix=True, tweed_box=(720, 744, 425, 492), claw="round", w=1.0, hand_h=1.0),
            "GRANDPA": dict(sleeve="#7A5A3F", kind="tweed", tweed="#563C28", tweed_box=(1232, 1288, 330, 398),
                            cuff="#EEE8DA", cuff_z=0.045, cuff_h=0.075),   # lk3: cream shirt cuff at the wrist (sheet)
            "GIRL": dict(sleeve="#D6A943", kind="knit"),
            "MR_WU": dict(sleeve="#A98A5E", kind="fabric"),
            "CHEF": dict(sleeve="#DCD7CE", kind="fabric")}

    CLEAN_HAIR = {"GRANDPA", "GRANDMA", "MOM", "TEEN", "GIRL"}

    def _clean_painted_hair(self):
        """lk2: the sheet's painted hair (grey/white) inside the head box is projected onto the head under the sculpted
        hair -> a painted hairline shows below the sculpt (double layer). Make those pixels transparent so the head
        falls back to flat skin there (in-memory copy of body.png; files untouched)."""
        from PIL import Image, ImageFilter
        S = self.S; cx0, cy0, cw, ch = S["crop"]
        node = next(nd for nd in self.mat.node_tree.nodes if nd.type == "TEX_IMAGE" and nd.image and nd.image.filepath.endswith("body.png"))
        src = node.image; W, H = src.size
        px = np.empty(W * H * 4, np.float32); src.pixels.foreach_get(px); px = px.reshape(H, W, 4)   # bottom-up rows
        sc = W / cw
        hx0, hx1, hy0, hy1 = S["head"]; fx0, fx1, fy0, fy1 = S["face"]
        def col_(x): return int(round((x - cx0) * sc))
        def row_(y): return H - 1 - int(round((y - cy0) * sc))   # sheet y -> bottom-up row
        mask = np.zeros((H, W), bool)
        hm = np.asarray(Image.open(os.path.join(self.texdir, "hair.png")).resize((W, H)).filter(ImageFilter.MaxFilter(9)))[::-1] > 127
        r0, r1 = row_(hy1 + 2), row_(hy0 - 40); c0, c1 = col_(hx0 - 12), col_(hx1 + 12)
        sub = px[r0:r1, c0:c1, :3]
        grey = (sub.max(-1) - sub.min(-1) < 0.09) & (sub.max(-1) > 0.25)
        mask[r0:r1, c0:c1] = grey | hm[r0:r1, c0:c1]
        mask[row_(fy0 - 2):r1, c0:c1] |= True   # forehead band above the printed face = hair/fringe on the sheet
        if self.name in ("TEEN", "MOM", "GIRL"):   # retry: old painted black hair/fringe on the head box
            mask[r0:r1, c0:c1] |= sub.max(-1) < 0.62
            mask[row_(fy0 + 14):r1, c0:c1] = True
        if self.name in self.CORNER_CLEAN:   # lk3: painted cream curl highlights at the face's upper corners (under the perm)
            fx_, fy_ = self.CORNER_CLEAN[self.name]
            cw_ = (hx1 - hx0) * fx_; rr = row_(fy0 + (fy1 - fy0) * fy_)
            # paint (not cut) the corners with the sheet's own nearby face skin, so no flat-colour rectangle shows
            cA, cB = col_(hx0 + cw_), col_(hx1 - cw_)
            band = px[rr - 30:rr - 4, cA:cB, :3].reshape(-1, 3)
            band = band[(band.max(-1) - band.min(-1)) > 0.12]   # skin pixels only (not grey glasses/brows)
            sk = np.median(band, 0) if len(band) > 20 else None
            for a0, a1, inner in ((col_(hx0 - 12), cA, 1), (cB, c1, 0)):
                if sk is not None:   # feathered towards the face centre and downwards (no hard-edged block)
                    hgt, wid = r1 - rr, a1 - a0
                    gx = np.clip((np.arange(wid) if inner else np.arange(wid)[::-1]) / max(1, wid), 0, 1)
                    gx = np.clip((1 - gx) / 0.45, 0, 1)   # 1 at the outer edge .. 0 at the inner boundary
                    gy = np.clip(np.arange(hgt) / max(1, 0.35 * hgt), 0, 1)   # rows bottom-up: 0 at bottom edge
                    w_ = (gy[:, None] * gx[None, :])[..., None]
                    reg = px[rr:r1, a0:a1, :3]
                    keep = mask[rr:r1, a0:a1][..., None]   # pixels already cut (grey hair) blend from skin, not from grey
                    reg = np.where(keep, sk, reg)
                    px[rr:r1, a0:a1, :3] = reg * (1 - w_) + sk * w_; px[rr:r1, a0:a1, 3] = 1.0
                    mask[rr:r1, a0:a1] = False
        # keep the printed face area itself (eyes/brows/moustache live on the decal, but keep skin shading)
        # (inside the printed-face rect only grey/white pixels go: brows, moustache and glasses live on the face decals)
        px[..., 3][mask] = 0.0
        px[row_(hy1 - 1):r1, c0:c1, 3] = 0.0   # design C: one clean peach skin tone on the whole head
        if False:   # retry: whole forehead + brow band = clean skin (stray painted curl); brows live on the decal
            r_ = row_(fy0 + 32); f_ = max(1, int(8 * sc))
            px[r_:r1, c0:c1, 3] = 0.0
            px[r_ - f_:r_, c0:c1, 3] *= np.linspace(1, 0, f_)[:, None]
        img = bpy.data.images.new(f"{self.name}_body_clean", W, H, alpha=True)
        img.colorspace_settings.name = src.colorspace_settings.name
        img.pixels.foreach_set(px.ravel()); img.pack()
        node.image = img

    CORNER_CLEAN = {"GRANDMA": (0.24, 0.32)}

    def _sheet_tweed_mat(self, box):
        """lk3: tileable tweed swatch cut from the sheet sleeve (sheet px box x0,x1,y0,y1), sheet lighting flattened by
        dividing out a broad blur, mirror-tiled 2x2 so it repeats seamlessly; box-projected in object space at the
        sheet's own scale (K) so the herringbone matches the jacket's projected weave."""
        S = self.S; cx0, cy0, cw, ch = S["crop"]
        src = bpy.data.images.load(os.path.join(self.texdir, "body.png"), check_existing=True)
        W, H = src.size; sc = W / cw
        px = np.empty(W * H * 4, np.float32); src.pixels.foreach_get(px); px = px.reshape(H, W, 4)[::-1, :, :3]  # top-down
        x0, x1, y0, y1 = box
        c0, c1, r0, r1 = [int(round(v)) for v in ((x0 - cx0) * sc, (x1 - cx0) * sc, (y0 - cy0) * sc, (y1 - cy0) * sc)]
        pt = px[r0:r1, c0:c1].astype(np.float64)
        k = 15   # broad box blur (separable, edge-padded) = the sheet's shading; divide it out, keep the weave
        pad = np.pad(pt, ((k, k), (k, k), (0, 0)), mode="edge")
        cs = np.cumsum(np.cumsum(pad, 0), 1); cs = np.pad(cs, ((1, 0), (1, 0), (0, 0)))
        n2 = 2 * k + 1
        bl = (cs[n2:, n2:] - cs[:-n2, n2:] - cs[n2:, :-n2] + cs[:-n2, :-n2]) / (n2 * n2)
        flat = pt / np.maximum(bl, 1e-3) * pt.reshape(-1, 3).mean(0)
        flat = np.clip(flat, 0, 1)
        tile = np.concatenate([flat, flat[:, ::-1]], 1); tile = np.concatenate([tile, tile[::-1]], 0)
        th, tw = tile.shape[:2]
        rgba = np.concatenate([tile, np.ones((th, tw, 1))], 2)[::-1].astype(np.float32)
        img = bpy.data.images.new(f"{self.name}_tweedSheet", tw, th, alpha=False)
        img.colorspace_settings.name = src.colorspace_settings.name
        img.pixels.foreach_set(rgba.ravel()); img.pack()
        m = bpy.data.materials.new(f"{self.name}_sleeveT"); m.use_nodes = True
        nt = m.node_tree; N = nt.nodes; L = nt.links; b = N["Principled BSDF"]
        b.inputs["Roughness"].default_value = 0.78; b.inputs["Coat Weight"].default_value = 0.0
        tc = N.new("ShaderNodeTexCoord"); mp = N.new("ShaderNodeMapping")
        tile_w = tw / sc * K   # world size of one tile
        mp.inputs["Scale"].default_value = (1 / tile_w, 1 / tile_w, 1 / tile_w)
        L.new(tc.outputs["Object"], mp.inputs["Vector"])
        tx = N.new("ShaderNodeTexImage"); tx.image = img; tx.projection = "BOX"; tx.projection_blend = 0.25
        tx.interpolation = "Cubic"
        L.new(mp.outputs[0], tx.inputs["Vector"]); L.new(tx.outputs["Color"], b.inputs["Base Color"])
        bump = N.new("ShaderNodeBump"); bump.inputs["Strength"].default_value = 0.35; bump.inputs["Distance"].default_value = 0.004
        L.new(tx.outputs["Color"], bump.inputs["Height"]); L.new(bump.outputs["Normal"], b.inputs["Normal"])
        return m

    DECAL_CLIP = {"GRANDMA": (0, 468, 0, 104)}   # lk3: the whole band above the glasses (painted curls both sides)

    def _mirror_brow(self, m):
        """retry: only her left-hand-side-of-frame brow was lost under a painted curl -> mirror the intact one."""
        img = next(nd for nd in m.node_tree.nodes if nd.type == "TEX_IMAGE").image
        if img.get("brow_ok"): return
        W, H = img.size; px = np.empty(W * H * 4, np.float32); img.pixels.foreach_get(px); px = px.reshape(H, W, 4)
        def clear(x0, x1, y0, y1): px[H - y1:H - y0, x0:x1, 3] = 0.0
        def mirror(cx_, y1):   # right-hand brow -> left
            for x in range(0, int(cx_)):
                q = int(2 * cx_ - x)
                px[H - y1:H, x] = px[H - y1:H, q] if q < W else 0.0
        if self.name == "GRANDMA": mirror(W / 2, 104)
        elif self.name == "MOM": mirror(222, 50)
        elif self.name == "TEEN": clear(0, W, 0, 64)
        else: clear(0, W, 0, 74)
        img.pixels.foreach_set(px.ravel()); img.pack(); img["brow_ok"] = 1

    def _glasses(self, cx, cz, w):
        """retry: real round wire glasses exactly over the (broken) printed rims."""
        k = w / 468.0; m = tmat(f"{self.name}_wire", hexc("#A5A29B"), "plastic"); y = -0.045
        for sx, x in ((-1, 140), (1, 325)):
            X_ = cx + (x - 234) * k; Z_ = cz + (220 - 192) * k
            torus_arc(f"{self.name}_rim{sx}", 63 * k, 0.017, 360, m, self.face, (X_, y, Z_), rot=(math.radians(90), 0, 0), nu=48, nv=10)
            cyl(f"{self.name}_temple{sx}", 0.015, 0.34, (X_ + sx * (63 * k + 0.0), y + 0.17, Z_ + 0.02), m, self.face, rot=(math.radians(90), 0, 0), seg=12)
        cyl(f"{self.name}_bridge", 0.016, 62 * k, (cx + (232.5 - 234) * k, y, cz + (220 - 178) * k), m, self.face, rot=(0, math.radians(90), 0), seg=12)

    def _clip_decal(self, m, box):
        node = next(nd for nd in m.node_tree.nodes if nd.type == "TEX_IMAGE")
        img = node.image
        if img.get("lk2_clipped"):
            return
        W, H = img.size
        px = np.empty(W * H * 4, np.float32); img.pixels.foreach_get(px); px = px.reshape(H, W, 4)
        x0, x1, y0, y1 = box
        px[H - y1:H - y0, x0:x1, 3] = 0.0
        img.pixels.foreach_set(px.ravel()); img.pack(); img["lk2_clipped"] = 1

    SKINFIX = {k: "#F3BC94" for k in ("GRANDMA", "GRANDPA", "TEEN", "MOM", "GIRL", "MR_WU", "CHEF")}

    SCULPT = {"TEEN": "swoop", "MOM": "bun", "GRANDMA": "curly", "GRANDPA": "side", "GIRL": "pigtails"}

    def _hair_sculpt(self, style):
        """approach A's sculpted metaball hair, fitted onto this sheet-sized head (holds up from the side)."""
        import figure_hq as HA
        S, n = self.S, self.name
        hx0, hx1, hy0, hy1 = S["head"]
        hw, hh = (hx1 - hx0) * K, (hy1 - hy0) * K
        hc_z = (self.Z(hy0) + self.Z(hy1)) / 2 - self.Z(S["torso"][2])
        hp = empty(f"{n}_hairpivot", (self.head_x, 0, hc_z - 0.62 * hh), self.head)
        hp.scale = (hw / 1.02, self.Dh / 0.96, hh / 1.0)
        shim = type("HairShim", (), {})()
        shim.name, shim.hp, shim.spec = n, hp, {"hair_color": S["hair"], "tie_color": S.get("tie", "#F2C230")}
        shim.c = lambda k, d: shim.spec.get(k, d) if isinstance(shim.spec.get(k, d), str) else d
        col = {"GRANDMA": "#C8C9CC", "GRANDPA": "#ECEBE7"}.get(n, S["hair"])   # true silver / white under warm light
        shim.spec["hair_color"] = col
        if n == "GRANDMA":   # QA (EP2 review): sheet hair is a mid silver-grey; #C8C9CC renders near-white/foamy
            col = "#9A9B9F"; shim.spec["hair_color"] = col
        hm = HA.tmat(f"{n}_hairA", col, "hair")
        if n == "GRANDMA":
            b = hm.node_tree.nodes["Principled BSDF"]
            b.inputs["Roughness"].default_value = 0.34; b.inputs["Coat Weight"].default_value = 0.35
            for nd in hm.node_tree.nodes:
                if nd.type == "BUMP":
                    nd.inputs["Strength"].default_value = 0.12
        if n in ("GRANDPA", "GRANDMA", "MOM", "TEEN", "GIRL"):   # lk2: rebuilt sculpts (combed swept-back strands / soft white-grey perm)
            import hair_locks as HL   # retry: thick swept locks
            return {"GRANDPA": HL.grandpa, "GRANDMA": HL.grandma, "MOM": HL.mom, "TEEN": HL.teen, "GIRL": HL.girl}[n](n, hp)
        HA.Figure._hair(shim, style, hm, 1.0)

    def _hair_mat_lk2(self, n, base, groove, rough, coat, scale, strength, direction="X", wave="BANDS", disp=0.0, sweep=None, ao=0.0):
        m = bpy.data.materials.new(f"{n}_hairLK2"); m.use_nodes = True
        nt = m.node_tree; N = nt.nodes; L = nt.links; b = N["Principled BSDF"]
        b.inputs["Roughness"].default_value = rough; b.inputs["Coat Weight"].default_value = coat
        b.inputs["Coat Roughness"].default_value = 0.25
        tc = N.new("ShaderNodeTexCoord")
        if wave == "BANDS":
            tx = N.new("ShaderNodeTexWave"); tx.wave_type = "BANDS"; tx.bands_direction = direction
            tx.inputs["Scale"].default_value = scale; tx.inputs["Distortion"].default_value = 2.2
            tx.inputs["Detail"].default_value = 1.5; tx.inputs["Detail Scale"].default_value = 0.6
            fac = tx.outputs["Fac"]
        else:
            tx = N.new("ShaderNodeTexNoise"); tx.inputs["Scale"].default_value = scale; tx.inputs["Detail"].default_value = 3
            fac = tx.outputs["Fac"]
        if sweep:   # curved, swept-back strands: band coordinate u = x + a*z + b*y^2 (lines rise from the hairline and bend back)
            a_, b_ = sweep
            sp = N.new("ShaderNodeSeparateXYZ"); L.new(tc.outputs["Object"], sp.inputs[0])
            m1 = N.new("ShaderNodeMath"); m1.operation = "MULTIPLY_ADD"; m1.inputs[1].default_value = a_
            L.new(sp.outputs["Z"], m1.inputs[0]); L.new(sp.outputs["X"], m1.inputs[2])
            y2 = N.new("ShaderNodeMath"); y2.operation = "MULTIPLY"; L.new(sp.outputs["Y"], y2.inputs[0]); L.new(sp.outputs["Y"], y2.inputs[1])
            m2 = N.new("ShaderNodeMath"); m2.operation = "MULTIPLY_ADD"; m2.inputs[1].default_value = b_
            L.new(y2.outputs[0], m2.inputs[0]); L.new(m1.outputs[0], m2.inputs[2])
            cx = N.new("ShaderNodeCombineXYZ"); L.new(m2.outputs[0], cx.inputs[0])
            L.new(cx.outputs[0], tx.inputs["Vector"])
        else:
            L.new(tc.outputs["Object"], tx.inputs["Vector"])
        ramp = N.new("ShaderNodeValToRGB")
        ramp.color_ramp.elements[0].color = tuple(hexc(groove)) + (1,); ramp.color_ramp.elements[1].color = tuple(hexc(base)) + (1,)
        ramp.color_ramp.elements[0].position = 0.0; ramp.color_ramp.elements[1].position = 0.55 if wave == "BANDS" else 0.6
        if wave != "BANDS":
            ramp.color_ramp.elements[0].position = 0.3
        L.new(fac, ramp.inputs["Fac"])
        if ao:   # darken crevices between locks/curls so the hair never flattens to one white tone under a hot key
            aon = N.new("ShaderNodeAmbientOcclusion"); aon.inputs["Distance"].default_value = ao; aon.samples = 8
            mx_ = N.new("ShaderNodeMix"); mx_.data_type = "RGBA"; mx_.blend_type = "MULTIPLY"; mx_.inputs["Factor"].default_value = 0.85
            L.new(ramp.outputs["Color"], mx_.inputs[6]); L.new(aon.outputs["AO"], mx_.inputs[7])
            L.new(mx_.outputs[2], b.inputs["Base Color"])
        else:
            L.new(ramp.outputs["Color"], b.inputs["Base Color"])
        bump = N.new("ShaderNodeBump"); bump.inputs["Strength"].default_value = strength
        L.new(fac, bump.inputs["Height"]); L.new(bump.outputs["Normal"], b.inputs["Normal"])
        if disp:   # true combed grooves
            if wave == "BANDS":
                tx.wave_profile = "SAW" if False else "SIN"
            dn = N.new("ShaderNodeDisplacement"); dn.inputs["Scale"].default_value = disp; dn.inputs["Midlevel"].default_value = 0.5
            L.new(fac, dn.inputs["Height"]); L.new(dn.outputs["Displacement"], N["Material Output"].inputs["Displacement"])
            try:
                m.displacement_method = "BOTH"
            except Exception:
                m.cycles.displacement_method = "BOTH"
        return m

    def _hair_lk2(self, hp, n):
        import figure_hq as HA
        import random as _r
        top, mid = 1.12, 0.62
        B = []
        if n == "GRANDPA":
            # lk3 (ref + HQ): soft WHITE swept-back pompadour with side wings. Built from a few broad, unevenly sized
            # locks (ellipsoid chains) that start at a raised front roll and flow front->back over the crown, plus
            # wing locks that start at the temples and curve back around the sides over the ears. The shape carries
            # the strands; the material is near-white with only faint streaks + crevice AO (no stripe texture).
            B += [(0, 0.06, top - 0.06, 0.54, (1.02, 1.0, 0.5)),          # skull cap (fills between locks)
                  (0, 0.40, mid + 0.22, 0.48, (1.04, 0.40, 0.95)),        # back
                  (0, -0.31, top + 0.19, 0.32, (1.45, 0.64, 0.9)),         # core of the front roll (overhangs the brow edge)
                  (0, -0.45, top - 0.05, 0.2, (2.35, 0.45, 0.62))]         # hairline: roll comes down over the forehead edge
            T = []   # top locks: kept separate so their grooves stay crisp (sides are smoothed into one wing)
            tops = [(-0.37, 0.125), (-0.19, 0.14), (0.0, 0.15), (0.17, 0.14), (0.35, 0.12)]   # uneven lock widths
            for xi, r in tops:
                hump = 1 - (xi / 0.45) ** 2
                for t in [i / 10 for i in range(11)]:
                    y = -0.42 + 0.9 * t
                    z = top + 0.08 + hump * 0.1 + 0.16 * math.sin(math.pi * min(1.0, t * 1.6 + 0.12)) - 0.2 * t * t
                    x = xi * (1 + 0.18 * t)
                    T.append((x, y, z, r * (1.0 - 0.25 * t), (1.25, 1.25, 0.9)))
            for sx in (-1, 1):
                B.append((sx * 0.5, 0.12, mid + 0.2, 0.30, (0.42, 1.25, 1.0)))    # side fill over the ear
                B.append((sx * 0.51, 0.04, top - 0.2, 0.31, (0.42, 1.35, 0.85)))    # wing body: locks fuse into one mass
                for k, (z0, r) in enumerate([(top - 0.03, 0.13), (top - 0.17, 0.125), (top - 0.31, 0.115), (top - 0.44, 0.1)]):
                    y0 = -0.40 + 0.07 * k
                    for t in [i / 8 for i in range(9)]:
                        y = y0 + (0.46 - y0) * t
                        x = sx * (0.53 + 0.035 * math.sin(math.pi * min(1.0, t * 1.3)) - 0.04 * t)
                        z = z0 + 0.05 * math.sin(math.pi * t) - 0.04 * t
                        B.append((x, y, z, r * (1.0 - 0.15 * t), (0.55, 1.3, 1.15)))
            hm = self._hair_mat_lk3_white(n)
            HA.meta(f"{n}_hair", hp, hm, B, resolution=0.014, smooth=12)
            HA.meta(f"{n}_hairTop", hp, hm, T, resolution=0.013, smooth=5)
        else:
            # ref: soft white-grey perm, a rounded cloud of overlapping curls wider than the head, top puffed up.
            # lk3: the curls frame the face down to the jaw (temples + head corners covered), not just a cap.
            rng = _r.Random(7)
            B += [(0, 0.1, top - 0.02, 0.6, (1.12, 1.0, 0.62)), (0, 0.36, mid + 0.15, 0.58, (1.15, 0.5, 1.0))]
            for sx in (-1, 1):
                B.append((sx * 0.58, 0.12, mid + 0.18, 0.32, (0.5, 1.1, 1.05)))
                B.append((sx * 0.55, 0.04, mid - 0.14, 0.28, (0.4, 1.2, 1.05)))     # lower side mass down to the jaw
            for i in range(140):
                u = rng.uniform(0, 2 * math.pi); v = rng.uniform(-0.15, 1.0)
                x = math.cos(u) * 0.66 * math.sqrt(max(0.0, 1 - 0.35 * v * v)); y = 0.1 + math.sin(u) * 0.55
                z = mid + 0.05 + v * 0.55
                if y < -0.3 and z < top - 0.05 and abs(x) < 0.5:   # keep the face and forehead open
                    continue
                B.append((x, y, z, rng.uniform(0.13, 0.17)))
            for i in range(70):   # lower curls: sides and back of the head, down to jaw level
                y = rng.uniform(-0.42, 0.5); z = rng.uniform(0.28, mid + 0.1)
                sx = rng.choice((-1, 1)); x = sx * rng.uniform(0.54, 0.61)
                B.append((x, y, z, rng.uniform(0.11, 0.14)))
            for sx in (-1, 1):   # face-framing column at the head's front corners (temples -> jaw)
                for j, z in enumerate((0.30, 0.43, 0.56, 0.69, 0.82, 0.95, 1.06)):
                    B.append((sx * (0.55 + 0.02 * (j % 2)), -0.40 + 0.03 * (j % 2), z, 0.125))
            for i in range(30):   # back of the head down to the nape
                B.append((rng.uniform(-0.5, 0.5), rng.uniform(0.42, 0.52), rng.uniform(0.3, mid + 0.1), rng.uniform(0.12, 0.15)))
            hm = self._hair_mat_lk2(n, "#A3A4A9", "#8C8D92", 0.6, 0.04, 9.0, 0.08, wave="NOISE", ao=0.2)
            HA.meta(f"{n}_hair", hp, hm, B, resolution=0.016, smooth=3)

    def _hair_mat_lk3_white(self, n):
        """near-white hair: base slightly cool so warm lantern light reads white (not tan); faint front->back streaks
        (noise stretched along y) as roughness/bump only; AO darkens the creases between locks."""
        m = bpy.data.materials.new(f"{n}_hairLK3"); m.use_nodes = True
        nt = m.node_tree; N = nt.nodes; L = nt.links; b = N["Principled BSDF"]
        b.inputs["Roughness"].default_value = 0.42; b.inputs["Coat Weight"].default_value = 0.2
        b.inputs["Coat Roughness"].default_value = 0.3
        tc = N.new("ShaderNodeTexCoord"); mp = N.new("ShaderNodeMapping")
        mp.inputs["Scale"].default_value = (42.0, 1.6, 42.0)
        L.new(tc.outputs["Object"], mp.inputs["Vector"])
        nz = N.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 1.0; nz.inputs["Detail"].default_value = 2.0
        L.new(mp.outputs[0], nz.inputs["Vector"])
        ramp = N.new("ShaderNodeValToRGB")
        ramp.color_ramp.elements[0].color = tuple(hexc("#E6E6E4")) + (1,); ramp.color_ramp.elements[0].position = 0.35
        ramp.color_ramp.elements[1].color = tuple(hexc("#EEEEEC")) + (1,); ramp.color_ramp.elements[1].position = 0.65
        L.new(nz.outputs["Fac"], ramp.inputs["Fac"])
        aon = N.new("ShaderNodeAmbientOcclusion"); aon.inputs["Distance"].default_value = 0.12; aon.samples = 8
        gm = N.new("ShaderNodeMath"); gm.operation = "POWER"; gm.inputs[1].default_value = 0.6
        L.new(aon.outputs["AO"], gm.inputs[0])
        mx_ = N.new("ShaderNodeMix"); mx_.data_type = "RGBA"; mx_.blend_type = "MULTIPLY"; mx_.inputs["Factor"].default_value = 0.55
        L.new(ramp.outputs["Color"], mx_.inputs[6]); L.new(gm.outputs[0], mx_.inputs[7])
        L.new(mx_.outputs[2], b.inputs["Base Color"])
        return m

    def _hair(self):
        """extrude the sheet's hair silhouette (hair.png) into a rounded solid around the head."""
        S, n = self.S, self.name
        if n in self.SCULPT and os.environ.get("BRICK_HAIR", "sculpt") == "sculpt":
            return self._hair_sculpt(self.SCULPT[n])
        from PIL import Image
        mask = np.asarray(Image.open(os.path.join(self.texdir, "hair.png"))) > 127
        if mask.sum() < 30:
            return
        cx0, cy0, cw, ch = S["crop"]
        step = 2
        m = mask[::step, ::step]
        # distance to the silhouette edge (px), iterative erosion
        dist = np.zeros(m.shape, np.float32); cur = m.copy()
        for i in range(1, 25):
            dist[cur] = i
            nb = cur.copy()
            nb[1:, :] &= cur[:-1, :]; nb[:-1, :] &= cur[1:, :]; nb[:, 1:] &= cur[:, :-1]; nb[:, :-1] &= cur[:, 1:]
            cur = nb
            if not cur.any():
                break
        dist *= step
        hx0, hx1, hy0, hy1 = S["head"]
        Dh = self.Dh
        vox = step * K
        ys = np.arange(-Dh / 2 - 0.3, Dh / 2 + 0.3, vox)
        H, W = m.shape
        top_py = cy0 + step * int(np.nonzero(m.any(1))[0].min())
        occ = np.zeros((W, len(ys), H), bool)   # x, y, z(row: top->down)
        marg = 14
        for r in range(H):
            py = cy0 + r * step
            for c in range(W):
                px = cx0 + c * step
                inside = hx0 - marg <= px <= hx1 + marg
                if m[r, c]:
                    d = dist[r, c]
                    if inside:
                        t = 0.03 + 0.11 * math.sqrt(min(d, 16) / 16)
                        y0, y1 = -Dh / 2 - t, Dh / 2 + 0.03 + 0.3 * t
                        if py < hy0:   # crown: round the extrusion front-to-back above the skull
                            u = min(1.0, (hy0 - py) / max(1.0, hy0 - top_py))
                            fsc = math.sqrt(max(0.12, 1 - u * u))
                            mid_ = (y0 + y1) / 2; hw_ = (y1 - y0) / 2 * fsc
                            y0, y1 = mid_ - hw_, mid_ + hw_
                    else:
                        half = min(Dh / 2 + 0.05, 0.05 + d * K * 1.1)
                        y0, y1 = -half, half
                    occ[c, (ys >= y0) & (ys <= y1), r] = True
                if S.get("hair_back") and hx0 - 4 <= px <= hx1 + 4 and S["nape"] >= py >= hy0 - 6:
                    occ[c, (ys >= Dh / 2 - 0.12) & (ys <= Dh / 2 + 0.07), r] = True
        # boundary faces of the voxel solid
        verts = {}; faces = []
        def vid(i, j, k):
            key = (i, j, k)
            if key not in verts:
                verts[key] = len(verts)
            return verts[key]
        P = np.pad(occ, 1)
        for ax in range(3):
            a = P[1:-1, 1:-1, 1:-1]
            for sgn in (-1, 1):
                nb = np.roll(P, -sgn, axis=ax)[1:-1, 1:-1, 1:-1]
                for (i, j, k) in zip(*np.nonzero(a & ~nb)):
                    base = [i, j, k]; base[ax] += 1 if sgn > 0 else 0
                    o1, o2 = [(1, 2), (0, 2), (0, 1)][ax]
                    q = []
                    for d1, d2 in ((0, 0), (1, 0), (1, 1), (0, 1)):
                        v = list(base); v[o1] += d1; v[o2] += d2; q.append(vid(*v))
                    faces.append(q if sgn > 0 else q[::-1])
        hcz = (self.Z(hy0) + self.Z(hy1)) / 2
        vco = [None] * len(verts)
        x_off = self.X(cx0) - self.X((hx0 + hx1) / 2)
        for (i, j, k), idx in verts.items():
            x = x_off + i * vox - vox / 2
            y = ys[0] + j * vox - vox / 2
            z = self.Z(cy0 + k * step - step / 2) - hcz
            vco[idx] = (x, y, z)
        me = bpy.data.meshes.new(f"{n}_hair"); me.from_pydata(vco, [], faces); me.update()
        o = bpy.data.objects.new(f"{n}_hair", me); o.data.materials.append(self.mat)
        o.location = (self.head_x, 0, (self.Z(hy0) + self.Z(hy1)) / 2 - self.Z(S["torso"][2]))
        _link(o, self.head)
        rm = o.modifiers.new("remesh", "REMESH"); rm.mode = "VOXEL"; rm.voxel_size = vox * 0.9; rm.use_smooth_shade = True
        sm = o.modifiers.new("smooth", "SMOOTH"); sm.factor = 0.9; sm.iterations = 6
        o["bump"] = 0.15; o["sidetex"] = 1.0
        o["tintv"] = float(S.get("hair_tint", 1.0)); o["coatv"] = 0.0; o["specv"] = 0.2
        self.textured.append((o, hexc(S["hair"]), 0.42, 0.0, True))

    # ------------------------------------------------------------------ robot
    def _robot(self):
        S, n = self.S, self.name
        X, Z = self.X, self.Z
        white = self.col("torso", (0.8, 0.8, 0.78)); grey = lin((0.62, 0.64, 0.66))
        greym = E.mat("rref_grey", grey, rough=0.3, coat=0.4, metallic=0.6)
        dark = E.mat("rref_dark", lin((0.1, 0.1, 0.11)), rough=0.5, coat=0.2)
        eye = E.mat("rref_eye", hexc("#4FD8FF"), emit=hexc("#4FD8FF"), emit_strength=6.0)
        self.hips = empty(f"{n}_hips", (0, 0, 0), self.root); self.hips_z = 0.0
        bx0, bx1, by0, by1 = S["base"]
        bw, bh = (bx1 - bx0) * K, (by1 - by0) * K; D = bw * 0.72
        for sx in (-1, 1):
            for sy in (-1, 1):
                cyl(f"{n}_wheel{sx}{sy}", 0.14, 0.16, (sx * (bw / 2 - 0.22), sy * D * 0.3, 0.14), dark, self.hips, rot=(0, math.radians(90), 0), bevel=0.04)
        self.part(f"{n}_base", (bw, D, bh), (0, 0, Z(by1) + bh / 2 + 0.0), self.hips, self.col("base", white), 0.25, 0.12, seg=4)
        tx0, tx1, ty0, ty1 = S["torso"]
        tw, th = (tx1 - tx0) * K, (ty1 - ty0) * K
        self.torso = empty(f"{n}_torso", (X((tx0 + tx1) / 2), 0, Z(ty1)), self.hips)
        self.part(f"{n}_body", (tw, D * 0.85, th), (0, 0, th / 2), self.torso, white, 0.25, 0.14, seg=5)
        for side in ("L", "R"):
            tcx, ty_, bcx, by_, w = S[f"arm{side}"]
            sx = -1 if side == "L" else 1
            piv = empty(f"{n}_arm{side}", (X(tcx) - X((tx0 + tx1) / 2), 0, Z(ty_) - Z(ty1) - 0.1), self.torso)
            E.sphere(f"{n}_shoulder{side}", 0.11, (-sx * 0.05, 0, 0), greym, piv)
            L_ = (by_ - ty_) * K
            self.part(f"{n}_armm{side}", (w * K, 0.32, L_ * 0.55), (0, 0, -L_ * 0.3), piv, white, 0.25, 0.08, tex=False)
            cyl(f"{n}_elbow{side}", 0.1, w * K * 1.05, (0, 0, -L_ * 0.62), greym, piv, rot=(0, math.radians(90), 0), seg=16)
            self.part(f"{n}_fore{side}", (w * K * 0.9, 0.3, L_ * 0.35), (0, 0, -L_ * 0.82), piv, white, 0.25, 0.07, tex=False)
            hand = empty(f"{n}_hand{side}", (0, -0.03, -L_ - 0.05), piv)
            torus_arc(f"{n}_claw{side}", 0.08, 0.04, 280, greym, hand, rot=(math.pi, math.radians(90), 0))
            self.arms[side] = piv; self.props[f"hand{side}"] = hand
        hx0, hx1, hy0, hy1 = S["head"]
        hw, hh = (hx1 - hx0) * K, (hy1 - hy0) * K; Dh = hw * 0.78
        self.head = empty(f"{n}_head", (0, 0, th), self.torso)
        cyl(f"{n}_neck", 0.16, 0.12, (0, 0, 0.03), greym, self.head, seg=24)
        hcz = (Z(hy0) + Z(hy1)) / 2 - Z(ty0)
        self.part(f"{n}_headm", (hw, Dh, hh), (0, 0, hcz), self.head, self.col("head", white), 0.2, 0.22, seg=6)
        for sx in (-1, 1):
            cyl(f"{n}_ear{sx}", 0.17, 0.1, (sx * (hw / 2 + 0.03), 0, hcz), greym, self.head, rot=(0, math.radians(90), 0), bevel=0.03)
            torus_arc(f"{n}_earring{sx}", 0.11, 0.02, 360, eye, self.head, (sx * (hw / 2 + 0.08), 0, hcz), rot=(0, math.radians(90), 0), nu=32, nv=8)
        self.head_z = Z(ty1) + th + hcz
        # screen eyes (emissive, per expression) at the sheet's eye positions
        sx0, sx1, sy0, sy1 = S["screen"]
        scz = (Z(sy0) + Z(sy1)) / 2 - Z(ty0)
        self.face = empty(f"{n}_face", (0, -Dh / 2 - 0.006, hcz), self.head)
        ez = Z(400) - Z(ty0) - hcz
        ex = (884 - 825) / 2 * K
        r = 11 * K
        shapes = {"smile": (1.0, 1.0), "grin": (1.1, 0.6), "open": (1.0, 1.2), "flat": (1.15, 0.3), "frown": (1.0, 0.7),
                  "worried": (0.9, 1.0), "sad": (1.0, 0.55), "shock": (1.2, 1.35), "smirk": (1.05, 0.7), "talk": (1.0, 1.0), "angry": (1.0, 0.6)}
        for k, (sxs, szs) in shapes.items():
            objs = []
            for side, x in (("L", -ex), ("R", ex)):
                if k in ("grin", "smirk"):
                    objs.append(arc_ribbon(f"{n}_e_{k}{side}", r * sxs, 20, 160, r * 0.5, eye, self.face, (x, 0, ez - r * 0.3)))
                else:
                    o = disc(f"{n}_e_{k}{side}", r * sxs, r * szs, eye, self.face, (x, 0, ez))
                    if k in ("sad", "worried", "angry"):
                        o.rotation_euler = (0, math.radians((18 if x < 0 else -18) * (-1 if k == "angry" else 1)), 0)
                    objs.append(o)
            self.mouths[k] = objs
        self.brows = {"neutral": [], "raised": [], "worried": [], "angry": []}

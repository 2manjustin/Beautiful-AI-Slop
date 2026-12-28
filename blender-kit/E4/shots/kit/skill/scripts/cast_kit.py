"""cast_kit.py - the cast of the studio.
make(id, outfit=None)  ready-made characters: leo mei mom nainai grandpa (the originals), chef, robot, cook and the invented PRESETS
custom(spec)           a NEW character from a plain dict (see OPTIONS); same bodies, hands, faces and finish as the originals
extra(seed)            a random background guest, light mesh
Every figure has the same handles: root hips legs torso arms elbows props[handL/R] hands head face faces L1 L2 th hips_z, reach() orient_hand() set_hand()
show_face(expr, talk) and show(expr, viseme, lid, gaze).  Front is -Y, feet at z 0, scale the root."""
import hashlib, math, os, random
import bpy
import numpy as np
from mathutils import Vector
import brick_engine as E
from brick_engine import empty, _link
import figure_b as FB, figure_sculpt as FS, figure_e as FE, newhair as NH
from figure_b import loft, tex, pbr, lathe, tube, blob, mesh, K
import cast_faces as CF, cast_outfits as CO, cast_hair as CH
rad = math.radians; CAPS = ("cook", "cap", "beanie", "beret", "hardhat", "driver", "grad")
OPTIONS = dict(
    age=("child", "teen", "adult", "old"), body=("broad", "slim", "small", "child"), build="0.85 thin .. 1.2 stout", height="0.85 .. 1.12",
    skin=("porcelain", "fair", "light", "tan", "brown", "dark", "#hex"), hair=("bald", "sides", "buzz", "short", "swept", "tousled", "spiky", "messy", "afro", "puffs", "hightop", "bob", "long", "ponytail", "ponytail_fringe", "topknot", "bun", "pigtails", "curly"), hair_color="name or #hex",
    brows=("bar", "arc", "thin", "thick", "bushy", None), brow_color="#hex", lashes=bool, lips="#hex", blush=bool, freckles=bool, wrinkles="0..2", stubble=bool,
    moustache=("thick", "handlebar", "pencil"), beard=("full", "goatee"), beard_color="#hex", glasses=("round", "square", "sun"), glasses_color="#hex",
    hat=("chef", "cook", "cap", "beanie", "beret", "hardhat", "driver", "grad", "bow", "headband"), hat_color="#hex", outfit=CO.KINDS, color="#hex", under="#hex", accent="#hex", tie="#hex", bow_tie="#hex", text="print", pattern=("stripes", "band", "check", "dots", "flowers"),
    sleeves=("long", "short", "none"), boots=bool, flour=bool, bottom=("pants", "shorts", "skirt"), bottom_color="#hex", shoes="#hex", scarf="#hex")
SKIN = {"porcelain": (.93, .635, .485), "fair": (.90, .555, .385), "light": (.83, .495, .322), "tan": (.60, .325, .190), "brown": (.350, .172, .098), "dark": (.180, .086, .053)}   # linear; same peach family as figure_e.TONE
HAIRC = {"black": "#26292E", "brown": "#4A2E20", "chestnut": "#6E3D24", "auburn": "#8E3E20", "red": "#9C4522", "ginger": "#B8642C", "blond": "#D3A24E", "platinum": "#E5D3A6", "grey": "#A9AFB5", "white": "#DCE4E6", "blue": "#2F62A8", "pink": "#D4688F", "teal": "#238A88", "purple": "#6D4A9A"}
BODY = {   # sheet pixels x K, measured on the originals
    "broad": dict(hips=1.62, torso=[(0, 172), (178, 172)], tz=178, Dt=.86, aw=.69, ad=.80, L=(.74, .70), bv=.085, hs=(1.10, 1.08, 1.07), rd=(.24, .22), hk=.93, drop=.05, tp=1., soft=0),
    "slim": dict(hips=1.80, torso=[(0, 154), (36, 144), (66, 146), (96, 152), (156, 152)], tz=156, Dt=.80, aw=.58, ad=.62, L=(.72, .70), bv=.085, hs=(1.05, 1.04, 1.05), rd=(.24, .24), hk=.95, drop=.05, tp=.92, soft=0),
    "small": dict(hips=1.39, torso=[(0, 160), (25, 155), (55, 148), (70, 146), (95, 143), (142, 131)], tz=142, Dt=.84, aw=.53, ad=.56, L=(.64, .60), bv=.16, hs=(1.07, 1.06, 1.08), rd=(.26, .23), hk=1.04, drop=.05, tp=.94, soft=1),
    "child": dict(hips=1.01, torso=[(0, 138), (86, 122), (109, 116)], tz=109, Dt=.80, aw=.38, ad=.40, L=(.48, .44), bv=.125, hs=(.99, .99, .99), rd=(.27, .26), hk=1.0, drop=.16, tp=.92, soft=1)}
ALIAS = {"leo": "TEEN", "mei": "GIRL", "mom": "MOM", "nainai": "GRANDMA", "grandpa": "GRANDPA"}
FACE = {  # printed face by age/body (sheet px)
    "adult": dict(ex=18.2, ey=64.5, rx=6.3, ry=10.2, by=84.5, my=38, mw=14.5), "slim": dict(ex=19, ey=63.5, rx=6.4, ry=10.4, by=82, my=33.5, mw=15.5), "old": dict(ex=19.5, ey=63.5, rx=6.4, ry=10., by=84.5, my=31, mw=15), "teen": dict(ex=18.8, ey=64, rx=6.5, ry=10.4, by=85, my=39, mw=14), "child": dict(ex=23.2, ey=56.5, rx=7.1, ry=11.2, by=76.5, my=31.5, mw=16.5)}


def srgb(c): return tuple(int(round(255 * (12.92 * v if v <= .0031308 else 1.055 * v ** (1 / 2.4) - .055))) for v in c)
def hexof(c): return CO.hexs(srgb(c))
def shade(c, k): return CO.hexs(CO.mul(c, k))
def cloth(c, rough=.62): return FS.pmat(f"k_cloth_{c}_{rough}", c, rough, 0, bump=.10, bscale=2.6, mottle=.06, spec=.3)
def flour(c, rough=.62):
    """work cloth with dusty white streaks"""
    n = f"k_flour_{c}_{rough}"
    if n in FS._M: return FS._M[n]
    m = FS.pmat(n, c, rough, 0, bump=.10, bscale=2.6, spec=.3); N, W = m.node_tree.nodes, m.node_tree.links; b = N["Principled BSDF"]; tc = N.new("ShaderNodeTexCoord"); mp = N.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (2.2, 2.2, .9); mp.inputs["Rotation"].default_value = (.2, .5, 0); W.new(tc.outputs["Object"], mp.inputs[0]); no = N.new("ShaderNodeTexNoise"); no.inputs["Detail"].default_value = 5; W.new(mp.outputs[0], no.inputs["Vector"]); mr = N.new("ShaderNodeMapRange"); mr.inputs["From Min"].default_value = .50; mr.inputs["From Max"].default_value = .82; mr.inputs["To Max"].default_value = .55; W.new(no.outputs["Fac" if "Fac" in no.outputs else 0], mr.inputs["Value"])
    mx = N.new("ShaderNodeMix"); mx.data_type = "RGBA"; W.new(mr.outputs[0], mx.inputs[0]); mx.inputs[6].default_value = (*E.hexc(c), 1); mx.inputs[7].default_value = (.80, .76, .68, 1); W.new(mx.outputs[2], b.inputs["Base Color"]); return m
def hairmat(c):
    """satin plastic hair: dark creases, a cooler underside on light colours"""
    L = CO.lum(c); n = f"k_hair_{c}"
    if n in FS._M: return FS._M[n]
    if L < .19: return FS.pmat(n, c, .44, .06, ao=(shade(c, .42), .07), spec=.48)
    m = FS.pmat(n, c, .42, .06, ao=(shade(c, .40 if L < .7 else .56), .085), spec=.38); N, W = m.node_tree.nodes, m.node_tree.links; r = next(q for q in N if q.type == "VALTORGB"); g = N.new("ShaderNodeNewGeometry"); x = N.new("ShaderNodeSeparateXYZ"); W.new(g.outputs["Normal"], x.inputs[0]); mr = N.new("ShaderNodeMapRange"); mr.interpolation_type = "SMOOTHSTEP"; mr.inputs["From Min"].default_value = -.6; mr.inputs["From Max"].default_value = .55; mr.inputs["To Min"].default_value = .62; W.new(x.outputs["Z"], mr.inputs["Value"])
    v = N.new("ShaderNodeVectorMath"); v.operation = "SCALE"; W.new(r.outputs["Color"], v.inputs[0]); W.new(mr.outputs[0], v.inputs["Scale"]); W.new(v.outputs[0], N["Principled BSDF"].inputs["Base Color"]); return m


def full(spec):
    """fill in every option that was left out"""
    s = dict(spec); age = s.setdefault("age", "adult"); fem = bool(s.get("lashes") or s.get("lips")); s.setdefault("body", {"child": "child", "old": "small" if fem else "broad"}.get(age, "slim" if fem else "broad")); s.setdefault("build", .90 if age == "teen" and s["body"] == "broad" else 1.); s.setdefault("height", .92 if age == "teen" else 1.)
    s.setdefault("skin", "light"); s.setdefault("hair", "short"); s.setdefault("hair_color", "white" if age == "old" else "black"); s["hair_color"] = HAIRC.get(s["hair_color"], s["hair_color"]); L = CO.lum(s["hair_color"])
    s.setdefault("brows", ("grey" and "bushy") if age == "old" and not fem else "arc" if fem or age == "child" else "bar"); s.setdefault("brow_color", "#1C1614" if L < .30 else shade(s["hair_color"], .62 if L < .75 else .74)); s.setdefault("beard_color", s["hair_color"]); s["beard_color"] = HAIRC.get(s["beard_color"], s["beard_color"]); s.setdefault("wrinkles", 1 if age == "old" else 0); s.setdefault("blush", age == "child")
    s.setdefault("outfit", "tshirt"); s.setdefault("color", {"labcoat": "#ECEAE4", "chef": "#EAE7E2", "blazer": "#6B4F3A", "coat": "#A8814F", "apron": "#E6E0D4", "jacket": "#3265C8"}.get(s["outfit"], "#3F7FB5")); s.setdefault("under", "#EDE9E1"); s.setdefault("accent", {"apron": "#9E2430", "jacket": "#B07C2E", "overalls": "#E9C57A", "chef": s["color"]}.get(s["outfit"], "#F0EDE6"))
    s.setdefault("sleeves", "short" if s["outfit"] in ("tshirt", "polo", "apron", "scrubs", "overalls") else "none" if s["outfit"] == "jersey" else "long"); s.setdefault("bottom", "skirt" if s["outfit"] == "dress" else "shorts" if age == "child" else "pants"); s.setdefault("bottom_color", s["color"] if s["outfit"] in ("overalls", "scrubs", "dress") else "#2B2D3A" if s["outfit"] not in ("suit", "coat") else shade(s["color"], .85)); s.setdefault("shoes", "#E9E6E0" if age in ("child", "teen") else "#221A17"); return s


class Custom(FE.Figure):
    def __init__(self, spec, name=None, exprs=None):
        S = self.spec = full(spec); n = self.name = name or S.get("name", "NEW"); like = S.get("like"); b = BODY[S["body"]]; kw, kh = S["build"], S["height"]; self.scale = 1.0; self.robot = False; self.K = b
        self.mouths, self.brows, self.props, self.extra_toggle, self.faces, self.legs, self.arms, self.elbows, self.hands = {}, {}, {}, {}, {}, {}, {}, {}, {}
        sk = SKIN.get(S["skin"]) or tuple(E.hexc(S["skin"])); sk = tuple(a * q for a, q in zip(FE.SKIN, FE.TONE[like])) if like else sk; self.skinhex = hexof(sk); self.skin = FS.pmat(f"k_skin_{self.skinhex}", sk, .56 if CO.lum(self.skinhex) > .4 else .50, .0, bump=.035, bscale=9, sss=.22, spec=.32, mottle=.035)
        self.face_spec(S, like); self.root = empty(f"{n}_root"); hz = self.hips_z = b["hips"] * kh; self.hips = empty(f"{n}_hips", (0, 0, hz), self.root); Dt = b["Dt"] * (1 + (kw - 1) * .7); prof = [(z * K * kh, w * K * kw, Dt) for z, w in b["torso"]]; th = self.th = b["tz"] * K * kh; w0 = prof[0][1]
        self.S = dict(b, hips=hz, Dt=Dt, head=(123, 118, 118)); o = S["outfit"]; self.fabric(S, w0); self._legs(S, w0, hz)
        self.torso = empty(f"{n}_torso", (0, 0, 0), self.hips); f = CO.front(o, S["color"], S["under"], S["accent"], self.skinhex if o != "turtleneck" else shade(S["color"], .8), S.get("tie") or S.get("bow_tie") if o == "blazer" else S.get("tie"), S.get("text"), S.get("pattern")); fr = tex(f"k_t_{f}", f, uv=True, rough=.7, bump=.06); sl = self.sl
        loft(f"{n}_torso_m", prof, [fr, self.side], self.torso, .16 if S["body"] == "small" else .10, .09, .03, front=0, box=True)
        self._arms(S, prof, Dt, th); self._head(S, th, like, exprs); self._extras(S, prof, Dt, th, w0); self.show_face(S.get("expr", "smile"))

    # ------------------------------------------------ colours and cloth
    def fabric(self, S, prof_w):
        o, c = S["outfit"], S["color"]; u = S["under"]; knit = lambda q: tex(f"k_cable_{q}", CO.cable(q), uv=True, size=(.392, .36), rough=.78, bump=.10); plain = lambda q: tex(f"k_plain{self.th:.2f}{prof_w:.2f}_{q}", CO.pattern_cloth(q, q, None), uv=True, size=(prof_w, self.th), rough=.7, bump=.05); self.rib = None
        if o in ("sweater", "cardigan", "turtleneck"): self.side = self.sl = knit(c)
        elif o == "blazer": self.side = self.sl = tex(f"k_tweed_{c}", CO.cloth("tweed", c), uv=True, size=(.70, .34), rough=.9, bump=.12, spec=.15)
        elif S.get("pattern") and o not in ("vest", "overalls"): self.side = self.sl = tex(f"k_pat{self.th:.2f}{prof_w:.2f}_{c}{S['accent']}{S['pattern']}", CO.pattern_cloth(c, S["accent"], S["pattern"]), uv=True, size=(prof_w, self.th), rough=.72, bump=.04)
        elif o in ("vest", "overalls"): self.side = plain(c); self.sl = plain(u) if not S.get("pattern") else tex(f"k_pat{self.th:.2f}{prof_w:.2f}_{u}{S['accent']}{S['pattern']}", CO.pattern_cloth(u, S["accent"], S["pattern"]), uv=True, size=(prof_w, self.th), rough=.72, bump=.04)
        else: self.side = self.sl = plain(c)
        if o in ("sweater", "cardigan", "turtleneck", "hoodie"): self.rib = tex(f"k_rib_{c}", CO.cloth("rib", c), uv=True, size=(.62, 9), rough=.75, bump=.3)

    def _legs(self, S, w0, hz):
        n = self.name; Dt = self.S["Dt"]; o, bt = S["outfit"], S["bottom"]; lm = (flour if S.get("flour") else cloth)(S["bottom_color"], .6); sm = pbr(f"k_shoe_{S['shoes']}", S["shoes"], .4, .15); ll = hz - .12; sc = Dt / .84; loft(f"{n}_pelvis", [(-.24, w0 * .97, Dt * .95), (.03, w0 * .97, Dt * .95)], lm, self.hips, .06, .02, .04); self.legs = {}
        for s, sx in (("L", -1), ("R", 1)):
            pv = empty(f"{n}_leg{s}", (sx * w0 * .243, 0, -.12), self.hips); q = w0 * .455
            if bt == "pants": loft(f"{n}_legm{s}", [(-ll + .2, w0 * .47, .78 * sc), (.0, q, .74 * sc)], lm, pv, .08, .1, .04)
            else:
                k = min(ll - .42, (.67 if bt == "shorts" else .95) * hz / 1.62); wide = 1.0 if bt == "shorts" else 1.10; lap = 0 if bt == "shorts" else .05 + w0 * .016
                y_ = -.014 * (s == "R") * bool(lap); loft(f"{n}_legm{s}", [(-k, q * wide + lap, .74 * sc * (wide + .03) + y_), (.0, q + lap, .74 * sc + y_)], lm, pv, .08 if wide == 1 else .06, .1, .03, loc=(sx * (q * (wide - 1) - lap) * .5, 0, 0)); loft(f"{n}_shin{s}", [(-ll + .2, w0 * .42, .66 * sc), (-k + .06, w0 * .42, .66 * sc)], self.skin, pv, .08, .02, .02)
                if S["body"] == "child": loft(f"{n}_sock{s}", [(-ll + .22, w0 * .435, .68 * sc), (-ll + .36, w0 * .435, .68 * sc)], pbr("k_sock", "#E9E6DF", .8, 0), pv, .08, .02, .02)
            if o in ("coat", "labcoat"): k = min(.80 * hz / 1.62, ll - .5); g = .05 + w0 * .016; y_ = -.014 * (s == "R"); loft(f"{n}_tail{s}", [(-k, q + .11 + g, .74 * sc + .18 + y_), (.0, q + .035 + g, .74 * sc + .13 + y_)], self.side, pv, .07, .02, .03, loc=(sx * (.030 - g / 2), .012, 0))
            S.get("boots") and loft(f"{n}_boot{s}", [(-ll + .02, w0 * .475, .90 * sc), (-ll + .62, w0 * .49, .84 * sc)], sm, pv, .10, .04, .04); loft(f"{n}_shoe{s}", [(-ll, w0 * .485, 1.0 * sc), (-ll + .30, w0 * .465, .92 * sc)], sm, pv, .12, .14, .03, loc=(0, -.08, 0)); self.legs[s] = pv

    def _arms(self, S, prof, Dt, th):
        n, b, o = self.name, self.K, S["outfit"]; kw, kh = S["build"], S["height"]; L1, L2 = self.L1, self.L2 = tuple(v * kh for v in b["L"]); aw = self.aw = b["aw"] * (1 + (kw - 1) * .6); ad = min(b["ad"] * (1 + (kw - 1) * .6), Dt * .97); tw = prof[-1][1]; soft = b["soft"]; sh = S["sleeves"] != "long"; bare = S["sleeves"] == "none"; ring = lambda nm, z, h, w, d, m, par, r=.09: loft(nm, [(z - h / 2, w, d), (z + h / 2, w, d)], m, par, r, .006, .006)
        for s, sx in (("L", -1), ("R", 1)):
            r = ad * .42; pv = empty(f"{n}_arm{s}", (sx * (tw / 2 + aw / 2 - (.03 if soft else -.005)), 0, th - r - (.05 if soft else .01)), self.torso); eb = empty(f"{n}_elbow{s}", (0, 0, -L1), pv)
            FS.Figure._arm(self, f"{n}_armm{s}", aw - (.05 if sh else 0), ad - (.05 if sh else 0), r - (.12 if sh and not soft else .06 if sh else 0), L1, -L2 + .02, self.skin if sh else self.sl, pv, eb, b["bv"]); self._taper(f"{n}_armm{s}", b["tp"] if not sh else min(b["tp"], .90))
            if bare: pass
            elif sh: loft(f"{n}_sleeve{s}", [(-.34 * kh * (L1 / .72), aw + (.11 if not soft else .07), ad + .07), (r, aw + .01, ad)], self.sl, pv, .10 if not soft else .15, .09 if not soft else .13, .025, box=True)
            elif o == "jacket": ring(f"{n}_cfa{s}", -L2 + .084, .163, aw + .030, ad + .030, pbr(f"k_band_{S['accent']}", S["accent"], .7, 0), eb); ring(f"{n}_cfb{s}", -L2 + .085, .062, aw + .042, ad + .042, pbr("k_bandw", "#ECE6DA", .7, 0), eb, .096); loft(f"{n}_cap{s}", [(-L2 - .014, aw - .05, ad - .05), (-L2 + .03, aw - .05, ad - .05)], self.sl, eb, .09, .01, .012)
            elif self.rib: t = b["tp"]; loft(f"{n}_cf{s}", [(-L2 - .02, aw * t + .03, ad * t + .03), (-L2 + .13, aw * t + .035, ad * t + .035)], self.rib, eb, .16 if soft else .11, .03, .03, box=True)
            elif o in ("blazer", "suit", "coat", "labcoat"): t = b["tp"]; loft(f"{n}_cf{s}", [(-L2 - .03, aw * t - .03, ad * t - .03), (-L2 + .03, aw * t - .024, ad * t - .024)], pbr(f"k_cuff_{S['under']}", S["under"], .7, 0), eb, .09, .02, .02)
            else: t = b["tp"]; loft(f"{n}_cf{s}", [(-L2 - .006, aw * t + .018, ad * t + .018), (-L2 + .12, aw * t + .026, ad * t + .026)], cloth(shade(S["under"] if o in ("vest",) else S["color"], .95)), eb, .10, .012, .012)
            h = empty(f"{n}_hand{s}", (0, 0, -L2), eb); self.arms[s] = pv; self.elbows[s] = eb; self.props["hand" + s] = h; hw = aw * b["hk"]; hz = max(hw, ad * .87); P_ = dict(mitt=(None, .92), flat=(FE.FLAT, .98), slab=(FE.SLAB, 1.0), arch=(FE.ARCH, .96), cup=(None, .88)); self.hands[s] = {k: FE.mitt(f"{n}_{k}{s}", hz, hw * d, self.skin, h, *([p] if p else [])) for k, (p, d) in P_.items()}; self.set_hand(s, "mitt")

    # ------------------------------------------------ head
    def face_spec(self, S, like):
        if like: self.cid = like; return
        k = "child" if S["body"] == "child" else "teen" if S["age"] == "teen" else "old" if S["age"] == "old" else "slim" if S["body"] == "slim" else "adult"; F = dict(FACE[k]); F["rx"] *= .92; F["ry"] *= .91; t = S.get("moustache") or S.get("beard") == "full"
        if S.get("moustache"): F.update(my=26.5, mw=14.5, tash=1)
        if S.get("beard") == "full": F.update(my=22.5, mw=13, tash=1)
        elif S.get("beard") == "goatee": F["my"] = max(F["my"], 30) if not t else 28
        F.update(brow=S["brows"], brow_col=S["brow_color"], lash=S.get("lashes"), blush=S.get("blush"), lips=S.get("lips"), freckles=S.get("freckles"), wrinkles=S["wrinkles"], stubble=S.get("stubble"), beard_col=S["beard_color"], skin=CO.hx(self.skinhex), smile=S.get("smile")); F.update(S.get("face", {}))
        self.cid = "K" + hashlib.md5((repr(sorted(F.items(), key=lambda q: q[0])) + "v6").encode()).hexdigest()[:9]; CF.register(self.cid, F)

    def _head(self, S, th, like, exprs):
        n, b = self.name, self.K; Dt = self.S["Dt"]; self.CH = .02; hw, hh, hd = self.hw, self.hh, self.hd = [q * K for q in (123, 118, 118)]; self.head = empty(f"{n}_head", (0, 0, th - b["drop"]), self.torso); self.head_x = 0
        r = min(hw * .35, Dt / 2 - .11); lathe(f"{n}_neck", [(r, -.06), (r, .20)], self.skin, self.head, n=32); self.er, self.eb_ = FE.ROUND[like] if like else b["rd"]
        top = .30 if S["hair"] in ("bald", "sides") else .12; loft(f"{n}_headm", [(0, hw * .985, hd * .985), (hh * .35, hw, hd), (hh, hw * .985, hd * .985)], self.skin, self.head, self.er, top, self.eb_, loc=(0, 0, self.CH), k=10 if top > .2 else 8); self.top = top
        self.head.scale = b["hs"]; self.head_z = self.hips_z + th + self.CH + hh / 2; self.face = empty(f"{n}_face", (0, -hd / 2, self.CH + hh / 2), self.head); self.hp = empty(f"{n}_hairp", (0, 0, self.CH), self.head); self.HB = (hw / 2, hd / 2, hh, .19)
        self.exprs = exprs
        if not like:
            for e in exprs or FB.EXPRS:
                for t in (False, True):
                    p = os.path.join(FB.TX, f"face_{self.cid}_{e}{'_talk' if t else ''}.png"); os.path.exists(p) or CF.face(self.cid, e, t).save(p)
        nm = self.name; self.name = self.cid; keep = FB.EXPRS
        try:
            if exprs: FB.EXPRS = list(exprs)
            self._decals()
        finally: FB.EXPRS = keep; self.name = nm
        if like and "hair" not in self.spec["given"]: getattr(self, "_h_" + like)()
        else: self.hair(S)
        self.facial(S); S.get("glasses") and self.glasses(S); S.get("hat") and self.hat(S)

    def front_y(self, x, z):      # bald heads have a rounder crown
        y = super().front_y(x, z); t = getattr(self, "top", .12)
        if t > .12 and z > self.hh - t: d = z - (self.hh - t); y += t - math.sqrt(max(0, t * t - min(d, t) ** 2)); d2 = max(0, z - (self.hh - .12)); y -= .12 - math.sqrt(max(0, .0144 - min(d2, .12) ** 2)) if d2 else 0
        return y

    def hair(self, S):
        h = S["hair"]; n = self.name; dm = (self.hw, self.hh, self.hd); m = hairmat(S["hair_color"]); C = lambda k, nm="hair": CH.obj(f"{n}_{nm}", k, m, self.hp, dm); o = None
        if h == "bald": return
        if h in ("bun", "pigtails", "tousled"):
            o = NH.BLACK.build({"bun": "MOM", "pigtails": "GIRL", "tousled": "TEEN"}[h], dm, self.hp, m, f"{n}_hair")
            if h == "tousled":
                q = np.empty(3 * len(o.data.vertices), np.float32); o.data.vertices.foreach_get("co", q); q = q.reshape(-1, 3); q[:, 0] *= .94; q[:, 1] *= .95; q[:, 2] += .20 * np.maximum(0, q[:, 2] - .90); o.data.vertices.foreach_set("co", q.ravel()); o.data.update()
        elif h == "swept": o = NH.grandpa(self, self.hp, m)
        elif h == "curly": o = NH.nainai(self, self.hp, m); o.scale = (.95, .95, .98)
        elif h == "puffs":
            o = C("SLEEK"); tie = S.get("tie_color", "#E3B23C")
            for q in (-1, 1): k = C("PUFF", f"puff{q}"); k.parent = o; k.location = (q * .60, .06, 1.24); k.scale = (1.06, 1.06, 1.06); d = Vector((q * .62, .02, .42)); lathe(f"{n}_ptie{q}", [(.13, -.05), (.20, -.05), (.215, 0), (.20, .05), (.13, .05)], pbr(f"k_tie_{tie}", tie, .5, .15), o, (q * .44, .05, 1.10), d.to_track_quat("Z", "Y").to_euler())
        elif h in ("ponytail", "ponytail_fringe", "topknot"):
            o = C("SWEEP" if h == "ponytail_fringe" else "SLEEK"); tie = S.get("tie_color", "#E3B23C")
            if h == "topknot": k = C("KNOT", "knot"); k.parent = o; k.location = (0, .10, 1.50 * self.hh / CH.H); k.scale = (1.0,) * 3
            else:
                t = NH.BLACK._obj(f"{n}_tail", "TAIL", m, o); t.location = (0, self.hd / 2 + .10, .93); t.rotation_euler = (0, 0, rad(90)); t.scale = (1.15, 1.25, 1.30); lathe(f"{n}_tie", [(.10, -.055), (.165, -.055), (.185, -.02), (.185, .02), (.165, .055), (.10, .055)], pbr(f"k_tie_{tie}", tie, .5, .15), o, (0, self.hd / 2 + .11, .95), Vector((0, .9, .42)).to_track_quat("Z", "Y").to_euler())
        else: o = C({"sides": "SIDES", "buzz": "BUZZ", "short": "SHORT", "spiky": "SPIKY", "messy": "MESSY", "afro": "AFRO", "hightop": "HITOP", "bob": "BOB", "long": "LONG"}[h])
        self.hairo = o
        if S.get("hat") in CAPS: self._tuck(o)
        if S.get("hat") in CAPS:
            for c in o.children:
                if "knot" in c.name: bpy.data.objects.remove(c, do_unlink=True)

    def _tuck(self, o, z0=.80):
        """press the hair under the hat: nothing stays outside the head block above the brim"""
        q = np.empty(3 * len(o.data.vertices), np.float32); o.data.vertices.foreach_get("co", q); q = q.reshape(-1, 3); w = np.clip((q[:, 2] - z0) / .08, 0, 1)[:, None]; L = np.array([self.hw / 2 * 1.005, self.hd / 2 * 1.005]); c = np.clip(q[:, :2], -L, L); a = np.abs(c) - (L - .24); t = np.hypot(np.maximum(a[:, 0], 0), np.maximum(a[:, 1], 0)); k = np.where(t > .22, .22 / np.maximum(t, 1e-6), 1)[:, None]; c = np.where((a > 0) & (t[:, None] > .22), np.sign(c) * (L - .24 + np.maximum(a, 0) * k), c); q[:, :2] = q[:, :2] * (1 - w) + c * w; q[:, 2] = np.minimum(q[:, 2], self.hh - .02); o.data.vertices.foreach_set("co", q.ravel()); o.data.update()

    def facial(self, S):
        n = self.name; m = hairmat(S["beard_color"]); f = lambda x, z: self.front_y(x, z); t = S.get("moustache"); dm = (self.hw, self.hh, self.hd)
        if S.get("beard"): CH.obj(f"{n}_beard", {"full": "BEARD", "goatee": "GOATEE"}[S["beard"]], m, self.hp, dm)
        if S.get("beard") == "full" and not t: t = "thick"
        if not t: return
        q = FS.Locks((0, .4, .6)); mw = 1.07
        for s in (-1, 1):
            if t == "thick":
                for k, (dz, w, dy) in enumerate(((.010, .052, 0), (-.026, .050, .010), (-.058, .034, .004))): q.add([(mw * x, y - .012 * (abs(x) > .2), z) for x, y, z in [(s * -.012, f(0, .4) - .016 - dy, .362 + dz), (s * .085, f(.10, .40) - .042 - dy, .376 + dz), (s * .18, f(.20, .34) - .036 - dy, .352 + dz * .85), (s * .265, f(.28, .31) - .018, .322 + dz * .55), (s * (.340 - .025 * k), f(.34, .31) - .004, .336 + dz * .3)]], w, .056, strands=2, groove=.30, tip=.16, root=.75)
            elif t == "handlebar":
                q.add([(s * -.015, f(0, .4) - .020, .405), (s * .10, f(.10, .4) - .050, .412), (s * .21, f(.21, .37) - .045, .352), (s * .315, f(.315, .33) - .030, .322), (s * .405, f(.405, .36) - .022, .352), (s * .447, f(.445, .42) - .018, .420), (s * .418, f(.42, .46) - .022, .470), (s * .375, f(.375, .45) - .022, .452)], .074, .060, strands=2, groove=.14, tip=.22, root=.80, peak=.28, seg=40)
            else: q.add([(s * .012, f(0, .4) - .008, .366), (s * .10, f(.10, .37) - .010, .372), (s * .19, f(.19, .34) - .008, .340)], .024, .022, strands=1, groove=0, tip=.3, root=.7)
        q.build(f"{n}_tash", m, self.hp, fuse=.0085, smooth=2)

    def glasses(self, S):
        kind = S["glasses"]; n = self.name; F = CF.TB.FACE[self.cid]; c = S.get("glasses_color") or {"round": "#8E7F72", "square": "#1E1C1E", "sun": "#1A1A1C"}[kind]; r = .0125 if kind == "round" else .019; w = pbr(f"k_wire_{c}", c, .34, .15, metal=.3 if kind == "round" else 0); g = empty(f"{n}_glasses", (0, 0, 0), self.hp); zc = F["ey"] * K - .01; cx = max(.215, F["ex"] * K * 1.06); e = {"round": 1, "square": .42, "sun": .60}[kind]; a_, b_ = {"round": (.195, .195), "square": (.195, .150), "sun": (.205, .160)}[kind]; a_ = min(a_, cx - .025); yy = -self.hd / 2 - .055
        sg = lambda v: math.copysign(abs(v) ** e, v); pts = lambda s: [(s * cx + a_ * sg(math.cos(t)), yy, zc + b_ * sg(math.sin(t))) for t in [i / 40 * 2 * math.pi for i in range(41)]]
        for s in (-1, 1):
            tube(f"{n}_rim{s}", pts(s), r, w, g, 120, 10); er = self.er; O = .022 + r - .0125; tube(f"{n}_tmp{s}", [(s * (cx + a_), yy, zc + .02), *[(s * (self.hw / 2 - er + (er + O) * math.sin(a)), -self.hd / 2 + er - (er + O) * math.cos(a), zc + .03) for a in (rad(35), rad(55), rad(75), rad(90))], (s * (self.hw / 2 + O), .1, zc + .04)], r, w, g, 24, 10)
            if kind == "sun": P2 = [(x, z) for x, _, z in pts(s)[:-1]]; FS.plate(f"{n}_lens{s}", P2, yy - .004, .010, pbr("k_lens", "#0C0E12", .08, .8, spec=.6), g, 0)
        tube(f"{n}_bridge", [(-cx + a_, yy, zc + .01), (0, yy - .012, zc + .04), (cx - a_, yy, zc + .01)], r, w, g, 12, 10)

    def hat(self, S):
        n = self.name; k = S["hat"]; c = S.get("hat_color") or {"chef": "#EDEAE6", "cook": "#EDEAE4", "cap": "#B5342B", "beanie": "#2F6B57", "beret": "#8E2430", "hardhat": "#E8B21E", "driver": "#1E2A47", "grad": "#1F2230", "bow": "#D8433C", "headband": "#D8433C"}[k]; dm = (self.hw, self.hh, self.hd); H = self.hh; g = empty(f"{n}_hat", (0, 0, 0), self.hp); m = cloth(c, .7); C = lambda key, mat=m: CH.obj(f"{n}_{key}", key, mat, g, dm)
        if k == "chef":
            g.location = (-.10, -.04, H - .045); g.rotation_euler = (rad(4), rad(-9), 0); g.scale = (1.12,) * 3; lathe(f"{n}_band", [(0, -.04), (.262, -.04), (.272, -.02), (.282, .20), (.27, .215), (0, .215)], m, g, n=48); r = [("e", (0, 0, .36), (.27, .27, .17))]
            for i in range(6): a = i / 6 * 2 * math.pi + .3; r.append(("e", (.205 * math.cos(a), .205 * math.sin(a), .355 + .02 * math.sin(3 * a)), (.165, .165, .150)))
            blob(f"{n}_puff", g, m, r + [("e", (0, 0, .25), (.25, .25, .08))], .014, 5)
        elif k == "cook": C("H_COOK"); q = pbr("k_hatband", S.get("accent2", "#B3282D"), .6, 0); w, d = self.hw * .645 / CH.A + .012, self.hd * .588 / CH.B + .012; loft(f"{n}_stripe", [(1.245, w, d), (1.285, w, d)], q, g, .15, .008, .008)
        elif k == "driver": C("H_PEAK"); C("H_PEAKB", pbr("k_peak", "#14161C", .22, .5)); w, d = self.hw * .645 / CH.A + .012, self.hd * .590 / CH.B + .012; loft(f"{n}_band", [(.930, w, d), (.985, w, d)], pbr("k_capband", S.get("accent2", "#D9A63A"), .5, .1), g, .10, .008, .008)
        elif k == "bow":
            y = -.06; g.location = (.26, -.30, H + .185 if S["hair"] not in ("bald", "buzz") else H + .04); g.rotation_euler = (0, rad(14), 0); blob(f"{n}_bow", g, pbr(f"k_hb_{c}", c, .5, .1), [("b", (0, -.02, 0), (.055, .055, .055), .5)] + [("b", (s * x, 0, 0), (.055, .05, h), .5) for s in (-1, 1) for x, h in ((.08, .06), (.15, .10), (.22, .135), (.255, .14))], .01, 3)
        elif k == "headband": t = S["hair"] in ("bald", "buzz", "sides"); w, d = self.hw * (1.03 if t else 1.13), self.hd * (1.03 if t else 1.15); loft(f"{n}_hbnd", [(.80 if t else .835, w, d), (.925 if t else .965, w * .995, d * .995)], pbr(f"k_hb_{c}", c, .7, 0), g, .22, .02, .02)
        elif k == "grad":
            C("H_COOK").scale = (.97, .97, .90); z = H * 1.19 + .02; b = FS.block(f"{n}_board", (1.55, 1.55, .055), (0, .02, z), m, g, .02); b.rotation_euler = (rad(4), 0, rad(45)); gold = pbr("k_tassel", "#D9A63A", .6, .1); tube(f"{n}_cord", [(0, .02, z + .045), (.35, -.30, z + .04), (.66, -.60, z + .0), (.72, -.64, z - .22), (.72, -.64, z - .36)], .014, gold, g, 24, 8); lathe(f"{n}_tas", [(0, 0), (.035, 0), (.055, -.22), (0, -.22)], gold, g, (.72, -.64, z - .34), n=16)
        else: C({"cap": "H_CAP", "beanie": "H_BEANIE", "beret": "H_BERET", "hardhat": "H_HARD"}[k], m if k != "hardhat" else pbr(f"k_hard_{c}", c, .30, .35))

    # ------------------------------------------------ modelled clothing parts
    def _extras(self, S, prof, Dt, th, w0):
        n, o, T = self.name, S["outfit"], self.torso; soft = self.K["soft"]
        if o == "jacket": A_ = pbr(f"k_band_{S['accent']}", S["accent"], .7, 0); loft(f"{n}_hema", [(.0775, w0 + .020, Dt - .020), (.2225, w0 + .020, Dt - .020)], A_, T, .05, .006, .006, loc=(0, .020, 0)); loft(f"{n}_hemb", [(.1235, w0 + .030, Dt + .008), (.1785, w0 + .030, Dt + .008)], pbr("k_bandw", "#ECE6DA", .7, 0), T, .05, .006, .006, loc=(0, .014, 0))
        if self.rib: loft(f"{n}_hemrib", [(-.008, w0 + .022, Dt), (.15, w0 * .992 + .022, Dt)], self.rib, T, .09, .01, .03, loc=(0, .016, 0), box=True)
        if o == "turtleneck": w = prof[-1][1] * .60; loft(f"{n}_roll", [(th - .13, w, Dt + .055), (th + .045, w * .97, Dt + .02)], self.rib, T, .16, .04, .05, box=True)
        if o == "hoodie": w = prof[-1][1] / 2 * .82; d = Dt / 2; tube(f"{n}_hood", [(-w * .62, -d * .72, th - .06), (-w * .98, -d * .10, th + .05), (-w * .86, d * .72, th + .05), (0, d * 1.10, th + .02), (w * .86, d * .72, th + .05), (w * .98, -d * .10, th + .05), (w * .62, -d * .72, th - .06)], .125, self.sl, T, 40, 16, taper=lambda t: .45 + .75 * math.sin(math.pi * t) ** .6)
        if o == "apron":
            ap = cloth(S["accent"], .75); k = min(.80, self.hips_z - .75); self.apron = fl = empty(f"{n}_apron", (0, -Dt / 2 - .012, .04), self.hips); loft(f"{n}_flap", [(-k, w0 * .90, .05), (0, w0 * .80, .05)], ap, fl, .02, .02, .02); wz = lambda z: next(a[1] + (b[1] - a[1]) * (z - a[0]) / (b[0] - a[0]) for a, b in zip(prof, prof[1:]) if z <= b[0]); loft(f"{n}_tie", [(.40, wz(.46) + .025, Dt + .03), (.52, wz(.46) + .025, Dt + .03)], ap, T, .07, .02, .02, loc=(0, .025, 0))
            d = fl.driver_add("rotation_euler", 0).driver; v = d.variables.new(); v.name = "a"; v.type = "TRANSFORMS"; v.targets[0].id = self.legs["L"]; v.targets[0].transform_type = "ROT_X"; v.targets[0].transform_space = "LOCAL_SPACE"; d.expression = "min(0, a*0.93)"
        bow = S.get("bow_tie") or (o == "blazer" and not S.get("tie") and "#8E1C22")
        if bow: p = empty(f"{n}_bowtie", (0, -Dt / 2 - .030, th - .155), T); blob(f"{n}_bowm", p, pbr(f"k_bow_{bow}", bow, .6, .05, bump=.1, bscale=12), [("b", (0, -.02, 0), (.075, .07, .07), .4)] + [("b", (s * x, 0, 0), (.055, .05, h), .5) for s in (-1, 1) for x, h in ((.10, .07), (.16, .095), (.22, .115), (.255, .12))], .01, 2)
        if S.get("scarf"):
            c = S["scarf"]; m = tex(f"k_knit_{c}", CO.cloth("knit", c), uv=True, size=(.27, .31), rough=.85, bump=.06); d = Dt / 2 - .02; tube(f"{n}_scarf", [(1.18 * d * math.sin(t), -d * math.cos(t) - .01, th - .01 + .02 * math.sin(2 * t)) for t in [2 * math.pi * i / 16 for i in range(17)]], .105, m, T, 64, 16); loft(f"{n}_scend", [(-.62, .30, .10), (0, .24, .10)], m, T, .04, .03, .03, loc=(.20, -Dt / 2 - .055, th - .06), rot=(0, rad(-5), 0), box=True)

    def show(self, expr="smile", viseme=None, lid=0., gaze=(0, 0), smile=1., browup=0.): return show(self, expr, viseme, lid, gaze, smile, browup)


def express(f, name, lid=0., gaze=(0, 0)):
    """acting faces for any character, old or new: CF.MOODS = focused frantic manic exhausted proud deadpan shouting huge_grin sipping, or a normal expression"""
    return show(f, name, None, lid, gaze)


def show(f, expr="smile", viseme=None, lid=0., gaze=(0, 0), smile=1., browup=0.):
    """any face for a still: expression + mouth shape (CF.VISEMES name or (open, wide)) + eyelids 0..1 + gaze (px). Works on every figure here"""
    mo = CF.VISEMES.get(viseme, viseme) if viseme is not None else None; key = (expr, viseme, round(lid, 2), tuple(gaze), smile, browup); fn = f"facex_{f.cid}_{hashlib.md5((repr(key) + CF.VER).encode()).hexdigest()[:8]}.png"; p = os.path.join(FB.TX, fn)
    if not os.path.exists(p): q = f"{p}.{os.getpid()}.png"; CF.FP.paint(f.cid, expr, lid, gaze, (*mo, smile) if mo else None, browup).save(q); os.replace(q, p)      # several Blenders share this folder: never leave a half-written face
    im = bpy.data.images.load(p, check_existing=False); src = next(iter(f.faces.values()))[0]; o = src.copy(); o.data = src.data.copy(); o.name = f"{f.name}_shown"; _link(o, src.parent); o.matrix_parent_inverse = src.matrix_parent_inverse; m = src.data.materials[0].copy(); o.data.materials.clear(); o.data.materials.append(m)
    for nd in m.node_tree.nodes:
        if nd.type == "TEX_IMAGE": nd.image = im
    f.faces[("shown", False)] = [o]; f.show_face("shown"); return o


# ---------------------------------------------------------------------------------------------------------------- robot
class Robot(FB.Figure):
    """white serving robot: dark screen face, glowing eyes, red bow tie; rolls on a base instead of walking"""
    def __init__(self, name="ROBOT", color="#DFE1E6", glow="#45E0F5", bow="#C7242C", exprs=None):
        n = self.name = name; self.scale = 1.; self.robot = True; self.mouths, self.brows, self.props, self.extra_toggle, self.faces, self.legs, self.arms, self.elbows, self.hands = {}, {}, {}, {}, {}, {}, {}, {}, {}
        W = pbr(f"k_robot_{color}", color, .28, .45, spec=.45); G = pbr("k_robot_grey", "#8F949C", .32, .2, metal=.55); D = pbr("k_robot_dark", "#23262B", .4, .2); self.skin = W; F = dict(robot=1, glow=glow, brow=None); self.cid = "R" + hashlib.md5((glow + "v2").encode()).hexdigest()[:8]; CF.register(self.cid, F)
        self.root = empty(f"{n}_root"); self.hips_z = .62; self.hips = empty(f"{n}_hips", (0, 0, .62), self.root); self.S = dict(hips=.62, Dt=.80); self.th = th = .92; self.L1, self.L2 = .46, .44; self.aw = .30
        loft(f"{n}_base", [(-.50, 1.16, 1.06), (-.14, 1.02, .92)], W, self.hips, .20, .10, .05); loft(f"{n}_skirt", [(-.56, 1.10, 1.0), (-.46, 1.10, 1.0)], D, self.hips, .20, .02, .02); lathe(f"{n}_waist", [(.30, -.16), (.30, .06)], G, self.hips, n=32)
        for s, sx in (("L", -1), ("R", 1)):
            self.legs[s] = empty(f"{n}_leg{s}", (sx * .25, 0, -.12), self.hips)
            for y in (-.34, .34): E.cyl(f"{n}_wheel{s}{y}", .15, .16, (sx * .50, y, -.47), D, self.hips, rot=(0, rad(90), 0), seg=28, bevel=.03); E.cyl(f"{n}_hub{s}{y}", .07, .18, (sx * .505, y, -.47), G, self.hips, rot=(0, rad(90), 0), seg=20, bevel=.015)
        self.torso = empty(f"{n}_torso", (0, 0, 0), self.hips); loft(f"{n}_body", [(.0, 1.02, .80), (.45, 1.10, .84), (th - .02, 1.0, .78)], W, self.torso, .20, .14, .10); FS.stroke(f"{n}_panel", [(x, -.425, z) for x, z in self._rr(.36, .15, .07)], .008, G, self.torso, True, (0, 0, .26)); E.cyl(f"{n}_led", .028, .03, (.26, -.425, .26), pbr("k_led", glow, .3, 0), self.torso, rot=(rad(90), 0, 0), seg=16)
        blob(f"{n}_bow", empty(f"{n}_bowp", (0, -.44, .68), self.torso), pbr(f"k_bow_{bow}", bow, .4, .25), [("b", (0, -.03, 0), (.07, .07, .075), .45)] + [("b", (s * x, 0, 0), (.055, .05, h), .5) for s in (-1, 1) for x, h in ((.10, .07), (.17, .11), (.24, .14), (.28, .145))], .01, 3)
        for s, sx in (("L", -1), ("R", 1)):
            pv = empty(f"{n}_arm{s}", (sx * .70, 0, .66), self.torso); E.cyl(f"{n}_sh{s}", .19, .30, (sx * -.02, 0, 0), W, pv, rot=(0, rad(90), 0), seg=32, bevel=.06); loft(f"{n}_armm{s}", [(-self.L1, .20, .22), (.02, .24, .26)], W, pv, .09, .04, .04); eb = empty(f"{n}_elbow{s}", (0, 0, -self.L1), pv); E.cyl(f"{n}_el{s}", .135, .27, (0, 0, 0), G, eb, rot=(0, rad(90), 0), seg=28, bevel=.03); loft(f"{n}_fo{s}", [(-self.L2 + .02, .26, .26), (-.06, .20, .22)], W, eb, .09, .04, .04); lathe(f"{n}_wr{s}", [(.10, -self.L2 - .05), (.10, -self.L2 + .06)], G, eb, n=24)
            h = empty(f"{n}_hand{s}", (0, 0, -self.L2), eb); self.arms[s] = pv; self.elbows[s] = eb; self.props["hand" + s] = h; self.hands[s] = {k: FE.mitt(f"{n}_{k}{s}", .33, .30, W, h, *([p] if p else [])) for k, p in dict(mitt=None, flat=FE.FLAT, slab=FE.SLAB, arch=FE.ARCH, cup=None).items()}; self.set_hand(s, "mitt")
        self.CH = .0; self.hw, self.hh, self.hd = 1.34, 1.06, 1.08; self.er, self.eb_ = .28, .24; self.head = empty(f"{n}_head", (0, 0, th + .06), self.torso); self.head_x = 0; self.HB = (.67, .54, 1.06, .2); self.head_z = .62 + th + .06 + .53; lathe(f"{n}_neck", [(.24, -.10), (.24, .10)], G, self.head, n=32)
        loft(f"{n}_headm", [(0, 1.28, 1.04), (.45, 1.34, 1.08), (1.06, 1.30, 1.04)], W, self.head, .28, .24, .24, k=10); loft(f"{n}_seam", [(.548, 1.337, 1.077), (.560, 1.337, 1.077)], G, self.head, .28, .001, .001); self.face = empty(f"{n}_face", (0, -.54, .53), self.head); self.hp = empty(f"{n}_hairp", (0, 0, 0), self.head)
        for sx in (-1, 1): E.cyl(f"{n}_ear{sx}", .19, .10, (sx * .69, 0, .53), G, self.head, rot=(0, rad(90), 0), seg=36, bevel=.03); g = pbr(f"k_glow_{glow}", glow, .4, 0); b = g.node_tree.nodes["Principled BSDF"]; b.inputs["Emission Color"].default_value = (*E.hexc(glow), 1); b.inputs["Emission Strength"].default_value = 1.1; E.cyl(f"{n}_earl{sx}", .12, .03, (sx * .745, 0, .53), g, self.head, rot=(0, rad(90), 0), seg=32, bevel=.01)
        rr = self._rr(.50, .335, .13); FS.plate(f"{n}_bezel", [(x * 1.035, z * 1.05) for x, z in rr], -.556, .10, D, self.head, .02, loc=(0, 0, .535)); self._screen(rr, exprs); self.show_face("smile")
    @staticmethod
    def _rr(a, b, r, k=10): return [(sx * (a - r) + r * math.cos(rad(q + 90 * i / k)), sz * (b - r) + r * math.sin(rad(q + 90 * i / k))) for sx, sz, q in ((1, 1, 0), (-1, 1, 90), (-1, -1, 180), (1, -1, 270)) for i in range(k + 1)]
    def _screen(self, rr, exprs):
        n = self.name; zc = .535
        for e in exprs or FB.EXPRS:
            for t in (False, True):
                fn = f"face_{self.cid}_{e}{'_talk' if t else ''}.png"; p = os.path.join(FB.TX, fn); os.path.exists(p) or CF.face(self.cid, e, t).save(p); m = tex(f"k_screen_{fn}", fn, uv=True, rough=.16, coat=.3, bump=0, emit=.95)
                o = mesh(f"{n}_f_{e}{t:d}", [(x, -.562, z + zc) for x, z in rr], [tuple(range(len(rr)))], m, self.head, uvs=[(x / (132 * K) + .5, (z + zc - .06) / (118 * K) + .02) for x, z in rr], smooth=False); o.visible_shadow = False; self.faces[(e, t)] = [o]
    def expr(self, e, talk=False): self.show_face(e, talk)
    knee_geo = None; knees = {}
    def use_knees(self, on=True): pass
    def sit(self, deg=62, spread=0, knee=None): pass
    def sit_on(self, seat, floor=0.0, spread=4, deg=None, knee=True):
        """has wheels, cannot sit: stays parked upright on the floor at the place you gave it"""
        self.root.location.z = floor; print(f"  {self.name}: the robot has no legs, it stays standing on the floor"); return 0
    def bake(self, f0, f1): return FE.bake(self, f0, f1)
    def show(self, *a, **k): return show(self, *a, **k)


# ---------------------------------------------------------------------------------------------------------------- light version
def lighten(f, faces=("smile", "blink"), hair=.16):
    """background version of a finished figure: same look from a distance, a tenth of the mesh, plain cheap materials, still posable"""
    dg = bpy.context.evaluated_depsgraph_get(); kids = [o for o in f.root.children_recursive if o.type == "MESH"]; keep = {o.name for (e, t), v in f.faces.items() if e in faces for o in v}
    for k, v in list(f.faces.items()):
        if k[0] not in faces: [bpy.data.objects.remove(o, do_unlink=True) for o in v]; del f.faces[k]
    for s in "LR":
        for k in list(f.hands[s]):
            if k not in ("mitt", "slab"): bpy.data.objects.remove(f.hands[s].pop(k), do_unlink=True)
    n = 0
    for o in [o for o in f.root.children_recursive if o.type == "MESH"]:
        for q in o.modifiers:
            if q.type == "BEVEL": q.segments = 2
        for sl in o.material_slots:
            m = sl.material
            if m and not m.name.endswith("_lt"):
                c = bpy.data.materials.get(m.name[:58] + "_lt")
                if not c:
                    c = m.copy(); c.name = m.name[:58] + "_lt"; N, L = c.node_tree.nodes, c.node_tree.links; b = N["Principled BSDF"]; b.inputs["Subsurface Weight"].default_value = 0
                    for l in list(b.inputs["Normal"].links): L.remove(l)
                    r = next((q for q in N if q.type == "VALTORGB"), None)
                    if any(q.type in ("AMBIENT_OCCLUSION", "TEX_NOISE") for q in N):
                        col = tuple(r.color_ramp.elements[-1].color) if r else next((tuple(q.inputs[0].default_value) + (1,) for q in N if q.type == "VECT_MATH" and q.operation == "SCALE"), None)
                        if col: [L.remove(l) for l in list(b.inputs["Base Color"].links)]; b.inputs["Base Color"].default_value = col
                if o.data.users > 1 and sl.link == "DATA": o.data = o.data.copy()
                sl.material = c
        if o.name in keep or any(q.type in ("HOOK",) for q in o.modifiers): n += len(o.data.polygons); continue
        big = len(o.data.polygons)
        if big > 700:
            r = hair if big > 4000 else .30; o.data = o.data.copy() if o.data.users > 1 else o.data; q = o.modifiers.new("lt", "DECIMATE"); q.ratio = r; hv = o.hide_viewport; o.hide_viewport = False; bpy.context.view_layer.update(); me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); o.modifiers.clear(); o.data = me; o.hide_viewport = hv
        n += len(o.data.polygons)
    f.lite = True; f.polys = n; f.set_hand = lambda side, kind: [(setattr(o, "hide_render", k != (kind if kind in f.hands[side] else "mitt")), setattr(o, "hide_viewport", o.hide_render)) for k, o in f.hands[side].items()] and None; return f


# ---------------------------------------------------------------------------------------------------------------- the cast list
PRESETS = {
    "chef": dict(hair="sides", hair_color="black", skin="light", brows="thick", moustache="handlebar", hat="chef", outfit="chef", bottom_color="#2B2B30", build=1.06, face=dict(brow_w=1.05, by=80, ey=62)),
    "cook": dict(hair="buzz", hair_color="black", hat="cook", outfit="apron", skin="light", build=.95),
    "professor": dict(age="old", hair="sides", beard="full", hair_color="white", glasses="round", outfit="cardigan", color="#7A3B3B", under="#EFE6D2", bottom_color="#4A3A2C", bow_tie="#2E5B8A", skin="fair"),
    "doctor": dict(hair="afro", hair_color="black", skin="brown", lashes=True, lips="#9E3B3A", outfit="labcoat", under="#5FA7B8", glasses="square", bottom_color="#2B3550"),
    "coach": dict(hair="buzz", hair_color="brown", skin="tan", beard="goatee", hat="cap", hat_color="#1F4FA8", outfit="polo", color="#2F6FB5", accent="#F2C230", build=1.1, bottom_color="#33363F", shoes="#E9E6E0"),
    "nina": dict(age="teen", body="slim", hair="ponytail_fringe", hair_color="red", skin="porcelain", freckles=True, lashes=True, outfit="hoodie", color="#5E4B9A", accent="#F2C94C", bottom_color="#34486E", tie_color="#45B5AA"),
    "sam": dict(age="child", hair="afro", hair_color="black", skin="dark", outfit="tshirt", color="#F0EDE6", accent="#D9483B", pattern="stripes", bottom_color="#3E5F96"),
    "riya": dict(hair="long", hair_color="black", skin="tan", lashes=True, lips="#B5443F", outfit="dress", color="#C9466B", accent="#F3D9A8", pattern="dots", under="#F6F1EA", shoes="#8E2A44"),
    "banker": dict(hair="short", hair_color="blond", skin="fair", outfit="suit", color="#2B3550", under="#F0EDE6", tie="#B5342B"),
    "zara": dict(hair="bob", hair_color="chestnut", skin="light", lashes=True, lips="#C4554E", outfit="turtleneck", color="#2F7A74", glasses="round", glasses_color="#B98A3E", bottom="skirt", bottom_color="#4A3A33"),
    "mechanic": dict(hair="spiky", hair_color="brown", skin="light", stubble=True, outfit="overalls", color="#3E5F96", under="#D9A53A", bottom="pants"),
    "gardener": dict(age="old", body="small", hair="topknot", hair_color="grey", skin="brown", lashes=True, outfit="shirt", color="#B5382F", accent="#2A2526", pattern="check", bottom_color="#3B4A36"),
    # the people of the user's scripts; looks are proposals, a and b are alternatives
    "nia_a": dict(age="teen", body="slim", build=.92, height=.90, hair="puffs", hair_color="black", skin="brown", lashes=True, outfit="hoodie", color="#E8B43A", accent="#F6F1E4", bottom_color="#33435F", tie_color="#D8433C", shoes="#E9E6E0"),
    "nia_b": dict(body="slim", hair="bob", hair_color="#1F1A1C", skin="dark", lashes=True, lips="#8E3436", glasses="round", glasses_color="#D0A23C", outfit="cardigan", color="#D9694A", under="#F1E6CF", bottom_color="#3B4A5E", shoes="#5A2F2A"),
    "cal_a": dict(build=1.18, hair="messy", hair_color="ginger", skin="fair", brows="thick", stubble=True, outfit="tshirt", color="#EFEAE0", accent="#2F7A74", pattern="stripes", bottom="shorts", bottom_color="#8A6A45", shoes="#E9E6E0"),
    "cal_b": dict(build=.84, height=1.12, hair="sides", hair_color="brown", skin="light", brows="thick", moustache="thick", glasses="square", outfit="vest", color="#7B3F63", under="#CFE0E6", bottom_color="#4A4E58"),
    "mina": dict(body="slim", hair="topknot", hair_color="brown", skin="tan", lashes=True, lips="#B0564A", hat="headband", hat_color="#5E8F7B", outfit="apron", color="#F2EADB", accent="#5E8F7B", bottom_color="#3A3D48"),
    "hoops_leo": dict(age="teen", hair="hightop", hair_color="brown", skin="tan", outfit="jersey", color="#E2712B", accent="#F6F1E4", text="7", hat="headband", hat_color="#F0EDE6", bottom="shorts", bottom_color="#26315A", height=1.02, shoes="#F0EDE6"),
    "mara": dict(build=.94, body="slim", hair="long", hair_color="auburn", skin="porcelain", lashes=True, freckles=True, hat="driver", outfit="suit", color="#2B3F6B", under="#C9D9E8", tie="#D9A63A", bottom_color="#222C48", shoes="#1B1716", boots=True),
    # five walk-in customers: five different outlines (wide, tall, tiny, stick, small and square)
    "customer1": dict(build=1.20, hair="buzz", hair_color="brown", skin="tan", beard="full", hat="hardhat", outfit="vest", color="#E8761F", under="#D8CDB8", accent="#F2E24A", bottom_color="#4A4E58", shoes="#6B4326", boots=True),
    "customer2": dict(body="slim", height=1.08, hair="afro", hair_color="black", skin="brown", lashes=True, lips="#A03A3C", glasses="sun", outfit="turtleneck", color="#7A3F9A", bottom="skirt", bottom_color="#D9A53A", shoes="#7A3F9A"),
    # short arms: she reaches only about 0.9 from the shoulder. Give her nearer hand targets (Figure.reach returns the missing distance)
    "customer3": dict(age="old", body="small", height=.80, build=1.05, hair="topknot", hair_color="white", skin="fair", lashes=True, lips="#B0433C", glasses="round", hat="beret", hat_color="#A8242C", outfit="coat", color="#4E7F8C", under="#EFE6D2", scarf="#E3B23C", bottom_color="#3A3D48"),
    "customer4": dict(build=.78, height=1.16, hair="bald", skin="light", brows="thick", moustache="handlebar", hat="headband", hat_color="#28A79A", outfit="jersey", color="#28A79A", accent="#F6F1E4", text="42", bottom="shorts", bottom_color="#D8433C", shoes="#F0EDE6"),
    "customer5": dict(age="child", hair="short", hair_color="blond", skin="porcelain", glasses="square", freckles=True, outfit="suit", color="#5B4A3E", under="#F0EDE6", tie="#2F7A4B", bottom="pants", bottom_color="#5B4A3E", shoes="#221A17"),
    "student": dict(age="teen", hair="tousled", hair_color="brown", skin="tan", hat="beanie", hat_color="#C9772B", outfit="jacket", color="#2F6B4B", under="#F2E6C8", accent="#D8D2C4", bottom_color="#3A3D48", scarf="#8E2430")}


def make(id, outfit=None, name=None, lite=False, exprs=None):
    """the approved cast untouched, or the same person in other clothes (outfit = dict of the clothing options of custom)"""
    k = ALIAS.get(str(id).lower(), id)
    if k in FE.HAIR:
        if not outfit: f = FE.Figure(name or k, cid=k)
        else: S = FB.SPEC[k]; f = custom(dict(dict(body={"TEEN": "broad", "GRANDPA": "broad", "MOM": "slim", "GRANDMA": "small", "GIRL": "child"}[k], bottom_color=S["leg"], shoes=S["shoe"], bottom="shorts" if k == "GIRL" else "pants"), **outfit, like=k), name or k)
        f.show = lambda *a, **q: show(f, *a, **q)
        return lighten(f) if lite else f
    if k == "robot": f = Robot(name or "ROBOT", exprs=exprs, **(outfit or {})); return lighten(f) if lite else f
    if k not in PRESETS: raise KeyError(f"unknown character {id!r}; have {sorted(ALIAS) + ['robot'] + sorted(PRESETS)}")
    return custom(dict(PRESETS[k], **(outfit or {})), name or k.upper(), lite, exprs)


def check(spec):
    bad = [k for k in spec if k not in OPTIONS and k not in ("name", "like", "face", "expr", "smile", "tie_color", "accent2", "given")]
    bad += [f"{k}={v!r}" for k, v in spec.items() if isinstance(OPTIONS.get(k), tuple) and v is not None and v not in OPTIONS[k] and not (k == "skin" and str(v).startswith("#"))]
    if bad: raise ValueError(f"custom(): not understood: {bad}; see cast_kit.OPTIONS")


def custom(spec, name=None, lite=False, exprs=None):
    """new character from a plain dict; everything left out gets a sensible default for the age. exprs = only these expressions (faster)"""
    check(spec); spec = dict(spec, given=tuple(spec)); f = Custom(spec, name, exprs or (("smile", "blink", "grin", "flat") if lite else None)); return lighten(f, ("smile", "blink", "grin", "flat")) if lite else f


def random_spec(seed):
    r = random.Random(seed); fem = r.random() < .5; age = r.choice(("teen", "adult", "adult", "adult", "old", "child")); old = age == "old"; C = ("#B5413A", "#33435F", "#2F7A4B", "#D9A53A", "#6B4FA0", "#3F7FB5", "#C9772B", "#5B3A2E", "#8E9AA6", "#C9466B")
    s = dict(age=age, skin=r.choice(tuple(SKIN)), hair=r.choice(("bob", "long", "ponytail", "ponytail_fringe", "topknot", "bun", "curly", "afro") if fem else ("bald", "sides", "swept", "short") if old else ("buzz", "short", "swept", "tousled", "spiky", "afro")), hair_color=r.choice(("grey", "white") if old else ("black", "black", "brown", "chestnut", "blond", "red")), outfit=r.choice(("tshirt", "hoodie", "shirt", "sweater", "cardigan", "jacket", "polo", "turtleneck") + (("dress",) if fem else ("suit", "vest"))), color=r.choice(C), under=r.choice(("#EDE9E1", "#D8C7A0", "#C8D4DE")), accent=r.choice(("#F0EDE6", "#F2C230", "#2A2526")), bottom_color=r.choice(("#2B2D3A", "#34486E", "#4A3A2C", "#3B4A36")), build=r.uniform(.92, 1.1), height=r.uniform(.94, 1.05))
    if fem: s["lashes"] = True
    elif not old and age == "adult" and r.random() < .35: s["beard"] = r.choice(("full", "goatee"))
    if r.random() < .25: s["glasses"] = r.choice(("round", "square"))
    if s["outfit"] in ("tshirt", "shirt") and r.random() < .5: s["pattern"] = r.choice(("stripes",) if s["outfit"] == "tshirt" else ("check",))
    return s
def extra(seed, name=None): return custom(random_spec(seed), name or f"EXTRA{seed}", lite=True)

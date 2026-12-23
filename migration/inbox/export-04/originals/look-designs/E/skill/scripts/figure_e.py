"""figure_e.py - DESIGN E cast: B's printed faces, glasses, sheet clothing (figure_b/texb) on A's one-piece bending arms, new fused
C-mitts and hairshell hair. Rig interface = figure_ref.Figure (root, hips, hips_z, legs, torso, arms, elbows, props, head, face, faces..)
plus B's reach()/orient_hand()/place() and show_face()/expr()."""
import math, random
import bpy
from mathutils import Vector, Matrix
import brick_engine as E
from brick_engine import empty, _link
import figure_b as FB, figure_sculpt as FS, hairshell as HS
from figure_b import loft, tex, pbr, lathe, tube, K
rad = math.radians
SKIN = "#EDBB95"
HAIR = {"TEEN": "#2A2E34", "MOM": "#23272C", "GIRL": "#23272C", "GRANDPA": "#F6F5F1", "GRANDMA": "#A2A8B0"}


def hmat(cid):
    n = "e_hair_" + cid; dark = cid in ("TEEN", "MOM", "GIRL")
    return FS.pmat(n, HAIR[cid], .40 if dark else .40 if dark else .52 if cid == "GRANDPA" else .36, .06 if dark else .0 if cid == "GRANDPA" else .16, ao=({"GRANDPA": "#858C96", "GRANDMA": "#4C525B"}.get(cid, "#08080A"), .07), spec=.38)


FLAT = [(-.46, .06), (-.49, -.30), (-.47, -.74), (-.38, -1.0), (-.14, -1.10), (.10, -1.05), (.19, -.90), (.14, -.74), (.03, -.64), (-.01, -.53), (.05, -.44), (.17, -.45), (.24, -.55), (.35, -.58), (.45, -.48), (.48, -.28), (.46, .06)]

SLAB = [(-.46, .06), (-.47, -.35), (-.46, -.82), (-.38, -1.08), (-.18, -1.18), (.06, -1.14), (.17, -1.00), (.16, -.84), (.10, -.68), (.05, -.56), (.07, -.46), (.18, -.42), (.32, -.42), (.43, -.32), (.46, -.12), (.46, .06)]      # flat palm, fingers just curling over an edge


def mitt(name, w, d, mat, parent, P=None):
    """thick C-mitt: finger slab curls over the front, short thumb below, seen side-on; points along -Z, back of hand -Y"""
    P = P or [(-.46, .06), (-.49, -.20), (-.49, -.50), (-.43, -.80), (-.27, -.99), (-.06, -1.03), (.07, -.94), (.06, -.82), (-.07, -.75), (-.15, -.62), (-.14, -.44), (-.03, -.34), (.10, -.37), (.16, -.50), (.21, -.64), (.32, -.70), (.44, -.64), (.48, -.44), (.48, -.18), (.46, .06)]
    q = HS.cr(P, 90); me = bpy.data.meshes.new(name); n = len(q); V = [(sx * d / 2, y * w, z * w) for sx in (-1, 1) for y, z in q]
    F = [tuple(range(n)), tuple(range(2 * n - 1, n - 1, -1))] + [(i + n, (i + 1) % n + n, (i + 1) % n, i) for i in range(n)]; me.from_pydata(V, [], F); me.update()
    import bmesh; bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free()
    return FS._finish(name, FS._fuse(name, me, .017, 14), mat, parent)


class Figure(FB.Figure):
    def __init__(self, name, spec=None, cid=None):
        self.name = n = name; self.cid = c = cid or name; S = self.S = FB.SPEC[c]; self.scale = 1.0; self.robot = False
        self.mouths, self.brows, self.props, self.extra_toggle, self.faces, self.legs, self.arms, self.elbows, self.hands = {}, {}, {}, {}, {}, {}, {}, {}, {}
        self.skin = FS.pmat("e_skin", SKIN, .5, .04, bump=.02, bscale=3, sss=.10); self.root = empty(f"{n}_root"); self.hips_z = S["hips"]
        self.hips = empty(f"{n}_hips", (0, 0, S["hips"]), self.root); sl, rib = self._sleeve(S["sleeve"]); self.sl = sl
        lm = pbr(f"e_leg_{c}", S["leg"], .6, .02); sm = pbr(f"e_shoe_{c}", S["shoe"], .4, .15); prof = [(z * K, w * K, S["Dt"]) for z, w in S["torso"]]; th = self.th = S["tz"] * K; w0 = prof[0][1]
        loft(f"{n}_pelvis", [(-.24, w0 * .97, S["Dt"] * .95), (.0, w0 * .97, S["Dt"] * .95)], lm, self.hips, .06, .02, .04)
        for s, sx in (("L", -1), ("R", 1)):
            pv = empty(f"{n}_leg{s}", (sx * w0 * .245, 0, -.12), self.hips); ll = S["hips"] - .12; sk = {"GIRL": .55, "MOM": .42}.get(c)
            if sk: loft(f"{n}_legm{s}", [(-ll + (.42 if c == "MOM" else ll - .55), w0 * .47, .74), (.0, w0 * .47, .74)], lm, pv, .08, .1, .04); loft(f"{n}_shin{s}", [(-ll + .2, w0 * .44, .68), (-ll + .45 if c == "MOM" else -.5, w0 * .44, .68)], self.skin, pv, .08, .02, .02)
            else: loft(f"{n}_legm{s}", [(-ll + .2, w0 * .48, .78), (.0, w0 * .47, .74)], lm, pv, .08, .1, .04)
            loft(f"{n}_shoe{s}", [(-ll, w0 * .5, 1.0), (-ll + .30, w0 * .47, .92)], sm, pv, .12, .14, .03, loc=(0, -.08, 0)); self.legs[s] = pv
        self.torso = empty(f"{n}_torso", (0, 0, 0), self.hips); fr = tex(f"e_torso_{c}", f"torso_{c}.png", uv=True, rough=.7, bump=.12, gain=.92)
        loft(f"{n}_torso_m", prof, [fr, sl], self.torso, .10 if c != "GRANDMA" else .16, .09, .03, front=0, box=True)
        bands = lambda zs, w, d, par, r, z0=0, y=0: [loft(f"{n}_bd{par.name}{z}", [(z0 + z - h / 2, w, d), (z0 + z + h / 2, w, d)], pbr("e_h" + q, q, .7, 0), par, r, .006, .006, loc=(0, y, 0)) for z, h, q in zs]
        if c == "TEEN": bands(((.10, .045, "#B07C2E"), (.15, .055, "#E9E3D7"), (.20, .045, "#B07C2E")), w0 + .006, S["Dt"] - .01, self.torso, .09, y=.012)
        if c == "MOM":
            ap = pbr("e_apron", "#9E2430", .75, 0, bump=.1, bscale=4); self.apron = fl = empty(f"{n}_apron", (0, -S["Dt"] / 2 - .012, .04), self.torso)
            loft(f"{n}_flap", [(-.80, 1.28, .05), (0, 1.12, .05)], ap, fl, .02, .02, .02); loft(f"{n}_tie", [(.40, 1.315, S["Dt"] + .02), (.52, 1.315, S["Dt"] + .02)], ap, self.torso, .07, .02, .02, loc=(0, .025, 0))
            d = fl.driver_add("rotation_euler", 0).driver; v = d.variables.new(); v.name = "a"; v.type = "TRANSFORMS"; v.targets[0].id = self.legs["L"]; v.targets[0].transform_type = "ROT_X"; v.targets[0].transform_space = "LOCAL_SPACE"; d.expression = "min(0, a*0.93)"
        if c == "GRANDPA": self._bow()
        if c in ("GRANDMA", "GIRL"): loft(f"{n}_hemrib", [(0, w0 + .008, S["Dt"]), (.15, w0 * .992 + .008, S["Dt"])], rib, self.torso, .09, .01, .03, loc=(0, .016, 0), box=True)
        # arms: A's one-piece mitred block, B's proportions
        self.L1, self.L2 = L1, L2 = S["L"]; aw = sum(S["aw"]) / 2 + (.03 if c in ("TEEN", "GRANDPA") else 0); ad = min(S["ad"], S["Dt"] * .97); tw = prof[-1][1]; soft = c in ("GRANDMA", "GIRL"); bv = .16 if soft else .085; self.aw = aw
        for s, sx in (("L", -1), ("R", 1)):
            r = ad * .42; pv = empty(f"{n}_arm{s}", (sx * (tw / 2 + aw / 2 - (.03 if soft else .0)), 0, th - r - (.05 if soft else .01)), self.torso); eb = empty(f"{n}_elbow{s}", (0, 0, -L1), pv); sh = c == "MOM"
            FS.Figure._arm(self, f"{n}_armm{s}", aw - (.05 if sh else 0), ad - (.05 if sh else 0), r - (.12 if sh else 0), L1, -L2 + .02, self.skin if sh else sl, pv, eb, bv)
            if sh: loft(f"{n}_sleeve{s}", [(-.34, aw + .07, ad + .07), (r, aw + .01, ad + .0)], sl, pv, .10, .09, .025)
            if c == "TEEN": bands(((.03, .055, "#B07C2E"), (.085, .06, "#ECE6DA"), (.14, .05, "#B07C2E")), aw + .022, ad + .022, eb, .09, -L2)
            if c == "TEEN": loft(f"{n}_cap{s}", [(-L2 - .012, aw - .004, ad - .004), (-L2 + .03, aw - .004, ad - .004)], sl, eb, .09, .01, .012)
            if c == "GRANDPA": loft(f"{n}_cf{s}", [(-L2 - .012, aw - .02, ad - .02), (-L2 + .03, aw - .012, ad - .012)], pbr("e_white", "#DEDAD2", .7, 0), eb, .09, .02, .02)
            if soft: loft(f"{n}_cf{s}", [(-L2 - .02, aw + .01, ad + .01), (-L2 + .13, aw + .015, ad + .015)], rib, eb, .16, .03, .03, box=True)
            h = empty(f"{n}_hand{s}", (0, 0, -L2), eb); self.arms[s] = pv; self.elbows[s] = eb; self.props["hand" + s] = h
            hw = aw * .93; self.hands[s] = {"mitt": mitt(f"{n}_mitt{s}", hw, hw * .92, self.skin, h), "flat": mitt(f"{n}_flat{s}", hw, hw * .98, self.skin, h, FLAT), "slab": mitt(f"{n}_slab{s}", hw, hw * 1.0, self.skin, h, SLAB)}; self.set_hand(s, "mitt")
        # head
        self.CH = .02; hw, hh, hd = [q * K for q in S["head"]]; self.hw, self.hh, self.hd = hw, hh, hd; self.head = empty(f"{n}_head", (0, 0, th), self.torso); self.head_x = 0
        lathe(f"{n}_neck", [(hw * .3, -.03), (hw * .3, .16)], self.skin, self.head, n=32)
        self.er = .19; self.eb_ = .20; loft(f"{n}_headm", [(0, hw * .985, hd * .985), (hh * .35, hw, hd), (hh, hw * .985, hd * .985)], self.skin, self.head, self.er, .12, self.eb_, loc=(0, 0, self.CH), k=8)
        self.head.scale = ({"GIRL": 1.03, "TEEN": 1.03, "GRANDPA": 1.09, "GRANDMA": 1.07, "MOM": 1.02}[c],) * 3
        if c == "GRANDPA": self.head.scale.z = 1.02
        self.head_z = S["hips"] + th + self.CH + hh / 2; self.face = empty(f"{n}_face", (0, -hd / 2, self.CH + hh / 2), self.head); self.hp = empty(f"{n}_hairp", (0, 0, self.CH), self.head)
        nm = self.name; self.name = c; self._decals(); self.name = nm; self.HB = (hw / 2, hd / 2, hh, .19); getattr(self, "_h_" + c)(); self.show_face("smile")

    def _sleeve(self, kind):
        if kind == "blue": m = FS.pmat("e_blue", "#2565B8", .62, 0, bump=.10, bscale=2.6, mottle=.06, spec=.3); return m, m
        if kind == "white": m = pbr("e_shirt", "#DDD8CE", .75, 0, bump=.08, bscale=4); return m, m
        if kind == "tweed": m = tex("e_tweed", "tweed.png", uv=True, size=(.94, .46), rough=.9, bump=.3, gain=.80, spec=.15); return m, m
        c = kind.split("_")[1]; return tex(f"e_{kind}", kind + ".png", uv=True, size=(.36, .41), rough=.75, bump=.14, gain=.92), tex(f"e_rib_{c}", f"rib_{c}.png", uv=True, size=(.62, 9), rough=.75, bump=.4, gain=.92)

    def set_hand(self, side, kind):
        for k, o in self.hands[side].items(): o.hide_render = o.hide_viewport = k != kind
    def expr(self, e, talk=False): self.show_face(e, talk)

    # ---------------------------------------------------------------- hair
    def _shell(self, outer, line, locks, **k):
        me = HS.to_mesh(f"{self.name}_hair", *HS.shell(self.cid, self.HB, outer, line, locks, **k)); return FS._finish(f"{self.name}_hair", me, hmat(self.cid), self.hp)

    def _h_TEEN(self): import newhair as NH; NH.black("TEEN", self, self.hp)

    def _h_GRANDPA(self):
        import newhair as NH; NH.grandpa(self, self.hp, hmat("GRANDPA"))
        q = FS.Locks((0, .4, .6)); f = lambda x, z: self.front_y(x, z)            # flat brows + moustache
        for s in (-1, 1):
            q.add([(s * .085, f(.08, .78) + .004, .770), (s * .16, f(.16, .82) + .000, .785), (s * .25, f(.25, .80) + .000, .780), (s * .325, f(.32, .74) + .004, .750)], .040, .021, strands=1, groove=0, tip=.5)
            for k, (d, z, w) in enumerate(((0, 0, .062), (.03, -.040, .055))): q.add([(s * -.015, f(0, .4) - .012, .395 + z * .5), (s * .10, f(.10, .40) - .030, .395 + z), (s * .22, f(.22, .34) - .022, .345 + z * .6), (s * (.325 - .06 * k), f(.33, .31) - .004, .325 - .01 * k)], w, .056, strands=3, groove=.14, tip=.3, root=.7)
        q.build(f"{self.name}_tash", FS.pmat("e_tash", "#C9D0D8", .5, .05, ao=("#8D949D", .04)), self.hp, fuse=.0085, smooth=5)

    def _h_GRANDMA(self):
        a, b, h, _ = self.HB; L = []; V = lambda p, w, H, **k: L.append(dict(p=p, w=w, h=H, over=1, **k)); P = .12; R = random.Random(11); j = lambda e=.02: R.uniform(-e, e)
        for row, z in enumerate((.36, .56, .76, .96)):        # big comma curls laid bottom to top, each one overlapping the row below
            for i in range(4):
                f = 1 if (i + row) % 2 else -1; x = -.45 + .29 * i + (.12 if row % 2 else 0); zz = z + j(); V([(x - f * .15, b, zz + .14), (x + f * .03, b, zz + .17), (x + f * .16, b, zz + .04), (x + f * .05, b, zz - .12), (x - f * .10, b, zz - .13)], .150, .200, skew=-.5 * f, tip=.35, root=.5, soft=.10)
            for s in (-1, 1):
                for i in range(4):
                    y = -.40 + .285 * i + (.14 if row % 2 else 0); zz = z + j()
                    if z < .66 and y < -.30 + (.66 - z) * 1.0: continue
                    V([(s * a, y - .16, zz + .14), (s * a, y + .02, zz + .18), (s * a, y + .15, zz + .05), (s * a, y + .06, zz - .11), (s * a, y - .11, zz - .13)], .150, .200, skew=.5 * s, tip=.35, root=.5, soft=.10, cut=row < 2)
        for y, dz in ((.40, .0), (.14, .10), (-.12, -.04), (-.36, .06)):         # crown waves from the parting, ends staggered and curled
            for s in (-1, 1): V([(P, y, h), (P + s * .15, y - .10, h), (s * .36, y + .07, h), (s * a, y - .06, 1.02 + dz), (s * a, y + .10, .88 + dz), (s * a, y + .02, .76 + dz), (s * a, y - .10, .78 + dz)], .160, .190, skew=.55 * s, st=2, gr=.028, tip=.35, lift=.02, soft=.12)
        for s in (-1, 1): V([(P, -b + .02, h), (P + s * .13, -b, 1.065), (s * .34 + P * .4, -b, 1.01), (s * .50, -b, .86), (s * a, -b + .12, .76), (s * a, -b + .22, .64)], .135, .12, skew=.4 * s, st=2, gr=.020, tip=.4, root=.6, lift=.05, soft=.12)
        self._shell(((0, .03, .76), (a + .090, b + .075, .585), .46), [(0.0, 1.01), (.28, .97), (.46, .86), (.57, .70), (.72, .56), (.86, .42), (1.0, .29), (1.2, .20), (1.6, .16), (2.3, .15)], L, edge=.08, k=.014, smooth=2)
        w = pbr("e_wire", "#8B8580", .35, .2, metal=.35); g = empty(f"{self.name}_glasses", (0, 0, 0), self.hp); zc = 61 * K; cx = .222; Rr = .182; yy = -self.hd / 2 - .055; n = self.name
        for s in (-1, 1):
            tube(f"{n}_rim{s}", [(s * cx + Rr * math.cos(t), yy, zc + Rr * math.sin(t)) for t in [i / 24 * 2 * math.pi for i in range(26)]], .0125, w, g, 72, 10)
            tube(f"{n}_tmp{s}", [(s * (cx + Rr), yy, zc + .02), (s * (cx + Rr + .09), yy + .02, zc + .03), (s * (self.hw / 2 + .02), yy + .16, zc + .03), (s * (self.hw / 2 + .025), .1, zc + .04)], .0125, w, g, 24, 10)
        tube(f"{n}_bridge", [(-cx + Rr, yy, zc + .01), (0, yy - .012, zc + .04), (cx - Rr, yy, zc + .01)], .0125, w, g, 12, 10)

    def _h_MOM(self): import newhair as NH; NH.black("MOM", self, self.hp)

    def _h_GIRL(self): import newhair as NH; NH.black("GIRL", self, self.hp)

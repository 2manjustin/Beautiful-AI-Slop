"""Procedural, deterministic construction of the four canonical characters.

Every dimension comes from canon/characters.json (measured on the original lineup).
Anatomy is RIGID: each body part is weighted 100% to exactly one bone, so posing can
never stretch or deform the design (no elbows/knees, matching the reference figures).

Bones:  root -> hips -> spine -> head
                          spine -> arm.L -> hand.L,  arm.R -> hand.R
                 hips -> leg.L, leg.R
Character faces -Y.  Character LEFT = +X (".L").
Face control custom props on the armature (keyframed by engine/face.py):
   upper_u, upper_v, mouth_u, mouth_v, gaze_u, gaze_v
"""
import bpy, math, json, os
from mathutils import Vector
from . import util as U

R = math.radians


class Dims:
    def __init__(self, spec, k):
        L = spec["landmarks_px"]; W = spec["widths_px"]; g = 758
        z = lambda px: (g - px) * k
        self.hair_top = z(L["hair_top"]); self.head_top = z(L["head_top"]); self.chin = z(L["chin"])
        self.torso_top = z(L["torso_top"]); self.torso_bot = z(L["torso_bottom"]); self.hand_bot = z(L["hand_bottom"])
        self.pant_bot = z(L["pant_bottom"]); self.shoe_top = z(L["shoe_top"])
        self.head_w = W["head"] * k; self.hair_w = W["hair"] * k; self.torso_w = W["torso"] * k
        self.arm_w = W["arm"] * k; self.leg_w = W["leg"] * k
        self.face_h = self.head_top - self.chin
        self.head_d = self.head_w * 0.92
        self.head_box_top = self.head_top + self.face_h * 0.16
        self.head_cz = (self.head_box_top + self.chin) / 2
        self.head_h = self.head_box_top - self.chin
        self.torso_d = self.torso_w * 0.52
        self.gap = 0.006
        self.arm_x = self.torso_w / 2 + self.arm_w / 2 + self.gap
        self.hand_h = 0.14
        self.arm_len = self.torso_top - (self.hand_bot + self.hand_h)
        self.leg_x = self.leg_w / 2 + 0.004
        self.leg_d = self.leg_w * 1.0
        self.front = -self.torso_d / 2


def _part(parts, ob, bone):
    U.apply_transform(ob); U.assign_vgroup(ob, bone); parts.append(ob); return ob


# ------------------------------------------------------------------ body
def body(cid, spec, d, M, coll):
    """Generic rigid block body. M: dict of materials keyed by slot name."""
    P = []
    # head + neck
    _part(P, U.rbox(f"{cid}_head", d.head_w, d.head_d, d.head_h, (0, 0, d.head_cz), bevel=d.head_w * 0.22, seg=8, mat=M["skin"], coll=coll), "head")
    _part(P, U.cyl(f"{cid}_neck", d.head_w * 0.22, (d.chin - d.torso_top) + 0.04, (0, 0, (d.chin + d.torso_top) / 2), mat=M["skin"], coll=coll), "head")
    # torso
    th = d.torso_top - d.torso_bot
    _part(P, U.rbox(f"{cid}_torso", d.torso_w, d.torso_d, th, (0, 0, d.torso_bot + th / 2), bevel=0.035, mat=M["torso"], coll=coll), "spine")
    # arms (upper sleeve material may differ: short sleeves)
    for s, side in ((1, "L"), (-1, "R")):
        x = s * d.arm_x
        sleeve_len = d.arm_len * spec.get("_sleeve_frac", 1.0)
        top = d.torso_top
        _part(P, U.rbox(f"{cid}_sleeve.{side}", d.arm_w * spec.get("_sleeve_puff", 1.0), d.arm_w * spec.get("_sleeve_puff", 1.0), sleeve_len,
                        (x, 0, top - sleeve_len / 2), bevel=0.028, mat=M["sleeve"], coll=coll), f"arm.{side}")
        if sleeve_len < d.arm_len:   # bare forearm
            fl = d.arm_len - sleeve_len + 0.01
            _part(P, U.rbox(f"{cid}_forearm.{side}", d.arm_w * 0.92, d.arm_w * 0.92, fl, (x, 0, top - sleeve_len - fl / 2 + 0.01), bevel=0.025, mat=M["skin"], coll=coll), f"arm.{side}")
        hand(P, cid, side, x, d, M["skin"], coll)
    # legs + footwear
    lh = d.torso_bot - d.pant_bot
    for s, side in ((1, "L"), (-1, "R")):
        x = s * d.leg_x
        _part(P, U.rbox(f"{cid}_leg.{side}", d.leg_w, d.leg_d, lh + 0.02, (x, 0, d.pant_bot + lh / 2 - 0.01), bevel=0.02, mat=M["legs"], coll=coll), f"leg.{side}")
        if d.shoe_top < d.pant_bot - 0.005:   # visible ankle
            ah = d.pant_bot - d.shoe_top + 0.01
            _part(P, U.rbox(f"{cid}_ankle.{side}", d.leg_w * 0.8, d.leg_d * 0.8, ah, (x, 0, d.shoe_top + ah / 2 - 0.005), bevel=0.015, mat=M["skin"], coll=coll), f"leg.{side}")
        sh = max(d.shoe_top, 0.054)
        _part(P, U.rbox(f"{cid}_shoe.{side}", d.leg_w * 1.02, d.leg_d * 1.3, sh, (x, -d.leg_d * 0.15, sh / 2), bevel=0.02, mat=M["shoe"], coll=coll), f"leg.{side}")
    return P


def hand(P, cid, side, x, d, mat, coll):
    """C-shaped hand opening toward the front (-Y): back bar + upper and lower fingers."""
    hw = d.arm_w * 0.82; hd = d.arm_w * 0.95; hh = d.hand_h
    zc = d.hand_bot + hh / 2
    _part(P, U.rbox(f"{cid}_palm.{side}", hw, hd * 0.42, hh, (x, hd * 0.29, zc), bevel=0.018, mat=mat, coll=coll), f"hand.{side}")
    _part(P, U.rbox(f"{cid}_fingerT.{side}", hw, hd * 0.75, hh * 0.32, (x, -hd * 0.05, zc + hh * 0.34), bevel=0.016, mat=mat, coll=coll), f"hand.{side}")
    _part(P, U.rbox(f"{cid}_fingerB.{side}", hw, hd * 0.75, hh * 0.32, (x, -hd * 0.05, zc - hh * 0.34), bevel=0.016, mat=mat, coll=coll), f"hand.{side}")
    _part(P, U.rbox(f"{cid}_wrist.{side}", d.arm_w * 0.7, d.arm_w * 0.7, 0.03, (x, 0, d.hand_bot + hh + 0.005), bevel=0.01, mat=mat, coll=coll), f"hand.{side}")


# ------------------------------------------------------------------ hair styles (deterministic)
def _golden(n):
    """Fibonacci sphere directions (deterministic even spread)."""
    pts = []; ga = math.pi * (3 - math.sqrt(5))
    for i in range(n):
        z = 1 - (i + 0.5) / n * 2; r = math.sqrt(1 - z * z); t = ga * i
        pts.append((r * math.cos(t), r * math.sin(t), z))
    return pts


def hair_curly_top(d):   # CHAR_01
    W, D = d.head_w, d.head_d; top = d.hair_top; ht = d.head_box_top
    E = [dict(co=(0, 0.01, ht - 0.03), ext=(W * 0.54, D * 0.56, 0.085))]
    for s in (-1, 1):   # straight sideburn slabs down to just above jaw
        E.append(dict(co=(s * (W / 2 + 0.006), 0.03, d.head_top - d.face_h * 0.12), ext=(0.022, D * 0.42, d.face_h * 0.4)))
    E.append(dict(co=(0, D / 2 + 0.008, d.head_cz + 0.03), ext=(W * 0.5, 0.03, d.head_h * 0.42)))   # back
    for (x, y, z) in _golden(70):
        if z < 0.15: continue
        r = 0.052
        E.append(dict(type="BALL", co=(x * W * 0.5, y * D * 0.52 + 0.01, ht - 0.03 + z * (top - ht + 0.0)), radius=r))
    for i in range(7):   # front fringe curls
        x = (i - 3) / 3 * W * 0.42
        E.append(dict(type="BALL", co=(x, -D / 2 + 0.035, d.head_top + 0.02 + 0.01 * (1 - abs(i - 3) / 3)), radius=0.05))
    return E


def hair_bob_bun(d):   # CHAR_02
    W, D = d.head_w, d.head_d; ht = d.head_box_top
    E = [dict(co=(0, 0.015, ht - 0.02), ext=(W * 0.57, D * 0.6, 0.1))]
    for s in (-1, 1):   # side volume framing the face to chin
        E.append(dict(co=(s * (W / 2 + 0.012), 0.02, d.head_cz - 0.02), ext=(0.04, D * 0.46, d.head_h * 0.46)))
    E.append(dict(co=(0, D / 2 + 0.01, d.head_cz + 0.02), ext=(W * 0.54, 0.045, d.head_h * 0.5)))
    # deep side part: bangs swept from her right (-X) to her left (+X) across the forehead
    E.append(dict(type="CAPSULE", co=(0.02, -D / 2 + 0.03, d.head_top + 0.005), radius=0.05, size=(W * 0.36, 0.01, 0.01), rot=(0, R(-12), 0)))
    E.append(dict(co=(W * 0.44, -D / 2 + 0.05, d.head_top - 0.06), ext=(0.035, 0.04, 0.1)))
    # low bun at the nape
    E.append(dict(type="BALL", co=(0, D / 2 + 0.075, d.chin + d.head_h * 0.42), radius=0.085))
    E.append(dict(co=(0, D / 2 + 0.05, d.chin + d.head_h * 0.5), ext=(0.07, 0.05, 0.05)))
    return E


def hair_curls_cloud(d):   # CHAR_03
    W, D = d.head_w, d.head_d; hw = d.hair_w; top = d.hair_top
    E = [dict(co=(0, 0.02, d.head_box_top - 0.02), ext=(W * 0.56, D * 0.6, 0.09))]
    cz = d.head_cz + 0.03
    for (x, y, z) in _golden(110):
        if y < -0.45 and z < 0.55: continue   # keep the face open
        if z < -0.55: continue
        px = x * hw * 0.44; py = y * D * 0.68 + 0.02; pz = cz + z * (top - cz - 0.05)
        r = 0.055 + 0.012 * ((x * 7 + z * 3) % 1)
        E.append(dict(type="BALL", co=(px, py, pz), radius=r))
    return E


def hair_swept_back(d):   # CHAR_04
    W, D = d.head_w, d.head_d; top = d.hair_top; ht = d.head_box_top
    E = [dict(co=(0, 0.02, ht - 0.02), ext=(W * 0.56, D * 0.6, 0.09))]
    for i, xo in enumerate((-0.32, -0.11, 0.11, 0.32)):   # wave ridges front->back
        for j in range(6):
            t = j / 5
            E.append(dict(type="BALL", co=(xo * W + 0.012 * math.sin(t * 6 + i), -D * 0.42 + t * D * 0.95, top - 0.05 - 0.05 * t * t + 0.012 * (i % 2)), radius=0.055 - 0.008 * t))
    E.append(dict(type="CAPSULE", co=(0, -D * 0.38, top - 0.045), radius=0.05, size=(W * 0.3, 0.01, 0.01)))   # front quiff
    for s in (-1, 1):   # puffy sides above ears
        E.append(dict(co=(s * (W / 2 + 0.018), 0.03, d.head_top - d.face_h * 0.12), ext=(0.045, D * 0.44, d.face_h * 0.32)))
    E.append(dict(co=(0, D / 2 + 0.012, d.head_cz + 0.03), ext=(W * 0.52, 0.045, d.head_h * 0.45)))
    return E


def moustache(d):
    y = -d.head_d / 2 - 0.012; z = d.chin + d.face_h * 0.2
    E = []
    for s in (-1, 1):
        for i in range(5):
            t = i / 4
            E.append(dict(type="BALL", co=(s * (0.012 + t * d.head_w * 0.17), y - 0.004 * (1 - t), z + 0.012 * (1 - t) - 0.006 + 0.03 * t * t), radius=0.034 - 0.012 * t))
    return E


# ------------------------------------------------------------------ outfits
def front_panel(P, name, w, z0, z1, d, mat, coll, bone="spine", dy=0.006, x=0.0, thick=0.012, bevel=0.005):
    h = z1 - z0
    return _part(P, U.rbox(name, w, thick, h, (x, d.front - dy + thick / 2 - 0.004, z0 + h / 2), bevel=bevel, seg=2, mat=mat, coll=coll), bone)


def band(P, name, w, dd, z, h, mat, coll, bone, x=0.0, y=0.0):
    return _part(P, U.rbox(name, w, dd, h, (x, y, z), bevel=min(h / 2.2, 0.01), seg=2, mat=mat, coll=coll), bone)


def outfit_char01(cid, d, M, P, coll, pal):
    tw = d.torso_w
    front_panel(P, f"{cid}_tee", tw * 0.3, d.torso_bot + 0.02, d.torso_top - 0.005, d, M["tee"], coll, dy=0.004)
    for s in (-1, 1):   # zipper tapes + chest pockets with flaps
        front_panel(P, f"{cid}_zip{s}", 0.012, d.torso_bot + 0.03, d.torso_top - 0.02, d, M["zip"], coll, dy=0.008, x=s * tw * 0.155, thick=0.01)
        front_panel(P, f"{cid}_pocket{s}", tw * 0.18, d.torso_top - 0.25, d.torso_top - 0.13, d, M["torso"], coll, dy=0.01, x=s * tw * 0.3)
        front_panel(P, f"{cid}_flap{s}", tw * 0.19, d.torso_top - 0.15, d.torso_top - 0.115, d, M["torso"], coll, dy=0.016, x=s * tw * 0.3)
        front_panel(P, f"{cid}_btn{s}", 0.012, d.torso_top - 0.14, d.torso_top - 0.128, d, M["zip"], coll, dy=0.022, x=s * tw * 0.3, thick=0.006)
    # striped hem band: gold / white / gold
    for i, (h, m) in enumerate(((0.018, "gold"), (0.01, "white"), (0.016, "gold"))):
        z = d.torso_bot + 0.012 + sum((0.018, 0.01, 0.016)[:i]) + h / 2
        band(P, f"{cid}_hem{i}", d.torso_w + 0.008, d.torso_d + 0.008, z, h, M[m], coll, "spine")
    for s, side in ((1, "L"), (-1, "R")):   # matching cuffs just above the hand
        z0 = d.hand_bot + d.hand_h + 0.03
        for i, (h, m) in enumerate(((0.016, "gold"), (0.009, "white"), (0.014, "gold"))):
            band(P, f"{cid}_cuff{i}.{side}", d.arm_w + 0.008, d.arm_w + 0.008, z0 + sum((0.016, 0.009, 0.014)[:i]) + h / 2, h, M[m], coll, f"arm.{side}", x=s * d.arm_x)
        # sneaker details: white sole, toe cap, lace stripe
        x = s * d.leg_x
        band(P, f"{cid}_sole.{side}", d.leg_w * 1.06, d.leg_d * 1.34, 0.012, 0.024, M["sole"], coll, f"leg.{side}", x=x, y=-d.leg_d * 0.15)
        band(P, f"{cid}_toe.{side}", d.leg_w * 1.04, d.leg_d * 0.25, 0.03, 0.045, M["sole"], coll, f"leg.{side}", x=x, y=-d.leg_d * 0.15 - d.leg_d * 0.55)
        band(P, f"{cid}_lace.{side}", d.leg_w * 0.4, d.leg_d * 0.3, 0.062, 0.014, M["sole"], coll, f"leg.{side}", x=x, y=-d.leg_d * 0.42)
        band(P, f"{cid}_bpocket.{side}", d.leg_w * 0.55, 0.01, d.torso_bot - 0.07, 0.07, M["legs_dark"], coll, f"leg.{side}", x=x, y=d.leg_d / 2 + 0.002)


def outfit_char02(cid, d, M, P, coll, pal):
    tw = d.torso_w
    z_top = d.torso_top - 0.08; z_bot = d.torso_bot - 0.11   # apron hangs below the blouse hem
    front_panel(P, f"{cid}_apron", tw * 0.78, z_bot, z_top, d, M["apron"], coll, dy=0.006, thick=0.014)
    front_panel(P, f"{cid}_apron_skirt", tw * 0.86, z_bot, d.torso_bot + 0.13, d, M["apron"], coll, dy=0.01, thick=0.014)
    front_panel(P, f"{cid}_apron_pocket", tw * 0.5, d.torso_bot - 0.06, d.torso_bot + 0.06, d, M["apron_stitch"], coll, dy=0.022, thick=0.004)
    band(P, f"{cid}_waisttie", tw + 0.012, d.torso_d + 0.012, d.torso_bot + 0.15, 0.03, M["apron"], coll, "spine")
    for s in (-1, 1):   # straps over shoulders, down the back
        band(P, f"{cid}_strapF{s}", 0.03, 0.012, d.torso_top - 0.03, 0.1, M["apron"], coll, "spine", x=s * tw * 0.3, y=d.front - 0.006)
        band(P, f"{cid}_strapTop{s}", 0.03, d.torso_d + 0.014, d.torso_top - 0.004, 0.012, M["apron"], coll, "spine", x=s * tw * 0.3)
        band(P, f"{cid}_strapB{s}", 0.03, 0.012, (d.torso_top + d.torso_bot + 0.15) / 2, d.torso_top - d.torso_bot - 0.15, M["apron"], coll, "spine", x=s * tw * 0.22, y=-d.front + 0.006)
    # back bow
    y = -d.front + 0.02; z = d.torso_bot + 0.15
    for s in (-1, 1):
        _part(P, U.sphere(f"{cid}_bowloop{s}", 0.045, (s * 0.05, y, z + 0.005), scale=(1.0, 0.35, 0.6), mat=M["apron"], coll=coll), "spine")
        _part(P, U.rbox(f"{cid}_bowtail{s}", 0.025, 0.012, 0.1, (s * 0.03, y + 0.004, z - 0.06), bevel=0.005, mat=M["apron"], coll=coll), "spine")
    _part(P, U.sphere(f"{cid}_bowknot", 0.02, (0, y + 0.006, z), scale=(1, 0.6, 1), mat=M["apron"], coll=coll), "spine")
    # neckline notch hint
    front_panel(P, f"{cid}_neckline", 0.03, d.torso_top - 0.06, d.torso_top - 0.002, d, M["skin"], coll, dy=0.002, thick=0.006)


def outfit_char03(cid, d, M, P, coll, pal):
    tw = d.torso_w
    # V-neck opening showing cream collared blouse
    v_top = d.torso_top - 0.002; v_bot = d.torso_top - 0.17
    for i in range(6):
        t = i / 5; w = tw * 0.34 * (1 - t) + 0.015
        front_panel(P, f"{cid}_blouse{i}", w, v_bot + (v_top - v_bot) * t - 0.012, v_bot + (v_top - v_bot) * t + 0.03, d, M["blouse"], coll, dy=0.004 + 0.001 * i, thick=0.01)
    for s in (-1, 1):
        ob = U.rbox(f"{cid}_collar{s}", 0.07, 0.012, 0.045, (s * 0.045, d.front - 0.012, d.torso_top - 0.02), bevel=0.006, mat=M["blouse"], coll=coll)
        ob.rotation_euler = (0, s * R(25), 0); _part(P, ob, "spine")
        ob = U.rbox(f"{cid}_vedge{s}", 0.03, 0.014, 0.19, (s * tw * 0.1, d.front - 0.008, d.torso_top - 0.09), bevel=0.006, mat=M["rib"], coll=coll)
        ob.rotation_euler = (0, s * R(-24), 0); _part(P, ob, "spine")
    front_panel(P, f"{cid}_placket", 0.035, d.torso_bot, v_bot + 0.01, d, M["rib"], coll, dy=0.008, thick=0.01)
    for i in range(3):
        z = v_bot - 0.02 - i * (v_bot - d.torso_bot - 0.06) / 2.6
        _part(P, U.cyl(f"{cid}_button{i}", 0.017, 0.012, (0, d.front - 0.016, z), rot=(R(90), 0, 0), mat=M["button"], coll=coll), "spine")
    band(P, f"{cid}_hemrib", tw + 0.01, d.torso_d + 0.01, d.torso_bot + 0.02, 0.04, M["rib"], coll, "spine")
    for s, side in ((1, "L"), (-1, "R")):
        band(P, f"{cid}_cuffrib.{side}", d.arm_w * 1.08, d.arm_w * 1.08, d.hand_bot + d.hand_h + 0.025, 0.045, M["rib"], coll, f"arm.{side}", x=s * d.arm_x)
    # round glasses (3-D accessory, part of the head)
    f = json.loads(json.dumps(CANON["characters"]["CHAR_03"]["face"]))
    ez = d.head_top - f["eye_y"] * d.face_h; yfr = -d.head_d / 2 - 0.016
    rr = d.head_w * 0.155
    for s in (-1, 1):
        ex = s * f["eye_dx"] * d.head_w
        _part(P, U.torus(f"{cid}_lens{s}", rr, 0.0045, (ex, yfr, ez), rot=(R(90), 0, 0), mat=M["glasses"], coll=coll), "head")
        _part(P, U.cyl(f"{cid}_temple{s}", 0.0045, d.head_d * 0.75, (s * (d.head_w / 2 + 0.004), yfr + d.head_d * 0.37, ez + 0.005), rot=(R(90), 0, 0), mat=M["glasses"], coll=coll), "head")
        _part(P, U.cyl(f"{cid}_hinge{s}", 0.0045, abs(s * (d.head_w / 2) - (ex + s * rr)) + 0.004, ((ex + s * rr + s * d.head_w / 2) / 2, yfr, ez + 0.005), rot=(0, R(90), 0), mat=M["glasses"], coll=coll), "head")
    _part(P, U.cyl(f"{cid}_bridge", 0.004, 2 * (f["eye_dx"] * d.head_w - rr) + 0.004, (0, yfr, ez + 0.01), rot=(0, R(90), 0), mat=M["glasses"], coll=coll), "head")


def outfit_char04(cid, d, M, P, coll, pal):
    tw = d.torso_w
    belt_z = (758 - 522) * CANON["px_to_m"]
    front_panel(P, f"{cid}_shirt", tw * 0.3, belt_z, d.torso_top - 0.002, d, M["shirt"], coll, dy=0.004)
    for i in range(4):
        z = d.torso_top - 0.12 - i * 0.09
        _part(P, U.cyl(f"{cid}_sbtn{i}", 0.009, 0.006, (0, d.front - 0.012, z), rot=(R(90), 0, 0), mat=M["shirt_btn"], coll=coll), "spine")
    front_panel(P, f"{cid}_belt", tw * 0.3, belt_z - 0.035, belt_z, d, M["belt"], coll, dy=0.008)
    front_panel(P, f"{cid}_buckle", 0.05, belt_z - 0.033, belt_z - 0.002, d, M["buckle"], coll, dy=0.014, thick=0.008)
    front_panel(P, f"{cid}_trouser_gap", tw * 0.24, d.torso_bot, belt_z - 0.035, d, M["legs"], coll, dy=0.004)
    for s in (-1, 1):   # lapels + flap pockets
        ob = U.rbox(f"{cid}_lapel{s}", 0.06, 0.014, 0.3, (s * tw * 0.17, d.front - 0.01, d.torso_top - 0.15), bevel=0.006, mat=M["torso"], coll=coll)
        ob.rotation_euler = (0, s * R(-14), 0); _part(P, ob, "spine")
        front_panel(P, f"{cid}_pflap{s}", tw * 0.24, d.torso_bot + 0.1, d.torso_bot + 0.135, d, M["torso"], coll, dy=0.012, x=s * tw * 0.3)
        front_panel(P, f"{cid}_bbtn{s}", 0.014, d.torso_bot + 0.16, d.torso_bot + 0.174, d, M["belt"], coll, dy=0.014, x=s * tw * 0.17, thick=0.006)
    # bow tie
    z = d.torso_top - 0.025; y = d.front - 0.03
    for s in (-1, 1):
        ob = U.rbox(f"{cid}_bow{s}", 0.085, 0.022, 0.065, (s * 0.046, y, z), bevel=0.008, mat=M["bowtie"], coll=coll, taper_top=1.0)
        for v in ob.data.vertices:   # trapezoid: narrow at the knot
            t = (v.co.x * s + 0.0425) / 0.085
            v.co.z *= 0.55 + 0.45 * t
        _part(P, ob, "spine")
    _part(P, U.rbox(f"{cid}_bowknot", 0.024, 0.024, 0.03, (0, y - 0.004, z), bevel=0.006, mat=M["bowtie"], coll=coll), "spine")
    for s, side in ((1, "L"), (-1, "R")):   # shirt cuffs peeking out
        band(P, f"{cid}_shirtcuff.{side}", d.arm_w * 0.95, d.arm_w * 0.95, d.hand_bot + d.hand_h + 0.012, 0.03, M["shirt"], coll, f"arm.{side}", x=s * d.arm_x)


CANON = None


def load_canon(root):
    global CANON
    CANON = json.load(open(os.path.join(root, "canon", "characters.json")))
    cal = CANON.get("render_calibration", {})
    U.WHITE_SCALE = (cal.get("white_albedo_scale", 1.0), cal.get("white_luminance_threshold", 1.0))
    return CANON


def materials(cid, pal):
    P = lambda n: f"{cid}_{n}"
    M = {"skin": U.mat_plastic(P("skin"), pal["skin"], rough=0.42, spec=0.45)}
    if cid == "CHAR_01":
        M.update(torso=U.mat_fabric(P("jacket"), pal["jacket"], "cotton", rough=0.55), tee=U.mat_fabric(P("tee"), pal["tee"], "cotton"),
                 zip=U.mat_plastic(P("zip"), "#c9c4be", 0.3), gold=U.mat_plastic(P("trim_gold"), pal["trim_gold"], 0.4),
                 white=U.mat_plastic(P("trim_white"), pal["trim_white"], 0.45), legs=U.mat_fabric(P("jeans"), pal["jeans"], "denim"),
                 legs_dark=U.mat_fabric(P("jeans_pocket"), "#2f5288", "denim"), shoe=U.mat_plastic(P("shoe"), pal["shoe"], 0.45),
                 sole=U.mat_plastic(P("sole"), pal["sole"], 0.5), hair=U.mat_fabric(P("hair"), pal["hair"], "hair", rough=0.4, strength=0.15))
        M["sleeve"] = M["torso"]
    elif cid == "CHAR_02":
        M.update(torso=U.mat_fabric(P("blouse"), pal["blouse"], "cotton"), apron=U.mat_fabric(P("apron"), pal["apron"], "cotton", rough=0.6),
                 apron_stitch=U.mat_fabric(P("apron_pocket"), "#b83132", "cotton", rough=0.6),
                 legs=U.mat_fabric(P("pants"), pal["pants"], "cotton"), shoe=U.mat_plastic(P("shoe"), pal["shoe"], 0.3),
                 hair=U.mat_fabric(P("hair"), pal["hair"], "hair", rough=0.35, strength=0.15))
        M["sleeve"] = M["torso"]
    elif cid == "CHAR_03":
        M.update(torso=U.mat_fabric(P("cardigan"), pal["cardigan"], "knit", strength=0.6), rib=U.mat_fabric(P("rib"), "#47903e", "knit", scale=1.6, strength=0.6),
                 blouse=U.mat_fabric(P("blouse"), pal["blouse"], "cotton"), button=U.mat_plastic(P("button"), pal["button"], 0.35),
                 legs=U.mat_fabric(P("pants"), pal["pants"], "cotton"), shoe=U.mat_plastic(P("shoe"), pal["shoe"], 0.35),
                 glasses=U.mat_plastic(P("glasses"), pal["glasses"], 0.25, spec=0.8), hair=U.mat_fabric(P("hair"), pal["hair"], "hair", rough=0.5, strength=0.25))
        M["sleeve"] = M["torso"]
    else:
        M.update(torso=U.mat_fabric(P("blazer"), pal["blazer"], "tweed", strength=0.5), shirt=U.mat_fabric(P("shirt"), pal["shirt"], "cotton"),
                 shirt_btn=U.mat_plastic(P("shirt_btn"), "#f7f2ea", 0.3), belt=U.mat_plastic(P("belt"), pal["belt"], 0.35),
                 buckle=U.mat_plastic(P("buckle"), pal["buckle"], 0.25, spec=0.9), bowtie=U.mat_fabric(P("bowtie"), pal["bowtie"], "cotton", rough=0.5),
                 legs=U.mat_fabric(P("pants"), pal["pants"], "cotton"), shoe=U.mat_plastic(P("shoe"), pal["shoe"], 0.22, coat=0.4),
                 hair=U.mat_fabric(P("hair"), pal["hair"], "hair", rough=0.45, strength=0.2))
        M["sleeve"] = M["torso"]
    return M


SPECIAL = {"CHAR_01": dict(hair=hair_curly_top, outfit=outfit_char01),
           "CHAR_02": dict(hair=hair_bob_bun, outfit=outfit_char02, _sleeve_frac=0.33, _sleeve_puff=1.08),
           "CHAR_03": dict(hair=hair_curls_cloud, outfit=outfit_char03, _sleeve_puff=1.08),
           "CHAR_04": dict(hair=hair_swept_back, outfit=outfit_char04)}


def build(cid, root):
    from . import face
    canon = CANON or load_canon(root)
    spec = dict(canon["characters"][cid]); k = canon["px_to_m"]
    sp = SPECIAL[cid]; spec.update({kk: v for kk, v in sp.items() if kk.startswith("_")})
    d = Dims(spec, k)
    coll = bpy.data.collections.new(cid); bpy.context.scene.collection.children.link(coll)
    M = materials(cid, spec["palette"])
    parts = body(cid, spec, d, M, coll)
    sp["outfit"](cid, d, M, parts, coll, spec["palette"])
    hs = canon.get("render_calibration", {}).get("hair_albedo_scale", {}).get(cid, 1.0)
    if hs != 1.0:
        for el in M["hair"].node_tree.nodes["Color Ramp"].color_ramp.elements:
            el.color = tuple(v * hs for v in el.color[:3]) + (1,)
    _part(parts, U.metaball_mesh(f"{cid}_hair", sp["hair"](d), resolution=0.01, mat=M["hair"], coll=coll), "head")
    if cid == "CHAR_04":
        _part(parts, U.metaball_mesh(f"{cid}_moustache", moustache(d), resolution=0.006, mat=M["hair"], coll=coll), "head")
    # face decals (2 planes on the flat front of the head)
    for layer in ("upper", "mouth"):
        mat = face.decal_material(cid, layer, root)
        pl = U.plane(f"{cid}_face_{layer}", d.head_w * 0.98, d.face_h, (0, -d.head_d / 2 - (0.0012 if layer == "upper" else 0.0016), d.chin + d.face_h / 2), mat=mat, coll=coll)
        _part(parts, pl, "head")
    # join into one rigid-skinned mesh
    body_ob = parts[0]
    ctx = {"active_object": body_ob, "selected_editable_objects": parts, "object": body_ob}
    with bpy.context.temp_override(**ctx):
        bpy.ops.object.join()
    body_ob.name = f"{cid}_body"; body_ob.data.name = f"{cid}_body"
    # armature
    arm = bpy.data.armatures.new(f"{cid}_rig"); rig = bpy.data.objects.new(f"{cid}_rig", arm); coll.objects.link(rig)
    bpy.context.view_layer.objects.active = rig
    bpy.ops.object.mode_set(mode='EDIT')
    def bone(name, head, tail, parent=None):
        b = arm.edit_bones.new(name); b.head = head; b.tail = tail
        if parent: b.parent = arm.edit_bones[parent]
        return b
    bone("root", (0, 0, 0), (0, 0.25, 0))
    bone("hips", (0, 0, d.torso_bot), (0, 0, d.torso_bot + 0.1), "root")
    bone("spine", (0, 0, d.torso_bot), (0, 0, d.torso_top), "hips")
    bone("head", (0, 0, d.torso_top), (0, 0, d.hair_top), "spine")
    for s, side in ((1, "L"), (-1, "R")):
        sh = (s * d.arm_x, 0, d.torso_top - d.arm_w * 0.45)
        bone(f"arm.{side}", sh, (s * d.arm_x, 0, d.hand_bot + d.hand_h), "spine")
        bone(f"hand.{side}", (s * d.arm_x, 0, d.hand_bot + d.hand_h), (s * d.arm_x, 0, d.hand_bot), f"arm.{side}")
        bone(f"leg.{side}", (s * d.leg_x, 0, d.torso_bot), (s * d.leg_x, 0, 0.02), "hips")
    bpy.ops.object.mode_set(mode='OBJECT')
    for pb in rig.pose.bones: pb.rotation_mode = 'ZYX' if pb.name.startswith(("arm.", "leg.", "hand.")) else 'XYZ'
    body_ob.parent = rig
    mod = body_ob.modifiers.new("rig", 'ARMATURE'); mod.object = rig
    # metadata for motions / QC
    rig["char_id"] = cid; rig["canon_version"] = canon["version"]
    for kk in ("hair_top", "head_top", "chin", "torso_top", "torso_bot", "hand_bot", "arm_len", "arm_x", "leg_x", "leg_d", "torso_d", "head_d", "head_w", "torso_w", "face_h", "arm_w", "leg_w"):
        rig["dim_" + kk] = float(getattr(d, kk))
    rig["dim_leg_len"] = float(d.torso_bot)
    face.install_controls(rig, body_ob, cid, root)
    return rig, body_ob, coll

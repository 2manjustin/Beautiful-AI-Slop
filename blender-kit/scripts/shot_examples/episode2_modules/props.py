"""props.py : shared props of Episode 2 V3. Import it after props_kit and with E2_v2 on the path (it needs props_ep2):   import props as P3
Everything comes from K.get(name, ...): origin bottom centre, z up, front -Y at rotation 0. Every function takes frame=None (set now) or a frame number (set a key).
PLACE["timer"], PLACE["timer_to_mom"], PLACE["sponge"] = (x, y, turn in degrees) on the hero table, the same in all shots. Table top z = 1.84.

red_timer     t = K.get("red_timer", id="timer0", loc=(x, y, z))     .66 wide, .93 high with knob (body .62), .46 deep, display on the front (-Y), leaning back a little, bottom flat
  timer_set(t, "10:00", frame)                                  display MM:SS (every time is possible)
  timer_dial(t, minutes, frame)                                 knob on top = Empty "timer0_dial", local Z, 10 minutes = -60 degrees (clockwise from above)
  timer_twist(t, f0, f1, "00:00", "10:00")                      hand twist: knob turns, display runs along
  timer_tick(t, f0, f1, "09:15", first=None)                    counts down one second every 24 frames, knob nudges with every tick. first = frame of the first tick
  timer_ring(t, f0, f1, amp=1)                                  shakes and hops (inner part only: the root stays free for your own movement)
  grips: bar on the knob (use="dial", rod), both sides of the body (rod)
wet_sponge    s = K.get("wet_sponge", loc=..., wet=True)        .62 x .42 x .27, yellow with a thin green scouring side below (reads as a sponge at once); wet=False = the clean one of s8. Grips as in the old "sponge"
  sponge_squash(s, hit, k=.5)                                   slap: flat at frame hit, springs back in 9 frames
  splash(at, hit, n=30, r=.3, seed=1, power=1)                  droplets fly from a point on the table and stay as beads; -> list of objects
  drip(s, f0, f1, every=9, floor=z)                             drops fall from the lower edge while it is carried (call it after the sponge has its keys)
  puddle(at, r, f0)                                             flat wet patch that spreads from frame f0
essay_screen  l = K.get("essay_screen", id="essay_laptop0", s=.88)   the laptop of all booth shots. Keep this id: the look finds the lid by it (stickers)
  screen_set(l, 642..650, frame)                                650 = "650/650 WORDS" + SAVED
  screen_play(l, [(1, 642), (20, 644)], N)                      words appear at these frames; the cursor blinks in between and is steady after typing
  install()   call once BEFORE the staging: every K.get("essay_laptop") of ep2.py then builds this laptop (page 0 = 642, page 1 = 650), nothing else to change
  lid(l, 0..1, frame)                                           0 = open (108 degrees), 1 = closed;  lid_close(l, f0, f1)
"""
import math, os, random
import bpy
from mathutils import Vector, Matrix
import props_kit as K, figure_sculpt as FS, brick_engine as E, props_ep2 as K2
from props_kit import prop, grip, lathe, slab, pic, font, sheet, wrap
from brick_engine import empty, _link
from figure_sculpt import pmat, block, _finish
rad = math.radians; H = os.path.dirname(os.path.abspath(__file__)).replace("\\", "/"); FPS = 24
TIMER_LEO = -70      # s3 to s5c: turned to Leo's side (picture left), 48 degrees off the camera in s4c, display readable; in s6 he turns it to timer_to_mom (coordinator's decision, value from the s4c still)
TIMER_MOM = 8        # from s6 on: turned towards Mom (picture right), display almost square to the camera
PLACE = dict(timer=(.86, .40, TIMER_LEO), timer_to_mom=(.86, .40, TIMER_MOM), sponge=(.85, -.30, 50))      # PROVEN in s3 and s6 (18:20): sitting Leo reaches the knob with no miss; right beside the laptop, sponge in front


def fcurves(idb):
    ad = idb.animation_data; a = ad and ad.action
    if not a: return []
    if hasattr(a, "fcurves"): return list(a.fcurves)
    return [c for ly in a.layers for st in ly.strips for bag in st.channelbags for c in bag.fcurves]
def _interp(o, path, kind):
    for c in fcurves(o):
        if c.data_path == path:
            for q in c.keyframe_points: q.interpolation = kind
def _part(g, tag): return next(o for o in g.children_recursive if o.get("part") == tag)
def _show(o, on, frame=None):
    o.hide_render = not on
    if frame is None: o.hide_viewport = not on
    else: o.hide_viewport = False; o.keyframe_insert("hide_render", frame=frame); _interp(o, "hide_render", "CONSTANT")
def lit(name, col, k):
    if name in FS._M: return FS._M[name]
    m = pmat(name, col, .35, .1); b = m.node_tree.nodes["Principled BSDF"]; b.inputs["Emission Color"].default_value = (*E.hexc(col)[:3], 1); b.inputs["Emission Strength"].default_value = k; m.cycles.emission_sampling = "NONE"; return m


# ------------------------------------------------------------------ timer
SEG = dict(zip("0123456789", ("abcdef", "bc", "abged", "abgcd", "fgbc", "afgcd", "afgedc", "abc", "abcdefg", "abcdfg")))
@prop
def red_timer(g, n, col="#D3211B", t="10:00", **k):
    """red plastic kitchen timer: chunky block, big lit display, thick white twist knob with a bar on top"""
    red = pmat("v3_red" + col, col, .26, .45, spec=.5); dark = pmat("v3_red2", "#7F100D", .4, .2); wh = pmat("v3_white", "#F6EFE2", .30, .35); ink = pmat("v3_ink", "#15110F", .45, .1); W, Hh, D = .66, .58, .42
    sh = empty(f"{n}_shake", (0, 0, 0), g); sh["part"] = "shake"; b = empty(f"{n}_lean", (0, .01, .04), sh); b.rotation_euler = (rad(-9), 0, 0)
    block(f"{n}_foot", (W * .94, D * 1.06, .075), (0, .02, .0375), dark, sh, .025, 4); block(f"{n}_body", (W, D, Hh), (0, 0, Hh / 2), red, b, .080, 6)
    fy = -D / 2; cz = Hh * .52; block(f"{n}_frame", (W * .925, .04, .43), (0, fy - .004, cz), ink, b, .018, 4); block(f"{n}_glass", (W * .87, .03, .375), (0, fy - .014, cz), lit("v3_display", "#FFF3CF", .95), b, .012, 3)
    y = fy - .031; w, h, th = .084, .262, .034      # digits: seven bars each, dark on the lit display
    BAR = dict(a=(0, h / 2, 1), g=(0, 0, 1), d=(0, -h / 2, 1), f=(-w / 2, h / 4, 0), b=(w / 2, h / 4, 0), e=(-w / 2, -h / 4, 0), c=(w / 2, -h / 4, 0))
    for i, x in enumerate((-.218, -.090, .090, .218)):
        for s, (u, v, flat) in BAR.items():
            L = (w if flat else h / 2) / 2 - .004; q = th / 2; P = [(-L - q * .55, 0), (-L + q * .45, q), (L - q * .45, q), (L + q * .55, 0), (L - q * .45, -q), (-L + q * .45, -q)]; P = P if flat else [(-b_, a_) for a_, b_ in P]
            me = bpy.data.meshes.new(f"{n}_d{i}{s}"); me.from_pydata([(x + u + a_, y, cz + v + b_) for a_, b_ in P], [], [tuple(range(6))]); me.update(); o = _finish(f"{n}_d{i}{s}", me, ink, b); o["seg"] = f"{i}{s}"; o.visible_shadow = False
    for v in (-.060, .060): E.cyl(f"{n}_col", .0175, .003, (0, y, cz + v), ink, b, rot=(rad(90), 0, 0), seg=20)
    # knob on top: thick ribbed disc, a red pointer, and a bar the hand closes round, well above the body
    d = empty(f"{n}_dial", (0, 0, Hh), b); d["part"] = "dial"; E.cyl(f"{n}_kb", .215, .03, (0, 0, .012), dark, d, seg=64, bevel=.008); E.cyl(f"{n}_kn", .185, .10, (0, 0, .072), wh, d, seg=64, bevel=.018)
    for i in range(20): a = 2 * math.pi * i / 20; block(f"{n}_rb{i}", (.024, .024, .078), (.185 * math.sin(a), .185 * math.cos(a), .070), wh, d, .010, 3, rot=(0, 0, -a))
    block(f"{n}_neck", (.26, .070, .10), (0, 0, .150), wh, d, .02, 4); block(f"{n}_bar", (.40, .115, .115), (0, 0, .235), wh, d, .045, 5); block(f"{n}_pt", (.034, .120, .02), (0, -.118, .124), pmat("v3_red" + col, col, .26, .45), d, .008, 3)
    e = grip(g, (0, 0, .235), (1, 0, 0), (0, 0, -1)); e["use"] = "dial"; e.parent = d; e.matrix_parent_inverse = Matrix()
    for sx in (-1, 1): grip(g, (sx * (W / 2 - .05), 0, .34), (0, 0, 1), (-sx, 0, 0))
    timer_set(g, t); timer_dial(g, int(t[:2]) + int(t[3:]) / 60)


def _sec(t): return int(t[:-3]) * 60 + int(t[-2:])
def _mmss(s): s = max(0, int(s)); return f"{s // 60:02d}:{s % 60:02d}"
def timer_set(g, t, frame=None):
    q = t.replace(":", "")
    for o in g.children_recursive:
        if "seg" in o: _show(o, o["seg"][1] in SEG[q[int(o["seg"][0])]], frame)
    g["time"] = t
def timer_dial(g, minutes, frame=None):
    d = _part(g, "dial"); d.rotation_euler = (0, 0, rad(-minutes * 6))
    if frame is not None: d.keyframe_insert("rotation_euler", frame=frame)
def timer_twist(g, f0, f1, a="00:00", b="10:00"):
    A, B = _sec(a), _sec(b); last = None
    for f in range(f0, f1 + 1):
        u = (f - f0) / max(1, f1 - f0); e = u * u * (3 - 2 * u); s = A + (B - A) * e; timer_dial(g, s / 60, f); t = _mmss(s if f in (f0, f1) else round(s / 5) * 5)
        if t != last: timer_set(g, t, f); last = t
def timer_tick(g, f0, f1, start, first=None):
    s = _sec(start); timer_set(g, _mmss(s), f0); timer_dial(g, s / 60, f0); f = first if first is not None else f0 + FPS
    while f <= f1 and s > 0:
        timer_dial(g, s / 60, f - 1); s -= 1; timer_set(g, _mmss(s), f); timer_dial(g, s / 60 - .45, f + 1); timer_dial(g, s / 60, f + 4); f += FPS
def timer_ring(g, f0, f1, amp=1.):
    o = _part(g, "shake")
    for f in range(f0 - 1, f1 + 2):
        on = f0 <= f <= f1; k = amp * (min(1, (f - f0 + 1) / 2) * min(1, (f1 - f + 1) / 5) if on else 0); o.rotation_euler = (rad(2.2) * k * math.sin(f * 2.9), rad(6.5) * k * (1 if f % 2 else -1), rad(5) * k * math.sin(f * 2.2)); o.location = (.016 * k * (1 if f % 2 else -1), 0, k * (.035 + .05 * abs(math.sin(f * 1.25)))); o.keyframe_insert("rotation_euler", frame=f); o.keyframe_insert("location", frame=f)


# ------------------------------------------------------------------ sponge and water
def water():
    """real clear drops: they bend what is behind them and carry a sharp little light"""
    if "v3_drop" in FS._M: return FS._M["v3_drop"]
    m = pmat("v3_drop", "#F4FBFF", .015, 0, spec=.5); b = m.node_tree.nodes["Principled BSDF"]; b.inputs["Base Color"].default_value = (.95, .985, 1, 1); b.inputs["Transmission Weight"].default_value = 1.; b.inputs["IOR"].default_value = 1.33; return m
def _bead(name, r, parent=None, flat=1., seg=20):
    return lathe(name, [(0, -r * flat)] + [(r * math.cos(a), r * flat * math.sin(a)) for a in (rad(q) for q in range(-75, 90, 15))] + [(0, r * flat)], water(), parent, n=seg)
@prop
def wet_sponge(g, n, w=.62, d=.42, h=.27, wet=True, seed=4, **k):
    """thick yellow sponge; wet = darker shine and beads on it"""
    b = empty(f"{n}_squash", (0, 0, 0), g); b["part"] = "squash"; m = K2._pores("#FFCB1F"); y = block(f"{n}_y", (w, d, h * .80), (0, 0, h * .60), m, b, .055, 6); pad = pmat("v3_scour", "#1F7A3A", .8, 0, bump=.6) if "bump" in pmat.__code__.co_varnames else pmat("v3_scour", "#1F7A3A", .8, 0); block(f"{n}_pad", (w * .99, d * .99, h * .26), (0, 0, h * .13), pad, b, .03, 4)
    if wet:
        m = m.copy(); m.name = "v3_wet_pores"; q = m.node_tree.nodes["Principled BSDF"]; q.inputs["Roughness"].default_value = .38; q.inputs["Coat Weight"].default_value = .30; q.inputs["Coat Roughness"].default_value = .50; y.data.materials[0] = m; R = random.Random(seed)
        for i in range(26):
            s = R.choice("tttfflr"); r = R.uniform(.010, .026); p = {"t": (R.uniform(-.42, .42) * w, R.uniform(-.40, .40) * d, h), "f": (R.uniform(-.42, .42) * w, -d / 2, R.uniform(.15, .85) * h), "l": (-w / 2, R.uniform(-.4, .4) * d, R.uniform(.15, .85) * h), "r": (w / 2, R.uniform(-.4, .4) * d, R.uniform(.15, .85) * h)}[s]; o = _bead(f"{n}_bd{i}", r, b, .75); o.location = p; o.scale = (1, 1, 1 if s == "t" else 1.5)
    for s in (-1, 1): grip(g, (0, s * (d / 2 - .05), h / 2), (1, 0, 0), (0, -s, 0)); grip(g, (s * (w / 2 - .05), 0, h / 2), (0, 1, 0), (-s, 0, 0))
    e = grip(g, (0, 0, h), (1, 0, 0), (0, 0, -1), "palm"); e["use"] = "scrub"; g["h"] = h; g["w"] = w; g["d"] = d


def sponge_squash(g, hit, k=.5):
    b = _part(g, "squash")
    for f, z in ((hit - 1, 1.10), (hit, k), (hit + 1, k * .94), (hit + 3, 1.13), (hit + 5, .92), (hit + 7, 1.04), (hit + 9, 1.)): x = z ** -.5; b.scale = (x, x, z); b.keyframe_insert("scale", frame=f)
def _fall(o, p, v, hit, floor, r, grav=11., last=60):
    """ballistic flight in scene units per second, stretched along the way; a bead on the table afterwards"""
    o.rotation_mode = "QUATERNION"; _show(o, False, hit - 1); _show(o, True, hit)
    for f in range(hit, hit + last):
        t = (f - hit) / FPS; q = p + v * t + Vector((0, 0, -.5 * grav * t * t)); u = v + Vector((0, 0, -grav * t)); down = q.z <= floor + r * .3 and u.z < 0
        if down: q.z = floor + r * .12; o.rotation_quaternion = (1, 0, 0, 0); o.scale = (1.5, 1.5, .42)
        else: s = min(2.1, 1 + u.length * .13); o.rotation_quaternion = u.to_track_quat("Z", "Y"); o.scale = (s ** -.5, s ** -.5, s)
        o.location = q; [o.keyframe_insert(c, frame=f) for c in ("location", "rotation_quaternion", "scale")]
        if down: return f
    _show(o, False, hit + last); return hit + last
def splash(at, hit, n=30, r=.3, seed=1, power=1., size=1., keep=None):
    """keep(x, y) -> floor height there (None = table height of `at`)"""
    R = random.Random(seed); at = Vector(at); out = []
    for i in range(n):
        a = 2 * math.pi * (i + R.uniform(-.4, .4)) / n; up = R.uniform(1.3, 3.6) * power; sp = R.uniform(.9, 2.5) * power; z = R.uniform(.013, .044) * size * (1.35 if i % 7 == 0 else 1); o = _bead(f"drop{seed}_{i}", z); p = at + Vector((r * math.cos(a), r * .7 * math.sin(a), .05)); v = Vector((sp * math.cos(a), sp * math.sin(a), up)); T = 2 * v.z / 11.; e = p + v * T; _fall(o, p, v, hit + (i % 3 == 0), keep(e.x, e.y) if keep else at.z, z); out.append(o)
    return out
def drip(g, f0, f1, every=9, floor=0., seed=2):
    R = random.Random(seed); out = []; sc = bpy.context.scene; f = f0
    while f <= f1: sc.frame_set(f); p = g.matrix_world @ Vector((R.uniform(-.4, .4) * g["w"], -g["d"] * .3, 0)); z = R.uniform(.018, .03); o = _bead(f"{g.name}_fall{len(out)}", z); _fall(o, p, Vector((0, 0, -.2)), f, floor, z); out.append(o); f += every + R.randint(-2, 3)
    return out
def puddle(at, r=.5, f0=None, seed=3):
    """thin wet patch with an uneven edge"""
    R = random.Random(seed); ph = [R.uniform(0, 6.28) for _ in range(4)]; n = 96; e = lambda a: r * (1 + .10 * math.sin(2 * a + ph[0]) + .07 * math.sin(3 * a + ph[1]) + .05 * math.sin(5 * a + ph[2]) + .03 * math.sin(9 * a + ph[3])); A = [2 * math.pi * i / n for i in range(n)]
    vs = [(0, 0, .016)] + [(e(a) * q * math.cos(a), e(a) * q * .72 * math.sin(a), z) for q, z in ((.90, .016), (.95, .0135), (.985, .008), (1, .0008)) for a in A]; fs = [(0, 1 + i, 1 + (i + 1) % n) for i in range(n)] + [(1 + j * n + i, 1 + (j + 1) * n + i, 1 + (j + 1) * n + (i + 1) % n, 1 + j * n + (i + 1) % n) for j in range(3) for i in range(n)]
    me = bpy.data.meshes.new("puddle"); me.from_pydata(vs, [], fs); me.update(); [setattr(p, "use_smooth", True) for p in me.polygons]; o = _finish("puddle", me, K2._wet("v3_puddle", (.34, .20, .11), .20), None); o.location = Vector(at) + Vector((0, 0, .001))
    if f0 is not None:
        _show(o, False, f0 - 1); _show(o, True, f0)
        for f, s in ((f0, .35), (f0 + 3, .85), (f0 + 10, 1.)): o.scale = (s, s, 1); o.keyframe_insert("scale", frame=f)
    return o


# ------------------------------------------------------------------ laptop with the essay
TEXT = "Booth Four is where I learned to read, to count change, and to say sorry in two languages. Every night we close at ten. That is when my homework begins. I don't want to leave Booth Four behind. I want"
END = "to bring it with me, all of it.".split()      # 8 words: 642 + 8 = 650
def essay_pic(c):
    """screen picture at c words -> (file, cursor (u, v, height))"""
    from PIL import Image, ImageDraw
    fn = f"{H}/tex/essay_{c}.png"; S = 2; W, Hh = 1550 * S, 910 * S; im = Image.new("RGB", (W, Hh), (252, 251, 247)); d = ImageDraw.Draw(im); done = c >= 650; band = 395 * S; d.rectangle((0, 0, W, band), fill=(20, 120, 62) if done else (14, 38, 92)); m = 62 * S
    a, b, w_ = font("arialbd.ttf", 104 * S), font("ariblk.ttf", 168 * S), font("ariblk.ttf", 116 * S); d.text((m, 34 * S), "YALE ESSAY:", font=a, fill=(255, 255, 255)); num = f"{c}/650"; base = (142 + 185) * S; d.text((m, base), num, font=b, fill=(255, 214, 64) if not done else (255, 255, 255), anchor="ls"); d.text((m + d.textlength(num, font=b) + 44 * S, base), "WORDS", font=w_, fill=(255, 255, 255), anchor="ls")
    if done: f = font("ariblk.ttf", 92 * S); tw = d.textlength("SAVED", font=f); d.rounded_rectangle((W - m - tw - 60 * S, 30 * S, W - m, 156 * S), 26 * S, fill=(255, 255, 255)); d.text((W - m - tw / 2 - 30 * S, 93 * S), "SAVED", font=f, fill=(20, 120, 62), anchor="mm")
    d.rectangle((0, band, W, band + 10 * S), fill=(255, 214, 64) if not done else (160, 230, 180)); f = font("georgia.ttf", 76 * S); L = wrap(d, TEXT + "".join(" " + w for w in END[:c - 642]), f, W - 2 * m); L = L[-5:]; lh = 93 * S; y = band + 34 * S
    [d.text((m, y + i * lh), q, font=f, fill=(26, 26, 34)) for i, q in enumerate(L)]; cx, cy = m + d.textlength(L[-1], font=f) + 12 * S, y + (len(L) - 1) * lh; os.makedirs(H + "/tex", exist_ok=True); im.save(fn); return fn, (cx / W, 1 - (cy + 48 * S) / Hh, 88 * S / Hh)
@prop
def essay_screen(g, n, glow_=.92, light=0, first=642, **k):
    sw, sh = 1.55, .91; P = {c: essay_pic(c) for c in range(642, 651)}; K.REG["laptop"](g, n, picture=P[642][0], glow=glow_, light=light); s0 = next(o for o in g.children_recursive if o.name.startswith(f"{n}_screen")); cur = lit("v3_cursor", "#1650D8", .5)
    for c, (fn, (u, v, h)) in P.items():
        o = s0
        if c > 642: o = s0.copy(); o.data = s0.data.copy(); o.name = f"{n}_screen_w{c}"; _link(o, s0.parent); o.data.materials.clear(); o.data.materials.append(pic(fn, glow_))
        o["words"] = c; q = block(f"{n}_cursor{c}", (.017, .003, h * sh), ((u - .5) * sw + .006, -.0172, .115 + v * sh), cur, s0.parent, 0); q["cursor"] = c
    screen_set(g, first)
def screen_set(g, c, frame=None, cursor=True):
    for o in g.children_recursive:
        if "words" in o: _show(o, o["words"] == c, frame)
        elif "cursor" in o: _show(o, cursor and o["cursor"] == c, frame)
def screen_play(g, steps, N, beat=11, hold=9):
    steps = sorted(steps); last = None
    for f in range(1, N + 1):
        i = max([j for j, q in enumerate(steps) if q[0] <= f], default=0); f0, c = steps[i]; age = f - f0; on = (age < hold and i > 0) or ((age - (hold if i else 0)) // beat) % 2 == (1 if i else 0)
        if (c, on) != last: screen_set(g, c, f, on); last = (c, on)
def lid(g, k, frame=None, open=108):
    l = next(o for o in g.children_recursive if o.name.endswith("_lid")); l.rotation_euler.x = rad((90 - open) + open * k)
    if frame is not None: l.keyframe_insert("rotation_euler", frame=frame)
def lid_close(g, f0, f1): [lid(g, u * u * (3 - 2 * u), f0 + round((f1 - f0) * u)) for u in (0, .25, .5, .75, 1)]
def install():
    """ep2.py's own staging gets the new laptop, without editing ep2.py"""
    K.REG["essay_laptop"] = lambda g, n, pages=None, **k: essay_screen(g, n, **k); K2.page_set = lambda g, i, *a: screen_set(g, 642 if i == 0 else 650)
def put(name, where=None, z=1.84, **k):
    """put("red_timer", id="timer0"), put("wet_sponge"): on its fixed place on the hero table"""
    x, y, t = PLACE[where or {"red_timer": "timer", "wet_sponge": "sponge"}[name]]; return K.get(name, loc=(x, y, z + .003), rot=t, **k)

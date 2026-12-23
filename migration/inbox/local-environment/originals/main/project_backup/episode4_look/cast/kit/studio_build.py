"""studio_build.py - builds ONE planned shot into a self-contained .blend (called by studio.py in its own process), and tells what the kit offers."""
import contextlib, importlib, importlib.util, inspect, json, math, os, sys, time
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H); sys.path.insert(0, os.path.join(H, "skill", "scripts"))
KIT = ("set_kit", "places_kit", "cast_kit", "act_kit", "props_kit", "move_kit", "cam_kit")


def kits():
    """real kit modules where their file exists, stand-ins otherwise"""
    if importlib.util.find_spec("facepaint") and not _PAINT:
        with contextlib.suppress(Exception): import facepaint; _PAINT.append(facepaint.paint)
    out = {}; stub = None; off = os.environ.get("STUDIO_STUB", "").split(",")
    for k in KIT:
        if importlib.util.find_spec(k) and k not in off and "all" not in off: out[k] = importlib.import_module(k)
        else:
            import studio_stub as stub; out[k] = getattr(stub, k)
    join_faces(); lk = os.path.join(H, "cast_lock.json")      # characters the user approved: their description stays as approved, whatever the cast module says later
    if hasattr(out.get("cast_kit"), "PRESETS") and os.path.exists(lk):
        tup = lambda v: tuple(map(tup, v)) if isinstance(v, list) else v
        for n, d in json.load(open(lk, encoding="utf-8")).items():
            d = {k: tup(v) for k, v in d.items()}
            if out["cast_kit"].PRESETS.get(n) != d: print(f"STUDIO note: {n} was changed in the cast module, the approved version is used"); out["cast_kit"].PRESETS[n] = d
    pin_approved(out.get("cast_kit"))
    return type("Kits", (), out)


def approved_painter():
    """cast_faces with the texb and facepaint of the day the customers were approved (*_approved.py), beside the newest ones of the original five"""
    if "cast_faces_approved" not in sys.modules:
        keep = {n: sys.modules.get(n) for n in ("texb", "facepaint")}
        try:
            for n in ("texb", "facepaint", "cast_faces"):
                m = importlib.import_module(n + "_approved")
                if n != "cast_faces": sys.modules[n] = m
        finally: [sys.modules.__setitem__(n, m) if m else sys.modules.pop(n, None) for n, m in keep.items()]
    return sys.modules["cast_faces_approved"]


def pin_approved(CK):
    """the approved customers keep the hands and the ink colour they were approved with (skill/scripts/figure_e_approved.py); the original five use the newest figure file"""
    if not hasattr(CK, "Custom") or getattr(CK, "_pinned", 0) or not importlib.util.find_spec("figure_e_approved"): return
    import figure_e as new, figure_e_approved as old
    class Pin:
        mitt = staticmethod(old.mitt)
        def __getattr__(self, k): return getattr(new, k)
    CK.FE = Pin(); CK._pinned = 1


def join_faces():
    """cast_kit and move_kit both bring a face painter: new characters are painted by the cast's, the original five by the motion's (it blends expressions)"""
    FP, CF = sys.modules.get("facepaint"), sys.modules.get("cast_faces")
    if not FP or not CF or getattr(FP, "_joined", 0) or not _PAINT: return
    theirs, ours = CF.paint, _PAINT[0]; FP._joined = 1
    def paint(cid, base="smile", lid=0., gaze=(0, 0), mo=None, browup=0., mix=(("smile", 1.),), happy=0.):
        e = max(mix, key=lambda q: q[1])[0]; m = dict(focus="focused", tired="exhausted", shout="shouting").get(e, e); acting = m in getattr(CF, "MOODS", ())
        if cid == "GRANDPA" and happy == 1: lid, happy = max(lid, .55), 0.      # on the way to shut
        if e == "sipping_shut" or happy == 2: import texb; return texb.face(cid, "blink")      # the calm shut eyes of the approved still
        if cid not in CF.REG and not acting: return ours(cid, base, lid, gaze, mo, browup, tuple((plain.get(a, a), b) for a, b in mix), happy)
        rest = getattr(sys.modules.get("move_kit"), "EX", {}).get(e, (0,))[0]
        if acting and mo is not None and mo[0] <= rest + .04: mo = None      # not speaking: the acting face has a mouth of its own
        go = theirs
        if cid in CF.REG:      # an approved customer: painted by the painter it was approved with
            A = approved_painter(); go = A.paint; A.REG[cid] = CF.REG[cid]; A.TB.FACE[cid] = sys.modules["texb"].FACE[cid]
        mo = tuple(mo)[:3] if mo is not None else None
        try: return go(cid, m, lid, gaze, mo, browup)
        except (KeyError, ValueError): return go(cid, base, lid, gaze, mo, browup)
    plain = {"manic": "shock", "manic_closed": "shock", "deadpan": "flat", "focused": "flat", "exhausted": "flat", "frantic": "worried", "proud": "smile", "shouting": "angry", "huge_grin": "grin", "sipping": "flat", "sipping_closed": "flat", "sipping_shut": "blink"}
    FP.paint = CF.paint = paint; mk = sys.modules.get("move_kit")
    if mk is not None and hasattr(mk, "_paint"): mk._paint = lambda cid, base, lid, gaze, mo, up, mix, happy: paint(cid, base, 1. if max(mix, key=lambda q: q[1])[0] == "sipping_shut" else lid, gaze, mo, up, mix, happy)      # newer move_kits ask the plain painter directly and would lose the acting faces
    if hasattr(CF, "MOODS"): CF.MOODS.setdefault("sipping_shut", {**CF.MOODS["sipping_closed"], "eye": None, "lid": 1.})      # eyes shut while drinking, as in the approved still of clip 8
    if mk is not None: [mk.BROW.__setitem__(m, m) for m in getattr(CF, "MOODS", {})]
    if mk is not None: mk.EX["sipping_shut"] = (0., .6, .7, 0., 0., 0., 2.)      # figures with modelled brows lose the name of the expression in move_kit: the last value, 2, says it
    if mk is not None:      # acting faces: the painter raises the brows itself, and between words the mouth is the face's own
        for m in getattr(CF, "MOODS", {}):
            if m in mk.EX: x = list(mk.EX[m]); x[5] = 0.; x[0] = x[0] if isinstance(CF.MOODS[m]["mouth"], tuple) else 0.; mk.EX[m] = tuple(x)
    for m, d in getattr(CF, "MOODS", {}).items() if mk is not None else ():      # the cast's acting faces become expressions a figure can move into; brows and mouth as on their basic face
        if m not in mk.EX: b = d["base"] if d["base"] in mk.EX else "flat"; mk.EX[m] = (0., *mk.EX[b][1:]) if "closed" in m or not isinstance(d["mouth"], tuple) else mk.EX[b]
_PAINT = []


def call(fn, *a, **k):
    """pass only the options a function knows, so kit parts may grow without breaking the studio"""
    try: p = inspect.signature(fn).parameters
    except (TypeError, ValueError): return fn(*a)
    return fn(*a, **(k if any(q.kind == q.VAR_KEYWORD for q in p.values()) else {x: v for x, v in k.items() if x in p}))


def names(o, *attrs):
    for a in attrs:
        v = getattr(o, a, None)
        if callable(v) and not isinstance(v, type): v = v()
        if v: return list(v)
    return []


PREFER = "hero_left hero_right hero_back hero_back_left hero_back_right hero_stand_left hero_stand_right hero_stand".split()


def reset(size=(1920, 1080), fps=24):
    import brick_engine as E, figure_sculpt as FS, bpy
    cam, tgt = E.reset_scene(tuple(size), fps=fps, engine="CYCLES", samples=16); FS.reset(); tgt.name = "studio_target"; sc = bpy.context.scene; sc.view_settings.view_transform = "Khronos PBR Neutral"; sc.view_settings.exposure = 0; cy = sc.cycles
    cy.max_bounces = 5; cy.diffuse_bounces = 3; cy.glossy_bounces = 2; cy.transparent_max_bounces = 6; cy.use_adaptive_sampling = True; cy.adaptive_threshold = .04; cy.denoiser = "OPENIMAGEDENOISE"; cy.use_denoising = True; cy.sample_clamp_indirect = 4
    if importlib.util.find_spec("cam_kit") and "cam_kit" not in os.environ.get("STUDIO_STUB", ""):      # its camera is keyed directly
        for c in list(cam.constraints): cam.constraints.remove(c)
        cam.data.dof.focus_object = None
    return sc


ORIG = ("TEEN", "MOM", "GRANDMA", "GRANDPA", "GIRL")
def cast_names(K): return names(K.cast_kit, "names", "NAMES", "CAST", "IDS") or [*ORIG, "ROBOT", *(k.upper() for k in K.cast_kit.PRESETS)]
def rooms(K):
    """every place that exists: name -> function(mood, focus, **options)"""
    R = {}
    for k in ("set_kit", "places_kit"):
        m = getattr(K, k)
        for n in dir(m):
            fn = getattr(m, n)
            if n.startswith("_") or not inspect.isfunction(fn) or getattr(fn, "__module__", k) not in (k, "studio_stub"): continue
            try: first = next(iter(inspect.signature(fn).parameters), None)
            except ValueError: continue
            if first == "mood" and "focus" in inspect.signature(fn).parameters: R.setdefault(n, (fn, m))
    if "plain" not in R: import studio_stub as ST; R["plain"] = (ST.places_kit.plain, ST.places_kit)      # stand-in for places nobody has made yet
    return R


def things_of(S):
    """movable or readable parts of a room that a story may name -> object"""
    T = {}
    for i, q in enumerate(S.get("queue", []), 1): T[f"marker_{i}"] = q["root"]
    for d in ("signs", "screens"):
        for n, v in (S.get(d) or {}).items() if isinstance(S.get(d), dict) else (): T.setdefault(n, v["obj"] if isinstance(v, dict) and "obj" in v else v)
    for d in ("doors", "lids"): T.update(S.get(d) or {})
    T.update(S.get("things") or {}); return {k: getattr(v, "root", v) for k, v in T.items() if v is not None and hasattr(getattr(v, "root", v), "matrix_world")}


def info(out):
    """what the installed kit offers -> kit_info.json, so stories can be checked without opening Blender"""
    K = kits(); R = {}; D = {}
    for n, (fn, m) in rooms(K).items():
        reset(); S = fn("evening"); M = S["marks"]; seated = [q for q in M if M[q].get("seated")]
        R["_plain" if n == "plain" else n] = dict(marks=[*M, *S.get("spots", {})], default_marks=[q for q in PREFER if q in M] + [q for q in M if q not in PREFER and q in seated and not q.endswith("_in")] if n == "restaurant" else [q for q in M if not q.startswith(("door", "aisle"))], tables=list(S["tables"]) if isinstance(S.get("tables"), dict) else [], things=list(things_of(S)), options=[p for p in inspect.signature(fn).parameters if p not in ("mood", "focus")])
    import studio_stub as ST; lib = names(K.props_kit, "names", "NAMES"); D.update(faces=list(getattr(K.move_kit, "EX", {})), rooms=R, poses=names(K.act_kit, "poses", "POSES"), gestures=names(K.move_kit, "GEST") + list(REACT) + ["face", "look", "sit_down", "stand_up", "stick", "sip", "scribble", "tap", "lunge", "wind_up", "recoil", "relax", "freeze"], moves=["push", "pull", "zoom", "pan", "drift", "whip_in", "whip_out", "whip_through"], props=lib + [n for n in ST.extra_props.NAMES if n not in lib], standin_props=[n for n in ST.extra_props.NAMES if n not in lib], cast=cast_names(K), moods=names(K.cam_kit, "MOODS") or ["evening", "day", "night"], real=[k for k in KIT if "studio_stub" not in getattr(getattr(K, k), "__module__", "")])
    json.dump(D, open(out, "w"), indent=1); print("STUDIO kit:", ", ".join(D["real"]) or "stand-ins only", "| places:", ", ".join(k for k in R if k[0] != "_"))


REACT = ("nod", "shake", "laugh", "gasp", "sigh", "flinch")
def face(mv, e):
    """story expression -> the nearest one the moving faces know"""
    X = getattr(mv, "EX", None); e2 = {"grin_closed": "laugh", "half": "tired", "flat": "flat", "blink": "squint"}.get(e, e); return e if X is None or e in X else e2 if e2 in X else "smile"


def table_spots(S, key, n, near=None):
    """where props go when the story does not say: spread along the near half of the table"""
    from mathutils import Matrix, Vector
    T = S["tables"]
    if not T: return [Vector((near.x + .8 * (i - (n - 1) / 2), near.y - 1.2, 0)) if near else Vector() for i in range(n)]
    t = T.get(key) or min(T.values(), key=lambda t: (Vector(t["pos"][:2]) - near).length if near else 0); p = Vector(t["pos"])
    if t.get("laid") is not None and n: [setattr(o, "hide_render", True) for o in [t["laid"], *t["laid"].children_recursive]]      # the story's own things replace the standard table setting
    w, d = t.get("size", (3, 2))[:2]; R_ = Matrix.Rotation(math.radians(t.get("rot", 0)), 3, "Z")
    return [p + R_ @ Vector((w * (.56 * ((i + .5) / n) - .28), -d * .08 + d * .14 * (i % 2), 0)) for i in range(n)]


def kids(o): return [o, *o.children_recursive]
def key_hide(o, fr, off):
    for q in kids(o):
        if q.type != "EMPTY": q.hide_render = off; q.keyframe_insert("hide_render", frame=fr)


def _knees_down(f, up):
    """on a bench at a table the shins hang down, so no lap shows above or below the table"""
    with contextlib.suppress(Exception): f.sit(84, 4, knee=True); up()
    for q in f.legs.values(): [setattr(o, "visible_camera", False) for o in kids(q)]      # behind a table only the soles would show


def placed_view(C, sh, subj, kind, N):
    """a camera the story places by hand: "view": {"eye": [x, y, z], "at": [x, y, z], "lens": 46}; moves work as with the automatic camera"""
    import bpy; from mathutils import Vector
    w = sh["view"]; e, a = Vector(w["eye"]), Vector(w["at"]); d = a - e; sc = bpy.context.scene; r = sc.render; asp = r.resolution_x / r.resolution_y; v = C.View(e, math.atan2(-d.x, d.y), w.get("lens", 46), math.atan2(d.z, math.hypot(d.x, d.y)), aspect=asp); v.axes()
    MS = C.samples(subj, (1, N)); figs = [i for i, m in enumerate(MS[0]) if m["kind"] == "fig"]; mi = [i for i in figs if not w.get("focus") or getattr(subj[i], "name", "") == w["focus"]] or figs or [0]
    c = bpy.data.objects.new("cam_placed", bpy.data.cameras.new("cam_placed")); sc.collection.objects.link(c); sc.camera = c; dep = [(M[i]["c"] - v.loc).dot(v.f) - (M[i]["sub"].hd / 2 * .8 if M[i]["kind"] == "fig" else 0) for M in MS for i in mi]; foc = 2 * min(dep) * max(dep) / (min(dep) + max(dep)); own = w.get("_focus"); dep = [(Vector(own) - v.loc).dot(v.f)] if own else dep; foc = dep[0] if own else foc
    c.data.dof.use_dof = True; c.data.dof.focus_distance = foc; c.data.dof.aperture_fstop = max(w.get("fstop", .75), C.fstop(v.lens, foc, .02, min(dep), max(dep))); C._apply(c, v); end = v; parts = [q for q in str(sh.get("move") or "none").replace(" ", "").split("+") if q != "none"]; slow = [q for q in parts if not q.startswith("whip")]; wh = [q for q in parts if q.startswith("whip")]
    if slow: end = C._move(c, v, slow[0], w.get("amount"), (1, N), MS, mi, foc, kind, asp, None, True)
    if wh: C._whip(c, v, end, wh[0], (1, N), w.get("whip", 1))
    return C.Shot(c, v, end, (1, N), subj, dict(clear=set(), cost=0, turn={}, blocked={}, cut=[]), kind, foc, mi)


# The approved light (H1/hero2.py, equal to the user's floor pictures). People are lit by key, fill and rim only; a mood changes background level and warmth, never burns a face, a hand or a table.
APPROVED = {"evening": (500, 640, 280, .36), "day": (500, 640, 260, .42), "rush": (440, 590, 260, .40), "closed": (470, 640, 290, .31), "night": (470, 640, 300, .30)}
def approved_light(K, S, sh, subj, cs, mod):
    import bpy; md = sh["mood"] if sh["mood"] in APPROVED else "evening"; key, fill, rim, amb = APPROVED[md]; w_ = sh.get("view") or {}; key, fill = w_.get("key", key), w_.get("fill", fill); warm = w_.get("warm"); g = (sh.get("view") or {}).get("gain", 1); restaurant = mod is K.set_kit
    if restaurant and hasattr(mod, "light"):      # room V2 brings the approved light itself, one recipe per mood (as in S1/ep.py)
        from mathutils import Vector
        bpy.context.view_layer.update(); h = [f.head.matrix_world @ Vector((0, -f.hd / 2, f.CH + f.hh * .5)) for f in subj if hasattr(f, "head")]; k_, f_, r_, _ = mod.MOOD[S["mood"]]["rig"]; m = lambda n, d: (w_.get(n) or d) * g
        call(mod.light, S, bpy.context.scene.camera.matrix_world.translation, sum(h, Vector()) / max(1, len(h)) if h else bpy.context.scene.camera.matrix_world @ Vector((0, 0, -8)), key=m("key", k_), fill=m("fill", f_), rim=r_, tint=w_.get("tint")); return
    call(K.cam_kit.light, S, subj, "evening", shot=cs, ambient=False, key=key * g, fill=fill * g, rim=rim, off=3.5, kc=tuple(warm) if warm else (1, .94, .86), fc=(1, .92, .86), rc=(1, .84, .70), up=7.5, spread=2.0 if sh["kind"] == "over_shoulder" else 1.0)
    if not restaurant: return
    low = min(1, 1 / max(.01, mod.MOOD.get(sh["mood"], {}).get("down", 1))); at = [f.head.matrix_world.translation for f in subj if hasattr(f, "head")]
    for o in bpy.data.objects:
        if o.type != "LIGHT" or o.get("face_light"): continue
        o.visible_camera = False; n = o.name.split(".")[0]
        if n in ("booth_pool", "sun_patch", "spotlight") or n.startswith("sun_"): o.hide_render = True
        elif n.startswith("down"):
            o.data.energy = o.get("base_e", o.data.energy) * low * (.28 if any((o.location.xy - p.xy).length < 5.2 for p in at) else .5); o.data.spot_size = math.radians(150); o.data.spot_blend = 1
    bpy.context.scene.world.node_tree.nodes["Background"].inputs[1].default_value = amb


def pack(sh, out, warn, moving, t0):
    """the finished scene -> one file that runs on either computer, and built.json"""
    import bpy; sc = bpy.context.scene; name = os.path.basename(out); sc.frame_set(1); raw = os.path.join(out, "build.blend"); bpy.context.preferences.filepaths.save_version = 0; bpy.ops.wm.save_as_mainfile(filepath=raw)
    sys.path.insert(0, os.path.join(H, "studio_farm")); import portable; portable.make_portable(raw, os.path.join(out, "pack"), name); os.remove(raw)
    json.dump(dict(camera="moving" if moving else "still", frames=sh["frames"], still=sh["still"], warnings=warn, kit=sh["kit"], seconds=round(time.time() - t0, 1), lights=sum(o.type == "LIGHT" for o in bpy.data.objects)), open(os.path.join(out, "built.json"), "w"))
    print(f"STUDIO built {sh['id']} {time.time() - t0:.0f}s", *(f"| note: {w}" for w in warn), flush=True)


def build(sh, out):
    if sh.get("clip"): import ep1_clips as EC; t0 = time.time(); return pack(sh, out, *EC.build(sh, out, sys.modules[__name__], kits()), t0)      # a clip with its own approved staging
    import bpy; from mathutils import Euler, Matrix, Vector
    K = kits(); t0 = time.time(); fps = sh["fps"]; N = sh["frames"]; sc = reset(sh["size"], fps); sc.frame_start, sc.frame_end = 1, N; RM = rooms(K); fn, mod = RM.get("plain" if sh.get("standin") else sh["room"], RM.get("plain")); near_mood = lambda have: sh["mood"] if sh["mood"] in have else {"rush": "bright", "closed": "night"}.get(sh["mood"], "evening"); mm = [*getattr(mod, "MOOD", ()), *getattr(mod, "MORE", ())] or ["evening", "day", "night"]; md = near_mood(mm); md = md if md in mm else "day" if md == "bright" else "evening"; F = {}; warn = []
    here = next((c["at"] for c in sh["cast"] if isinstance(c.get("at"), str)), None); hasattr(mod, "STREET") and (sh.get("options") or {}).get("street") and mod.STREET.__setitem__(md, sh["options"]["street"]); S = call(fn, md, focus=sh.get("focus") or here, **{k: v for k, v in (sh.get("options") or {}).items() if v is not None}); M = S["marks"]; SP = S.get("spots", {}); T = things_of(S); up = bpy.context.view_layer.update
    POS = names(K.act_kit, "poses", "POSES"); GEST = names(K.move_kit, "GEST"); GES = GEST + list(REACT) + ["walk", "look"]; SIT = "arms_on_table" if "arms_on_table" in POS else "hands_on_table"; STAND = "stand" if "stand" in POS else "rest"; fr_ = lambda t: max(1, min(N, round(t * fps) + 1)); mv = K.move_kit; import studio_stub as ST
    @contextlib.contextmanager
    def soft(what):      # a missing extra (a gesture, a prop) must not cost the whole shot; it is reported instead
        try: yield
        except Exception as e: warn.append(f"{what}: {type(e).__name__}: {e}")
    def box(o):
        up(); q = [x.matrix_world @ Vector(c) for x in kids(o) if x.type in ("MESH", "FONT", "CURVE") for c in x.bound_box] or [o.matrix_world.translation]; return Vector([min(p[i] for p in q) for i in range(3)]), Vector([max(p[i] for p in q) for i in range(3)])
    def mark(m):
        """name of a place, or [x, y] / [x, y, turn] -> mark"""
        if isinstance(m, dict): return dict(dict(rot=0, seated=False), **m)
        if isinstance(m, list): return dict(pos=(m[0], m[1], 0), rot=m[2] if len(m) > 2 else 0, seated=False)
        if m in M: return dict(M[m])
        if m in SP: return dict(pos=tuple(SP[m]), rot=0, seated=False)
        if m in S["tables"] and P.get(m) is None: return dict(pos=tuple(S["tables"][m]["pos"]), rot=0, seated=False)
        o = P.get(m) or T.get(m)
        if o is None: raise KeyError(f"no place called {m}")
        a, b = box(o); return dict(pos=((a.x + b.x) / 2, (a.y + b.y) / 2, b.z), rot=0, seated=False)
    P = {}; near_tab = lambda q: min((t for t in S["tables"].values()), key=lambda t: (Vector(t["pos"][:2]) - q).length, default=None)
    for c in sh["cast"]:
        i, sp = c["id"], c.get("spec") or {}; own = {k: v for k, v in sp.items() if k not in ("base", "voice", "display")}; o_ = c.get("outfit"); own.update(o_ if isinstance(o_, dict) else {"outfit": o_} if o_ else {}); base = sp.get("base") or (i if not sp else None)
        f = call(K.cast_kit.make, base if base in ORIG else base.lower(), outfit=own or None, name=i) if base else call(K.cast_kit.custom, own, name=i)
        f.name = getattr(f, "name", i); mk = mark(c["at"]); mk["rot"] = c.get("rot", mk["rot"]) + (c.get("turn") or 0); b_ = c.get("by") or (0, 0); mk["pos"] = (mk["pos"][0] + b_[0], mk["pos"][1] + b_[1], *mk["pos"][2:]); tb = near_tab(Vector(mk["pos"][:2])) if mk.get("seated") else None
        if tb and (Vector(tb["pos"][:2]) - Vector(mk["pos"][:2])).length < max(tb["size"]) / 2 + 1.2: mk.setdefault("table", tb["pos"][2])
        F[i] = f; f.root["studio_live"] = 1; K.act_kit.place(f, mk); mk.get("seated") and mk.get("table") and _knees_down(f, up); want = c.get("pose")
        with soft(f"{i} pose"): K.act_kit.pose(f, want if want in POS and want not in ("holds", "show", "read", "drink", "eat", "carry", "type", "write", "pour", "phone_call", "hug", "point", "offer") else SIT if mk.get("table") else "sit" if mk.get("seated") and "sit" in POS else STAND)
    # things: build, then put on places, on tables, on other things, or into hands
    todo = [p for p in sh["props"] if not p.get("_room")]
    for p in todo:
        with soft(f"prop {p['what']}"):
            o_ = {k: v for k, v in p.items() if k not in "what on at held_by hand dx dy dz rot facing id hidden state _box scale xy".split()}
            if p.get("_box") or p["what"] not in names(K.props_kit, "names", "NAMES"): o = ST.extra_props.block(p["id"], p["size"], p.get("col") or "#8A8078", p.get("text")) if p.get("_box") else ST.extra_props.get(p["what"], p["id"], **{k: v for k, v in p.items() if k in ("col", "text", "fill")})
            else: o = K.props_kit.get(p["what"], id=p["id"], **o_)
            r = getattr(o, "root", o); P[p["id"]] = r; r.scale = tuple(v * p.get("scale", 1) for v in r.scale); r["studio_live"] = 1
    loose = [p for p in todo if not p.get("held_by") and (p.get("on") or p.get("at")) is None or p.get("on") in S["tables"]]; by = {}; near = sum((f.root.matrix_world.translation.to_2d() for f in F.values()), Vector((0, 0))) / max(1, len(F))
    for p in loose: by.setdefault(p.get("on"), []).append(p)
    spots = {p["id"]: q for k, v in by.items() for p, q in zip(v, table_spots(S, k, len(v), near))}; left = [p for p in todo if p["id"] in P and not p.get("held_by")]; left.sort(key=lambda p: (p.get("on") in P) + (P.get(p.get("on")) is not None and next((q.get("on") in P for q in todo if q["id"] == p["on"]), 0)))
    for p in left:
        with soft(f"prop {p['id']}"):
            r = P[p["id"]]; q = spots.get(p["id"]); tb_ = S["tables"].get(p.get("on")); q = Vector(tb_["pos"]) + Matrix.Rotation(math.radians(tb_.get("rot", 0)), 3, "Z") @ Vector((*p["xy"], 0)) if tb_ and p.get("xy") else q; q = Vector(q) if q is not None else Vector(mark(p.get("on") or p.get("at"))["pos"]); r.location = q + Vector((p.get("dx", 0), p.get("dy", 0), p.get("dz", 0) + (r.location.z if 0 <= r.location.z < 1 else 0))); g = F.get(p.get("facing")); v = g and g.root.matrix_world.translation - r.location; r.rotation_euler[2] += math.radians(p.get("rot", 0)) + (math.atan2(v.x, -v.y) if g else 0)
            if p["what"] == "pen" and tb_: r.location.z = tb_["pos"][2] + .06; r.rotation_euler = (math.radians(90), 0, math.radians(p.get("rot", 65)))      # lying down
    hands = {}; used = {a["prop"] for a in sh["acts"] if a.get("prop")}; live = hasattr(mv, "study")
    for p in todo:
        if p.get("held_by") in F and p["id"] in P and live and p["id"] in used: hands.setdefault(p["held_by"], []).append(p["id"])      # taken over by the motion module below
        elif p.get("held_by") in F and p["id"] in P:
            with soft(f"{p['held_by']} holds {p['id']}"): f = F[p["held_by"]]; po = next((c.get("pose") for c in sh["cast"] if c["id"] == p["held_by"]), None); K.act_kit.pose(f, po, prop=P[p["id"]]) if po in ("show", "read", "drink", "carry") and p["held_by"] not in hands else K.act_kit.hold(f, P[p["id"]], p.get("hand") or ("auto" if p["held_by"] not in hands else "L")); hands.setdefault(p["held_by"], []).append(p["id"])
        elif p.get("held_by") and p["id"] in P: key_hide(P[p["id"]], 1, True)      # its holder is not in this picture
        if p.get("hidden") and p["id"] in P: key_hide(P[p["id"]], 1, True)
        if p.get("state") == "squashed" and p["id"] in P: P[p["id"]].scale.z *= .22
    OPEN = {"dryer": -105, "door": -85, "lid": 75}; swing = lambda n, o: (0, OPEN["lid"]) if n in (S.get("lids") or {}) else (2, OPEN["dryer"] if "dryer" in n else 85 if n == "street" else OPEN["door"])
    for p in sh["props"]:      # parts of the room keep the state the last shot left them in
        if not p.get("_room") or p["id"] not in T: continue
        n, o, s = p["id"], T[p["id"]], p.get("state")
        with soft(f"{n} state"):
            if s == "open": ax, dg = swing(n, o); o.rotation_euler[ax] = math.radians(dg)
            elif n.startswith("marker_") and s is not None and hasattr(mod, "set_marker"): mod.set_marker(S, int(n[7:]) - 1, s or None)
            elif s and s != "closed" and hasattr(mod, "set_sign"): mod.set_sign(S, n, s)
            if p.get("hidden"): key_hide(o, 1, True)
    if hasattr(mod, "spin"):
        for n, d in (S.get("dryers") or {}).items():
            if d.get("on"): mod.spin(S, n, 1, N, fps)
    # movement: everybody breathes and blinks; listeners look at the speaker (a moment late), the speaker at the person spoken to
    mv.begin(); talk = [l for l in sh["lines"] if l["who"] in F and not l.get("offscreen")]; start = {c["id"]: c for c in sh["cast"]}; tgt = lambda x: tuple(mark(x)["pos"]) if isinstance(x, dict) else x if x in ("camera", "front") else F.get(x) or P.get(x) or T.get(x) or ((lambda q: (q[0], q[1], q[2] if x in SP else 3.6))(mark(x)["pos"]) if x else None)
    tabs = {c["id"]: near_tab(F[c["id"]].root.matrix_world.translation.to_2d()) for c in sh["cast"]}; tab = lambda i: (tabs[i] or {}).get("obj") or (tabs[i]["pos"][2] if tabs[i] and start[i].get("at") in M and M[start[i]["at"]].get("seated") else None)
    laid = {}
    def studied(i, name, o=None, side=None, more=None):
        """any static pose of act_kit as something the figure can move into"""
        f = F[i]; k = {**({"side": side} if side else {}), **{a: P.get(b) or F[b] for a, b in (more or {}).items() if isinstance(b, str) and (b in P or b in F)}, **{a: Vector(b) if isinstance(b, list) else b for a, b in (more or {}).items() if not isinstance(b, str) or a in ("hand", "at")}, **({"move": False} if name == "hand_over" else {})}
        def go():
            if name == "hold": K.act_kit.hold(f, o, side or "auto")
            elif name == "write" and o is not None and k.get("page") is not None:      # the page is laid in front of the writer, the tip goes to where the writing stops
                b = dict(prop=o, table=tab(i), hunch=10, **k); K.act_kit.pose(f, name, **b, keep=laid.get(i) == k["page"].name); laid[i] = k["page"].name
                with contextlib.suppress(Exception): K.act_kit.pose(f, name, **b, keep=True, target=K.props_kit.ink_pos(k["page"], k["page"].get("ink", .45) or .45))
            else: K.act_kit.pose(f, name, **({"prop": o} if o else {}), **({"table": tab(i)} if tab(i) is not None and name in ("arms_on_table", "read", "write", "type", "drink", "eat", "pour") else {}), **k)
        L = {}
        def go2(): go(); L.update(lean=math.degrees(f.torso.rotation_euler.x), twist=math.degrees(f.torso.rotation_euler.z))      # the body leans with the pose, or the hands end too high
        q = mv.study(f, go2, props=[o] if o else []); q.update(L); return q
    def posed(f, q, t, dur=.5, **k):
        mv.pose_to(f, q, t, **k); A_ = mv.actor(f)
        for c_, b_ in (("lean", A_.t0.x), ("twist", A_.t0.z)): c_ in q and A_.T[c_].to(t, q[c_] - math.degrees(b_), dur, "smooth")
    for w, ps in hands.items():      # things a figure holds from the start and does something with
        for x in ps:
            if x in used and live:
                with soft(f"{w} holds {x}"): pr = next(q for q in todo if q["id"] == x); po = start[w].get("pose"); fa = next((a for a in sh["acts"] if a.get("prop") == x and a["t0"] <= .15), {}); po = fa.get("do") if fa.get("do") in POS else "write" if fa.get("do") == "scribble" else po; q = studied(w, po if po in ("show", "read", "drink", "carry", "carry_load", "write", "pour", "phone_call", "hold_up", "offer") and ps[0] == x else "hold", P[x], pr.get("hand"), fa.get("with")); sd_ = q["rel"][P[x].name][0]; posed(F[w], q, -1, sides=sd_ if ps[0] != x else "LR"); mv.take(F[w], P[x], -1, q)
    for i, f in F.items():
        mv.idle(f); e = start[i].get("expr") or next((l.get("expr") for l in talk if l["who"] == i and l.get("expr")), None) or ("smile" if talk else "flat"); lk = start[i].get("look")
        with soft(f"{i} face"): mv.expr(f, face(mv, e))
        with soft(f"{i} look"):
            if e == "blink" and hasattr(mv, "EX"): mv.EX.setdefault("asleep", (*mv.EX["flat"][:4], 1.0, *mv.EX["flat"][5:])); mv.expr(f, "asleep")
            elif lk: mv.look(f, tgt(lk))
            elif not talk and len(F) > 1: mv.look(f, next((F[x] for x in sh["subjects"] if x in F and x != i), next(F[x] for x in F if x != i)))
    last = {i: start[i].get("look") for i in F}
    for n, l in enumerate(talk):
        a = l["who"]; to = l.get("to") if l.get("to") in F or l.get("to") in P else next((x["who"] for x in reversed(talk[:n]) if x["who"] != a), None) or next((x for x in [*sh["subjects"], *sh.get("axis", []), *F] if x in F and x != a), None)
        for i, f in F.items():
            tg = to if i == a else a
            if tg and last.get(i) != tg and not (n == 0 and start[i].get("look")): mv.look(f, tgt(tg), -1e6 if n == 0 and l["t0"] < .6 else l["t0"] + (-.12 if i == a else .10)); last[i] = tg
        with soft(f"{a} talking"):
            if l.get("expr"): mv.expr(F[a], face(mv, l["expr"]), -1e6 if n == 0 and not start[a].get("expr") else l["t0"] - .1)
            mv.talk(F[a], l.get("wav"), l["t0"], text=l["text"], words=l.get("words"), dur=l["t1"] - l["t0"])
            if l.get("expr_after"): mv.expr(F[a], face(mv, l["expr_after"]), l["t1"])
    # actions in time order
    for a in sh["acts"]:
        d, t, t1 = a["do"], a["t0"], a["t1"]; ln = max(.05, t1 - t)
        with soft(f"{a.get('who') or a.get('what')} {d}"):
            if a.get("what"):
                n = a["what"]; o = P.get(n) or T[n]; o["studio_live"] = 1; key = lambda path, v, q, ix=-1: (o.__setattr__(path, v) if ix < 0 else getattr(o, path).__setitem__(ix, v), o.keyframe_insert(path, frame=q, index=ix)); A, B = fr_(t), max(fr_(t) + 1, fr_(t1)); L0, R0, S0 = o.location.copy(), o.rotation_euler.copy(), o.scale.copy()
                if d in ("open", "close"): ax, dg = swing(n, o); v0 = R0[ax]; key("rotation_euler", v0, A, ax); key("rotation_euler", math.radians(dg) if d == "open" else 0, B, ax)
                elif d in ("hide", "show"): key_hide(o, 1, d == "show"); key_hide(o, max(2, A), d == "hide")
                elif d in ("move", "drop"):
                    q = Vector(mark(a["to"])["pos"]) if a.get("to") is not None else Vector((L0.x, L0.y, 0)); q += Vector(a["by"]) if isinstance(a.get("by"), list) else Vector(); vis = fr_(t); key("location", L0, A)
                    for u in (.25, .5, .75, 1) if d == "drop" else (1,): key("location", L0.lerp(q, u) if d == "move" else Vector((L0.x + (q.x - L0.x) * u, L0.y + (q.y - L0.y) * u, L0.z + (q.z - L0.z) * u * u)), A + max(1, round((B - A) * u)))
                    if d == "drop" and a.get("axis") != "flat": key("rotation_euler", R0, A); key("rotation_euler", Euler((R0.x + .5, R0.y + .3, R0.z + .6)), B)
                elif d == "turn": key("rotation_euler", R0, A); q = R0.copy(); q["xyz".index(a.get("axis", "z"))] += math.radians(a.get("by", 90)); key("rotation_euler", q, B)
                elif d == "spin": key("rotation_euler", R0, A); q = R0.copy(); q["xyz".index(a.get("axis", "y"))] += 6.283 * (a.get("by") or 1) * ln; key("rotation_euler", q, B)
                elif d == "squash": key("scale", S0, A); key("scale", Vector((S0.x * 1.12, S0.y * 1.12, S0.z * .22)), B)
                elif d == "run":      # things with a value of their own: paper that comes out, ink that is written, a basket that gives way
                    st, ky = next((getattr(m, x + "_set", None) or getattr(m, x), getattr(m, x + "_key")) for q_, m in list(sys.modules.items()) if q_.startswith("props_") for x in [{"receipt_printer": "receipt", "notebook": "ink", "basket": "squash", "timer": "timer", "clock": "clock"}[o["prop"]]] if hasattr(m, x + "_key")); v0, v1 = a.get("amount", [0, 1])
                    for k_ in range(A, B + 1, max(1, (B - A) // 24)): st(o, v0 + (v1 - v0) * (k_ - A) / max(1, B - A)); ky(o, k_)
                    st(o, v1); ky(o, B)
                elif d == "shake":
                    for q in range(A, B + 1): o.location = L0 + Vector((.018 * (1 if (q - A) % 2 else -1) * (q < B), 0, 0)); o.keyframe_insert("location", frame=q)
                elif d == "set": s = a.get("state") or a.get("text"); mod.set_marker(S, int(n[7:]) - 1, s) if n.startswith("marker_") else mod.set_sign(S, n, s); n.startswith("marker_") and [(setattr(q, "hide_render", True), q.keyframe_insert("hide_render", frame=1), setattr(q, "hide_render", False), q.keyframe_insert("hide_render", frame=max(2, A))) for q in T[n].children]
                continue
            f = F[a["who"]]; tg = tgt(a.get("to")) if a.get("to") is not None and d != "walk" else P.get(a.get("prop")); side = a.get("hand", "R")
            if d == "face": mv.expr(f, face(mv, a["expr"]), t)
            elif d == "walk": to = mark(a["to"]); mv.walk(f, to, t, t1 if a.get("timed") else None, **({"via": [mark(q) for q in a["via"]]} if a.get("via") else {}))
            elif d == "stick": q = mark(a.get("to") or a.get("on")); o = P[a["prop"]]; sd_ = next((x for x in "LR" if mv._busy(mv.actor(f), x, t) and mv.actor(f).hold[x][-1][1] == o.name), "R"); mv.stick(f, o, Matrix.LocRotScale(Vector(q["pos"]), Euler((0, 0, math.radians(q.get("rot", 0)))), None), t, sd_)
            elif d == "sip": o = P[a["prop"]]; q = studied(a["who"], "drink", o, a.get("hand")); sd_ = q["rel"][o.name][0]; mv.sip(f, max(0, t - 1.2), t, t1, q, sd_)
            elif d in ("write", "scribble"): o = P.get(a.get("prop")); q = studied(a["who"], "write", o, a.get("hand"), a.get("with")); posed(f, q, t if t > .3 else -1); o and mv.take(f, o, t if t > .3 else -1, q); mv.scribble(f, t + (.6 if t > .3 else 0), t1, side=q["rel"][o.name][0] if o else "L")
            elif d == "take": e = mv.reach(f, P[a["prop"]], t, side); mv.carry(f, e + .05, side=side)
            elif d == "put":
                q = a.get("on") or a.get("to"); o = P[a["prop"]]; w = Vector(mark(q)["pos"]); w += Vector((*a["xy"], 0)) if a.get("xy") else Vector(); mv.put_down(f, o, t, w)
                if d == "put" and o.get("prop") in ("pen", "chopsticks", "ticket_punch"): mv.PROPS[o.name]["own"][-1] = (mv.PROPS[o.name]["own"][-1][0], "path", lambda t_, M_=Matrix.LocRotScale(w + Vector((0, 0, .05)), Euler((0, math.radians(90), math.radians(a.get("rot", 25)))), o.scale): M_)      # long thin things end lying down
            elif d == "give": mv.hand_over(f, F[a["to"]], P[a["prop"]], t)
            elif d in REACT: mv.react(f, d, t)
            elif d == "look": mv.look(f, tg or "front", t)
            elif d in ("sit_down", "stand_up"): getattr(mv, d.split("_")[0])(f, t)
            elif d in GEST: mv.gesture(f, d, t, t1, side=side, target=tg)
            elif d in ("tap", "lunge", "wind_up", "recoil", "relax") and hasattr(mv, d): getattr(mv, d)(f, t)
            elif d == "freeze" and hasattr(mv, d): mv.freeze(f, t, t1)
            elif d in POS and live:      # any static pose, reached in the middle of the shot
                o = P.get(a.get("prop")); has = o and any(mv._busy(mv.actor(f), x, t) and [h for h in mv.actor(f).hold[x] if h[0] <= t][-1][1] == o.name for x in "LR"); q = studied(a["who"], d, o, a.get("hand"), a.get("with")); u = t if t > .15 else -1; posed(f, q, u); o and not has and mv.take(f, o, u, q)
            else: warn.append(f"{a['who']}: \"{d}\" is not possible with the installed motion module")
    os.makedirs(out, exist_ok=True); mv.bake(N, fps, os.path.join(out, "faces")); sc.frame_set(sh["still"])
    # camera, light
    fig = [F[x] for x in sh["subjects"] if x in F]; obj = [P.get(x) or T.get(x) for x in sh["subjects"] if x not in F]; obj = [x for x in obj if x is not None]; kind = sh["kind"]
    if kind == "insert": subj = (obj or fig)[:1] + (fig[:1] if obj else [])
    elif fig: subj = fig[:2] if kind in ("two_shot", "over_shoulder") else fig
    else: subj, kind = obj[:1] or list(F.values()), "insert" if obj or not F else kind
    if kind == "over_shoulder" and len(subj) < 2: kind = "medium"
    ax = [F[x] for x in sh.get("axis", []) if x in F]; ref = None; P_ = inspect.signature(K.cam_kit.shot).parameters; more = {k: sh[k] for k in ("background", "height") if sh.get(k) is not None}; more.get("background") and more.update(background=Vector(mark(more["background"])["pos"]) + Vector((0, 0, 2.5)))
    if len(ax) == 2 and kind in ("two_shot", "over_shoulder") and "avoid" in P_: ref = call(K.cam_kit.shot, "two_shot", ax, sh["side"], S, verbose=False)      # all shots of a scene stay on one side of the talking pair
    if sh.get("view"):
        vw = sh["view"]
        if vw.get("focus") in P: up(); a_, b_ = box(P[vw["focus"]]); vw["_focus"] = list((a_ + b_) / 2)
        for n in [q for q in vw.get("hide", []) if q.startswith("laid:")]:      # what the room has standing on a table
            o = S["tables"][n[5:]].get("laid"); o and [setattr(q, "hide_render", True) for q in kids(o)]
        ph, dp = (next((P[q["id"]] for q in todo if q["what"] == n and q["id"] in P), None) for n in ("handset", "desk_phone"))
        if ph and dp: up(); K.props_kit.cord("cord", dp.matrix_world @ Vector(dp["cord"]), ph.matrix_world @ Vector(ph["cord"]))
        for n in vw.get("hide", []):      # a lantern or chair right in front of a face; its light stays
            for o in bpy.data.objects:
                if o.name == n or o.name.startswith((n + "_", n + ".")): [setattr(q, "visible_camera", False) for q in kids(o) if q.type != "LIGHT"]
        ride = hasattr(K.cam_kit, "ride"); rode = None; cs = placed_view(K.cam_kit, {**sh, "move": "none"} if ride else sh, subj, kind, N)
    else: cs = call(K.cam_kit.shot, kind, subj, sh["side"], S, move=sh["move"] if "whip" in (K.cam_kit.shot.__doc__ or "") else {"zoom": "push"}.get(sh["move"], sh["move"]).split("+")[-1].replace("whip_in", "pan").replace("whip_out", "pan"), hud=sh.get("hudpos") if sh.get("hudpos") in ("top", "left", "right") else None, frames=(1, N), lens=sh.get("lens"), avoid=ref, **more)
    cam = sc.camera; approved_light(K, S, sh, subj, cs, mod)
    if hasattr(mod, "clear_view") and (mod is not K.set_kit or sh.get("view")): up(); [warn.append(f"out of the camera's way: {', '.join(q)}") for q in [mod.clear_view(S, [cam.matrix_world.translation], [(f.head.matrix_world.translation + Vector((0, 0, .5))) for f in subj if hasattr(f, "head")] or [box(subj[0])[0].lerp(box(subj[0])[1], .5)])] if q]
    if sh.get("view") and ride:      # the placed picture is the approved one: the camera only rides into it (anchor end) or out of it (anchor start)
        vw = sh["view"]; hs = [x for x in subj if hasattr(x, "head")] or subj; rode = K.cam_kit.ride((1, N), (sh.get("move") or "none").replace("zoom", "push"), vw.get("amount", .06), vw.get("anchor", "end"), hs, [T[x] for x in vw.get("whole", []) if x in T], whip=vw.get("whip", 1), S=S); cam = sc.camera
        if rode["fails"]: warn.append("camera check: " + "; ".join(rode["fails"][:4]))
    else: rode = None
    os.makedirs(out, exist_ok=True); name = os.path.basename(out); track = None
    if hasattr(K.cam_kit, "export_track"):
        with soft("face track"): nm = [next(k for k, v in [*F.items(), *P.items(), *T.items()] if v is s) for s in subj]; track = K.cam_kit.ride_track(rode, os.path.join(out, "track.json"), texts=[q for q in (T.get(x) or P.get(x) for x in sh["subjects"] if sh.get("read_")) if q is not None and q.get("text")]) if rode else K.cam_kit.export_track(cs, os.path.join(out, "track.json"), 1, N, names=nm, texts=[q for q in (T.get(x) or P.get(x) for x in sh["subjects"] if sh.get("read_")) if q is not None and q.get("text")])
    moving = bool(cam.animation_data and cam.animation_data.action or cam.data.animation_data or cam.constraints and any(c.type == "TRACK_TO" and c.target and c.target.animation_data for c in cam.constraints))
    sc.frame_set(1); raw = os.path.join(out, "build.blend"); bpy.context.preferences.filepaths.save_version = 0; bpy.ops.wm.save_as_mainfile(filepath=raw)
    sys.path.insert(0, os.path.join(H, "studio_farm")); import portable; portable.make_portable(raw, os.path.join(out, "pack"), name); os.remove(raw)
    json.dump(dict(camera="moving" if moving else "still", frames=N, still=sh["still"], warnings=warn, kit=sh["kit"], seconds=round(time.time() - t0, 1), lights=sum(o.type == "LIGHT" for o in bpy.data.objects)), open(os.path.join(out, "built.json"), "w"))
    print(f"STUDIO built {sh['id']} {time.time() - t0:.0f}s", *(f"| note: {w}" for w in warn), flush=True)


if __name__ == "__main__":
    if sys.argv[1] == "info": info(sys.argv[2])
    else: build(json.load(open(sys.argv[2])), sys.argv[3])

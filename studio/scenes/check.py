"""check.py: finds staging mistakes in a Blender shot without drawing it (rays from the camera), and gives every moment a fingerprint so that an unchanged picture is never drawn twice.
Used by look.py. Works with any episode folder whose shots.py has Shot, ALL and KIND (see README.md)."""
import hashlib, math, os, re
import bpy
import numpy as np
from mathutils import Vector

MESH = ("MESH", "CURVE", "FONT", "SURFACE")
SOFT = re.compile(r"halo|pool_|_pool|haze|volume|steam|smoke|glass|bokeh|glow", re.I)      # light passes through these
NAMES = dict(TEEN="Leo", MOM="Mom", GRANDPA="Grandpa", NAINAI="Nainai", MEI="Mei", DEVON="Devon")
ACROSS, DOWN = 12, 21      # rays over the picture
stem = lambda n: re.sub(r"[._]?\d+$", "", re.sub(r"\.\d{3}$", "", n))


# ---------------------------------------------------------------- fingerprint
def _val(v):
    if isinstance(v, str): return v
    try: return tuple(round(float(x), 5) for x in v)
    except TypeError: return round(v, 5) if isinstance(v, float) else v if isinstance(v, (int, str, bool)) else str(type(v))
def _file(im, memo):
    p = bpy.path.abspath(im.filepath) if im.filepath else ""
    if p not in memo: memo[p] = hashlib.md5(open(p, "rb").read()).hexdigest() if p and os.path.isfile(p) else ""
    return (os.path.basename(p) if memo[p] else im.name, memo[p], tuple(im.size), im.source)
def _tree(nt, memo, deep=0):
    out = []
    for n in nt.nodes:
        r = [n.bl_idname, n.name, n.mute, [(i.name, _val(i.default_value)) for i in n.inputs if hasattr(i, "default_value") and not i.is_linked], [_val(o.default_value) for o in n.outputs if hasattr(o, "default_value") and n.type in ("RGB", "VALUE")]]
        for k in ("operation", "blend_type", "projection", "extension", "interpolation", "noise_dimensions", "object", "attribute_name", "wave_type", "bands_direction", "distribution", "feature", "data_type", "is_active_output"):
            if hasattr(n, k): v = getattr(n, k); r.append((k, v.name if hasattr(v, "name") else _val(v)))
        if getattr(n, "image", None): r.append(_file(n.image, memo)); r.append(n.image_user.frame_offset if hasattr(n, "image_user") else 0)
        if getattr(n, "color_ramp", None): r.append([(round(e.position, 5), _val(e.color)) for e in n.color_ramp.elements]); r.append(n.color_ramp.interpolation)
        if getattr(n, "mapping", None) and hasattr(n.mapping, "curves"): r.append([[_val(p.location) for p in c.points] for c in n.mapping.curves])
        if getattr(n, "node_tree", None) and deep < 4: r.append(_tree(n.node_tree, memo, deep + 1))
        out.append(r)
    out.append([(l.from_node.name, l.from_socket.identifier, l.to_node.name, l.to_socket.identifier) for l in nt.links]); return out
def fingerprint(sc, memo):
    """changes whenever anything that reaches the picture changes: shapes, places, colours, picture files, lamps, camera"""
    dg = bpy.context.evaluated_depsgraph_get(); h = hashlib.sha1(); add = lambda *a: h.update(repr(a).encode()); mats = {}
    for i in dg.object_instances:
        o = i.object
        if o.type not in MESH + ("LIGHT",) or o.hide_render: continue
        add(o.name, i.is_instance, np.round(np.array(i.matrix_world), 4).tolist(), o.visible_camera, o.visible_shadow, o.visible_diffuse, o.visible_glossy, o.visible_transmission, [(k, _val(o[k])) for k in o.keys() if isinstance(o[k], (int, float))])
        if o.type == "LIGHT":
            l = o.data; add(l.type, [_val(getattr(l, k)) for k in ("energy", "color", "size", "size_y", "shape", "spot_size", "spot_blend", "shadow_soft_size", "angle", "spread", "use_shadow") if hasattr(l, k)])
            for c in (o.light_linking.receiver_collection, o.light_linking.blocker_collection): add(sorted(x.name for x in c.all_objects) if c else None)
            if l.use_nodes and l.node_tree: add(_tree(l.node_tree, memo))
            continue
        me = o.data if o.type == "MESH" else o.to_mesh()
        if me:
            v = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get("co", v); h.update(np.round(v, 4).tobytes()); add(len(me.polygons), len(me.loops))
            if len(me.polygons): s = np.empty(len(me.polygons), np.int32); me.polygons.foreach_get("material_index", s); h.update(s.tobytes())
            raw = o.original.data      # picture coordinates before the modifiers: after them Blender leaves chance numbers in new corners
            if getattr(raw, "uv_layers", None) and raw.uv_layers.active: u = np.empty(len(raw.loops) * 2, np.float32); raw.uv_layers.active.data.foreach_get("uv", u); h.update(np.round(u, 4).tobytes())
        for m in o.material_slots:
            m = m.material
            if m and m.name not in mats: mats[m.name] = m
            add(m.name if m else None)
        if o.type != "MESH": o.to_mesh_clear()
    for k in sorted(mats): add(k, _tree(mats[k].node_tree, memo) if mats[k].use_nodes and mats[k].node_tree else _val(mats[k].diffuse_color))
    c = sc.camera.evaluated_get(dg); d = c.data; add(np.round(np.array(c.matrix_world), 5).tolist(), round(d.lens, 4), d.sensor_width, d.sensor_fit, d.shift_x, d.shift_y, d.dof.use_dof, round(d.dof.aperture_fstop, 3), round(d.dof.focus_distance, 3), np.round(np.array(d.dof.focus_object.matrix_world), 4).tolist() if d.dof.focus_object else None)
    if sc.world and sc.world.node_tree: add(_tree(sc.world.node_tree, memo))
    v = sc.view_settings; add(v.view_transform, v.look, round(v.exposure, 4), round(v.gamma, 4)); return h.hexdigest()


# ---------------------------------------------------------------- what the camera sees
class Eye:
    """the picture of one moment, as rays"""
    def __init__(s, sc):
        s.sc = sc; s.dg = bpy.context.evaluated_depsgraph_get(); c = sc.camera.evaluated_get(s.dg); s.m = c.matrix_world.copy(); s.i = s.m.inverted(); s.o = s.m.translation.copy()
        f = c.data.view_frame(scene=sc); s.w = max(abs(p.x / p.z) for p in f); s.h = max(abs(p.y / p.z) for p in f); s.soft = {}
    def xy(s, p):
        """place in the picture: 0-1 from left and from top; None behind the camera"""
        q = s.i @ p
        return None if q.z > -1e-3 else (.5 + q.x / -q.z / s.w / 2, .5 - q.y / -q.z / s.h / 2)
    def see_through(s, o):
        if o.name not in s.soft:
            m = [x.material for x in o.material_slots if x.material]; t = bool(SOFT.search(o.name)) or not o.visible_camera
            for x in m[:1]:
                p = next((n for n in x.node_tree.nodes if n.type == "BSDF_PRINCIPLED"), None) if x.use_nodes else None
                if p: i = p.inputs; t = t or i["Alpha"].is_linked or i["Alpha"].default_value < .5 or i["Transmission Weight"].default_value > .5
                elif x.use_nodes and any(n.type == "BSDF_TRANSPARENT" for n in x.node_tree.nodes): t = True
            s.soft[o.name] = t
        return s.soft[o.name]
    def first(s, d, far=500., skip=()):
        """first solid thing in direction d: (object, distance)"""
        o, gone = s.o.copy(), 0.
        for _ in range(14):
            ok, p, _, _, ob, _ = s.sc.ray_cast(s.dg, o, d, distance=far - gone)
            if not ok: return None, far
            gone = (p - s.o).length
            if not s.see_through(ob) and ob.name not in skip: return ob, gone
            o = p + d * .004; gone += .004
        return None, far
    def blocker(s, p, mine, near=.06):
        """what stands between the camera and point p (None = free); mine = names that belong to the thing itself"""
        d = p - s.o; n = d.length; ob, g = s.first(d.normalized(), n + .02)
        return None if ob is None or g > n - near or ob.name in mine else ob
    def grid(s):
        for y in range(DOWN):
            for x in range(ACROSS): yield (s.m.to_3x3() @ Vector((((x + .5) / ACROSS * 2 - 1) * s.w, (1 - (y + .5) / DOWN * 2) * s.h, -1))).normalized()


def _points(o, dg, n):
    e = o.evaluated_get(dg); me = e.data if o.type == "MESH" else e.to_mesh()
    if not me or not len(me.vertices): return []
    m = e.matrix_world; k = max(1, len(me.vertices) // n); return [m @ v.co for v in list(me.vertices)[::k]][:n + 4]
def top(o, stop=()):
    while o.parent and o.parent.name not in stop: o = o.parent
    return o


class Watch:
    """collects what is wrong over the moments of one shot"""
    def __init__(s, shot, before, show=()):
        s.S = shot; s.sc = shot.sc; s.n = 0; s.show = list(show); s.faces = {}; s.props = {}; s.front = {}; s.arm = {}; s.void = []; s.inside = []
        s.figs = sorted({o.name[:-5] for o in bpy.data.objects if o.name.endswith("_root")}, key=len, reverse=True); s.cast = {f.name: f for f in [x[0] for x in shot.F.values()] + [x[0] for x in shot.P.values()]}
        s.talks = {n for n, (f, k) in shot.F.items() if any(x[2] is not None for x in k)}; s.mood = {n: bool(k) for n, (f, k) in shot.F.items()}
        s.own = {}
        for o in bpy.data.objects: s.own[o.name] = next((f for f in s.figs if o.name.startswith(f + "_") or o.name == f), None)
        for o in bpy.data.objects:      # hair made by the grey-hair program carries no figure name
            if o.name.startswith("hair") and not s.own[o.name] and top(o).name.endswith("_root"): s.own[o.name] = top(o).name[:-5]
        g = {}
        for o in bpy.data.objects:
            if o.name in before or o.type not in MESH or s.own[o.name] or SOFT.search(o.name): continue
            t = o      # the thing it belongs to: the highest parent that is neither part of a figure nor of the room
            while t.parent and t.parent.name not in before and not s.own.get(t.parent.name): t = t.parent
            g.setdefault(stem(t.name), []).append(o)
        for k in s.show:      # SHOW may also name a part of a figure, such as TEEN_mittR
            if not any(x.startswith(k) for x in g): P = [o for o in bpy.data.objects if o.name.startswith(k) and o.type in MESH]; P and g.__setitem__(k, P)
        s.things = g
    def person(s, n): return NAMES.get(n, "a guest" if n.startswith("EXTRA") else n.capitalize())
    def name(s, o):
        f = s.own.get(o.name)
        if not f: return stem(top(o).name) if o.parent and len(stem(top(o).name)) > 2 else stem(o.name)
        part = "hand" if re.search(r"hand|mitt|arch|cup|flat|slab|point|_cap", o.name) else "arm" if re.search("arm|sleeve|elbow", o.name) else "hair" if "hair" in o.name else "head" if re.search("head|face|shown|hat", o.name) else "body"
        return f"{s.person(f)}'s {part}"
    def look(s, t):
        s.n += 1; e = Eye(s.sc); dg = e.dg
        for n, f in s.cast.items():      # faces
            if n not in s.mood: continue
            o = f.faces.get(("shown", False), [None])[0]; r = s.faces.setdefault(n, [])
            if not o or o.hide_render: r.append(None); continue
            P = _points(o, dg, 26); xy = [e.xy(p) for p in P]; inn = [p for p, q in zip(P, xy) if q and 0 <= q[0] <= 1 and 0 <= q[1] <= 1]; hw = f.head.matrix_world.to_3x3() @ Vector((0, -1, 0)); c = sum(P, Vector()) / len(P); turn = hw.normalized().dot((e.o - c).normalized())
            mine = {x.name for x in [f.head, *f.head.children_recursive] if "hair" not in x.name and s.own.get(x.name) == n}; B = [e.blocker(p, mine) for p in inn] if turn > .1 else []; q = [x for x in xy if x]
            box = (min(x[0] for x in q), min(x[1] for x in q), max(x[0] for x in q), max(x[1] for x in q)) if q else None
            r.append(dict(t=t, inn=len(inn) / len(P), turn=turn, free=1 - sum(b is not None for b in B) / max(1, len(B)), by=[s.name(b) for b in B if b], wide=box[2] - box[0] if box else 0, box=box))
        for k, O in s.things.items():      # things made for this shot
            O = [o for o in O if not o.hide_render and o.visible_camera]
            if not O: s.props.setdefault(k, []).append(None); continue
            pic = [o for o in O if any(m.material and m.material.use_nodes and any(n.type == "TEX_IMAGE" for n in m.material.node_tree.nodes) for m in o.material_slots)]; O_ = (pic or O)[:6]; mine = {o.name for o in O}
            P = [p for o in O_ for p in _points(o, dg, max(4, 20 // len(O_)))]; inn = [p for p in P if (lambda q: q and 0 <= q[0] <= 1 and 0 <= q[1] <= 1)(e.xy(p))]; B = [e.blocker(p, mine, .12) for p in inn]
            s.props.setdefault(k, []).append(dict(inn=len(inn) / max(1, len(P)), free=sum(b is None for b in B) / max(1, len(P)), by=[s.name(b) for b in B if b], pic=bool(pic)))
        aim = max(.5, (s.S.tgt.matrix_world.translation - e.o).length); near, void, close = {}, 0, 0      # what stands in front, and how much is empty
        for d in e.grid():
            o, g = e.first(d)
            if o is None: void += 1; continue
            if g < .3: close += 1
            if g < .5 * aim: k = s.own.get(o.name); k = s.person(k) if k else s.name(o); near[k] = near.get(k, 0) + 1
        a = ACROSS * DOWN; s.void.append(void / a); s.inside.append(close / a)
        for k, v in near.items(): s.front.setdefault(k, []).append(v / a)
        for n, f in s.cast.items():      # sleeves
            for q in "LR":
                o = bpy.data.objects.get(f"{f.name}_armm{q}")
                if not o or o.hide_render: continue
                P = _points(o, dg, 60); s.arm.setdefault((n, q), []).append((max((a - b).length for a in P[::3] for b in P[::3]), t))
        return {n: r[-1]["box"] for n, r in s.faces.items() if r[-1] and r[-1]["inn"] > .5 and r[-1]["turn"] > .2 and r[-1]["free"] > .5}
    def faults(s):
        """[(key, sentence)], worst first"""
        out = []; N = max(1, s.n); most = lambda L: max(set(L), key=L.count) if L else "something"; pc = lambda x: f"{round(100 * x)}%"
        add = lambda k, x: out.append((k, x))
        if sum(v > .3 for v in s.inside) / N > .2: add("camera inside", "the camera is inside or touching something")
        if sum(v > .06 for v in s.void) / N > .3: add("empty", f"{pc(max(s.void))} of the picture is empty: the camera looks past the edge of the set")
        main = {s.person(n) for n in s.cast}
        for k, L in sorted(s.front.items(), key=lambda x: -sum(x[1])):
            if k not in main and sum(L) / N > .13: add(f"front {k}", f"{k} stands right in front of the camera and covers {pc(sum(L) / N)} of the picture")
        for n, L in s.faces.items():
            R = [r for r in L if r]; w = s.person(n); seen = [r for r in R if r["inn"] > .85 and r["turn"] > .1 and r["free"] > .6]
            if not R: continue
            some = [r for r in R if r["inn"] > .1]
            if not some: add(f"{w} out", f"{w}'s face is never in the picture"); continue
            if sum(r["inn"] < .85 for r in some) / N > .4: add(f"{w} cropped", f"{w}'s face is cut off by the edge of the picture")
            if sum(r["turn"] <= .1 for r in some) / N > .5: add(f"{w} away", f"{w}'s face is turned away from the camera")
            own = w + "'s hair"; B = [r for r in some if r["turn"] > .1 and r["free"] < .7 and most(r["by"]) != own]      # own hair in front of the face = a side view
            if len(seen) / N < .2 and len(B) / N <= .25 and not any(k.startswith(w) for k, _ in out): add(f"{w} rarely", f"{w}'s face is clearly visible only {pc(len(seen) / N)} of the time")
            if len(B) / N > .25: add(f"{w} blocked", f"{w}'s face is covered by {most([b for r in B for b in r['by']])} ({pc(1 - sum(r['free'] for r in B) / len(B))} of it, {pc(len(B) / N)} of the time)")
            if seen and max(r["wide"] for r in seen) < .09 and n in s.talks: add(f"{w} small", f"{w} speaks but the face is only {pc(max(r['wide'] for r in seen))} of the picture's width")
        for k, L in s.props.items():
            must = any(k.startswith(x) for x in s.show); R = [r for r in L if r]
            if not R: must and add(f"{k} hidden", f"{k} is switched off all the time"); continue
            if len(s.things.get(k, ())) > 40 and not must: continue      # a crowd of small things: bags, cards, snow
            best = max(r["free"] for r in R); mean = sum(r["free"] for r in R) / len(R); pic = any(r["pic"] for r in R)
            if best < .08 and (must or pic): add(f"{k} unseen", f"{k} is never visible" + (f": {most([b for r in R for b in r['by']])} is in front of it" if any(r["by"] for r in R) else ": it is outside the picture"))
            elif (must and best < .6) or (pic and best < .4): add(f"{k} partly", f"{k} never shows more than {pc(best)}" + (f": {most([b for r in R for b in r['by']])} is in front of it" if sum(len(r["by"]) for r in R) > 2 else ": it is cut off by the edge"))
        for k in s.show:
            if not any(x.startswith(k) for x in s.things): add(f"{k} missing", f"{k} is not in this shot")
        for (n, q), L in s.arm.items():
            v = sorted(x[0] for x in L); m = max(L); r = m[0] / v[len(v) // 2]
            if r > 1.35: add(f"{s.person(n)} sleeve", f"{s.person(n)}'s {'left' if q == 'L' else 'right'} sleeve is stretched {r:.1f} times at {m[1]:.1f} s")
        return out

"""contacts.py : what touches or cuts what, on every frame of a built shot (hands, forearms, held props against tables, laptop, set and other people).
run(N, FIG, PROP, M, out) -> contacts.json {pair: {frame: depth}}  depth = how far the moving thing is inside the other (scene units; a head is about 1.1 wide). compare(a, b) prints what is deeper or longer than in the passed test."""
import json, sys
import numpy as np
LIM = .03
def run(N, FIG, PROP, M, out, every=1, most=1500):
    import bpy, time; from mathutils import Vector; from mathutils.bvhtree import BVHTree; t0 = time.time()
    sc = bpy.context.scene; tree = lambda r: [r, *r.children_recursive]; GEO = {}; BV = {}
    soft = lambda o: bool(o.modifiers) or bool(getattr(o.data, "shape_keys", None))
    def geo(o):      # points and faces in the object's own space; read once unless the shape itself can change
        k = (o.name, sc.frame_current if soft(o) and o.animation_data else 0)
        if k not in GEO:
            e = o.evaluated_get(bpy.context.evaluated_depsgraph_get()); me = e.to_mesh(); V = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get("co", V); GEO[k] = (V.reshape(-1, 3), [tuple(p.vertices) for p in me.polygons]); e.to_mesh_clear()
        return k, GEO[k]
    def bvh(o):
        k, (V, F) = geo(o)
        if k not in BV: BV[k] = BVHTree.FromPolygons(V.tolist(), F) if F else None
        return BV[k]
    def box(o): c = np.array([o.matrix_world @ Vector(v) for v in o.bound_box]); return c.min(0), c.max(0)
    act = {a.f.name: a for a in M.CAST.values()}; mov = {}      # name -> (function giving the shown meshes, owner figure, prop)
    for nm, a in act.items():
        for q in "LR": mov[f"{nm}.hand{q}"] = ((lambda f=a.f, q=q: [m for h in f.hands[q].values() if not h.hide_render for m in tree(h) if m.type == "MESH"]), a.f, None); mov[f"{nm}.forearm{q}"] = ((lambda f=a.f, q=q: [m for m in f.elbows[q].children if m.type == "MESH" and not m.hide_render]), a.f, None)
    for k, P in M.PROPS.items(): own = next((e[1].f for e in P["own"] if e[1] not in (None, "path")), None); mov["prop " + k] = ((lambda o=P["obj"]: [m for m in tree(o) if m.type == "MESH" and not m.hide_render]), own, P["obj"])
    body = {nm: {o.name for o in tree(a.f.root)} for nm, a in act.items()}; allp = {o.name for P in M.PROPS.values() for o in tree(P["obj"])}
    sc.frame_set(1); st = [o for o in bpy.data.objects if o.type == "MESH" and not o.hide_render and o.visible_camera and not any(o.name in b for b in body.values()) and o.name not in allp and "bubble" not in o.name.lower() and len(o.data.polygons)]
    ppl = {nm: [bpy.data.objects[x] for x in b if bpy.data.objects[x].type == "MESH"] for nm, b in body.items()}; bb = {o.name: box(o) for o in st}; anim = {o.name for o in st if o.animation_data or any(p.animation_data for p in iter_parents(o))}; res = {}; H0 = {}; near = {}
    for f in range(1, N + 1, every):
        sc.frame_set(f)
        for k, (get, own, prop) in mov.items():
            ms = get()
            if not ms: continue
            A = np.concatenate([(lambda V, W: V @ W[:3, :3].T + W[:3, 3])(geo(o)[1][0], np.array(o.matrix_world)) for o in ms])
            if len(A) > most: A = A[np.linspace(0, len(A) - 1, most).astype(int)]
            lo, hi = A.min(0), A.max(0); who = [o for nm, L in ppl.items() if not own or nm != own.name for o in L if not o.hide_render] if "forearm" not in k else []
            for o in [*st, *who]:
                l, h = bb[o.name] if o.name in bb and o.name not in anim else box(o)
                if (l > hi).any() or (h < lo).any(): continue
                c = A[((A >= l) & (A <= h)).all(1)]
                if not len(c): continue
                T = bvh(o)
                if T is None: continue
                W = o.matrix_world; I = np.array(W.inverted()); sc_ = min(W.to_scale()); d = 0.
                for v in (c @ I[:3, :3].T + I[:3, 3]).tolist():
                    co, no, i, dist = T.find_nearest(v, .5 / max(1e-6, sc_))
                    if co is not None and (Vector(v) - co).dot(no) < 0: d = max(d, dist * sc_)
                if d > .004: res.setdefault(f"{k} | {o.name}", {})[f] = round(d, 3)
            if prop is not None and own is not None:      # a held prop must not slide in the hand
                s = min("LR", key=lambda q: (own.props["hand" + q].matrix_world.translation - prop.matrix_world.translation).length); r = own.props["hand" + s].matrix_world.inverted() @ prop.matrix_world; H0.setdefault(k, r.copy()); near[k] = max(near.get(k, 0.), (r.translation - H0[k].translation).length)
    json.dump(dict(frames=N, pairs=res, slide=near, version=2), open(out, "w"), indent=0)
    for k, v in sorted(res.items(), key=lambda q: -max(q[1].values())):
        m = max(v, key=v.get)
        if v[m] > LIM: print("CONTACT", k, f"deepest {v[m]:.3f} at f{m}, {len(v)} of {N} frames")
    print("CONTACT prop slides in the hand by at most", {k: round(v, 4) for k, v in near.items()} or "-", f"| measured in {time.time() - t0:.0f} s", flush=True); return res
def iter_parents(o):
    while o.parent: o = o.parent; yield o
def compare(a, b, lim=.02):
    """b = new, a = passed"""
    A, B = json.load(open(a)), json.load(open(b)); bad = []; assert A.get("version") == B.get("version"), "measured with different versions of this tool: measure the older one again"
    for k, v in B["pairs"].items():
        o = A["pairs"].get(k, {}); mo, mn = max(o.values(), default=0.), max(v.values())
        if mn > mo + lim: m = max(v, key=v.get); bad.append((k, f"now {mn} at f{m} ({len(v)} frames), passed {mo}"))
    return bad
if __name__ == "__main__" and sys.argv[1] != "measure": [print(*q) for q in compare(*sys.argv[1:3])] or print("nothing deeper than in the passed test")

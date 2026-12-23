"""tuck2.py : after the bake, only in the given frames: what stands outside the cuff is tucked into the sleeve opening like in tuck.py, but on a finer wrist mesh and with the displacement smoothed, so the big flat hand shape gets no nicks.
Fingers, grip, movement, props and camera stay. One shape key per frame."""
import bpy, bmesh, numpy as np
from tuck import outside, sm, HX, HY, Z0, R
def fine(me, z=-.60, size=.05):
    bm = bmesh.new(); bm.from_mesh(me)
    for _ in range(4):
        es = [e for e in bm.edges if e.calc_length() > size and max(v.co.z for v in e.verts) > z]
        if not es: break
        bmesh.ops.subdivide_edges(bm, edges=es, cuts=1, use_grid_fill=True)
    bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4]); bm.to_mesh(me); bm.free(); me.update()
def bend(leo, frames, side="R", IN=.06, BAND=.24, its=12):
    sc = bpy.context.scene; done = {}; ready = {}
    for f in frames:
        sc.frame_set(f); o = next((o for o in leo.hands[side].values() if not o.hide_render), None)
        if o is None: continue
        m = np.array(leo.elbows[side].matrix_world.inverted() @ o.matrix_world)
        def get(me): src = me.shape_keys.key_blocks[0].data if me.shape_keys else me.vertices; v = np.empty(len(me.vertices) * 3); src.foreach_get("co", v); return v.reshape(-1, 3)
        p = get(o.data) @ m[:3, :3].T + m[:3, 3]
        if not ((outside(p) > .002) & (p[:, 2] > Z0 + .002)).any(): continue
        if o.name not in ready:
            n0 = len(o.data.vertices)
            if o.data.users > 1: o.data = o.data.copy()
            if not o.data.shape_keys: fine(o.data); o.shape_key_add(name="Basis", from_mix=False)
            e = np.array([x.vertices for x in o.data.edges]); ready[o.name] = (e, np.maximum(1, np.bincount(e.ravel(), minlength=len(o.data.vertices)))); print("SOUNDS finer wrist", o.name, n0, "->", len(o.data.vertices))
        v = get(o.data); p = v @ m[:3, :3].T + m[:3, 3]; e, deg = ready[o.name]; h = np.array([HX, HY]) - IN - R
        def clamp(q): core = np.clip(q[:, :2], -h, h); r = q[:, :2] - core; L = np.hypot(r[:, 0], r[:, 1]); return core + r * np.minimum(1, R / np.maximum(L, 1e-9))[:, None]
        w = sm((p[:, 2] - Z0 + BAND) / BAND)[:, None]; d = (clamp(p) - p[:, :2]) * w; hard = p[:, 2] > Z0 - .02
        for _ in range(its):
            a = np.zeros_like(d); np.add.at(a, e[:, 0], d[e[:, 1]]); np.add.at(a, e[:, 1], d[e[:, 0]]); d = .5 * d + .5 * a / deg[:, None]; q = p.copy(); q[:, :2] += d; d[hard] = (clamp(q) - p[:, :2])[hard]
        new = p.copy(); new[:, :2] += d; i = np.linalg.inv(m); co = new @ i[:3, :3].T + i[:3, 3]; k = o.shape_key_add(name=f"tuck{f}", from_mix=False); k.data.foreach_set("co", co.ravel()); c = (outside(new) > .002) & (new[:, 2] > Z0 + .002); done[f] = (o.name, round(float(np.abs(co - v).max()), 3), int(c.sum()))
        for x_, val in ((f - 1, 0.), (f, 1.), (f + 1, 0.)): k.value = val; k.keyframe_insert("value", frame=x_)
    for o in leo.hands[side].values():
        if o.data.shape_keys and o.data.shape_keys.animation_data:
            a = o.data.shape_keys.animation_data.action; cs = getattr(a, "fcurves", None) or [c for l in a.layers for s in l.strips for b in s.channelbags for c in b.fcurves]
            for c in cs:
                for kp in c.keyframe_points: kp.interpolation = "LINEAR"
    print("SOUNDS tucked, fine (frame: shape, largest move, points still outside)", done)

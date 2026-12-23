"""tuck.py : after the bake. In every frame where the hand's wrist end stands outside the cuff, exactly that part is tucked into the sleeve opening (one shape key per frame, only for the hand shape seen in that frame).
Movement, grips, props, camera untouched; frames without a fault keep the old hand to the last point. A wrist bent more than 45-60 degrees lies in FRONT of the cuff and is left alone."""
import bpy, numpy as np
HX, HY, Z0, R = .340, .410, -.697, .07; IN, BAND, LO, HI = .045, .10, 45., 60.
sm = lambda u: (lambda k: k * k * (3 - 2 * k))(np.clip(u, 0, 1))
def outside(p, g=0.): d = np.abs(p[:, :2]) - [HX - R, HY - R]; return np.hypot(np.maximum(d[:, 0], 0), np.maximum(d[:, 1], 0)) + np.minimum(d.max(1), 0) - R + g
def tuck(leo, n, frames=None, sides="LR", IN=IN, BAND=BAND, LO=LO, HI=HI):
    sc = bpy.context.scene; done = {}
    for f in range(1, n + 1):
        sc.frame_set(f)
        for q in sides:
            o = next((o for o in leo.hands[q].values() if not o.hide_render), None)
            if o is None or (frames and f not in frames): continue
            me = o.data; k0 = me.shape_keys.key_blocks[0].data if me.shape_keys else me.vertices; v = np.empty(len(me.vertices) * 3); k0.foreach_get("co", v); v = v.reshape(-1, 3)
            m = np.array(leo.elbows[q].matrix_world.inverted() @ o.matrix_world); p = v @ m[:3, :3].T + m[:3, 3]; ax = m[:3, 2] / np.linalg.norm(m[:3, 2]); ang = float(np.degrees(np.arccos(np.clip(ax[2], -1, 1)))); g = 1 - float(sm((ang - LO) / (HI - LO)))
            if g <= 0 or not ((outside(p) > .002) & (p[:, 2] > Z0 + .002)).any(): continue
            h = np.array([HX, HY]) - IN - R; core = np.clip(p[:, :2], -h, h); r = p[:, :2] - core; L = np.hypot(r[:, 0], r[:, 1]); t = core + r * np.minimum(1, R / np.maximum(L, 1e-9))[:, None]; w = sm((p[:, 2] - Z0 + BAND) / BAND) * g; new = p.copy(); new[:, :2] += (t - p[:, :2]) * w[:, None]; i = np.linalg.inv(m); co = new @ i[:3, :3].T + i[:3, 3]
            if me.users > 1: o.data = me.copy(); me = o.data
            if not me.shape_keys: o.shape_key_add(name="Basis", from_mix=False)
            k = o.shape_key_add(name=f"tuck{f}", from_mix=False); k.data.foreach_set("co", co.ravel()); done.setdefault(q, {})[f] = (round(float(np.abs(co - v).max()), 3), round(ang))
            for x, val in ((f - 1, 0.), (f, 1.), (f + 1, 0.)): k.value = val; k.keyframe_insert("value", frame=x)
    for q in sides:
        for o in leo.hands[q].values():
            if o.data.shape_keys and o.data.shape_keys.animation_data:
                a = o.data.shape_keys.animation_data.action; cs = getattr(a, "fcurves", None) or [c for l in a.layers for s in l.strips for b in s.channelbags for c in b.fcurves]
                for c in cs:
                    for kp in c.keyframe_points: kp.interpolation = "LINEAR"
    print("SOUNDS tucked wrist (frame: largest move, bend)", done)

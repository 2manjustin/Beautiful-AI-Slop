"""the part of the hand that sits inside the sleeve gets slimmer, so its corners cannot come through the cuff (all hand shapes, before the bake: in-between shapes follow)"""
import numpy as np
W = (-.25, .4)
def slim(leo, z1=W[0], k=W[1]):
    for q in "LR":
        for kind, o in leo.hands[q].items():
            o.data = o.data.copy(); me = o.data; n = len(me.vertices); v = np.empty(n * 3); me.vertices.foreach_get("co", v); v = v.reshape(-1, 3); u = np.clip((v[:, 2] - z1) / (.106 - z1), 0, 1); u = u * u * (3 - 2 * u); v[:, :2] *= (1 - (1 - k) * u)[:, None]; me.vertices.foreach_set("co", v.ravel()); me.update()
        print("SOUNDS slim wrist", q, sorted(leo.hands[q]))

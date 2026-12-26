"""face_mix.py EXPORT_SHOTS GRADED_ROOT [SHOT ...] [--do] : pictures whose two moments show different eyes (both faces half visible) become a copy of the next picture.
Reads the face per moment from scene.json. Changes of the mouth alone (speech) stay. Shots joined from one moment only must be left out. Run after post11.py and after14.py."""
import json, os, shutil, sys
import numpy as np
a = [x for x in sys.argv[1:] if x != "--do"]; do = "--do" in sys.argv; ex, gr = a[:2]; total = 0
for s in a[2:] or sorted(os.listdir(ex)):
    p = f"{ex}/{s}/scene.json"; g = f"{gr}/{s}/graded"
    if not (os.path.exists(p) and os.path.isdir(g)): continue
    J = json.load(open(p)); n = len(J["tm"]) // 2; blob = np.memmap(f"{ex}/{s}/blob.bin", np.uint8, "r"); bad = set()
    def eyes(i):
        im = J["images"][i]; o, l = im["data"]; return np.asarray(blob[o:o + l]).reshape(im["hh"], im["w"], 4)[:, :, :3].astype(np.int16)
    for q in J["parts"]:
        z = q.get("imgseq")
        if "shown" not in q["name"] or not z: continue
        for k in range(n):
            i, j = z[2 * k], z[2 * k + 1]
            if i == j: continue
            d = np.abs(eyes(i) - eyes(j)).max(2) > 60; y = np.nonzero(d.any(1))[0]; h = d.shape[0]
            if not len(y): continue
            rows = d.sum(1); top, low = rows[:h // 2].sum(), rows[h // 2:].sum()
            bad.add((k + 1, int(top), int(low)))
    ks = sorted(bad); print(s, n, ks)
    if do:
        for k, t, l in ks[::-1]:
            if t < 150: continue      # only the lower half changes: the mouth
            src = k + 1 if k < n else k - 1; shutil.copyfile(f"{g}/{src:04d}.png", f"{g}/{k:04d}.png"); total += 1
print("replaced", total)

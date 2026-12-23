"""post_soft.py: the grade 'look' of BEAUTY/post.py with less glow, for shots whose brightest thing is a face or white hair (Ep 3 s5b, reviewer aa8e9e274dba0b945 2026-12-22 23:17).
gain = brightness before the grade. post.py itself stays unchanged; all other shots keep 'post:look'."""
import os, sys
sys.path.append("D:/AI slop for claude/render_work/swarm/look4/BEAUTY")
import numpy as np, post
from PIL import Image
S = dict(a=dict(bloom=.10, wide=.04, gain=.95), b=dict(bloom=.10, wide=.04, gain=.97), c=dict(bloom=.16, wide=.06, gain=.95))
def grade(src, dst, level="a", seed=0):
    k = S[level]; post.K["soft_" + level] = {**post.K["look"], "bloom": k["bloom"], "wide": k["wide"]}; t = dst + ".in.png"
    a = np.asarray(Image.open(src).convert("RGB"), np.float32) * k["gain"]; Image.fromarray((a + .5).clip(0, 255).astype(np.uint8)).save(t, compress_level=1)
    try: post.grade(t, dst, "soft_" + level, seed)
    finally: os.remove(t)

#!/bin/bash
cd "$(dirname "$0")/.."; P=/c/Users/justi/.cache/brick-sitcom/venv/Scripts/python.exe; export BRICK_GPU=1
for s in 32 48 256; do for f in 40 41; do bash ../gpu.sh $P clip_f1.py render mo/c1_final.blend mo/noise_$s 1080 $s $f $f 1 2>&1 | grep "REND\|rror:"; done; done
$P - <<'Q'
from PIL import Image
import numpy as np, glob
R=lambda s,k: np.asarray(Image.open(sorted(glob.glob(f'mo/noise_{s}/*.png'))[k]).convert('RGB')).astype(float)
for s in (32,48):
    e=[np.abs(R(s,k)-R(256,k)) for k in (0,1)]; d=(R(s,1)-R(s,0))-(R(256,1)-R(256,0)); print(f'NOISE {s} samples: error against 256 = {np.mean([q.mean() for q in e]):.3f} of 255, 99 % below {np.percentile(e[0],99):.1f}; frame-to-frame flicker beyond the true motion {np.abs(d).mean():.3f}')
Q
echo NOISE-END

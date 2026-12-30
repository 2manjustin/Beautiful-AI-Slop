"""crop.py: punch-ins that lift the laptop screens above the caption row. shot: zoom, x anchor 0..1, y anchor (1 = keep the bottom), zoom at the end"""
import glob, os, shutil
from PIL import Image
from concurrent.futures import ProcessPoolExecutor
C = dict(i1=(1.13, .1, 1, 1.13), i3=(1.13, .30, 1, 1.13), j1=(1.28, 1., .55, 1.28), j2=(1.13, .5, 1, 1.13))
def one(a):
    p, o, z, ax, ay = a; w, h = 1080 / z, 1920 / z; x, y = (1080 - w) * ax, (1920 - h) * ay
    Image.open(p).convert('RGB').resize((1080, 1920), Image.LANCZOS, box=(x, y, x + w, y + h)).save(o, compress_level=1)
J = []
for s, (z0, ax, ay, z1) in C.items():
    d = f'/tmp/e25b/film/{s}'
    if os.path.islink(d): os.unlink(d)
    os.makedirs(d + '/graded', exist_ok=True); F = sorted(glob.glob(f'/tmp/e25/film/{s}/graded/*.png'))
    J += [(p, f'{d}/graded/{os.path.basename(p)}', z0 + (z1 - z0) * i / (len(F) - 1), ax, ay) for i, p in enumerate(F)]
with ProcessPoolExecutor(4) as e: list(e.map(one, J))

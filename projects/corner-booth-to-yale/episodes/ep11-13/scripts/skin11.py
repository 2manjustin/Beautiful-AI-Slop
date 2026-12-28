"""skin11.py DIR R G B -> brightens skin only (face, hands) in finished pictures of a shot lit from behind. Works from the untouched pictures in DIR_raw (made at the first run; delete that folder after a new grade)."""
import sys, os, glob, shutil
import numpy as np
from PIL import Image, ImageFilter
from multiprocessing import Pool
D = sys.argv[1].rstrip("/"); G = [float(v) for v in sys.argv[2:5]]
def one(f):
    im = Image.open(f"{D}_raw/{f}").convert("RGB"); a = np.asarray(im, np.float32); r, g, b = a[..., 0], a[..., 1], a[..., 2]; q = np.maximum(r, 1); c, h = (r - b) / q, g / q
    m = (r > 85) & (r < 226) & (c > .27) & (c < .56) & (h > .62) & (h < .87); m = Image.fromarray((m * 255).astype(np.uint8)).filter(ImageFilter.MedianFilter(9)).filter(ImageFilter.GaussianBlur(2.5)); m = np.asarray(m, np.float32)[..., None] / 255
    y = a * np.array(G, np.float32); y = np.where(y > 225, 225 + 30 * np.tanh((y - 225) / 30), y); w = np.clip((b - 150) / 50, 0, 1)[..., None]; a = a * (1 - w + w * np.array((.96, .90, .92), np.float32))      # white bags: a little calmer, no green
    Image.fromarray(np.clip(a * (1 - m) + y * m, 0, 255).astype(np.uint8)).save(f"{D}/{f}", compress_level=1)
if __name__ == "__main__":
    if not os.path.isdir(D + "_raw"): shutil.rmtree(D + "_raw", ignore_errors=True); os.rename(D, D + "_raw"); os.makedirs(D)
    F = [os.path.basename(f) for f in sorted(glob.glob(D + "_raw/*.png"))]
    with Pool(4) as p: p.map(one, F)

"""Snow Day shot e2: the filmed hands came out paler than the face. Tints only the two hands to the face color.
hands_e2.py IN_DIR OUT_DIR"""
import sys, glob, os, numpy as np
from PIL import Image, ImageFilter
from scipy import ndimage as N
A, B = sys.argv[1:3]; os.makedirs(B, exist_ok=True)
for p in sorted(glob.glob(A + "/*.png")):
    im = Image.open(p).convert("RGB"); a = np.asarray(im); h = im.convert("HSV"); H, S, V_ = [np.asarray(c).astype(int) for c in h.split()]
    skin = (H >= 13) & (H <= 32) & (S >= 55) & (S <= 150) & (V_ >= 95); purple = (H >= 175) & (H <= 212) & (S >= 90) & (V_ >= 60)
    skin = N.binary_opening(skin, iterations=3); lab, n = N.label(skin); near = N.binary_dilation(purple, iterations=9); m = np.zeros(skin.shape, bool)
    if n:
        size = np.bincount(lab.ravel()); touch = np.bincount(lab[near & skin].ravel(), minlength=n + 1); cnt = [i for i in range(1, n + 1) if 500 < size[i] < 40000 and touch[i] > 60]
        m = np.isin(lab, cnt)
    m = N.binary_closing(m, iterations=8); m = N.binary_dilation(m, iterations=3)
    k = np.asarray(Image.fromarray((m * 255).astype("uint8")).filter(ImageFilter.GaussianBlur(2.5)))[..., None] / 255.
    sk = ((H >= 8) & (H <= 40) & (S > 40) & ~purple)[..., None]; g = np.array([.84, .67, .64]); o = a * (1 - k * sk * (1 - g)); Image.fromarray(o.clip(0, 255).astype("uint8")).save(B + "/" + os.path.basename(p), compress_level=1)

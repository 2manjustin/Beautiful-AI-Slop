"""post: small lantern bloom, warm lift, soft vignette"""
import numpy as np
from PIL import Image, ImageFilter


def grade(src, dst, bloom=.42, vig=.22, warm=(1.01, 1.0, .99), gain=1.0, contrast=.08, sat=.90, lift=0.0):
    im = Image.open(src).convert("RGB"); a = np.asarray(im).astype(np.float32) / 255; h, w, _ = a.shape; a = a * gain
    hi = np.clip((a.max(-1, keepdims=True) - .80) / .20, 0, 1) * a; hi = Image.fromarray((np.clip(hi, 0, 1) * 255).astype(np.uint8))
    for r, k in ((.010, .5), (.035, .5)): a = a + bloom * k * np.asarray(hi.filter(ImageFilter.GaussianBlur(w * r))).astype(np.float32) / 255 * np.array([1, .72, .5])
    a = np.clip(a * np.array(warm), 0, 1); a = a + contrast * (a - a * a) * (2 * a - 1)
    L = a @ np.array([.3, .59, .11]); a = np.clip(L[..., None] + sat * (a - L[..., None]), 0, 1)
    a = a + lift * (1 - a) ** 3 * np.array([1.25, .95, .70])      # warm haze in the blacks
    yy, xx = np.mgrid[0:h, 0:w]; q = np.sqrt(((xx - w / 2) / (w / 2)) ** 2 + ((yy - h / 2) / (h / 2)) ** 2) / 1.414
    a = a * (1 - vig * np.clip((q - .4) / .6, 0, 1) ** 1.6)[..., None]; Image.fromarray((np.clip(a, 0, 1) * 255 + .5).astype(np.uint8)).save(dst)

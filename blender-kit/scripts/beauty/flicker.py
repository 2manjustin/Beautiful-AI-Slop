"""flicker.py DIR_BASE DIR_LOOK : how unsteady is a picture that should be steady? For every pixel the second difference over three frames (steady movement cancels out), looked at in 8x8 fields on the still parts. Prints base and look."""
import sys, glob, numpy as np
from PIL import Image
def m(d):
    A = np.stack([np.asarray(Image.open(p).convert("RGB"), np.float32).mean(-1) for p in sorted(glob.glob(d + "/*.png"))]); n, h, w = A.shape; B = A[:, :h // 8 * 8, :w // 8 * 8].reshape(n, h // 8, 8, w // 8, 8).mean((2, 4)); D = abs(B[2:] - 2 * B[1:-1] + B[:-2]); g = A.mean((1, 2)); s = np.median(D, 0); return dict(frames=n, fields_median=round(float(np.median(D)), 3), fields_p95=round(float(np.percentile(D, 95)), 3), fields_p99=round(float(np.percentile(D, 99)), 3), whole_picture_jump=round(float(abs(g[2:] - 2 * g[1:-1] + g[:-2]).max()), 3), worst=[int(x) * 8 for x in np.unravel_index(s.argmax(), s.shape)][::-1], worst_val=round(float(s.max()), 2))
for d in sys.argv[1:]: print(d, m(d))

"""compare.py OLD_RAW NEW_RAW OUT.jpg [every]   are two filmings of one shot the same picture? Prints numbers, saves first, middle and last picture as old | new | difference x8.
mean = average difference of all colours (0 to 255); over8 = part of the picture where a colour differs by more than 8; next = the same mean between two neighbouring OLD pictures, to compare with"""
import glob, sys
import numpy as np
from PIL import Image


def load(p): return np.asarray(Image.open(p).convert("RGB")).astype(np.int16)


def main(old, new, out, every=4):
    A, B = (sorted(glob.glob(d + "/[0-9]*.png")) for d in (old, new))
    if len(A) != len(B) or not A: sys.exit(f"STOP: {len(A)} old and {len(B)} new pictures")
    M = []; O = []; N = []; keep = {0, len(A) // 2, len(A) - 1}; rows = []
    for k in sorted({*range(0, len(A), every), *keep}):
        a, b = load(A[k]), load(B[k]); d = np.abs(a - b); M.append(d.mean()); O.append((d.max(2) > 8).mean()); N += [np.abs(a - load(A[k + 1])).mean()] if k + 1 < len(A) else []
        if k in keep: rows.append(np.concatenate([a, b, np.clip(d * 8, 0, 255)], 1).astype(np.uint8))
    im = Image.fromarray(np.concatenate(rows, 0)); im.resize((im.width // 2, im.height // 2), Image.LANCZOS).save(out, quality=90)
    print(f"{out}: {len(A)} pictures, {len(M)} compared | mean {np.mean(M):.2f}, worst {max(M):.2f} | over8 {np.mean(O) * 100:.2f} %, worst {max(O) * 100:.2f} % | next {np.mean(N) if N else 0:.2f}")


if __name__ == "__main__": main(*sys.argv[1:4], *(map(int, sys.argv[4:5]))) if len(sys.argv) > 3 else sys.exit(__doc__)

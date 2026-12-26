"""join.py WORK SHOT..   Studio pictures -> the moments of one frame averaged in linear light (motion blur) -> WORK/joined/ID.zip (JPEG 97, no colour change; the grade follows later). Unfinished shots are refused"""
import glob, io, json, os, sys, zipfile
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from PIL import Image
import state
x = np.arange(256) / 255; LUT = np.where(x <= .04045, x / 12.92, ((x + .055) / 1.055) ** 2.4).astype(np.float32)


def one(g):
    if len(g) == 1: im = Image.open(g[0]).convert("RGB")
    else: a = sum(LUT[np.asarray(Image.open(p).convert("RGB"))] for p in g) / len(g); im = Image.fromarray((np.where(a <= .0031308, a * 12.92, 1.055 * np.maximum(a, 1e-9) ** (1 / 2.4) - .055) * 255 + .5).astype(np.uint8))
    b = io.BytesIO(); im.save(b, "JPEG", quality=97, subsampling=0); return b.getvalue()


def joined(W, s):
    """is the zip made from the present pictures?"""
    try: return json.loads(zipfile.ZipFile(f"{W}/joined/{s}.zip").comment)["stamp"] == state.stamp(W, s)
    except (OSError, ValueError, KeyError, zipfile.BadZipFile): return False


def main(W, shots):
    os.makedirs(W + "/joined", exist_ok=True)
    with ProcessPoolExecutor(3) as ex:
        for s in shots:
            if joined(W, s): continue
            if not state.done(W, s, "full"): sys.exit(f"STOP: {s} is not completely filmed, {state.missing(W, s)} pictures are missing")
            n = state.load(f"{W}/shots/{s}/scene.json").get("sub") or 1; L = sorted(glob.glob(f"{W}/shots/{s}/raw/*.png")); R = list(ex.map(one, [L[k:k + n] for k in range(0, len(L), n)], chunksize=2)); t = f"{W}/joined/{s}.zip"
            with zipfile.ZipFile(t + ".part", "w") as z:
                for i, b in enumerate(R, 1): z.writestr(f"{i:04d}.jpg", b)
                z.comment = json.dumps(dict(stamp=state.stamp(W, s))).encode()
            os.replace(t + ".part", t); print("JOINED", s, len(R), "frames of", n, "moments", flush=True)


if __name__ == "__main__": main(sys.argv[1].rstrip("/\\"), sys.argv[2:])

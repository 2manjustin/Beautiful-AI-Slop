"""side_by_side.py pair OUT.jpg REFERENCE NEW [x0,y0,x1,y1 ...]  : reference left, new picture right, same height; each box (parts from 0 to 1 of the picture) is added below, enlarged on both
side_by_side.py sheet OUT.jpg FOLDER_OR_FILM [HOW_MANY=24] [FIRST-LAST] : numbered frames spread over the shot; HOW_MANY=all shows every frame
The pictures are for a person or reviewer to look at. The colour line it prints is only a hint."""
import sys, os, re, glob, subprocess, tempfile
import numpy as np
from PIL import Image, ImageDraw
def pair(out, a, b, *boxes):
    A, B = (Image.open(p).convert("RGB") for p in (a, b)); g = 8; H = 960 if A.height >= A.width else 540; R = [[im.resize((round(im.width * H / im.height), H), Image.LANCZOS) for im in (A, B)]]
    for q in boxes:
        x0, y0, x1, y1 = map(float, q.split(",")); r = []
        for im, big in zip((A, B), R[0]): c = im.crop((int(x0 * im.width), int(y0 * im.height), int(x1 * im.width), int(y1 * im.height))); k = min(big.width / c.width, H / c.height); r.append(c.resize((max(1, round(c.width * k)), max(1, round(c.height * k))), Image.LANCZOS))
        R.append(r)
    w = max(r[0].width for r in R); S = Image.new("RGB", (w + g + max(r[1].width for r in R), sum(max(i.height for i in r) + g for r in R)), (20, 20, 20)); y = 0
    for r in R: S.paste(r[0], (0, y)); S.paste(r[1], (w + g, y)); y += max(i.height for i in r) + g
    d = ImageDraw.Draw(S)
    for t, x in (("REFERENCE", 6), ("NEW", w + g + 6)): d.rectangle((x - 4, 2, x + 130, 28), fill=(0, 0, 0)); d.text((x, 4), t, fill=(255, 220, 90), font_size=20)
    S.save(out, quality=93); m = [np.asarray(i.resize((96, 96), Image.BOX), float).mean((0, 1)).round(1).tolist() for i in (A, B)]; print("PAIR", out, "| average colour reference", m[0], "new", m[1])
def sheet(out, src, n="24", span=None):
    with tempfile.TemporaryDirectory(dir=os.path.dirname(os.path.abspath(out))) as t:
        if not os.path.isdir(src): subprocess.run(["ffmpeg", "-v", "error", "-i", src, "-vf", "scale=432:-2", "-fps_mode", "passthrough", t + "/%05d.jpg"], check=True); src = t
        F = sorted((int(m[1]), p) for p in glob.glob(src + "/*") if (m := re.search(r"(\d+)\.(?:png|jpg|jpeg)$", p, re.I))); F or sys.exit("no pictures found")
        if span: a, b = map(int, span.split("-")); F = [q for q in F if a <= q[0] <= b]
        k = len(F) if n == "all" else min(int(n), len(F)); I = [F[round(i * (len(F) - 1) / max(1, k - 1))] for i in range(k)]; s = Image.open(I[0][1]).size; w = 240 if s[1] >= s[0] else 480; h = round(w * s[1] / s[0]); c = 1920 // w; S = Image.new("RGB", (w * c, h * -(-k // c)), (20, 20, 20)); d = ImageDraw.Draw(S)
        for i, (f, p) in enumerate(I): x, y = i % c * w, i // c * h; S.paste(Image.open(p).convert("RGB").resize((w, h), Image.LANCZOS), (x, y)); d.rectangle((x, y, x + 46, y + 20), fill=(0, 0, 0)); d.text((x + 4, y + 2), str(f), fill=(255, 220, 90), font_size=16)
    S.save(out, quality=92); print("SHEET", out, k, "of", len(F), "frames")
if __name__ == "__main__":
    a = sys.argv[1:]
    if len(a) < 3 or a[0] not in ("pair", "sheet"): sys.exit(__doc__)
    (pair if a[0] == "pair" else sheet)(*a[1:])

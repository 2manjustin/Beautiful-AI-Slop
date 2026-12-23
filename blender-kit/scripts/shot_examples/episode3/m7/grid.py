import sys; from PIL import Image, ImageDraw
d, out, n, w = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4]); F = [int(x) for x in sys.argv[5].split(",")]; B = [int(x) for x in sys.argv[6].split(",")] if len(sys.argv) > 6 else [0, 0, 432, 768]; h = w * (B[3] - B[1]) // (B[2] - B[0]); S = Image.new("RGB", (n * w, -(-len(F) // n) * h))
for i, f in enumerate(F): im = Image.open(f"{d}/motion/{f:04d}.png").convert("RGB").crop(B).resize((w, h), Image.LANCZOS); ImageDraw.Draw(im).text((4, 4), str(f), fill="yellow"); S.paste(im, (i % n * w, i // n * h))
S.save(out, quality=93)

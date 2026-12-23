import sys; from PIL import Image, ImageDraw
I = []
for p in sys.argv[2:]: im = Image.open(p).convert("RGB").resize((405, 720)); ImageDraw.Draw(im).text((5, 5), p[-22:], fill="yellow"); I.append(im)
S = Image.new("RGB", (405 * len(I), 720)); [S.paste(i, (405 * n, 0)) for n, i in enumerate(I)]; S.save(sys.argv[1], quality=93)

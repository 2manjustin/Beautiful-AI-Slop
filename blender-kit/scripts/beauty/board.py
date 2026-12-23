"""board.py OUT.jpg WIDTH FILE [FILE..] : pictures side by side"""
import sys
from PIL import Image
w = int(sys.argv[2]); I = [Image.open(f).convert("RGB") for f in sys.argv[3:]]; I = [i.resize((w, round(i.height * w / i.width)), Image.LANCZOS) for i in I]; S = Image.new("RGB", (w * len(I) + 8 * (len(I) - 1), max(i.height for i in I))); [S.paste(i, (k * (w + 8), 0)) for k, i in enumerate(I)]; S.save(sys.argv[1], quality=93)

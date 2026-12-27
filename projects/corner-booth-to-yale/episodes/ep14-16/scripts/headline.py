"""headline.py EP : the headline of the first 3.5 seconds as a picture (two lines, white over yellow, black edge) -> assets/headline_epNN.png"""
import os, sys, importlib
from PIL import Image, ImageDraw, ImageFont
H = os.path.dirname(os.path.abspath(__file__))
def draw(ep, lines, colors=("#FFFFFF", "#FFD21F"), size=104, width=950):
    F = next(p for p in ("/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf", H + "/../../ep11-13/fonts/Inter-ExtraBold.otf", H + "/../fonts/Inter-ExtraBold.otf") if os.path.exists(p))
    f = ImageFont.truetype(F, size)
    size = min(size, int(size * (width - 30) / max(f.getlength(l) for l in lines))); f = ImageFont.truetype(F, size); step = round(size * 1.08)
    im = Image.new("RGBA", (width, step * len(lines) + 40), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    for i, (l, c) in enumerate(zip(lines, colors)): d.text((width / 2, 20 + step * (i + .5)), l, font=f, fill=c, anchor="mm", stroke_width=round(size * .11), stroke_fill="#120A06")
    out = f"{H}/../assets/headline_ep{ep}.png"; im.save(out); return os.path.abspath(out)
if __name__ == "__main__":
    ep = sys.argv[1]; k = importlib.import_module("mk_ep" + ep); print(draw(ep, k.HEAD))

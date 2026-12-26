"""cover.py OUT.jpg SRC.png Y0 "LINE 1" "LINE 2" [zoom cx cy bright]   same lettering as the covers of Episodes 7 to 10"""
import os, sys
from PIL import Image, ImageDraw, ImageFont, ImageEnhance, ImageFilter
out, src, y0, a, b = sys.argv[1:6]; z, cx, cy, br = [float(x) for x in (sys.argv[6:] + ["1", ".5", ".5", "1.04"][len(sys.argv) - 6:])]
W, H = 1080, 1920; F = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + "/fonts/Inter-ExtraBold.otf"
im = Image.open(src).convert("RGB"); w, h = im.width / z, im.height / z; x, y = min(max(0, cx * im.width - w / 2), im.width - w), min(max(0, cy * im.height - h / 2), im.height - h)
im = im.crop((int(x), int(y), int(x + w), int(y + h))).resize((W, H), Image.LANCZOS)
im = ImageEnhance.Brightness(ImageEnhance.Contrast(ImageEnhance.Color(im).enhance(1.12)).enhance(1.07)).enhance(br)
g = Image.new("L", (1, H)); [g.putpixel((0, q), int(150 * max(0, 1 - q / 700))) for q in range(H)]; im.paste((8, 6, 10), (0, 0), g.resize((W, H)))
s = 150
while max(ImageFont.truetype(F, s).getlength(t) for t in (a, b)) > 900: s -= 2
f = ImageFont.truetype(F, s); L = Image.new("RGBA", (W, H)); d = ImageDraw.Draw(L)
for i, (t, c) in enumerate(((a, "#FFFFFF"), (b, "#FFD93B"))): d.text((W / 2, int(y0) + i * s * 1.08), t, font=f, fill=c, anchor="mt", stroke_width=20, stroke_fill="#0E0C10")
sh = Image.new("RGBA", (W, H)); sh.paste((0, 0, 0, 170), (0, 10), L.split()[3]); im = im.convert("RGBA"); im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(12))); im.alpha_composite(L); im.convert("RGB").save(out, quality=93)

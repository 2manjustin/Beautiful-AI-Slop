"""Generate two crisp 1024x1024 square profile pictures for YouTube & Instagram
from caption-free graded v5 Blender frames (Leo straight-on + 3/4 glowing laptop).
"""
from pathlib import Path
from PIL import Image, ImageDraw

GRADED = Path("export/_work/antigravity_studio_v5/graded")
OUT = Path("export")

# Option A: Shot 9 Leo warm smile with cyan laptop glow (pick smiling frame)
img_a = Image.open(GRADED / "frame_1320.jpg").convert("RGB")
w, h = img_a.size
crop_a = img_a.crop((int(w * 0.14), int(h * 0.20), int(w * 0.94), int(h * 0.20) + int(w * 0.80)))
pfp_a = crop_a.resize((1024, 1024), Image.LANCZOS)
pfp_a.save(OUT / "pfp_leo_option_a.png")

# Option B: Shot 3 Leo straight-on smiling in royal-blue varsity jacket
img_b = Image.open(GRADED / "frame_0395.jpg").convert("RGB")
crop_b = img_b.crop((int(w * 0.12), int(h * 0.14), int(w * 0.88), int(h * 0.14) + int(w * 0.76)))
pfp_b = crop_b.resize((1024, 1024), Image.LANCZOS)
pfp_b.save(OUT / "pfp_leo_option_b.png")

# Side-by-side preview with circular crop mask guide
prev = Image.new("RGB", (1100, 560), (20, 20, 26))
for i, p in enumerate((pfp_a, pfp_b)):
    th = p.resize((512, 512), Image.LANCZOS)
    prev.paste(th, (24 + i * 540, 24))
    d = ImageDraw.Draw(prev)
    d.ellipse([24 + i * 540, 24, 24 + i * 540 + 512, 24 + 512], outline=(255, 224, 102), width=5)
prev.save(OUT / "pfp_preview.jpg", quality=92)
print("SAVED: export/pfp_leo_option_a.png, export/pfp_leo_option_b.png, export/pfp_preview.jpg")

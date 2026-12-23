"""Generate crisp painted 2D PNG textures for Blender 5.3 Roblox-style characters & props."""

from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

OUT = Path("blender_ep1/textures")
OUT.mkdir(parents=True, exist_ok=True)


def get_font(size: int, bold: bool = True):
    candidates = [
        r"C:\Windows\Fonts\ariblk.ttf",
        r"C:\Windows\Fonts\arialbd.ttf",
        r"C:\Windows\Fonts\impact.ttf",
    ]
    for path in candidates:
        if Path(path).exists():
            return ImageFont.truetype(path, size)
    return ImageFont.load_default()


def make_face(filename: str, bg=(242, 204, 172), expr="determined", bags=False, wrinkles=False, blush=False, sweat=False):
    S = 1024
    img = Image.new("RGBA", (S, S), (*bg, 255))
    d = ImageDraw.Draw(img)

    # Subtle soft cheek warmth / shading gradient feel
    if blush:
        d.ellipse([140, 540, 310, 620], fill=(244, 165, 145, 120))
        d.ellipse([714, 540, 884, 620], fill=(244, 165, 145, 120))

    # Eye centers
    lx, rx, ey = 330, 694, 430

    if wrinkles:
        # Tired forehead lines
        for wy, ww in ((210, 160), (248, 120)):
            d.arc([512 - ww, wy - 18, 512 + ww, wy + 22], start=190, end=350, fill=(168, 122, 92, 255), width=8)
        # Crow's feet
        d.line([180, ey - 10, 225, ey], fill=(168, 122, 92, 255), width=6)
        d.line([844, ey - 10, 799, ey], fill=(168, 122, 92, 255), width=6)

    # Eyes
    if expr in ("groan",):
        # Tired half-closed eyes
        for cx in (lx, rx):
            d.ellipse([cx - 56, ey - 28, cx + 56, ey + 44], fill=(28, 24, 24, 255))
            d.ellipse([cx - 22, ey - 10, cx + 4, ey + 14], fill=(255, 255, 255, 255))
            # Heavy upper eyelid covering top half
            d.rectangle([cx - 66, ey - 45, cx + 66, ey - 2], fill=(*bg, 255))
            d.line([cx - 60, ey - 2, cx + 60, ey - 2], fill=(40, 32, 28, 255), width=14)
    elif expr in ("smile",):
        for cx in (lx, rx):
            d.ellipse([cx - 52, ey - 68, cx + 52, ey + 68], fill=(28, 24, 24, 255))
            d.ellipse([cx - 26, ey - 44, cx + 10, ey - 8], fill=(255, 255, 255, 255))
            d.ellipse([cx + 10, ey + 16, cx + 28, ey + 34], fill=(255, 255, 255, 255))
    elif expr in ("scream",):
        # Fierce wide eyes with small white ring
        for cx in (lx, rx):
            d.ellipse([cx - 64, ey - 72, cx + 64, ey + 72], fill=(255, 255, 255, 255), outline=(28, 24, 24, 255), width=14)
            d.ellipse([cx - 32, ey - 32, cx + 32, ey + 32], fill=(25, 20, 20, 255))
            d.ellipse([cx - 18, ey - 22, cx + 4, ey - 2], fill=(255, 255, 255, 255))
    else:
        for cx in (lx, rx):
            d.ellipse([cx - 50, ey - 66, cx + 50, ey + 66], fill=(26, 22, 22, 255))
            d.ellipse([cx - 26, ey - 42, cx + 8, ey - 6], fill=(255, 255, 255, 255))
            d.ellipse([cx + 8, ey + 14, cx + 24, ey + 30], fill=(255, 255, 255, 255))

    if bags:
        # Heavy tired under-eye bags
        for cx in (lx, rx):
            d.arc([cx - 62, ey + 28, cx + 62, ey + 98], start=15, end=165, fill=(148, 98, 78, 255), width=12)
            d.arc([cx - 52, ey + 42, cx + 52, ey + 110], start=25, end=155, fill=(182, 128, 108, 200), width=7)

    # Eyebrows
    if expr in ("angry", "scream"):
        d.line([lx - 72, 290, lx + 64, 345], fill=(32, 24, 22, 255), width=32)
        d.line([rx - 64, 345, rx + 72, 290], fill=(32, 24, 22, 255), width=32)
    elif expr in ("tired", "groan"):
        d.line([lx - 68, 342, lx + 60, 298], fill=(60, 48, 42, 255), width=28)
        d.line([rx - 60, 298, rx + 68, 342], fill=(60, 48, 42, 255), width=28)
    elif expr in ("smile",):
        d.arc([lx - 68, 296, lx + 68, 380], start=195, end=345, fill=(32, 26, 24, 255), width=24)
        d.arc([rx - 68, 296, rx + 68, 380], start=195, end=345, fill=(32, 26, 24, 255), width=24)
    else:
        # Determined
        d.line([lx - 66, 305, lx + 60, 330], fill=(30, 26, 24, 255), width=28)
        d.line([rx - 60, 330, rx + 66, 305], fill=(30, 26, 24, 255), width=28)

    # Mouth
    if expr == "scream":
        d.rounded_rectangle([350, 585, 674, 790], radius=58, fill=(92, 18, 24, 255), outline=(28, 18, 18, 255), width=16)
        # Upper teeth
        d.rounded_rectangle([376, 602, 648, 650], radius=16, fill=(252, 250, 246, 255))
        # Tongue
        d.ellipse([408, 705, 616, 782], fill=(224, 92, 102, 255))
    elif expr == "talk":
        d.rounded_rectangle([404, 620, 620, 748], radius=48, fill=(102, 24, 28, 255), outline=(32, 20, 20, 255), width=14)
        d.rounded_rectangle([424, 634, 600, 666], radius=10, fill=(252, 250, 246, 255))
        d.ellipse([438, 692, 586, 740], fill=(220, 96, 104, 255))
    elif expr == "groan":
        d.rounded_rectangle([395, 628, 629, 736], radius=44, fill=(96, 26, 32, 255), outline=(30, 20, 20, 255), width=14)
        d.ellipse([430, 690, 594, 728], fill=(214, 92, 102, 255))
    elif expr == "smile":
        d.arc([388, 560, 636, 706], start=15, end=165, fill=(38, 26, 22, 255), width=20)
    elif expr == "tired":
        d.arc([396, 638, 628, 760], start=200, end=340, fill=(56, 38, 32, 255), width=18)
    else:
        # Subtle confident smirk
        d.arc([404, 578, 620, 696], start=22, end=158, fill=(34, 24, 22, 255), width=18)

    if sweat:
        d.polygon([(790, 270), (826, 345), (790, 385), (754, 345)], fill=(155, 224, 255, 240), outline=(45, 95, 130, 255))

    img.save(OUT / filename)


def make_varsity_jacket():
    S = 1024
    img = Image.new("RGBA", (S, S), (22, 58, 128, 255))  # rich varsity navy blue
    d = ImageDraw.Draw(img)

    # White inner t-shirt V/center panel
    d.polygon([(380, 0), (644, 0), (644, 960), (380, 960)], fill=(242, 244, 248, 255))
    # Ribbed jacket edges along center tee
    d.rectangle([344, 0, 386, 950], fill=(28, 68, 146, 255))
    d.rectangle([638, 0, 680, 950], fill=(28, 68, 146, 255))

    # Striped ribbed neckline collar
    d.rectangle([280, 0, 744, 86], fill=(18, 46, 102, 255))
    d.rectangle([280, 18, 744, 38], fill=(245, 245, 248, 255))
    d.rectangle([280, 54, 744, 68], fill=(245, 245, 248, 255))
    # Re-open tee neckline
    d.polygon([(405, 86), (619, 86), (512, 210)], fill=(242, 244, 248, 255))

    # Snap buttons down jacket placket
    for by in (250, 420, 590, 760):
        d.ellipse([348, by - 16, 380, by + 16], fill=(235, 238, 242, 255), outline=(90, 102, 120, 255), width=4)
        d.ellipse([644, by - 16, 676, by + 16], fill=(235, 238, 242, 255), outline=(90, 102, 120, 255), width=4)

    # Diagonal white-trimmed pockets
    d.polygon([(120, 680), (260, 640), (274, 668), (134, 708)], fill=(245, 245, 248, 255))
    d.polygon([(904, 680), (764, 640), (750, 668), (890, 708)], fill=(245, 245, 248, 255))

    # Gold/white chenille "Y" patch on chest
    font_y = get_font(200)
    d.text((130, 240), "Y", font=font_y, fill=(248, 248, 252, 255), stroke_width=14, stroke_fill=(230, 192, 65, 255))

    # Bottom striped ribbed waistband
    d.rectangle([0, 888, S, S], fill=(16, 40, 90, 255))
    d.rectangle([0, 916, S, 942], fill=(245, 245, 248, 255))
    d.rectangle([0, 962, S, 988], fill=(245, 245, 248, 255))

    img.save(OUT / "kid_varsity_front.png")


def make_varsity_sleeve():
    S = 512
    img = Image.new("RGBA", (S, S), (242, 242, 246, 255))  # crisp cream-white sleeve
    d = ImageDraw.Draw(img)
    # Navy/white ribbed cuff at bottom
    d.rectangle([0, 396, S, S], fill=(20, 52, 118, 255))
    d.rectangle([0, 424, S, 444], fill=(245, 245, 248, 255))
    d.rectangle([0, 464, S, 482], fill=(245, 245, 248, 255))
    img.save(OUT / "kid_varsity_sleeve.png")


def make_yale_pennant():
    W, H = 1024, 512
    img = Image.new("RGBA", (W, H), (14, 46, 114, 255))
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, 58, H], fill=(245, 245, 248, 255))
    d.rectangle([14, 14, W - 14, H - 14], outline=(245, 245, 248, 255), width=16)
    font = get_font(260)
    d.text((135, 105), "YALE", font=font, fill=(250, 250, 252, 255))
    img.save(OUT / "yale_pennant.png")


def make_overdue_bill():
    W, H = 512, 320
    img = Image.new("RGBA", (W, H), (242, 238, 226, 255))
    d = ImageDraw.Draw(img)
    d.rectangle([10, 10, W - 10, H - 10], outline=(180, 174, 160, 255), width=4)
    d.rectangle([38, 120, 474, 210], outline=(202, 32, 32, 255), width=12)
    font = get_font(68)
    d.text((64, 126), "OVERDUE", font=font, fill=(202, 32, 32, 255))
    img.save(OUT / "overdue_bill.png")


def make_tips_label():
    W, H = 512, 256
    img = Image.new("RGBA", (W, H), (248, 242, 224, 255))
    d = ImageDraw.Draw(img)
    d.rectangle([8, 8, W - 8, H - 8], outline=(60, 52, 44, 255), width=8)
    font = get_font(120)
    d.text((92, 52), "TIPS", font=font, fill=(28, 26, 24, 255))
    img.save(OUT / "tips_label.png")


def main():
    # Kid faces
    make_face("kid_face_determined.png", bg=(242, 204, 172), expr="determined")
    make_face("kid_face_talk.png", bg=(242, 204, 172), expr="talk")
    make_face("kid_face_groan.png", bg=(242, 204, 172), expr="groan", sweat=True)
    make_face("kid_face_smile.png", bg=(242, 204, 172), expr="smile", blush=True)

    # Mom faces
    make_face("mom_face_angry.png", bg=(244, 208, 178), expr="angry", blush=True)
    make_face("mom_face_scream.png", bg=(244, 208, 178), expr="scream", blush=True)

    # Dad faces
    make_face("dad_face_tired.png", bg=(226, 186, 152), expr="tired", bags=True, wrinkles=True)
    make_face("dad_face_talk.png", bg=(226, 186, 152), expr="talk", bags=True, wrinkles=True)

    # Varsity jacket & props
    make_varsity_jacket()
    make_varsity_sleeve()
    make_yale_pennant()
    make_overdue_bill()
    make_tips_label()
    print(f"Generated {len(list(OUT.glob('*.png')))} textures in {OUT}")


if __name__ == "__main__":
    main()

"""Generate clean, minimalist Roblox toy-vinyl textures matching the user's uploaded reference lineup."""

from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

OUT = Path("blender_ep1/textures_v3")
OUT.mkdir(parents=True, exist_ok=True)


def get_font(size: int):
    for p in (r"C:\Windows\Fonts\ariblk.ttf", r"C:\Windows\Fonts\arialbd.ttf"):
        if Path(p).exists():
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()


def make_clean_face(filename, bg=(238, 198, 162), expr="smile", wrinkles=False, bags=False):
    """Minimal, friendly Roblox toy-vinyl face matching the uploaded reference image."""
    S = 1024
    img = Image.new("RGBA", (S, S), (*bg, 255))
    d = ImageDraw.Draw(img)

    lx, rx, ey = 370, 654, 445

    if wrinkles:
        d.arc([380, 210, 644, 270], start=195, end=345, fill=(176, 134, 104, 255), width=8)
        d.arc([410, 252, 614, 300], start=195, end=345, fill=(176, 134, 104, 255), width=6)

    # Eyes: clean tall dark ovals with tiny top highlight (just like reference!)
    if expr == "groan":
        for cx in (lx, rx):
            d.ellipse([cx - 38, ey - 18, cx + 38, ey + 34], fill=(24, 20, 20, 255))
            d.ellipse([cx - 16, ey - 10, cx + 2, ey + 8], fill=(255, 255, 255, 255))
            d.rectangle([cx - 46, ey - 32, cx + 46, ey - 2], fill=(*bg, 255))
            d.line([cx - 42, ey - 2, cx + 42, ey - 2], fill=(32, 26, 22, 255), width=12)
    else:
        for cx in (lx, rx):
            d.ellipse([cx - 34, ey - 52, cx + 34, ey + 52], fill=(22, 18, 18, 255))
            d.ellipse([cx - 18, ey - 36, cx + 4, ey - 10], fill=(255, 255, 255, 255))

    if bags:
        for cx in (lx, rx):
            d.arc([cx - 44, ey + 34, cx + 44, ey + 82], start=15, end=165, fill=(160, 114, 88, 255), width=9)

    # Eyebrows: soft, natural, curved
    if expr in ("angry", "scream"):
        d.line([lx - 52, 315, lx + 42, 352], fill=(30, 24, 22, 255), width=22)
        d.line([rx - 42, 352, rx + 52, 315], fill=(30, 24, 22, 255), width=22)
    elif expr in ("tired", "groan"):
        d.line([lx - 48, 358, lx + 40, 322], fill=(56, 46, 40, 255), width=20)
        d.line([rx - 40, 322, rx + 48, 358], fill=(56, 46, 40, 255), width=20)
    else:
        d.arc([lx - 46, 308, lx + 46, 376], start=200, end=340, fill=(32, 26, 22, 255), width=18)
        d.arc([rx - 46, 308, rx + 46, 376], start=200, end=340, fill=(32, 26, 22, 255), width=18)

    # Mouth: clean, toy-like proportions
    if expr == "scream":
        d.rounded_rectangle([395, 590, 629, 735], radius=48, fill=(98, 22, 28, 255), outline=(28, 20, 20, 255), width=12)
        d.rounded_rectangle([416, 604, 608, 636], radius=12, fill=(250, 248, 244, 255))
        d.ellipse([442, 672, 582, 728], fill=(224, 96, 106, 255))
    elif expr in ("talk", "groan"):
        d.rounded_rectangle([428, 606, 596, 704], radius=38, fill=(104, 26, 32, 255), outline=(32, 22, 22, 255), width=10)
        d.ellipse([458, 660, 566, 698], fill=(220, 98, 108, 255))
    elif expr == "tired":
        d.arc([426, 628, 598, 720], start=205, end=335, fill=(48, 34, 28, 255), width=14)
    else:
        # Friendly small smirk smile (matching reference Kid & Mom!)
        d.arc([432, 540, 592, 646], start=20, end=160, fill=(32, 22, 20, 255), width=16)

    img.save(OUT / filename)


def make_kid_blue_jacket():
    """Exact royal-blue zip-up jacket from the user's uploaded reference image."""
    S = 1024
    blue = (32, 96, 178, 255)
    blue_dark = (22, 72, 138, 255)
    tee = (232, 232, 234, 255)
    gold = (206, 168, 92, 255)
    white = (242, 242, 244, 255)

    img = Image.new("RGBA", (S, S), blue)
    d = ImageDraw.Draw(img)

    # Center light-grey inner t-shirt
    d.rectangle([386, 0, 638, 910], fill=tee)
    # Crewneck shadow rim
    d.arc([386, -60, 638, 130], start=10, end=170, fill=(198, 198, 202, 255), width=14)

    # Vertical silver zipper trim along both jacket edges
    d.rectangle([354, 0, 388, 910], fill=blue_dark)
    d.rectangle([636, 0, 670, 910], fill=blue_dark)
    for y in range(20, 900, 28):
        d.rectangle([376, y, 388, y + 14], fill=(208, 212, 218, 255))
        d.rectangle([636, y, 648, y + 14], fill=(208, 212, 218, 255))

    # Two buttoned chest flap pockets
    for px in (95, 725):
        d.rounded_rectangle([px, 235, px + 204, 415], radius=16, outline=blue_dark, width=10)
        d.polygon([(px, 235), (px + 204, 235), (px + 204, 295), (px + 102, 325), (px, 295)], fill=(28, 86, 162, 255), outline=blue_dark)
        d.ellipse([px + 90, 276, px + 114, 300], fill=(180, 200, 224, 255))

    # Bottom gold/white striped waistband (matching reference!)
    d.rectangle([0, 890, S, S], fill=gold)
    d.rectangle([0, 926, S, 960], fill=white)
    d.rectangle([0, 960, S, 988], fill=blue_dark)
    img.save(OUT / "kid_jacket_front.png")


def make_kid_blue_sleeve():
    """Royal blue sleeve with gold/white striped cuff matching reference."""
    S = 512
    img = Image.new("RGBA", (S, S), (32, 96, 178, 255))
    d = ImageDraw.Draw(img)
    d.rectangle([0, 410, S, S], fill=(206, 168, 92, 255))
    d.rectangle([0, 444, S, 472], fill=(242, 242, 244, 255))
    img.save(OUT / "kid_sleeve.png")


def make_mom_apron_front():
    """White short-sleeve shirt + red bib apron from the user's uploaded reference."""
    S = 1024
    white = (242, 240, 236, 255)
    red = (182, 42, 48, 255)
    red_dark = (142, 28, 34, 255)

    img = Image.new("RGBA", (S, S), white)
    d = ImageDraw.Draw(img)
    # Apron bib & skirt
    d.rectangle([240, 220, 784, 980], fill=red, outline=red_dark, width=10)
    # Two shoulder straps
    d.rectangle([272, 0, 346, 260], fill=red, outline=red_dark, width=8)
    d.rectangle([678, 0, 752, 260], fill=red, outline=red_dark, width=8)
    # Waistband ties hint
    d.rectangle([0, 560, 246, 610], fill=red)
    d.rectangle([778, 560, S, 610], fill=red)
    # Bottom hem line
    d.line([250, 930, 774, 930], fill=red_dark, width=8)
    img.save(OUT / "mom_apron_front.png")


def make_yale_pennant():
    W, H = 1024, 512
    img = Image.new("RGBA", (W, H), (14, 46, 114, 255))
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, 58, H], fill=(245, 245, 248, 255))
    d.rectangle([14, 14, W - 14, H - 14], outline=(245, 245, 248, 255), width=16)
    d.text((135, 105), "YALE", font=get_font(260), fill=(250, 250, 252, 255))
    img.save(OUT / "yale_pennant.png")


def make_overdue_bill():
    W, H = 512, 320
    img = Image.new("RGBA", (W, H), (242, 238, 226, 255))
    d = ImageDraw.Draw(img)
    d.rectangle([10, 10, W - 10, H - 10], outline=(180, 174, 160, 255), width=4)
    d.rectangle([38, 120, 474, 210], outline=(202, 32, 32, 255), width=12)
    d.text((64, 126), "OVERDUE", font=get_font(68), fill=(202, 32, 32, 255))
    img.save(OUT / "overdue_bill.png")


def make_tips_label():
    W, H = 512, 256
    img = Image.new("RGBA", (W, H), (248, 242, 224, 255))
    d = ImageDraw.Draw(img)
    d.rectangle([8, 8, W - 8, H - 8], outline=(60, 52, 44, 255), width=8)
    d.text((92, 52), "TIPS", font=get_font(120), fill=(28, 26, 24, 255))
    img.save(OUT / "tips_label.png")


def main():
    make_clean_face("kid_smile.png", bg=(238, 198, 162), expr="smile")
    make_clean_face("kid_talk.png", bg=(238, 198, 162), expr="talk")
    make_clean_face("kid_groan.png", bg=(238, 198, 162), expr="groan")

    make_clean_face("mom_angry.png", bg=(240, 202, 168), expr="angry")
    make_clean_face("mom_scream.png", bg=(240, 202, 168), expr="scream")

    make_clean_face("dad_tired.png", bg=(226, 186, 152), expr="tired", wrinkles=True, bags=True)
    make_clean_face("dad_talk.png", bg=(226, 186, 152), expr="talk", wrinkles=True, bags=True)

    make_kid_blue_jacket()
    make_kid_blue_sleeve()
    make_mom_apron_front()
    make_yale_pennant()
    make_overdue_bill()
    make_tips_label()
    print(f"Generated {len(list(OUT.glob('*.png')))} v3 textures in {OUT}")


if __name__ == "__main__":
    main()

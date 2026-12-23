"""Generate crisp transparent-alpha seamless faces, outfits, and props for Antigravity Studio."""

from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

OUT = Path("antigravity_studio/textures")
OUT.mkdir(parents=True, exist_ok=True)


def get_font(size: int):
    for p in (r"C:\Windows\Fonts\ariblk.ttf", r"C:\Windows\Fonts\arialbd.ttf"):
        if Path(p).exists():
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()


def alpha_face(name, expr="smile", lashes=False, blush=False, bags=False, wrinkles=False, sweat=False):
    S = 1024
    img = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    lx, rx, ey = 368, 656, 448

    if blush:
        d.ellipse([215, 515, 340, 578], fill=(238, 128, 118, 85))
        d.ellipse([684, 515, 809, 578], fill=(238, 128, 118, 85))

    if wrinkles:
        d.arc([390, 200, 634, 258], start=195, end=345, fill=(138, 96, 70, 210), width=9)
        d.arc([420, 244, 604, 290], start=195, end=345, fill=(138, 96, 70, 185), width=6)

    # Eyes
    if expr == "groan":
        for cx in (lx, rx):
            d.ellipse([cx - 38, ey - 16, cx + 38, ey + 34], fill=(18, 14, 14, 255))
            d.ellipse([cx - 16, ey - 8, cx + 2, ey + 10], fill=(255, 255, 255, 255))
            d.line([cx - 46, ey - 12, cx + 46, ey - 12], fill=(26, 20, 18, 255), width=16)
    else:
        for cx in (lx, rx):
            d.ellipse([cx - 35, ey - 54, cx + 35, ey + 54], fill=(16, 12, 12, 255))
            d.ellipse([cx - 18, ey - 38, cx + 6, ey - 10], fill=(255, 255, 255, 255))
            d.ellipse([cx + 8, ey + 16, cx + 20, ey + 28], fill=(255, 255, 255, 215))

    if lashes:
        d.line([lx - 34, ey - 30, lx - 58, ey - 46], fill=(18, 14, 14, 255), width=10)
        d.line([lx - 38, ey - 14, lx - 60, ey - 22], fill=(18, 14, 14, 255), width=8)
        d.line([rx + 34, ey - 30, rx + 58, ey - 46], fill=(18, 14, 14, 255), width=10)
        d.line([rx + 38, ey - 14, rx + 60, ey - 22], fill=(18, 14, 14, 255), width=8)

    if bags:
        for cx in (lx, rx):
            d.arc([cx - 46, ey + 34, cx + 46, ey + 86], start=15, end=165, fill=(128, 86, 62, 225), width=10)

    # Brows
    if expr in ("angry", "scream"):
        d.line([lx - 54, 310, lx + 44, 354], fill=(24, 18, 16, 255), width=24)
        d.line([rx - 44, 354, rx + 54, 310], fill=(24, 18, 16, 255), width=24)
    elif expr in ("tired", "groan"):
        d.line([lx - 50, 362, lx + 42, 322], fill=(48, 36, 30, 255), width=21)
        d.line([rx - 42, 322, rx + 50, 362], fill=(48, 36, 30, 255), width=21)
    else:
        d.arc([lx - 48, 304, lx + 48, 376], start=198, end=342, fill=(24, 18, 16, 255), width=19)
        d.arc([rx - 48, 304, rx + 48, 376], start=198, end=342, fill=(24, 18, 16, 255), width=19)

    # Mouth
    if expr == "scream":
        d.rounded_rectangle([392, 588, 632, 742], radius=50, fill=(96, 20, 26, 255), outline=(24, 16, 16, 255), width=12)
        d.rounded_rectangle([414, 602, 610, 636], radius=12, fill=(252, 250, 246, 255))
        d.ellipse([442, 676, 582, 734], fill=(226, 98, 108, 255))
    elif expr in ("talk", "groan"):
        d.rounded_rectangle([426, 604, 598, 706], radius=38, fill=(102, 24, 30, 255), outline=(26, 18, 18, 255), width=11)
        d.ellipse([456, 660, 568, 700], fill=(222, 98, 108, 255))
    elif expr == "tired":
        d.arc([424, 628, 600, 724], start=205, end=335, fill=(44, 28, 22, 255), width=16)
    else:
        # Lopsided confident smirk
        d.arc([428, 536, 596, 650], start=18, end=152, fill=(26, 18, 16, 255), width=17)

    if sweat:
        d.polygon([(780, 255), (814, 330), (780, 368), (746, 330)], fill=(128, 218, 255, 245), outline=(38, 86, 124, 255))

    img.save(OUT / name)


def make_leo_jacket():
    S = 1024
    blue = (36, 87, 194, 255)      # #2457C2 exact cast board royal blue!
    blue_d = (24, 62, 146, 255)
    tee = (246, 246, 242, 255)     # #F6F6F2
    gold = (210, 170, 86, 255)
    white = (248, 248, 248, 255)

    img = Image.new("RGBA", (S, S), blue)
    d = ImageDraw.Draw(img)
    d.rectangle([380, 0, 644, 900], fill=tee)
    d.arc([380, -64, 644, 134], start=10, end=170, fill=(210, 210, 206, 255), width=14)
    d.rectangle([348, 0, 382, 900], fill=blue_d)
    d.rectangle([642, 0, 676, 900], fill=blue_d)
    for y in range(18, 892, 26):
        d.rectangle([370, y, 382, y + 13], fill=(216, 220, 226, 255))
        d.rectangle([642, y, 654, y + 13], fill=(216, 220, 226, 255))
    for px in (92, 728):
        d.rounded_rectangle([px, 235, px + 204, 415], radius=16, outline=blue_d, width=10)
        d.polygon([(px, 235), (px + 204, 235), (px + 204, 295), (px + 102, 326), (px, 295)], fill=(30, 76, 172, 255), outline=blue_d)
        d.ellipse([px + 90, 276, px + 114, 300], fill=(196, 212, 238, 255))
    # Gold-white-gold hem stripe
    d.rectangle([0, 888, S, 924], fill=gold)
    d.rectangle([0, 924, S, 960], fill=white)
    d.rectangle([0, 960, S, S], fill=gold)
    img.save(OUT / "leo_jacket.png")


def make_mom_apron():
    S = 1024
    white = (247, 243, 234, 255)
    red = (184, 51, 58, 255)       # #B8333A exact cast board tomato red!
    red_d = (142, 32, 38, 255)
    img = Image.new("RGBA", (S, S), white)
    d = ImageDraw.Draw(img)
    d.rectangle([235, 225, 789, 985], fill=red, outline=red_d, width=10)
    d.rectangle([268, 0, 344, 260], fill=red, outline=red_d, width=8)
    d.rectangle([680, 0, 756, 260], fill=red, outline=red_d, width=8)
    d.rectangle([0, 560, 242, 610], fill=red)
    d.rectangle([782, 560, S, 610], fill=red)
    d.rounded_rectangle([320, 620, 704, 860], radius=16, outline=red_d, width=8)
    img.save(OUT / "mom_apron.png")


def make_wu_suit():
    S = 1024
    khaki = (191, 162, 122, 255)   # #BFA27A
    khaki_d = (148, 122, 88, 255)
    cream = (239, 230, 210, 255)
    btn = (88, 60, 38, 255)
    img = Image.new("RGBA", (S, S), khaki)
    d = ImageDraw.Draw(img)
    # Cream shirt V-opening
    d.polygon([(380, 0), (644, 0), (512, 360)], fill=cream)
    # Notched lapels
    d.polygon([(320, 0), (390, 0), (512, 360), (410, 340)], fill=(170, 142, 104, 255), outline=khaki_d)
    d.polygon([(704, 0), (634, 0), (512, 360), (614, 340)], fill=(170, 142, 104, 255), outline=khaki_d)
    d.line([512, 360, 512, S], fill=khaki_d, width=10)
    for by in (440, 600, 760):
        d.ellipse([484, by - 22, 528, by + 22], fill=btn)
    img.save(OUT / "wu_suit.png")


def make_baobot_screen(name, mode="normal"):
    W, H = 512, 320
    img = Image.new("RGBA", (W, H), (14, 18, 24, 255))
    d = ImageDraw.Draw(img)
    cyan = (79, 216, 255, 255)
    if mode == "happy":
        d.arc([110, 105, 214, 215], start=190, end=350, fill=cyan, width=24)
        d.arc([298, 105, 402, 215], start=190, end=350, fill=cyan, width=24)
    else:
        d.ellipse([118, 92, 206, 224], fill=cyan)
        d.ellipse([306, 92, 394, 224], fill=cyan)
    img.save(OUT / name)


def make_yale_pennant():
    W, H = 1024, 512
    img = Image.new("RGBA", (W, H), (14, 46, 114, 255))
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, 58, H], fill=(248, 248, 250, 255))
    d.rectangle([14, 14, W - 14, H - 14], outline=(248, 248, 250, 255), width=16)
    d.text((135, 105), "YALE", font=get_font(260), fill=(252, 252, 254, 255))
    img.save(OUT / "yale_pennant.png")


def make_overdue_bill():
    W, H = 512, 320
    img = Image.new("RGBA", (W, H), (242, 238, 226, 255))
    d = ImageDraw.Draw(img)
    d.rectangle([10, 10, W - 10, H - 10], outline=(180, 174, 160, 255), width=4)
    d.rectangle([38, 120, 474, 210], outline=(202, 32, 32, 255), width=12)
    d.text((64, 126), "OVERDUE", font=get_font(68), fill=(202, 32, 32, 255))
    img.save(OUT / "overdue_bill.png")


def make_tips():
    W, H = 512, 256
    img = Image.new("RGBA", (W, H), (248, 242, 224, 255))
    d = ImageDraw.Draw(img)
    d.rectangle([8, 8, W - 8, H - 8], outline=(60, 52, 44, 255), width=8)
    d.text((92, 52), "TIPS", font=get_font(120), fill=(28, 26, 24, 255))
    img.save(OUT / "tips_label.png")


def main():
    alpha_face("leo_smile.png", expr="smile")
    alpha_face("leo_talk.png", expr="talk")
    alpha_face("leo_groan.png", expr="groan", sweat=True)
    alpha_face("mom_angry.png", expr="angry", lashes=True, blush=True)
    alpha_face("mom_scream.png", expr="scream", lashes=True, blush=True)
    alpha_face("wu_tired.png", expr="tired", bags=True, wrinkles=True)
    alpha_face("wu_talk.png", expr="talk", bags=True, wrinkles=True)
    make_leo_jacket()
    make_mom_apron()
    make_wu_suit()
    make_baobot_screen("bot_normal.png", "normal")
    make_baobot_screen("bot_happy.png", "happy")
    make_yale_pennant()
    make_overdue_bill()
    make_tips()
    print(f"Generated {len(list(OUT.glob('*.png')))} Antigravity Studio textures")


if __name__ == "__main__":
    main()

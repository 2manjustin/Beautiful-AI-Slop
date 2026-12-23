"""Generate Antigravity Studio v2 textures matching exact hex palette from cast board (sheet_A + sheet_B)."""

from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

OUT = Path("antigravity_studio_v2/textures")
OUT.mkdir(parents=True, exist_ok=True)


def get_font(size: int):
    for p in (r"C:\Windows\Fonts\ariblk.ttf", r"C:\Windows\Fonts\arialbd.ttf"):
        if Path(p).exists():
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()


def alpha_face(name, expr="smile", lashes=False, blush=False, bags=False, wrinkles=False, brow_col=(24, 18, 16), glasses=False, mustache=False):
    S = 1024
    img = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    lx, rx, ey = 368, 656, 448

    if blush:
        d.ellipse([215, 515, 340, 578], fill=(238, 128, 118, 82))
        d.ellipse([684, 515, 809, 578], fill=(238, 128, 118, 82))

    if wrinkles:
        d.arc([390, 200, 634, 258], start=195, end=345, fill=(138, 96, 70, 205), width=9)
        d.arc([420, 244, 604, 290], start=195, end=345, fill=(138, 96, 70, 180), width=6)
        # Crow's feet
        d.line([230, ey - 8, 275, ey + 2], fill=(138, 96, 70, 180), width=6)
        d.line([794, ey - 8, 749, ey + 2], fill=(138, 96, 70, 180), width=6)

    if expr == "groan":
        for cx in (lx, rx):
            d.ellipse([cx - 38, ey - 16, cx + 38, ey + 34], fill=(18, 14, 14, 255))
            d.ellipse([cx - 16, ey - 8, cx + 2, ey + 10], fill=(255, 255, 255, 255))
            d.line([cx - 46, ey - 12, cx + 46, ey - 12], fill=(26, 20, 18, 255), width=16)
    else:
        for cx in (lx, rx):
            d.ellipse([cx - 34, ey - 52, cx + 34, ey + 52], fill=(16, 12, 12, 255))
            d.ellipse([cx - 18, ey - 36, cx + 6, ey - 10], fill=(255, 255, 255, 255))
            d.ellipse([cx + 8, ey + 14, cx + 20, ey + 26], fill=(255, 255, 255, 210))

    if lashes:
        for sx, dx in ((lx - 34, -24), (rx + 34, 24)):
            d.line([sx, ey - 28, sx + dx, ey - 46], fill=(18, 14, 14, 255), width=10)
            d.line([sx, ey - 12, sx + dx, ey - 22], fill=(18, 14, 14, 255), width=8)

    if bags:
        for cx in (lx, rx):
            d.arc([cx - 46, ey + 34, cx + 46, ey + 86], start=15, end=165, fill=(128, 86, 62, 220), width=10)

    # Eyebrows
    if expr in ("angry", "scream"):
        d.line([lx - 54, 310, lx + 44, 354], fill=(*brow_col, 255), width=24)
        d.line([rx - 44, 354, rx + 54, 310], fill=(*brow_col, 255), width=24)
    elif expr in ("tired", "groan"):
        d.line([lx - 50, 362, lx + 42, 322], fill=(*brow_col, 255), width=21)
        d.line([rx - 42, 322, rx + 50, 362], fill=(*brow_col, 255), width=21)
    else:
        d.arc([lx - 48, 304, lx + 48, 376], start=198, end=342, fill=(*brow_col, 255), width=20)
        d.arc([rx - 48, 304, rx + 48, 376], start=198, end=342, fill=(*brow_col, 255), width=20)

    if glasses:
        # Thin silver wire-rim round glasses for Grandma
        rim = (128, 134, 142, 255)
        for cx in (lx, rx):
            d.ellipse([cx - 108, ey - 104, cx + 108, ey + 104], outline=rim, width=14)
        d.arc([lx + 100, ey - 28, rx - 100, ey + 28], start=190, end=350, fill=rim, width=12)
        d.line([170, ey - 8, lx - 106, ey - 8], fill=rim, width=10)
        d.line([rx + 106, ey - 8, 854, ey - 8], fill=rim, width=10)

    if mustache:
        # Grandpa's thick white chevron moustache
        d.polygon(
            [(345, 622), (465, 558), (512, 578), (559, 558), (679, 622), (656, 672), (512, 622), (368, 672)],
            fill=(242, 242, 244, 255),
            outline=(192, 192, 198, 255),
        )
    elif expr == "scream":
        d.rounded_rectangle([392, 588, 632, 742], radius=50, fill=(96, 20, 26, 255), outline=(24, 16, 16, 255), width=12)
        d.rounded_rectangle([414, 602, 610, 636], radius=12, fill=(252, 250, 246, 255))
        d.ellipse([442, 676, 582, 734], fill=(226, 98, 108, 255))
    elif expr in ("talk", "groan"):
        d.rounded_rectangle([426, 604, 598, 706], radius=38, fill=(102, 24, 30, 255), outline=(26, 18, 18, 255), width=11)
        d.ellipse([456, 660, 568, 700], fill=(222, 98, 108, 255))
    elif expr == "tired":
        d.arc([424, 628, 600, 724], start=205, end=335, fill=(44, 28, 22, 255), width=16)
    else:
        d.arc([428, 536, 596, 650], start=18, end=152, fill=(26, 18, 16, 255), width=17)

    img.save(OUT / name)


def make_leo_jacket():
    S = 1024
    blue, blue_d, tee, gold, white = (36, 87, 194, 255), (24, 62, 146, 255), (246, 246, 242, 255), (210, 170, 86, 255), (248, 248, 248, 255)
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
    d.rectangle([0, 888, S, 924], fill=gold)
    d.rectangle([0, 924, S, 960], fill=white)
    d.rectangle([0, 960, S, S], fill=gold)
    img.save(OUT / "leo_jacket.png")


def make_mom_apron():
    S = 1024
    white, red, red_d = (247, 243, 234, 255), (184, 51, 58, 255), (142, 32, 38, 255)
    img = Image.new("RGBA", (S, S), white)
    d = ImageDraw.Draw(img)
    d.rectangle([235, 225, 789, 985], fill=red, outline=red_d, width=10)
    d.rectangle([268, 0, 344, 260], fill=red, outline=red_d, width=8)
    d.rectangle([680, 0, 756, 260], fill=red, outline=red_d, width=8)
    d.rectangle([0, 560, 242, 610], fill=red)
    d.rectangle([782, 560, S, 610], fill=red)
    d.rounded_rectangle([320, 620, 704, 860], radius=16, outline=red_d, width=8)
    img.save(OUT / "mom_apron.png")


def make_grandma_cardigan():
    S = 1024
    green, green_d, cream = (61, 138, 70, 255), (38, 96, 46, 255), (228, 216, 186, 255)
    img = Image.new("RGBA", (S, S), green)
    d = ImageDraw.Draw(img)
    # Subtle cable-knit vertical ribs
    for x in range(28, S, 56):
        d.line([x, 0, x, S], fill=(48, 114, 56, 255), width=8)
    # V-neck cream collared blouse
    d.polygon([(350, 0), (674, 0), (512, 340)], fill=cream)
    # Button band down center
    d.rectangle([476, 320, 548, S], fill=(46, 112, 54, 255), outline=green_d, width=6)
    for by in (410, 560, 710, 860):
        d.ellipse([492, by - 20, 532, by + 20], fill=(28, 68, 32, 255))
    # Ribbed hem
    d.rectangle([0, 910, S, S], fill=green_d)
    img.save(OUT / "grandma_cardigan.png")


def make_grandpa_tweed():
    S = 1024
    brown, brown_d, cream, bow, belt, gold = (
        (122, 82, 52, 255), (86, 56, 34, 255), (242, 236, 221, 255),
        (168, 30, 40, 255), (58, 36, 22, 255), (218, 178, 72, 255),
    )
    img = Image.new("RGBA", (S, S), brown)
    d = ImageDraw.Draw(img)
    # Subtle herringbone lines
    for y in range(0, S, 36):
        d.line([0, y, S, y + 18], fill=(104, 68, 42, 120), width=4)
    # Cream dress shirt opening
    d.polygon([(340, 0), (684, 0), (620, 880), (404, 880)], fill=cream)
    # Notched lapels
    d.polygon([(260, 0), (350, 0), (420, 880), (290, 880)], fill=(108, 72, 44, 255), outline=brown_d)
    d.polygon([(764, 0), (674, 0), (604, 880), (734, 880)], fill=(108, 72, 44, 255), outline=brown_d)
    # Red satin bow tie
    d.polygon([(395, 76), (512, 128), (395, 180)], fill=bow)
    d.polygon([(629, 76), (512, 128), (629, 180)], fill=bow)
    d.ellipse([484, 100, 540, 156], fill=(134, 20, 28, 255))
    # Dark brown belt + gold buckle
    d.rectangle([0, 880, S, 965], fill=belt)
    d.rounded_rectangle([456, 872, 568, 974], radius=12, outline=gold, width=14)
    img.save(OUT / "grandpa_tweed.png")


def make_wu_suit():
    S = 1024
    khaki, khaki_d, cream, btn = (191, 162, 122, 255), (148, 122, 88, 255), (239, 230, 210, 255), (88, 60, 38, 255)
    img = Image.new("RGBA", (S, S), khaki)
    d = ImageDraw.Draw(img)
    d.polygon([(380, 0), (644, 0), (512, 360)], fill=cream)
    d.polygon([(320, 0), (390, 0), (512, 360), (410, 340)], fill=(170, 142, 104, 255), outline=khaki_d)
    d.polygon([(704, 0), (634, 0), (512, 360), (614, 340)], fill=(170, 142, 104, 255), outline=khaki_d)
    d.line([512, 360, 512, S], fill=khaki_d, width=10)
    for by in (440, 600, 760):
        d.ellipse([484, by - 22, 528, by + 22], fill=btn)
    img.save(OUT / "wu_suit.png")


def make_bot_screen(name, mode="normal"):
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


def make_yale():
    W, H = 1024, 512
    img = Image.new("RGBA", (W, H), (14, 46, 114, 255))
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, 58, H], fill=(248, 248, 250, 255))
    d.rectangle([14, 14, W - 14, H - 14], outline=(248, 248, 250, 255), width=16)
    d.text((135, 105), "YALE", font=get_font(260), fill=(252, 252, 254, 255))
    img.save(OUT / "yale_pennant.png")


def make_overdue():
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
    alpha_face("leo_groan.png", expr="groan")
    alpha_face("mom_angry.png", expr="angry", lashes=True, blush=True)
    alpha_face("mom_scream.png", expr="scream", lashes=True, blush=True)
    alpha_face("grandma_smile.png", expr="smile", brow_col=(140, 140, 145), wrinkles=True, glasses=True)
    alpha_face("grandma_talk.png", expr="talk", brow_col=(140, 140, 145), wrinkles=True, glasses=True)
    alpha_face("grandpa_smile.png", expr="smile", brow_col=(236, 236, 238), wrinkles=True, mustache=True)
    alpha_face("wu_tired.png", expr="tired", brow_col=(107, 74, 50), bags=True, wrinkles=True)
    alpha_face("wu_talk.png", expr="talk", brow_col=(107, 74, 50), bags=True, wrinkles=True)
    make_leo_jacket()
    make_mom_apron()
    make_grandma_cardigan()
    make_grandpa_tweed()
    make_wu_suit()
    make_bot_screen("bot_normal.png", "normal")
    make_bot_screen("bot_happy.png", "happy")
    make_yale()
    make_overdue()
    make_tips()
    print(f"Generated {len(list(OUT.glob('*.png')))} v2 textures")


if __name__ == "__main__":
    main()

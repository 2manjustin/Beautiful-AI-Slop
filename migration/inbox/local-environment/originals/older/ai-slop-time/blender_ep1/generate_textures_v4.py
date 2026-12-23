"""Generate transparent-alpha seamless Roblox toy-vinyl face textures (zero visible square border!)."""

from pathlib import Path
from PIL import Image, ImageDraw

OUT = Path("blender_ep1/textures_v4")
OUT.mkdir(parents=True, exist_ok=True)


def make_alpha_face(filename, expr="smile", wrinkles=False, bags=False):
    S = 1024
    # Fully transparent background so face fuses seamlessly onto rounded 3D vinyl head!
    img = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)

    lx, rx, ey = 370, 654, 445

    if wrinkles:
        d.arc([380, 210, 644, 270], start=195, end=345, fill=(142, 98, 72, 210), width=10)
        d.arc([412, 254, 612, 302], start=195, end=345, fill=(142, 98, 72, 190), width=7)

    # Clean glossy dark oval eyes with crisp top-left highlight (matching reference lineup!)
    if expr == "groan":
        for cx in (lx, rx):
            d.ellipse([cx - 38, ey - 16, cx + 38, ey + 34], fill=(22, 18, 18, 255))
            d.ellipse([cx - 16, ey - 8, cx + 2, ey + 10], fill=(255, 255, 255, 255))
            # Top eyelid bar
            d.line([cx - 44, ey - 10, cx + 44, ey - 10], fill=(32, 24, 20, 255), width=16)
    else:
        for cx in (lx, rx):
            d.ellipse([cx - 34, ey - 52, cx + 34, ey + 52], fill=(20, 16, 16, 255))
            d.ellipse([cx - 18, ey - 36, cx + 4, ey - 10], fill=(255, 255, 255, 255))

    if bags:
        for cx in (lx, rx):
            d.arc([cx - 44, ey + 36, cx + 44, ey + 84], start=15, end=165, fill=(138, 92, 68, 215), width=10)

    # Natural curved eyebrows
    if expr in ("angry", "scream"):
        d.line([lx - 52, 315, lx + 42, 352], fill=(28, 22, 20, 255), width=22)
        d.line([rx - 42, 352, rx + 52, 315], fill=(28, 22, 20, 255), width=22)
    elif expr in ("tired", "groan"):
        d.line([lx - 48, 358, lx + 40, 322], fill=(50, 40, 34, 255), width=20)
        d.line([rx - 40, 322, rx + 48, 358], fill=(50, 40, 34, 255), width=20)
    else:
        d.arc([lx - 46, 308, lx + 46, 376], start=200, end=340, fill=(28, 22, 18, 255), width=18)
        d.arc([rx - 46, 308, rx + 46, 376], start=200, end=340, fill=(28, 22, 18, 255), width=18)

    # Mouth
    if expr == "scream":
        d.rounded_rectangle([395, 590, 629, 735], radius=48, fill=(98, 22, 28, 255), outline=(26, 18, 18, 255), width=12)
        d.rounded_rectangle([416, 604, 608, 636], radius=12, fill=(250, 248, 244, 255))
        d.ellipse([442, 672, 582, 728], fill=(224, 96, 106, 255))
    elif expr in ("talk", "groan"):
        d.rounded_rectangle([428, 606, 596, 704], radius=38, fill=(104, 26, 32, 255), outline=(28, 20, 20, 255), width=10)
        d.ellipse([458, 660, 566, 698], fill=(220, 98, 108, 255))
    elif expr == "tired":
        d.arc([426, 628, 598, 720], start=205, end=335, fill=(44, 30, 24, 255), width=15)
    else:
        d.arc([432, 540, 592, 646], start=20, end=160, fill=(30, 20, 18, 255), width=16)

    img.save(OUT / filename)


def main():
    make_alpha_face("kid_smile.png", expr="smile")
    make_alpha_face("kid_talk.png", expr="talk")
    make_alpha_face("kid_groan.png", expr="groan")
    make_alpha_face("mom_angry.png", expr="angry")
    make_alpha_face("mom_scream.png", expr="scream")
    make_alpha_face("dad_tired.png", expr="tired", wrinkles=True, bags=True)
    make_alpha_face("dad_talk.png", expr="talk", wrinkles=True, bags=True)
    print(f"Generated {len(list(OUT.glob('*.png')))} transparent-alpha face textures in {OUT}")


if __name__ == "__main__":
    main()

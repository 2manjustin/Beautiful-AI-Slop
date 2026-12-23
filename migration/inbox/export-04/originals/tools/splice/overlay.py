"""overlay.py - draw subtitles and game-HUD panels in the style of the user's compilation video.

Everything is drawn at 1920x1080 onto transparent PNGs that ffmpeg overlays on the rebuilt segments.
  subtitle(text)                         -> RGBA image, white Segoe UI Bold with a dark outline + soft shadow, bottom centre
  hud(title, sub, colour, pos, progress) -> RGBA image, chamfered translucent panel with a glowing border
"""
import math
from PIL import Image, ImageDraw, ImageFilter, ImageFont

W, H = 1920, 1080
BOLD = "C:/Windows/Fonts/segoeuib.ttf"
COLOURS = {"cyan": (64, 214, 240), "gold": (255, 206, 74), "red": (255, 70, 80), "orange": (255, 140, 60)}
BOSS_W = 1310   # the original boss bar spans about 300-1610 px at 1920


def _font(size):
    return ImageFont.truetype(BOLD, size)


def subtitle(text, size=50, y=1012):
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    f = _font(size)
    d = ImageDraw.Draw(im)
    w = d.textlength(text, font=f)
    x = (W - w) / 2
    sh = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(sh).text((x + 2, y + 3), text, font=f, fill=(0, 0, 0, 170), anchor="ls")
    im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(4)))
    d.text((x, y), text, font=f, fill=(255, 255, 255, 255), anchor="ls", stroke_width=3, stroke_fill=(15, 12, 10, 235))
    return im


def _chamfer(x0, y0, x1, y1, c):
    return [(x0 + c, y0), (x1 - c * 2.2, y0), (x1, y0 + c * 1.4), (x1, y1 - c), (x1 - c, y1), (x0 + c * 2.2, y1),
            (x0, y1 - c * 1.4), (x0, y0 + c)]


def hud(title, sub="", colour="cyan", pos="tr", progress=None, scale=1.4, width=None):
    """pos: tr / tl / tc (top right / left / centre) or (cx, cy) centre in px."""
    col = COLOURS.get(colour, colour)
    ft, fs = _font(int(42 * scale)), _font(int(28 * scale))
    tmp = ImageDraw.Draw(Image.new("RGBA", (1, 1)))
    tw = max(tmp.textlength(title, font=ft), tmp.textlength(sub, font=fs) if sub else 0)
    pw = int(width) if width else int(tw + 90 * scale)
    bar_h = 12 * scale if not width else 30 * scale      # wide = boss-bar style: a thick health bar under the title
    ph = int((78 + (42 if sub else 0) + ((bar_h / scale + 26) if progress is not None else 0)) * scale)
    if isinstance(pos, tuple):
        cx, cy = pos
    else:
        cx = {"tr": W - 70 - pw / 2, "tl": 70 + pw / 2, "tc": W / 2}[pos]; cy = 70 + ph / 2
    x0, y0, x1, y1 = cx - pw / 2, cy - ph / 2, cx + pw / 2, cy + ph / 2
    poly = _chamfer(x0, y0, x1, y1, 16 * scale)
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(glow).line(poly + [poly[0]], fill=col + (255,), width=int(10 * scale), joint="curve")
    im.alpha_composite(glow.filter(ImageFilter.GaussianBlur(14 * scale)))
    im.alpha_composite(glow.filter(ImageFilter.GaussianBlur(5 * scale)))
    body = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(body).polygon(poly, fill=(28, 48, 56, 190))
    im.alpha_composite(body)
    d = ImageDraw.Draw(im)
    d.line(poly + [poly[0]], fill=tuple(min(255, c + 60) for c in col) + (255,), width=max(2, int(4 * scale)), joint="curve")
    ty = y0 + 50 * scale
    d.text((cx, ty), title, font=ft, fill=col + (255,), anchor="ms")
    if sub:
        ty += 40 * scale
        d.text((cx, ty), sub, font=fs, fill=(235, 245, 245, 255), anchor="ms")
    if progress is not None:
        bx0, bx1, by = x0 + 34 * scale, x1 - 34 * scale, ty + 22 * scale
        d.rectangle([bx0, by, bx1, by + bar_h], outline=col + (255,), width=3 if width else 2)
        d.rectangle([bx0 + 4, by + 4, bx0 + 4 + (bx1 - bx0 - 8) * max(0, min(1, progress)), by + bar_h - 4], fill=col + (200,))
    return im


if __name__ == "__main__":
    import sys
    base = Image.open(sys.argv[1]).convert("RGBA").resize((W, H))
    base.alpha_composite(hud("COMBO x3", "VOCAB STREAK!", "gold", "tr", progress=0.6))
    base.alpha_composite(subtitle("Found everywhere! Like your opinions."))
    base.convert("RGB").save(sys.argv[2])

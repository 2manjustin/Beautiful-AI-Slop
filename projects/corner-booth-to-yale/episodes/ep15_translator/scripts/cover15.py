"""cover15.py: three covers of The Unpaid Translator from its filmed pictures, words in the look of the earlier covers"""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)) + "/lib")
from PIL import Image, ImageEnhance; import text_layers as T
F = "/tmp/eut/film/"; OUT = sys.argv[1]
def make(name, shot, k, crop, box, lines):
    """crop = (zoom, middle x, middle y) of the picture; box = pixel box of the words"""
    im = Image.open(f"{F}{shot}/graded/{k:04d}.png").convert("RGB"); z, cx, cy = crop; w, h = 1080 / z, 1920 / z; x, y = min(max(0, cx - w / 2), 1080 - w), min(max(0, cy - h / 2), 1920 - h)
    im = ImageEnhance.Brightness(im.resize((1080, 1920), Image.LANCZOS, (x, y, x + w, y + h))).enhance(1.06).convert("RGBA"); H = (box[3] - box[1]) // 2
    for n, (l, c) in enumerate(zip(lines, ("#FFFFFF", "#FFD400"))): t, a, b = T.words(l, (box[0], box[1] + n * H, box[2], box[1] + (n + 1) * H), (c,), 190, 17, 0, 1); im.alpha_composite(t, (a, b))
    im.convert("RGB").save(f"{OUT}/{name}.jpg", quality=94)
import glob; last = lambda s, q: max(1, round(len(glob.glob(f"{F}{s}/graded/*.png")) * q))
make("cover_A", "b1", last("b1", .85), (1.0, 540, 960), (60, 1350, 1020, 1650), ("MOM'S LEASE.", "MY HOMEWORK."))
make("cover_B", "d2", last("d2", .3), (1.0, 540, 960), (60, 1340, 1020, 1660), ("WHO TRANSLATED", "THAT?!"))
make("cover_C", "d3", last("d3", .8), (1.0, 540, 960), (60, 1330, 1020, 1610), ("RENT DOUBLES", "AT 5 PM."))

#!/usr/bin/env python3
"""Storyboard sheet from a scene file + its rendered frames: 3 panels per shot (start / middle / end),
labelled with shot id, time, camera spec and the performance/dialogue beats inside the shot.

  python3 scripts/make_storyboard.py SCENE.json FRAMES_DIR OUT.jpg

FRAMES_DIR is a produce.py frames folder (NNNN.png). Render a draft first; the board is then exactly what the scene does."""
import json, os, sys
from PIL import Image, ImageDraw, ImageFont

FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"; BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


def f(p, s): return ImageFont.truetype(p, s) if os.path.exists(p) else ImageFont.load_default()


def main(scene, frames, out):
    S = json.load(open(scene)); fps = S.get("fps", 24); pw = 480
    rows = []
    for sh in S["shots"]:
        a, b = sh["start_s"], sh["end_s"]; ts = [a + 0.1, (a + b) / 2, b - 0.1]
        ims = []
        for t in ts:
            p = os.path.join(frames, "%04d.png" % max(1, int(round(t * fps)) + 1))
            im = Image.open(p).convert("RGB"); im = im.resize((pw, int(im.size[1] * pw / im.size[0]))); ims.append((t, im))
        cam = sh["camera"]; cs = ", ".join(f"{k}={v}" for k, v in cam.items() if k in ("preset", "size", "size_to", "move", "angle", "angle_to", "lens"))
        beats = [e for e in S.get("performance", []) if a <= e["t"] < b and ("motion" in e or "face" in e)]
        beat = "; ".join(f"{e['t']:.1f}s {e['char'][-2:]} {e.get('motion') or e.get('face')}" for e in beats[:6])
        lines = [d for d in S.get("dialogue", []) if a <= d["t"] < b]
        rows.append((sh, cs, beat, lines, ims))
    ph = rows[0][4][0][1].size[1]; rh = ph + 96; W = pw * 3 + 40
    B = Image.new("RGB", (W, 70 + rh * len(rows)), (245, 244, 240)); D = ImageDraw.Draw(B)
    D.text((20, 14), f"{S['episode_id']} / {S['scene_id']} - {S.get('title', '')}", fill=(20, 20, 24), font=f(BOLD, 24))
    for r, (sh, cs, beat, lines, ims) in enumerate(rows):
        y = 70 + r * rh
        for i, (t, im) in enumerate(ims):
            x = 10 + i * (pw + 10); B.paste(im, (x, y)); D.text((x + 6, y + 4), f"{t:.1f}s", fill=(255, 255, 255), font=f(BOLD, 18))
        D.text((10, y + ph + 6), f"SHOT {sh['id']}  {sh['start_s']:.1f}-{sh['end_s']:.1f}s  |  {cs}", fill=(20, 20, 24), font=f(BOLD, 16))
        D.text((10, y + ph + 30), "beats: " + (beat or "-"), fill=(60, 60, 70), font=f(FONT, 15))
        if lines: D.text((10, y + ph + 52), "dialogue: " + " / ".join(f"{d['char'][-2:]}: \"{d['text']}\"" for d in lines), fill=(150, 30, 30), font=f(FONT, 15))
    os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True); B.save(out, quality=88); print("STORYBOARD", out)


if __name__ == "__main__":
    main(*sys.argv[1:4])

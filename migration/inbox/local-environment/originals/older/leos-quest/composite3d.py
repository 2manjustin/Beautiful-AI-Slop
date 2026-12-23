"""Turn the Blender frames (frames3d/f_0001.png ...) into the vertical video:
quest cards, series title, blurred top/bottom fill and the ending card.

  python composite3d.py leos_quest_part1_3d.mp4
  PREVIEW=10.5,15 python composite3d.py outdir
"""
import os, subprocess, sys
import numpy as np
from PIL import Image
import render as R

R.MAIN_BOX = (620, 60, 1060, 290)        # right side, over the poster; Leo is left of centre in the quest shot

def panel_at(i, t):
    im = Image.open(os.path.join("frames3d", f"f_{i + 1:04d}.png")).convert("RGB")
    im = im.resize((R.W, R.H), Image.LANCZOS)
    strength = .18 + .4 * R.prog(t, 17.5, 19.0)
    arr = np.asarray(im).astype("float32") * np.clip(1 - strength * R.VIG, 0, 1)[..., None]
    return Image.fromarray(arr.clip(0, 255).astype("uint8"))

def main():
    out = sys.argv[1] if len(sys.argv) > 1 else "leos_quest_part1_3d.mp4"
    prev = os.environ.get("PREVIEW")
    if prev:
        os.makedirs(out, exist_ok=True)
        for s in prev.split(","):
            t = float(s); i = int(round(t * R.FPS))
            R.finish(panel_at(i, t), t).save(os.path.join(out, f"t{t:05.2f}.png"))
        return
    n = len([f for f in os.listdir("frames3d") if f.endswith(".png")])
    ff = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
                           "-s", f"{R.VW}x{R.VH}", "-r", str(R.FPS), "-i", "-", "-c:v", "libx264",
                           "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p",
                           "-movflags", "+faststart", out], stdin=subprocess.PIPE)
    for i in range(n):
        t = i / R.FPS
        ff.stdin.write(R.finish(panel_at(i, t), t).tobytes())
    ff.stdin.close(); ff.wait()
    print("done", out, n, "frames")

if __name__ == "__main__":
    main()

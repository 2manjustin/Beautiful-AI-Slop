"""bank.py            fills assets/bank: reference pictures (refs) and reaction clips cut from FINISHED frames; what is not finished yet is listed as waiting. Run again any time.
   A reaction is a folder of clean pictures without captions or HUD. Use one in any episode: "pictures": {"final": "D:/AI slop for claude/studio/assets/bank/reactions/NAME"}, frames = as many as needed."""
import os, shutil, subprocess, sys
sys.dont_write_bytecode = True; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)) + "/lib"); from manifest import ROOT, J, dump
B = ROOT + "/assets/bank"; d = J(B + "/bank.json")
for n, p in d["refs"].items():
    if p and os.path.exists(p): shutil.copy2(p, f"{B}/refs/{n}.png")
    print(f"  ref {n:8} {'ready' if p and os.path.exists(p) else 'WAITING'}")
for n, r in d["reactions"].items():
    s = r["from"]; a, N = r["first"], r["frames"]; o = f"{B}/reactions/{n}"; k = os.path.dirname(s) + "/check.json"; ok = os.path.exists(k) and J(k).get("ok") and all(os.path.exists(f"{s}/{a + f:04d}.png") for f in range(N)); have = os.path.exists(f"{o}/{N:04d}.png")
    if ok:
        os.makedirs(o, exist_ok=True); [shutil.copy2(f"{s}/{a + f:04d}.png", f"{o}/{f + 1:04d}.png") for f in range(N)]
        subprocess.run(["ffmpeg", "-v", "error", "-nostdin", "-y", "-framerate", "24", "-i", o + "/%04d.png", "-vf", "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p", "-c:v", "libx264", "-threads", "3", "-crf", "14", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", f"{B}/reactions/{n}.mp4"], check=True)
    print(f"  reaction {n:24} {N / 24:.2f} s  {'ready' if ok or have else 'WAITING for the finished shot'}")

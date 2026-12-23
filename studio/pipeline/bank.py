"""bank.py SERIES     reference pictures and reusable reaction clips of a series, listed in projects/SERIES/bank.json -> media_root/SERIES/bank/{refs,reactions}. Run again any time.
   bank.json: {"refs": {"NAME": "picture.png"}, "reactions": {"NAME": {"from": "folder with 0001.png ...", "first": 1, "frames": 42, "note": "..."}}}
   A reaction is cut only from FINISHED pictures (check.json beside the folder says ok); what is not finished is listed as waiting. It has no captions and no HUD.
   Use one in any episode of the series: "pictures": {"final": "bank/reactions/NAME"}, frames = as many as needed."""
import os, shutil, subprocess, sys
sys.dont_write_bytecode = True; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)) + "/lib")
import machine; from manifest import J


def main(series):
    f = f"{machine.get('projects_root')}/{series}/bank.json"; B = f"{machine.get('media_root')}/{series}/bank"
    if not os.path.exists(f): machine.stop(f"there is no {f}")
    machine.activate(); d = J(f); os.makedirs(B + "/refs", exist_ok=True)
    def place(p): p = machine.mapped(p); return p if machine.FULL.match(p) else next((q for q in (f"{machine.get('projects_root')}/{series}/{p}", f"{machine.get('media_root')}/{series}/{p}") if os.path.exists(q)), p)
    for n, p in d.get("refs", {}).items():
        p = place(p) if p else None; ok = bool(p) and os.path.exists(p)
        if ok: shutil.copy2(p, f"{B}/refs/{n}.png")
        print(f"  ref {n:8} {'ready' if ok else 'WAITING'}")
    for n, r in d.get("reactions", {}).items():
        s = place(r["from"]); a, N = r["first"], r["frames"]; o = f"{B}/reactions/{n}"; k = os.path.dirname(s) + "/check.json"
        ok = os.path.exists(k) and J(k).get("ok") and all(os.path.exists(f"{s}/{a + i:04d}.png") for i in range(N)); have = os.path.exists(f"{o}/{N:04d}.png")
        if ok:
            os.makedirs(o, exist_ok=True); [shutil.copy2(f"{s}/{a + i:04d}.png", f"{o}/{i + 1:04d}.png") for i in range(N)]
            subprocess.run(["ffmpeg", "-v", "error", "-nostdin", "-y", "-framerate", "24", "-i", o + "/%04d.png", "-vf", "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p", "-c:v", "libx264", "-threads", "3", "-crf", "14", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", f"{B}/reactions/{n}.mp4"], check=True)
        print(f"  reaction {n:24} {N / 24:.2f} s  {'ready' if ok or have else 'WAITING for the finished shot'}")


if __name__ == "__main__":
    if len(sys.argv) != 2: sys.exit(__doc__)
    main(sys.argv[1])

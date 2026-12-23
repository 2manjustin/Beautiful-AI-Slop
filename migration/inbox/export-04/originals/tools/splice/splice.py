"""splice.py - rebuild the user's compilation: keep HQ clips + cards + the ORIGINAL audio, swap in new renders.

usage: python splice.py plan.json out.mp4
plan.json = {"video": ".../sample.mp4", "segments": ".../segments.json",
             "replace": {"12": {"clip": "path/to/frames_or_mp4", "fps": 24,
                                "overlays": [{"type": "sub", "text": "...", "t0": 0.4, "t1": 2.9},
                                             {"type": "hud", "title": "COMBO x3", "sub": "VOCAB STREAK!",
                                              "colour": "gold", "pos": "tr", "progress": 0.6, "t0": 0.0, "t1": 3.0}]}}}
Times in overlays are seconds from the segment start. A replacement clip is fitted to exactly the segment length
(last frame held if short, trimmed if long), scaled to 1920x1080, then overlays are composited.
"""
import json, os, subprocess, sys, tempfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import overlay as OV


def ff(*a):
    subprocess.run(["ffmpeg", "-v", "error", "-y", *map(str, a)], check=True)


def main(plan_path, out):
    plan = json.load(open(plan_path, encoding="utf-8"))
    segs = plan["segments"]
    if isinstance(segs, str):
        segs = json.load(open(segs, encoding="utf-8"))
    if plan.get("only"):  # preview: a contiguous range [first_i, last_i]; audio is offset to match
        a_, b_ = plan["only"]
        segs = [s for s in segs if a_ <= s["i"] <= b_]
    rep = plan.get("replace", {})
    work = tempfile.mkdtemp(prefix="splice_", dir=os.path.dirname(os.path.abspath(out)))
    parts = []
    enc = ["-c:v", "libx264", "-preset", "medium", "-crf", "16", "-pix_fmt", "yuv420p", "-r", "24", "-an"]
    for s in segs:
        i, t0, t1 = s["i"], s["start"], s["end"]
        dur = t1 - t0
        p = os.path.join(work, f"p{i:02d}.mp4")
        r = rep.get(str(i))
        if not r:
            ff("-ss", f"{t0:.3f}", "-i", plan["video"], "-t", f"{dur:.3f}", *enc, p)
        else:
            clip = r["clip"]
            src = ["-framerate", str(r.get("fps", 24)), "-i", os.path.join(clip, "%04d.png")] if os.path.isdir(clip) else ["-i", clip]
            ins, chains, last = list(src), [], "[0:v]"
            chains.append(f"{last}scale=1920:1080:flags=lanczos,fps=24,tpad=stop_mode=clone:stop_duration={dur + 1:.2f},trim=duration={dur:.3f},setpts=PTS-STARTPTS[v0]")
            last = "[v0]"
            for k, o in enumerate(r.get("overlays", [])):
                png = os.path.join(work, f"o{i:02d}_{k}.png")
                if o["type"] == "sub":
                    OV.subtitle(o["text"]).save(png)
                else:
                    OV.hud(o["title"], o.get("sub", ""), o.get("colour", "cyan"), tuple(o["pos"]) if isinstance(o.get("pos"), list) else o.get("pos", "tr"),
                           o.get("progress"), o.get("scale", 1.4), o.get("width")).save(png)
                ins += ["-loop", "1", "-i", png]
                a, b = max(0.0, o.get("t0", 0.0)), min(dur, o.get("t1", dur))
                chains.append(f"{last}[{k + 1}:v]overlay=0:0:enable='between(t,{a:.3f},{b:.3f})':shortest=1[v{k + 1}]")
                last = f"[v{k + 1}]"
            ff(*ins, "-filter_complex", ";".join(chains), "-map", last, "-t", f"{dur:.3f}", *enc, p)
        parts.append(p)
    lst = os.path.join(work, "list.txt")
    with open(lst, "w") as f:
        f.writelines(f"file '{p.replace(os.sep, '/')}'\n" for p in parts)
    silent = os.path.join(work, "video.mp4")
    ff("-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", silent)
    ff("-i", silent, "-ss", f"{segs[0]['start']:.3f}", "-i", plan["video"], "-map", "0:v", "-map", "1:a", "-c:v", "copy",
       "-c:a", "aac", "-b:a", "192k", "-shortest", out)
    print("WROTE", out)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])

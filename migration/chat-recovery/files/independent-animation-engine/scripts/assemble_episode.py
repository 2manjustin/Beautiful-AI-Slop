#!/usr/bin/env python3
"""Assemble rendered scenes into an episode with transitions (ffmpeg only).

  python3 scripts/assemble_episode.py EDIT.json [--out FILE.mp4]

EDIT.json:
  {"episode_id": "EP00_pilot",
   "clips": [ {"file": "outputs/EP00_pilot/SC01_acceptance/preview/SC01_acceptance_preview.mp4"},
              {"file": "...SC02.mp4", "transition": "whip", "duration": 0.35},
              {"file": "...", "transition": "fade", "duration": 0.5, "trim": [0.0, 6.0]} ],
   "captions": false}

transition (into this clip): cut (default) | fade | dissolve | fadeblack | whip (= slideleft + motion blur feel) |
                             wipeleft | wiperight | slideleft | slideright | circleopen   (any ffmpeg xfade name works)
Audio is cross-faded over the same duration (acrossfade). All clips must share resolution and fps
(they do when rendered with the same quality preset). Writes <out> and <out>.edl.json (what was used)."""
import argparse, json, os, subprocess, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ALIAS = {"dissolve": "fade", "whip": "slideleft", "whip_right": "slideright"}


def probe(f):
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration:stream=codec_type,width,height,r_frame_rate",
                        "-of", "json", f], capture_output=True, text=True, check=True)
    j = json.loads(r.stdout); v = next(s for s in j["streams"] if s["codec_type"] == "video")
    return float(j["format"]["duration"]), (v["width"], v["height"]), v["r_frame_rate"], any(s["codec_type"] == "audio" for s in j["streams"])


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("edit"); ap.add_argument("--out"); A = ap.parse_args()
    E = json.load(open(A.edit)); clips = E["clips"]
    out = A.out or os.path.join(ROOT, "outputs", E["episode_id"], f"{E['episode_id']}_assembled.mp4")
    os.makedirs(os.path.dirname(out), exist_ok=True)
    info = []
    for c in clips:
        f = c["file"] if os.path.isabs(c["file"]) else os.path.join(ROOT, c["file"])
        if not os.path.exists(f): sys.exit(f"missing clip {f}")
        d, wh, fr, has_a = probe(f); t0, t1 = c.get("trim", [0, d]); info.append(dict(f=f, d=t1 - t0, t0=t0, wh=wh, fr=fr, a=has_a))
    if len({i["wh"] for i in info}) > 1 or len({i["fr"] for i in info}) > 1:
        sys.exit("clips differ in resolution/fps - render them with the same quality preset: " + str([(i['wh'], i['fr']) for i in info]))
    inputs, fc = [], []; fpsv = info[0]["fr"]
    for k, i in enumerate(info):
        inputs += ["-i", i["f"]]
        fc.append(f"[{k}:v]trim={i['t0']}:{i['t0'] + i['d']},setpts=PTS-STARTPTS,fps={fpsv},settb=AVTB,format=yuv420p[v{k}]")
        if i["a"]: fc.append(f"[{k}:a]atrim={i['t0']}:{i['t0'] + i['d']},asetpts=PTS-STARTPTS,aformat=sample_rates=48000:channel_layouts=stereo[a{k}]")
        else: fc.append(f"anullsrc=r=48000:cl=stereo,atrim=0:{i['d']}[a{k}]")
    vl, al, length = "v0", "a0", info[0]["d"]
    for k in range(1, len(info)):
        tr = clips[k].get("transition", "cut"); dur = float(clips[k].get("duration", 0.4)) if tr != "cut" else 0.0
        if tr == "cut":
            fc.append(f"[{vl}][v{k}]concat=n=2:v=1:a=0,settb=AVTB[vx{k}]"); fc.append(f"[{al}][a{k}]concat=n=2:v=0:a=1[ax{k}]")
            length += info[k]["d"]
        else:
            name = ALIAS.get(tr, tr); off = max(0.0, length - dur)
            fc.append(f"[{vl}][v{k}]xfade=transition={name}:duration={dur}:offset={off:.3f}[vx{k}]")
            fc.append(f"[{al}][a{k}]acrossfade=d={dur}[ax{k}]")
            length += info[k]["d"] - dur
        vl, al = f"vx{k}", f"ax{k}"
    cmd = ["ffmpeg", "-y", "-loglevel", "error", *inputs, "-filter_complex", ";".join(fc), "-map", f"[{vl}]", "-map", f"[{al}]",
           "-c:v", "libx264", "-crf", "18", "-preset", "medium", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "160k", "-movflags", "+faststart", out]
    print("  $", " ".join(cmd[:6]), "... (filter graph in .edl.json)"); subprocess.run(cmd, check=True)
    json.dump(dict(edit=E, resolved=info, filter_complex=";".join(fc), duration_s=round(length, 3)), open(out + ".edl.json", "w"), indent=1)
    print("ASSEMBLED", out, f"{length:.2f}s")


if __name__ == "__main__":
    main()

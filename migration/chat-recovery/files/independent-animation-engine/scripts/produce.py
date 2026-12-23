#!/usr/bin/env python3
"""Scene production orchestrator (runs with system python3; calls Blender + ffmpeg).

  python3 scripts/produce.py SCENE.json [--quality draft|preview|standard|final] [--out DIR]
                            [--frames A-B] [--shots A,B] [--still N] [--skip-render] [--burn-captions] [--jobs N]

Steps: validate -> dialogue TTS + visemes -> Blender build/QC/render -> encode -> audio mix ->
captions -> mux -> manifest. Every step's output is kept so any single step can be re-run.
Exit code 3 = QC gate failed (nothing rendered)."""
import argparse, hashlib, json, os, subprocess, sys, time, shutil
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, ROOT)
from pipeline import audio, validate


def sh(cmd, **kw):
    print("  $", " ".join(cmd) if isinstance(cmd, list) else cmd); return subprocess.run(cmd, check=True, **kw)


def srt_time(t):
    h = int(t // 3600); m = int(t % 3600 // 60); s = t % 60
    return "%02d:%02d:%06.3f" % (h, m, s)


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("scene"); ap.add_argument("--quality"); ap.add_argument("--out")
    ap.add_argument("--frames"); ap.add_argument("--shots"); ap.add_argument("--still"); ap.add_argument("--skip-render", action="store_true")
    ap.add_argument("--burn-captions", action="store_true"); ap.add_argument("--no-qc-gate", action="store_true")
    ap.add_argument("--jobs", type=int, default=1, help="parallel Blender processes, each rendering a contiguous frame chunk")
    A = ap.parse_args()
    spec = json.load(open(A.scene)); errs = validate.scene(spec, ROOT)
    if errs:
        print("SCENE INVALID:"); [print("  -", e) for e in errs]; sys.exit(2)
    print("VALID", A.scene)
    q = A.quality or spec.get("quality", "preview")
    out = A.out or os.path.join(ROOT, "outputs", spec["episode_id"], spec["scene_id"], q)
    os.makedirs(out, exist_ok=True); t_start = time.time()
    # 1 dialogue
    lines = []; vis = {"lines": []}; adir = os.path.join(out, "audio"); os.makedirs(adir, exist_ok=True)
    for i, d in enumerate(spec.get("dialogue", [])):
        wav = d.get("audio") and os.path.join(ROOT, d["audio"])
        if not wav:
            wav = os.path.join(adir, f"line{i:02d}_{d['char']}.wav"); audio.tts(d["text"], d["char"], wav, ROOT)
        dur = audio.wav_duration(wav); v, method = audio.visemes(wav, d["text"], d["char"], ROOT)
        vis["lines"].append(dict(char=d["char"], t0=d["t"], duration=dur, visemes=v, text=d["text"], method=method, expression_after=d.get("expression_after")))
        lines.append((d["t"], wav)); print(f"  line {i} {d['char']} {dur:.2f}s visemes={len(v)} ({method})")
    vfile = os.path.join(out, "visemes.json"); json.dump(vis, open(vfile, "w"), indent=1)
    srt_lines = sorted(vis["lines"], key=lambda l: l["t0"])
    for a_, b_ in zip(srt_lines, srt_lines[1:]):
        if a_["t0"] + a_["duration"] > b_["t0"] - 0.1:
            print(f"DIALOGUE OVERLAP: {a_['char']} line ends {a_['t0'] + a_['duration']:.2f}s but {b_['char']} starts {b_['t0']:.2f}s - retime the scene"); sys.exit(2)
    for l in srt_lines:
        if l["t0"] + l["duration"] > spec["duration_s"]: print(f"DIALOGUE RUNS PAST SCENE END: {l['text'][:30]}"); sys.exit(2)
    # 2 render
    if not A.skip_render:
        cmd = ["xvfb-run", "-a", "blender", "-b", "-P", os.path.join(ROOT, "scripts", "render_scene.py"), "--", os.path.abspath(A.scene), out, "--visemes", vfile, "--quality", q]
        for k in ("frames", "shots", "still"):
            if getattr(A, k): cmd += [f"--{k}", getattr(A, k)]
        if A.no_qc_gate: cmd += ["--no-qc-gate"]
        jobs = 1 if A.still else max(1, A.jobs)
        if jobs == 1:
            procs = [(cmd, subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True))]
        else:
            fa, fb = (int(x) for x in A.frames.split("-")) if A.frames else (1, int(round(spec["duration_s"] * spec.get("fps", 24))))
            n = fb - fa + 1; step = -(-n // jobs); procs = []
            base = [c for i, c in enumerate(cmd) if not (c == "--frames" or (i and cmd[i - 1] == "--frames"))]
            for j in range(jobs):
                a_, b_ = fa + j * step, min(fb, fa + (j + 1) * step - 1)
                if a_ > b_: continue
                cj = base + ["--frames", f"{a_}-{b_}"]; print("  $", " ".join(cj))
                procs.append((cj, subprocess.Popen(cj, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)))
        logs, codes = [], []
        for cj, p_ in procs:
            o_, _ = p_.communicate(); logs.append(o_); codes.append(p_.returncode)
        log = "\n".join(logs); open(os.path.join(out, "blender.log"), "w").write(log)
        for ln in log.splitlines():
            if ln.startswith(("QC", "RENDER_DONE", "Traceback")) or "Error" in ln: print("  ", ln)
        if 3 in codes: print("QC GATE FAILED - see", os.path.join(out, "qc.json")); sys.exit(3)
        if any(codes): print("BLENDER FAILED - see blender.log"); sys.exit(1)
        if jobs > 1 and not A.still:
            mp = os.path.join(out, "blender_manifest.json"); bm_ = json.load(open(mp)); bm_["frames"] = [fa, fb]; bm_["jobs"] = jobs
            json.dump(bm_, open(mp, "w"), indent=1)
    if A.still: print("still written to", os.path.join(out, "frames")); return
    # 3 audio mix + captions
    mixp = audio.mix(spec, out, ROOT, lines)
    srt = os.path.join(out, "captions.srt")
    with open(srt, "w") as f:
        cl = sorted(vis["lines"], key=lambda l: l["t0"])
        for i, ln in enumerate(cl):
            end = ln['t0'] + ln['duration'] + 0.3   # captions linger 0.3 s but never overlap the next line
            if i + 1 < len(cl): end = min(end, cl[i + 1]["t0"] - 0.02)
            f.write(f"{i+1}\n{srt_time(ln['t0'])} --> {srt_time(end)}\n{ln['text']}\n\n")
    # 4 encode (frames -> mp4) + mux audio
    fps = spec.get("fps", 24); frames = os.path.join(out, "frames", "%04d.png")
    bm = json.load(open(os.path.join(out, "blender_manifest.json")))
    video = os.path.join(out, f"{spec['scene_id']}_{q}.mp4")
    vf = ["-vf", f"subtitles={srt}:force_style='FontSize=20,Outline=2'"] if (A.burn_captions and vis["lines"]) else []
    sh(["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(fps), "-start_number", str(bm["frames"][0]), "-i", frames,
        "-ss", str((bm["frames"][0] - 1) / fps), "-i", mixp, *vf, "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "18", "-preset", "medium",
        "-c:a", "aac", "-b:a", "160k", "-shortest", "-movflags", "+faststart", video])
    # 5 manifest (reproducibility)
    def h(p): return hashlib.sha256(open(p, "rb").read()).hexdigest()[:16]
    git = subprocess.run(["git", "-C", ROOT, "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip() or "uncommitted"
    locks = {c["id"]: json.load(open(os.path.join(ROOT, "assets", "characters", c["id"], "lock.json")))["fingerprint"][:16] for c in spec["characters"]}
    man = dict(scene_id=spec["scene_id"], episode_id=spec["episode_id"], quality=q, scene_file=os.path.relpath(A.scene, ROOT), scene_sha=h(A.scene),
               git_commit=git, character_fingerprints=locks, environment=spec.get("environment"),
               asset_file_sha256={os.path.relpath(f, ROOT): h(f) for f in [os.path.join(ROOT, "assets", "environments", spec["environment"], spec["environment"] + ".blend")] * bool(spec.get("environment")) + [os.path.join(ROOT, "assets", "props", "props.blend")] if os.path.exists(f)},
               tools=dict(blender=bm["blender"], ffmpeg=subprocess.run(["ffmpeg", "-version"], capture_output=True, text=True).stdout.split("\n")[0],
                          espeak=subprocess.run(["espeak-ng", "--version"], capture_output=True, text=True).stdout.strip()),
               render=bm, qc=json.load(open(os.path.join(out, "qc.json")))["pass"], output=os.path.relpath(video, ROOT),
               wall_seconds=round(time.time() - t_start, 1), seeds="none (deterministic: no stochastic generation anywhere in the pipeline)")
    json.dump(man, open(os.path.join(out, "manifest.json"), "w"), indent=1)
    print("DONE", video, f"{man['wall_seconds']}s")


if __name__ == "__main__":
    main()

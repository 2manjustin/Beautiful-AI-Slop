#!/usr/bin/env python
"""Motion-cadence QA for rendered episodes and source clips.

Decodes each video at 160x90 luma and computes the per-frame mean absolute difference
d[i] = MAD(frame i+1, frame i) (0..255 scale). Reports:

* duplicate frames  - d ~ 0 while the neighbouring frames move (pulldown / slow-mo repeats)
* reversals         - ping-pong turnarounds: frame i+1 looks like frame i-1 again while
                      the shot is moving (palindrome test)
* spikes            - jumps far above the local motion level that are not at a known cut
                      (whip smears, flashes, skipped frames)
* outlier frames    - a single frame that differs from both neighbours while those two
                      match each other (flash frames, glitch frames)
Informational: cadence dips (frames moving < 40% of both neighbours), global-motion
direction flips (phase correlation), motion stats.

Cuts: a sidecar written by render_episode.py (output/_tmp/part{N}_{fmt}_cuts.json, found
automatically for output/part{N}_{fmt}.mp4, or --cuts) lists the intended cut frames and
hold spans. Without one, a spike is accepted as a cut when the two frames are structurally
unrelated (low correlation) - i.e. a real scene change rather than a glitch.

Usage:
    python scripts/check_cadence.py output/part1_vertical.mp4 [more.mp4 ...] [--json out.json]
Exit status 1 if any video has duplicates, reversals, unexplained spikes or outlier frames.
"""
from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import FFMPEG, OUTPUT, video_info  # noqa: E402

AW, AH = 160, 90
DUP_ABS = 0.30          # MAD below this is "no change" (H.264 noise on a repeated frame ~0.0-0.15)
DUP_REL = 0.12          # ...or below this fraction of the neighbours' motion
MOVING = 0.80           # neighbours must move at least this much for a dup / reversal to count
SPIKE_ABS = 12.0
SPIKE_REL = 4.0


def decode(path: Path) -> tuple[np.ndarray, float]:
    info = video_info(path)
    r = subprocess.run([FFMPEG, "-v", "error", "-nostdin", "-i", str(path), "-an", "-sn",
                        "-vf", f"scale={AW}:{AH}:flags=area,format=gray", "-fps_mode", "passthrough",
                        "-f", "rawvideo", "-pix_fmt", "gray", "-"], capture_output=True)
    n = len(r.stdout) // (AW * AH)
    fr = np.frombuffer(r.stdout[:n * AW * AH], np.uint8).reshape(n, AH, AW).astype(np.float32)
    return fr, info["fps"] or 24.0


def phase_shift(a: np.ndarray, b: np.ndarray, win: np.ndarray) -> tuple[float, float, float]:
    """(dx, dy, peak) global translation b relative to a by phase correlation."""
    A = np.fft.fft2((a - a.mean()) * win)
    B = np.fft.fft2((b - b.mean()) * win)
    R = A.conj() * B
    R /= np.abs(R) + 1e-6
    c = np.fft.ifft2(R).real
    y, x = np.unravel_index(np.argmax(c), c.shape)
    if y > AH // 2:
        y -= AH
    if x > AW // 2:
        x -= AW
    return float(x), float(y), float(c.max())


def corr(a: np.ndarray, b: np.ndarray) -> float:
    a = a - a.mean()
    b = b - b.mean()
    den = float(np.sqrt((a * a).sum() * (b * b).sum())) + 1e-6
    return float((a * b).sum() / den)


def load_sidecar(video: Path, explicit: str | None) -> dict | None:
    cand = Path(explicit) if explicit else None
    if cand is None:
        m = re.match(r"(part\d+)_(horizontal|vertical)(_preview)?$", video.stem)
        if m:
            cand = OUTPUT / "_tmp" / f"{m.group(1)}_{m.group(2)}{m.group(3) or ''}_cuts.json"
    if cand and cand.exists():
        try:
            return json.loads(cand.read_text(encoding="utf-8"))
        except Exception:  # noqa: BLE001
            return None
    return None


def runs(idx: list[int]) -> list[tuple[int, int]]:
    out = []
    for i in idx:
        if out and i == out[-1][1] + 1:
            out[-1][1] = i
        else:
            out.append([i, i])
    return [tuple(x) for x in out]


def analyse(path: Path, cuts_json: str | None = None, verbose: bool = True) -> dict:
    fr, fps = decode(path)
    n = len(fr)
    if n < 3:
        return {"video": str(path), "frames": n, "error": "too few frames", "problems": 1}
    d = np.abs(np.diff(fr, axis=0)).mean((1, 2))           # d[i]: frame i -> i+1
    side = load_sidecar(path, cuts_json)
    cut_frames = set(side.get("cuts", [])) if side else set()   # frame index that starts a new shot
    dip_frames = set()
    for c in (side or {}).get("dips", []):
        dip_frames.update(range(c - 2, c + 3))
    hold_spans = [tuple(h) for h in (side or {}).get("holds", [])]
    fade_from = (side or {}).get("end_fade_from", n)

    def at_cut(i: int) -> bool:                             # transition i -> i+1
        return (i + 1) in cut_frames or (i + 1) in dip_frames

    # local motion level (median of the surrounding 9 transitions, excluding spikes)
    k = 4
    pad = np.pad(d, k, mode="edge")
    local = np.array([np.median(np.delete(pad[i:i + 2 * k + 1], k)) for i in range(len(d))])

    dups, dips, revs, spikes, outliers, auto_cuts = [], [], [], [], [], []
    for i in range(len(d)):
        nb = [d[j] for j in (i - 1, i + 1) if 0 <= j < len(d) and not at_cut(j)]
        if i >= fade_from - 1:
            continue
        move = min(nb) if nb else 0.0
        if nb and move > MOVING and not at_cut(i):
            if d[i] < max(DUP_ABS, DUP_REL * move):
                dups.append(i + 1)                            # frame i+1 repeats frame i
            elif d[i] < 0.4 * move:
                dips.append(i + 1)
        # spikes
        if d[i] > max(SPIKE_ABS, SPIKE_REL * max(local[i], 0.5)):
            if at_cut(i):
                continue
            if side is None and corr(fr[i], fr[i + 1]) < 0.55:
                auto_cuts.append(i + 1)
                continue
            spikes.append(i + 1)
    # outlier frames: f[i] unlike both neighbours, neighbours alike
    for i in range(1, n - 1):
        if at_cut(i - 1) or at_cut(i) or i >= fade_from:
            continue
        a, b = d[i - 1], d[i]
        skip = float(np.abs(fr[i + 1] - fr[i - 1]).mean())
        if min(a, b) > max(6.0, 3 * local[i]) and skip < 0.35 * min(a, b):
            outliers.append(i)
    # reversals (ping-pong turnaround): frame i+1 ~ frame i-1 while the shot moves
    for i in range(1, n - 1):
        if at_cut(i - 1) or at_cut(i) or i >= fade_from - 1:
            continue
        a, b = d[i - 1], d[i]
        if min(a, b) < MOVING:
            continue
        back = float(np.abs(fr[i + 1] - fr[i - 1]).mean())
        if back < 0.5 * min(a, b) and i not in outliers:
            revs.append(i)
    # global motion direction flips (info only; camera shake on alerts is intentional)
    win = np.outer(np.hanning(AH), np.hanning(AW)).astype(np.float32)
    shifts = []
    for i in range(len(d)):
        shifts.append(phase_shift(fr[i], fr[i + 1], win) if not at_cut(i) else (0.0, 0.0, 0.0))
    flips = []
    for i in range(2, len(shifts) - 2):
        p0, p1 = shifts[i - 2:i], shifts[i:i + 2]
        for ax in (0, 1):
            a = [s[ax] for s in p0 if s[2] > 0.15]
            b = [s[ax] for s in p1 if s[2] > 0.15]
            if len(a) == 2 and len(b) == 2 and min(abs(x) for x in a + b) >= 1 \
                    and np.sign(a[0]) == np.sign(a[1]) != np.sign(b[0]) == np.sign(b[1]):
                flips.append(i)
    moving = d[d > MOVING]
    res = {
        "video": str(path), "frames": n, "fps": round(fps, 3),
        "sidecar": bool(side), "cuts": sorted(cut_frames) if side else auto_cuts,
        "holds": hold_spans,
        "duplicates": dups, "duplicate_runs": runs(dups),
        "reversals": revs, "spikes": spikes, "outliers": outliers,
        "cadence_dips": dips, "motion_flips": sorted(set(flips)),
        "motion_median": round(float(np.median(moving)) if len(moving) else 0.0, 3),
        "motion_cv": round(float(np.std(moving) / max(1e-6, np.mean(moving))) if len(moving) else 0.0, 3),
    }
    res["problems"] = len(dups) + len(revs) + len(spikes) + len(outliers)
    if verbose:
        def fmt(lst, m=24):
            s = ", ".join(f"{x}" for x in lst[:m])
            return s + (f", ... (+{len(lst) - m})" if len(lst) > m else "")

        def tc(f):
            return f"{f / fps:.2f}s"
        print(f"== {path}  ({n} frames @ {fps:g} fps, cuts from {'sidecar' if side else 'auto-detect'}: "
              f"{len(res['cuts'])})")
        print(f"   duplicate frames : {len(dups):4d}  {fmt(dups)}")
        if dups:
            print(f"     runs (start..end, time): {', '.join(f'{a}..{b}@{tc(a)}' for a, b in res['duplicate_runs'][:12])}")
        print(f"   reversals        : {len(revs):4d}  {fmt(revs)}")
        print(f"   spikes (non-cut) : {len(spikes):4d}  {fmt([f'{s}@{tc(s)}' for s in spikes])}")
        print(f"   outlier frames   : {len(outliers):4d}  {fmt(outliers)}")
        print(f"   cadence dips     : {len(dips):4d}  (info)  {fmt(dips, 12)}")
        print(f"   motion flips     : {len(res['motion_flips']):4d}  (info)")
        print(f"   holds            : {len(hold_spans):4d}  (info)  {hold_spans[:8]}")
        print(f"   motion median {res['motion_median']}, cv {res['motion_cv']}  ->  "
              f"{'OK' if res['problems'] == 0 else 'PROBLEMS: ' + str(res['problems'])}")
    return res


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("videos", nargs="+")
    ap.add_argument("--cuts", help="cut sidecar json (only with a single video)")
    ap.add_argument("--json", help="write the full report here")
    a = ap.parse_args()
    reports = [analyse(Path(v), a.cuts if len(a.videos) == 1 else None) for v in a.videos]
    if a.json:
        Path(a.json).write_text(json.dumps(reports, indent=1), encoding="utf-8")
    bad = [r["video"] for r in reports if r.get("problems")]
    if bad:
        print(f"FAIL: {len(bad)}/{len(reports)} video(s) with cadence problems")
        sys.exit(1)
    print(f"PASS: {len(reports)} video(s)")


if __name__ == "__main__":
    main()

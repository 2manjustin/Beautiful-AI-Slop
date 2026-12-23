#!/usr/bin/env python3
"""Shot- and frame-level motion analysis of a rendered video (e.g. a Higgsfield clip).

MEASURED (from pixels): cut times, shot durations, global camera motion per frame
(translation / zoom / rotation from a RANSAC similarity fit on tracked features),
foreground-vs-background motion energy, brightness/colour drift, keyframes.
ESTIMATED: camera move labels (push-in, pan, orbit...) are classifications of the
measured 2-D motion; true 3-D camera paths, focal lengths and model settings are
NOT recoverable from a rendered clip and are never reported as fact.

usage: python3 analyze_motion.py VIDEO OUTDIR
"""
import sys, json, os, math
import cv2, numpy as np

def hist(frame):
    hsv = cv2.cvtColor(frame, cv2.COLOR_BGR2HSV)
    h = cv2.calcHist([hsv], [0, 1], None, [32, 32], [0, 180, 0, 256])
    return cv2.normalize(h, h).flatten()

def classify(tx, ty, zoom, rot, n):
    """Label a shot from its cumulative 2-D motion (normalised by frame width)."""
    labels = []
    if abs(zoom) > 0.04: labels.append("push-in" if zoom > 0 else "pull-out")
    if abs(tx) > 0.08: labels.append("pan/track " + ("left" if tx > 0 else "right"))
    if abs(ty) > 0.06: labels.append("tilt/crane " + ("up" if ty > 0 else "down"))
    if abs(rot) > 2: labels.append("roll/orbit-like rotation")
    if not labels: labels.append("static / locked-off (micro drift only)")
    return labels

def main(video, outdir):
    os.makedirs(outdir, exist_ok=True)
    cap = cv2.VideoCapture(video)
    fps = cap.get(cv2.CAP_PROP_FPS); W = cap.get(3); H = cap.get(4)
    frames = []
    while True:
        ok, f = cap.read()
        if not ok: break
        frames.append(f)
    n = len(frames)
    # --- cut detection (histogram correlation + adaptive threshold) ---
    hs = [hist(f) for f in frames]
    d = [0.0] + [1 - cv2.compareHist(hs[i-1], hs[i], cv2.HISTCMP_CORREL) for i in range(1, n)]
    # second signal: mean absolute pixel difference of 64x36 grey thumbnails
    sm = [cv2.cvtColor(cv2.resize(f, (64, 36), interpolation=cv2.INTER_AREA), cv2.COLOR_BGR2GRAY).astype(np.float32) for f in frames]
    px = [0.0] + [float(np.mean(np.abs(sm[i] - sm[i-1]))) for i in range(1, n)]
    med = float(np.median(d)); pmed = float(np.median(px)) + 1e-3; cuts = [0]
    for i in range(1, n):
        local = np.median(px[max(1, i-6):i] + px[i+1:i+7]) + 1e-3
        hard = d[i] > max(0.35, med * 8) or (px[i] > 14 and px[i] > 5 * local)
        if hard and i - cuts[-1] > 6: cuts.append(i)
    bounds = cuts + [n]
    # --- per-frame global motion ---
    gray = [cv2.cvtColor(cv2.resize(f, (427, 240)), cv2.COLOR_BGR2GRAY) for f in frames]
    per = [dict(tx=0, ty=0, zoom=0, rot=0, fg=0)]
    for i in range(1, n):
        if i in cuts: per.append(dict(tx=0, ty=0, zoom=0, rot=0, fg=0)); continue
        p0 = cv2.goodFeaturesToTrack(gray[i-1], 400, 0.01, 6)
        if p0 is None: per.append(dict(tx=0, ty=0, zoom=0, rot=0, fg=0)); continue
        p1, st, _ = cv2.calcOpticalFlowPyrLK(gray[i-1], gray[i], p0, None)
        a, b = p0[st == 1], p1[st == 1]
        if len(a) < 8: per.append(dict(tx=0, ty=0, zoom=0, rot=0, fg=0)); continue
        M, inl = cv2.estimateAffinePartial2D(a, b, method=cv2.RANSAC, ransacReprojThreshold=1.5)
        if M is None: per.append(dict(tx=0, ty=0, zoom=0, rot=0, fg=0)); continue
        s = math.hypot(M[0, 0], M[1, 0])
        resid = np.linalg.norm((a @ M[:, :2].T + M[:, 2]) - b, axis=1)
        per.append(dict(tx=float(M[0, 2] / 427), ty=float(M[1, 2] / 240), zoom=float(s - 1),
                        rot=float(math.degrees(math.atan2(M[1, 0], M[0, 0]))),
                        fg=float(np.mean(resid[inl.ravel() == 0])) if (inl.ravel() == 0).any() else 0.0))
    shots = []
    for k in range(len(bounds) - 1):
        s0, s1 = bounds[k], bounds[k+1]
        seg = per[s0+1:s1] or [per[s0]]
        tx = sum(p["tx"] for p in seg); ty = sum(p["ty"] for p in seg)
        zoom = float(np.prod([1 + p["zoom"] for p in seg]) - 1); rot = sum(p["rot"] for p in seg)
        speed = [math.hypot(p["tx"], p["ty"]) + abs(p["zoom"]) for p in seg]
        # easing: compare mean speed in first/last 20% vs middle
        q = max(1, len(speed) // 5)
        ease = dict(start=float(np.mean(speed[:q])), middle=float(np.mean(speed[q:-q] or speed)), end=float(np.mean(speed[-q:])))
        brightness = [float(cv2.cvtColor(frames[i], cv2.COLOR_BGR2GRAY).mean()) for i in range(s0, s1, max(1,(s1-s0)//8))]
        shot = dict(index=k, start_frame=s0, end_frame=s1-1, start_s=round(s0/fps, 3), duration_s=round((s1-s0)/fps, 3),
                    measured=dict(cum_translation_x=round(tx, 4), cum_translation_y=round(ty, 4), cum_zoom=round(zoom, 4),
                                  cum_rotation_deg=round(rot, 3), mean_subject_motion_px=round(float(np.mean([p["fg"] for p in seg])), 3),
                                  camera_speed_profile=ease, brightness_samples=[round(x,1) for x in brightness]),
                    estimated=dict(camera_move=classify(tx, ty, zoom, rot, s1-s0),
                                   easing=("ease-in-out" if ease["middle"] > 1.3*max(ease["start"], ease["end"], 1e-6) else
                                           "ease-in" if ease["end"] > 1.5*ease["start"] else
                                           "ease-out" if ease["start"] > 1.5*ease["end"] else "linear/constant")))
        # keyframes: first, middle, last
        for tag, fi in (("a", s0), ("b", (s0+s1)//2), ("c", s1-1)):
            cv2.imwrite(f"{outdir}/shot{k:02d}_{tag}_f{fi:04d}.jpg", frames[fi])
        shots.append(shot)
    # contact sheet: 1 frame / 0.5 s
    step = max(1, int(fps/2)); thumbs = [cv2.resize(frames[i], (284, 160)) for i in range(0, n, step)]
    cols = 8; rows = math.ceil(len(thumbs)/cols)
    sheet = np.full((rows*160, cols*284, 3), 255, np.uint8)
    for i, t in enumerate(thumbs):
        cv2.putText(t, f"{i*step/fps:.1f}s", (4, 16), cv2.FONT_HERSHEY_SIMPLEX, 0.45, (0, 255, 255), 1)
        sheet[(i//cols)*160:(i//cols+1)*160, (i%cols)*284:(i%cols+1)*284] = t
    cv2.imwrite(f"{outdir}/contact_sheet.jpg", sheet)
    report = dict(video=os.path.basename(video), fps=fps, width=W, height=H, frames=n, duration_s=round(n/fps, 3),
                  shot_count=len(shots), cut_frames=cuts[1:], shots=shots,
                  per_frame_motion=[{k: round(v, 5) for k, v in p.items()} for p in per],
                  notes="measured = computed from pixels; estimated = classification/inference. 3-D camera path, lens, seed and model settings are not recoverable.")
    json.dump(report, open(f"{outdir}/analysis.json", "w"), indent=1)
    print(json.dumps({k: report[k] for k in ("video", "duration_s", "shot_count", "cut_frames")}))
    for s in shots: print(f"  shot {s['index']}: {s['start_s']}s +{s['duration_s']}s  {s['estimated']['camera_move']}  {s['estimated']['easing']}  subj={s['measured']['mean_subject_motion_px']}")

if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])

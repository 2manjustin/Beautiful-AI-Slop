---
name: motion-analysis
description: Measure camera moves, cuts, easing and subject motion in reference videos (e.g. Higgsfield clips) with OpenCV.
---

# motion-analysis

## Purpose
Turn reference clips into measured numbers (cut frames, per-frame pan/zoom/roll, subject motion) that scene files can reproduce, separating measured facts from estimates.

## When to use
Studying a reference clip before recreating it; building cinematography presets from examples.

## Inputs
Any mp4.

## Outputs
OUTDIR/analysis.json (measured + estimated per shot, per-frame motion), contact_sheet.jpg, shotNN_{a,b,c}_fXXXX.jpg keyframes.

## Dependencies
python3, opencv-python-headless, numpy.

## Workflow
1. Run the analyzer.
2. Open contact_sheet.jpg and verify cuts by eye (whip pans are read as motion, not cuts).
3. Read per_frame_motion around beats (zoom<0 = pull-out). Write findings in references/motion-analysis/REPORT.md marking measured vs estimated.
4. Translate into a scene's shots (see camera skill) and note the measurement in the shot's `_measured` field.

## Commands
```bash
python3 scripts/analyze_motion.py references/higgsfield-videos/CLIP.mp4 references/motion-analysis/CLIP
```

## Examples
Clip 070050: locked 0-3.0 s (zoom drift <1%), pull-out 3.2-6.5 s to 0.448× image scale, pan left/tilt up, ease-in-out → SC01 shots A/B.

## Verification
Cut list matches the contact sheet; cumulative numbers agree with what you see.

## Common mistakes
Claiming recovered 'settings' (seeds, prompts, lens) - generated video has no real camera; trusting cumulative values across whip pans.

## Troubleshooting
Missed hard cut → lower the pixel-diff threshold (14) in detect_cuts; tracking dropouts → check `fg` and the number of features in dark shots.

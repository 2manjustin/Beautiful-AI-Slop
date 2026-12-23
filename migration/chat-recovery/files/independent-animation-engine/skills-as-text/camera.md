---
name: camera
description: Shoot a performance with the camera library: shot sizes, angles, moves, lenses, presets - independent of the acting.
---

# camera

## Purpose
Cinematography that can be changed without touching animation: cameras sample the already-animated subjects.

## When to use
Writing the `shots` of a scene; reframing an existing scene; recreating a measured reference move.

## Inputs
Scene `shots` [{id, start_s, end_s, camera:{...}}], cameras/presets.json (21 presets), environment camera_bounds.

## Outputs
One camera per shot bound to timeline markers; QC camera_continuity + subject_visible.

## Dependencies
Blender 4.x.

## Workflow
1. Shots must be contiguous and cover the whole scene (validator).
2. Pick a preset or set size/angle/height/lens/move explicitly; explicit keys override the preset.
3. angle = azimuth relative to the first subject's facing (0 front, +90 from their left). Choose an angle that sees the faces of every subject in the shot.
4. Render stills at shot start/middle/end; adjust; re-run QC (occlusion is a warning).

## Commands
```bash
python3 scripts/produce.py SCENE.json --quality draft --still 220
python3 scripts/produce.py SCENE.json --shots C --quality draft
```

## Examples
{"id": "B", "start_s": 3.2, "end_s": 8.0, "camera": {"subject": "CHAR_01", "size": "medium_close", "size_to": "medium_wide", "move": "pull_out", "angle_to": -8, "height": -0.02, "height_to": 0.42, "ease": "ease_in_out", "move_span": [0, 0.7]}}

## Verification
QC camera_continuity ok (no >0.2 m / >12° jumps inside a shot, whips exempt); subject_visible has no warnings or they are intended.

## Common mistakes
Two-shot angle that shows one character's back; camera inside walls (bounds clamp slides it toward the subject - check framing); forgetting move_span holds.

## Troubleshooting
Blank/dark frame → camera outside room: check layout.json camera_bounds. Occlusion warning → raise height or change angle.

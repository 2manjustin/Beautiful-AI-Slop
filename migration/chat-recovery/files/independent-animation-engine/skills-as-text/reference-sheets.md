---
name: reference-sheets
description: Render turnaround, expression, viseme, pose, motion-sequence, material, scale and interaction sheets from the frozen models.
---

# reference-sheets

## Purpose
Production reference that can never drift, because every sheet is a render of the locked model stamped with its fingerprint.

## When to use
After any character rebuild; when an animator/outside vendor needs reference; before any optional AI generation (sheets become its image refs).

## Inputs
Frozen characters, animations/library.json motions, canon palette.

## Outputs
reference-sheets/<ID>/<ID>_{turnaround,expressions,visemes,poses,motion_walk,motion_sit,motion_celebrate,materials}.png; reference-sheets/cast_scale.png, cast_interactions.png.

## Dependencies
Blender 4.x + xvfb, Pillow inside Blender's python.

## Workflow
1. Run the builder (all sheets, or a subset with --ids/--sheets).
2. Inspect: turnaround labels in red = PROPOSED geometry (not shown by lineup); footer shows model lock + status.
3. Commit sheets with the model version they came from.

## Commands
```bash
xvfb-run -a blender -b -P scripts/build_reference_sheets.py -- reference-sheets            # everything (~40-60 min on 4 CPU cores)
xvfb-run -a blender -b -P scripts/build_reference_sheets.py -- /tmp/s --ids CHAR_01 --sheets turnaround,visemes --samples 8
```

## Examples
Sheets: turnaround (front, 3/4, L, R, 3/4 back, back, top), 19 expressions, 9 visemes (X,A-H), 12 poses, walk cycle (8 samples), sit/stand, celebrate, materials (detail renders + canon palette chips), cast scale with metre grid, 4 interactions.

## Verification
Every sheet footer shows the current lock fingerprint; scale sheet heights match canon (1.800/1.815/1.605/1.803 m); expressions are readable at thumbnail size.

## Common mistakes
Editing sheets in an image editor (they must stay reproducible); using sheets from an older model version.

## Troubleshooting
Grey band at the bottom of a cell → ortho camera plane below the floor: raise elevation. Characters facing away in interaction cells → heading convention: rotation z = h, facing = (sin h, −cos h).

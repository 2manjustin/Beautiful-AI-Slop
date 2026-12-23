---
name: quality-control
description: Automated QC gate run before every render: identity, deformation, foot sliding, floor, intersections, camera continuity, visibility, heights, props.
---

# quality-control

## Purpose
Catch continuity and identity errors before spending render time.

## When to use
Automatically on every produce/render; read qc.json whenever a render is refused or looks wrong.

## Inputs
A built scene (render_scene.py runs it).

## Outputs
OUTDIR/qc.json {checks:[{check, ok, severity, detail}], pass}; exit code 3 when an error-severity check fails.

## Dependencies
Blender 4.x.

## Workflow
1. Errors (gate): identity fingerprint, deformers, rig scale, character_intersection, floor_penetration, camera_continuity, heights vs canon (±3 cm), props above floor.
2. Warnings: foot_sliding (reports character + worst frames), subject_visible (ray-cast occlusion).
3. Fix the scene, not the check. `--no-qc-gate` is for debugging only and is recorded in the manifest log.

## Commands
```bash
python3 scripts/produce.py SCENE.json --quality draft --still 1   # QC lines are printed
```

## Examples
SC02 QC: pass; warning foot_sliding: 27 frames over 0.35 m/s, worst ('CHAR_03', 156, 0.83 m/s) during the end-of-walk step-turn (rigid legs).

## Verification
`QC_PASS True` and every warning explained.

## Common mistakes
Shipping with the gate disabled; ignoring repeated occlusion warnings.

## Troubleshooting
Intersection between seated and standing characters → move the standing mark 10 cm; camera jumps → a pos/pos_to discontinuity or bounds clamp inside a move.

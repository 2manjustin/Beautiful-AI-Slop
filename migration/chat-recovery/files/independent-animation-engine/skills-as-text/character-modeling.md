---
name: character-modeling
description: Build or rebuild the frozen 3-D character models (rig, face controls, materials) from canon/characters.json.
---

# character-modeling

## Purpose
Produce reusable rigged characters: rigid block anatomy, 100% one-bone weights, face decal atlases with expression/viseme/gaze controls.

## When to use
Only when canon changes (measurements, palette, face params) or a new canonical character is added.

## Inputs
canon/characters.json, scripts/build_face_atlas.py (face art), engine/characters.py (parametric builders).

## Outputs
assets/characters/<ID>/<ID>.blend, lock.json (status PROPOSED), face/upper_atlas.png, mouth_atlas.png, atlas_index.json.

## Dependencies
Blender 4.x (apt python3-numpy/python3-pil available to Blender's python), python3 + Pillow.

## Workflow
1. Edit canon only (never the .blend by hand).
2. Rebuild face atlas, then the model.
3. Run the consistency checks (character-consistency skill) and regenerate reference sheets.
4. Commit .blend + lock.json + atlases together. New fingerprint = new canon version: bump `version` in canon/characters.json.

## Commands
```bash
python3 scripts/build_face_atlas.py CHAR_01            # or no args = all
blender -b -P scripts/build_character.py -- CHAR_01    # or no args = all
```

## Examples
Rig bones: root, hips, spine, head, arm.L/R, hand.L/R, leg.L/R. Custom props: dim_* (measured landmarks in m), upper_u/v, mouth_u/v, gaze_u/v (drive the decal Mapping nodes via SUM drivers). Character faces −Y; character left = +X.

## Verification
Build prints the fingerprint + vertex count; lineup check passes; `blender -b assets/characters/CHAR_01/CHAR_01.blend` opens with drivers working (no Python-expression drivers needed).

## Common mistakes
Adding elbows/knees or deform weights (breaks the rigid design and QC); putting faces in geometry instead of the atlas; forgetting to regenerate sheets after a rebuild.

## Troubleshooting
Hair looks tiny/huge → metaball `ext` vs radius semantics (engine/util.py metaball_mesh, VIS=0.57). Washed-out colours → render_calibration in canon (white_albedo_scale, hair_albedo_scale).

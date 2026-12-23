---
name: character-consistency
description: Keep CHAR_01-04 identical in every shot: canon rules, model locks, identity QC, palette check. Use before approving any asset, sheet, render or outside (AI) clip.
---

# character-consistency

## Purpose
Guarantee that the Protagonist (CHAR_01), Mother (CHAR_02), Grandmother (CHAR_03) and Grandfather (CHAR_04) look exactly like the canonical lineup in every episode.

## When to use
Before approving a model, a reference sheet, a scene render or any externally generated clip; whenever someone proposes a design change.

## Inputs
references/original-character-lineup/family_lineup_ORIGINAL.png (SOURCE OF TRUTH), canon/characters.json, assets/characters/<ID>/lock.json.

## Outputs
Pass/fail verdicts: qc.json identity checks, palette ΔE report, lineup comparison render.

## Dependencies
Blender 4.x, python3 + numpy/Pillow/scikit-image (palette test).

## Workflow
1. Identity comes ONLY from the lineup. Supporting sheets lose every conflict (see canon/characters.json `conflicts_resolved_in_favour_of_lineup`).
2. Characters exist only as frozen .blend files; scenes *append* them, never edit them.
3. Every render runs `qc.run`, which re-fingerprints geometry+materials+bones and fails on any mismatch with lock.json, any deformer, or a scaled rig/bone.
4. After any canon change: rebuild (character-modeling skill), re-run the lineup + palette check, regenerate sheets, review side by side with the lineup, then the owner flips `status` in lock.json.

## Commands
```bash
xvfb-run -a blender -b -P tests/render_lineup_check.py -- /tmp/lineup.png
python3 tests/palette_check.py /tmp/lineup.png          # CIE76 ΔE per swatch vs the lineup
python3 scripts/produce.py SCENE.json --still 1          # prints QC lines incl. identity checks
```

## Examples
Last verified run: palette mean ΔE ≈ 8.2 (from 22.5 before calibration); heights 1.800 / 1.815 / 1.605 / 1.803 m (canon ratios 1.000 / 1.008 / 0.892 / 1.002).

## Verification
qc.json has `identity:<ID>` ok=true for every character; lineup render overlays the original within a few px; palette mean ΔE < 10 with no single swatch > 15 except documented hair highlights.

## Common mistakes
Using a Higgsfield frame or a supporting sheet as identity reference; editing a character inside a scene file; 'fixing' colours with scene lighting instead of canon.

## Troubleshooting
Identity check fails → the .blend was rebuilt or edited: compare fingerprint in lock.json vs qc.json; rebuild from canon or restore from git. ΔE high on hair → sample point on a highlight; compare against the swatch region.

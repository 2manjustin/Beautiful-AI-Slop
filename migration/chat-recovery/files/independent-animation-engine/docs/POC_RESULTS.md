# Proof of concept: results

All numbers below were measured in this repo on the 4-core, no-GPU machine.

## SC01: recreation of Higgsfield clip `hf_20261220_070050` ("the acceptance")

| Deliverable | Where |
|---|---|
| Motion report (reference) | `references/motion-analysis/hf_20261220_070050_*/` and `REPORT.md` (070050 timeline) |
| Storyboard (3 panels per shot, with beats) | `docs/storyboards/SC01_storyboard.jpg` (made by `scripts/make_storyboard.py`) |
| Scene configuration | `episodes/EP00_pilot/scenes/SC01_acceptance.json` (calibration history in the shots' `_measured` fields) |
| Animation + camera | Generated from the scene file by `engine/motion.py` and `engine/camera.py` |
| Draft render (640×360) | `outputs/EP00_pilot/SC01_acceptance/draft/SC01_acceptance_draft.mp4` |
| Preview render (854×480, 16 samples) | `outputs/EP00_pilot/SC01_acceptance/preview/SC01_acceptance_preview.mp4` |
| "Final" render | Not made on this machine. `final` is 1080p at 96 samples, an estimated 2–3 min per frame on CPU. Run `--quality final` on a GPU machine. |
| Comparison | `outputs/EP00_pilot/SC01_acceptance/comparison_v{1,2,3}/` and `comparison_final_preview/`. Each holds `compare.json`, `curves.png` and `side_by_side.mp4`. |

### Measured camera match

Image-space motion was measured with the same analyzer on both clips (`scripts/compare_clips.py`).

| Metric | Reference | v1 | v2 | v3 draft | v3 preview (delivered) |
|---|---|---|---|---|---|
| Final image scale (pull-out) | 0.450 | 0.528 | 0.378 | 0.455 | **0.473** |
| Final pan x (frame widths) | 0.371 | 0.273 | 0.502 | 0.409 | **0.379** |
| Final tilt y (frame heights) | 0.336 | 0.121 | 0.343 | 0.282 | **0.243** |
| Pull-out 10–90 % window (s) | 3.79–5.71 | 3.88–5.79 | 3.83–5.75 | 3.88–5.75 | **3.92–5.79** |
| Zoom-curve correlation | — | 0.995 | 0.998 | 0.997 | **0.997** |
| Pan / tilt correlation | — | 0.986 / 0.983 | 0.998 / 0.993 | 0.997 / 0.990 | **0.997 / 0.990** |

What changed between versions:

- **v1 → v2:**
  - Reframed shot A to a medium shot at 35 mm, so the laptop is in frame as in the reference.
  - Pulled the front booth ("wild wall", `hide_set_pieces`) so the camera shoots across the table.
  - Raised the end height.
- **v2 → v3:** a numeric correction of the end size and the end angle, computed from the v2 measurements.

Each pass took one draft render (about 8 minutes) plus one comparison.

The draft and preview of the same v3 scene measure slightly differently: scale 0.455 vs 0.473, tilt 0.282 vs 0.243. The tracker sees different detail at 360p and 480p, so differences of a few percent are measurement noise. The tilt shortfall of about 0.06–0.09 frame heights is real and would be the next correction (`height_to` up).

The preview took 1618 s to render (192 frames, about 8.4 s per frame), and QC passed.

### Deliberate differences from the reference (not errors)

- **Identity:** the characters are the canonical lineup models, not the clip's drifted versions.
- **Removed:** the non-canon chefs in the kitchen window, the Apple logo, the "YEY" pennant glitch and the confetti (no particle system yet).
- **Set:** the restaurant is the engine's canonical set, so wall layout and kitchen-window position differ from the generated clip.

## SC02: new scene, "late night" (no reference)

The protagonist is studying late and exhausted. Grandmother walks over, comforts him and speaks. He thanks her and resolves to keep going.

- **Elements used:** dialogue with placeholder TTS and lip-sync, a walk, a hand-on-shoulder interaction and four shots (wide push, emotional push-in, two-shot, close-up).
- **Look:** the night_study lighting, with the practical lanterns dimmed.
- **Draft:** `outputs/EP00_pilot/SC02_late_night/draft/SC02_late_night_draft.mp4` (15 s, 360 frames, 867 s render, QC pass).
- **Storyboard:** `docs/storyboards/SC02_storyboard.jpg`.
- **Known issues still open:**
  - In shot A the Grandmother's walk crosses close to the lens as a dark foreground shape for about 1.5 s.
  - At the end of shot B the protagonist turns his head away from the camera toward her.
  - Both read as staging choices, but a director may want them changed.
- **Known warning:** foot_sliding on the Grandmother's end-of-walk step-turn, 0.83 m/s peak. See the plan.
- **Issues found and fixed through draft stills:**
  - blown-out face from the laptop light;
  - a two-shot showing the Grandmother's back;
  - a gesture starting before she arrived;
  - overlapping dialogue (now refused automatically);
  - cropped close-ups.

## Episode assembly

`python3 scripts/assemble_episode.py episodes/EP00_pilot/edit.json` produces `outputs/EP00_pilot/EP00_pilot_assembled.mp4`: 22.4 s, SC01 then a fade-to-black then SC02.

## Reproducibility test (independent agent)

A separate agent was given only a fresh clone (commit 2c2d0cb), the README and the skills. It did the following:

1. Cloned the repo and ran `git lfs pull`.
2. Validated both scenes.
3. Rendered six draft stills: SC01 frames 40, 120 and 190; SC02 frames 60, 200 and 300.

Results:

- **All six were pixel-identical** to this team's full draft renders: mean absolute difference 0, maximum difference 0, and identical file sizes.
- Each still took 11–15 s.
- QC passed with the same warnings.

Documentation gaps it reported have since been fixed:

- `--out` and the naming of still files were undocumented;
- the QC example frame was out of date;
- the README understated the foot-slide peak;
- the `RENDER_DONE` message was confusing on stills.

Conclusion: the pipeline is deterministic. The same commit and the same command give the same pixels, and another agent can run it from the documentation alone.

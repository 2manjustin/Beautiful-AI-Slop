# Higgsfield reference clips: motion and cinematography report

Source: the 7 clips in `references/higgsfield-videos/`, downloaded from the user's Higgsfield workspace. All are 854×480 at 24 fps. Six were made with `seedance_2_5` and one (`142946`) with `kling_4_5_preview`. The model names come from the generation metadata the read-only connector returned.

Tool: `python3 scripts/analyze_motion.py VIDEO OUTDIR`. Each clip folder holds:

- `analysis.json`: measured and estimated data.
- `contact_sheet.jpg`
- `shotNN_{a,b,c}_fXXXX.jpg`: the first, middle and last frame of each shot.

## What is measured and what is estimated

**Measured** (computed from the pixels):

- **Cut frames.** A cut is detected when the HSV histogram correlation drops, or when a 64×36 grey frame difference exceeds 14 and is more than 5× the local median.
- **Per-frame global image motion.** Features are tracked with Lucas-Kanade optical flow, then a RANSAC similarity transform gives:
  - `tx` and `ty`: fraction of frame width per frame;
  - `zoom`: log scale;
  - `rot`: degrees.
- **Foreground residual** (`fg`): the motion not explained by the camera. It stands in for subject motion.
- **Per-shot brightness samples.**

**Estimated** (labels inferred from the measurements):

- Camera move names (push-in, pan, …). Image-space zoom cannot separate a dolly from a focal-length zoom, and pan from track is ambiguous without parallax analysis.
- Easing class.

**Not recoverable:** seeds, prompts beyond what the generation record shows, internal model settings, "camera paths". The clips are generated video, so there is no camera to recover. What we measure is the apparent image motion, and we rebuild it with a real camera.

**Known analyzer limits** (checked by eye against the contact sheets):

- **Whip pans read as continuous motion.** In `065214` (about 2.0 s and 4.5 s) and `142457` (about 5, 10 and 20 s), the motion-blurred frames are treated as camera moves, not cuts. Cumulative zoom and translation over those shots is therefore unreliable. For example, `142457` shot 1 reports a zoom of +3.33.
- **Multi-shot cumulative values add up.** In very long shots, drift from tracking dropouts accumulates. Read the per-frame curves, not the sums.

## Per-clip summary (measured)

| Clip | Model | Length | Shots | Cut frames | Notes |
|---|---|---|---|---|---|
| 065214 | seedance_2_5 | 8.0 s | 1* | none detected | Push-in, pan right, tilt down, ease-in-out. *Contains 2 whip transitions. |
| 065707 | seedance_2_5 | 8.0 s | 2 | 91 | Both shots locked off (zoom < 0.6 %). Second shot has 4× the subject motion. |
| 070050 | seedance_2_5 | 8.0 s | 1 | none | **Recreated as SC01.** Locked 0–3.2 s, then pull-out to 0.45× image scale with pan left and tilt up, ease-in-out. |
| 070359 | seedance_2_5 | 27.0 s | 4 | 211, 243, 408 | Grandfather tea and Grandmother serving. Mostly locked off; one 1.3 s tilt up. |
| 142457 | seedance_2_5 | 30.0 s | 2* | 242 | Pull-out, then long push-in. *Whip transitions at about 5, 10 and 20 s were missed by the cut detector. |
| 142827 | seedance_2_5 | 28.0 s | 6 | 70, 132, 194, 309, 389 | Opens on a strong push-in (zoom +1.88 over 2.9 s). Ends on a slow 11.8 s push-in. |
| 142946 | kling_4_5_preview | 28.4 s | 14 | 44, 92, 140, 188, 207, 236, 296, 417, 454, 514, 562, 610, 658 | Cuts on an exact **48-frame (2.0 s) cadence**. Each shot is a small push-in (zoom 4–26 %) with ease-out. |

### 070050 timeline (the clip recreated by SC01)

| Time | Measured camera | Measured subject | Interpretation |
|---|---|---|---|
| 0.0–3.0 s | Locked; zoom drift < 1 % | Low `fg`: typing | Medium close-up on the protagonist at the laptop, looking worried |
| 3.2 s | Pull-out begins | Spike starts | Reaction |
| 4.0–5.0 s | Fastest pull (ease-in-out peak) | Peak at about 4.0 s | Arms thrown up. The family reacts. |
| about 6.5 s | Move complete. Final image scale 0.448, tx +0.37, tilt up. | Celebration loop | Medium-wide group shot |
| 6.5–8.0 s | Hold | — | — |

## Cinematography grammar observed (estimated, across the clips)

1. **Static shots are never perfectly static.** They show a 0.3–1 % micro drift. The engine's `drift` parameter reproduces this.
2. **Emotional beats use push-ins; reveals and celebrations use pull-outs.** Both are ease-in-out with a hold at the end.
3. **The Kling clip cuts every 2.0 s.** That is a generation artefact of its shot-length setting, not editorial intent. For our edits, cut on action and dialogue instead.
4. **Whip pans are the transition device** in the seedance montage clips. They are reproduced by the `whip_out` / `whip_in` presets and by `scripts/assemble_episode.py` transitions.
5. **Shot sizes are mostly medium close to medium wide** with a 35–50 mm apparent lens and shallow depth of field (lanterns turn into bokeh).

## Continuity problems in the reference clips (NOT canon)

These are why the clips are motion references only. Never use them for identity.

- **Non-canon extras appear:**
  - a girl in yellow;
  - a mustached chef;
  - a bald man in a tan suit holding an envelope;
  - a white robot with a bow tie.
- **Branding and text glitches:** an Apple-logo laptop (070050) and a garbled pennant reading "YEY".
- **Character drift:** hair colours, cardigan shade and trouser colour differ from the lineup. `canon/characters.json` records the lineup values (see `conflicts_resolved_in_favour_of_lineup`).
- **Story elements kept as canon candidates:**
  - "MAIN QUEST: GET INTO YALE — 5% COMPLETE" HUD;
  - the Yale pennant;
  - restaurant dressing: red tufted booths, red lanterns with gold tassels, wood panels, kitchen pass-through window.

  The engine's restaurant and pennant were built from these. The laptop is unbranded.

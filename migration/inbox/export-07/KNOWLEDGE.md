# Knowledge: EXP-07

"L123" is the line number in the session transcript. Script paths starting with `leos-quest/` mean `migration/inbox/local-environment/originals/older/leos-quest/`.

### EXP-07-K-001: Quest card drawn in code
- source: conversation "Open Skydive video creation", 2026-12-21
- topic: quest card
- stage: captions
- scope: reusable_creative
- authority: implemented_verified
- behavior: observed
- confidence: high
- evidence: visible in leos_quest_part1_3d.mp4 at about 10 to 17 s
- related_files: EXP-07-F-006
- dependencies: Python, Pillow, NumPy, Windows fonts Bahnschrift, Impact and Arial Bold
- limitations: card text and times are fixed in hud(); pass them in as settings before reuse. Check against the card style of the current show

`draw_quest()` and `hud()` in `leos-quest/render.py` draw the card with Pillow on a transparent layer, so text stays sharp and correct and can change without a new 3D render.

- Card: dark blue, almost opaque (alpha 244 of 255), faint scan lines, corner brackets, 18-step progress bar.
- Blue (100, 225, 255) for the main quest, orange (255, 172, 50) for a side quest.
- Entry: scale 0.7 to 1.0 with overshoot in 0.3 s. Opacity flickers per frame: 0.3, 1, 0.15, 0.9, 0.5, 1.
- Glow: the outline on its own layer, 7 px blur, 55% strength.
- The percentage counts up over 0.8 s. The side card shakes when the plates land.

First version was too see-through; alpha went from 185 to 228 to 244.

### EXP-07-K-002: Wide shot inside a vertical video
- source: conversation "Open Skydive video creation", 2026-12-21
- topic: vertical layout
- stage: editing
- scope: reusable_creative
- authority: implemented_verified
- behavior: observed
- confidence: high
- evidence: visible in both finished clips; code in leos-quest/render.py, finish()
- related_files: EXP-07-F-006, EXP-07-F-004

The 1080x608 shot sits in the middle of 1080x1920. The fill is a narrow centre strip of the same frame, shrunk to 60x107, blurred, enlarged and darkened to 68%. This is quick and moves with the shot. Title goes in the top area, the ending text in the bottom area.

Useful when only wide material exists. Shots made for vertical should be framed vertically instead.

### EXP-07-K-003: Arms that follow a target
- source: conversation "Open Skydive video creation", 2026-12-21
- topic: arm posing
- stage: animation
- scope: reusable_creative
- authority: implemented_verified
- behavior: observed
- confidence: high
- evidence: file check at L536 to L538; arms move in the finished clip
- related_files: EXP-07-F-003, EXP-07-F-005
- limitations: the arm is one stiff piece: no elbow, no reach limit, no grip

Each arm hangs from an empty at the shoulder with a Damped Track constraint (track axis -Z) aimed at a target empty. Animate only the target. In the scene the targets are free, so a hand stays on the poster while the body moves; in the exported character they are parented to Leo and travel with him.

### EXP-07-K-004: Swapping faces by visibility
- source: conversation "Open Skydive video creation", 2026-12-21
- topic: expressions
- stage: animation
- scope: reusable_creative
- authority: implemented_verified
- behavior: observed
- confidence: high
- evidence: four mouths and two eye sets in the finished clip and in leo_character.blend
- related_files: EXP-07-F-003

All mouths and eye sets exist at once and are switched with keyframes on `hide_render` and `hide_viewport`. Hiding a parent does not hide its children, so the helper must also go through the children (fixed at L417). Without that, highlights, pupils or the tongue stay visible.

Brow angle and height change with each expression. Blink: scale the eye on Z from 0.085 to 0.01 and back within 0.16 s.

### EXP-07-K-005: Falling props with weight
- source: conversation "Open Skydive video creation", 2026-12-21
- topic: impact
- stage: animation
- scope: reusable_creative
- authority: implemented_verified
- behavior: observed
- confidence: high
- evidence: plate towers in leos_quest_part1_3d.mp4 at 14 to 15.5 s; leos-quest/scene3d.py
- related_files: EXP-07-F-003

Two keyframes 0.6 s apart with BOUNCE interpolation and EASE_OUT. First contact is at 1/2.75 of the fall, not at the last keyframe; the script calculates this as `LANDS`. Shake, shocked face and raised arms are timed to first contact.

Camera shake: random offset of the aim point, starting at 0.07 units and fading by exp(-0.45 x frame) over 10 frames. All 95 plates share one mesh, which keeps the scene light.

### EXP-07-K-006: Several cameras, one render
- source: conversation "Open Skydive video creation", 2026-12-21
- topic: camera cuts
- stage: animation
- scope: shared_infrastructure
- authority: implemented_verified
- behavior: observed
- confidence: high
- evidence: five shots in one 480-frame render, L661
- related_files: EXP-07-F-003
- limitations: the reason about scene size is this export's explanation, not stated in the chat

Bind one camera to each timeline marker and Blender cuts by itself. Each camera tracks its own aim empty and uses depth of field focused on the head. Background blur became strong enough only after opening the aperture to f/1.0 to f/2.0 (L436), because the scene is about 1.7 times life size.

### EXP-07-K-007: Shadow memory error in EEVEE
- source: conversation "Open Skydive video creation", 2026-12-21
- topic: shadow buffer
- stage: generation
- scope: shared_infrastructure
- authority: implemented_verified
- behavior: observed
- confidence: high
- evidence: error at L386; no such line in render3d.log of the full render
- related_files: EXP-07-F-003
- dependencies: Blender 5.3.1, EEVEE

Test stills reported "Shadow buffer full, may result in missing shadows" (2231 / 2048). The final script sets the shadow pool to 1024 and lets only two of the five pendant lamps cast shadows. The full 480-frame log has no such message. The two settings were not tested separately.

### EXP-07-K-008: Animation curves in Blender 5.3
- source: conversation "Open Skydive video creation", 2026-12-21
- topic: Blender API change
- stage: infrastructure
- scope: shared_infrastructure
- authority: implemented_verified
- behavior: observed
- confidence: medium
- evidence: fcurves() in leos-quest/scene3d.py ran in Blender 5.3.1
- related_files: EXP-07-F-003

`action.fcurves` may be missing in new Blender versions. The helper `fcurves()` tries it and otherwise uses `bpy_extras.anim_utils.action_get_channelbag_for_slot(action, action_slot).fcurves`. Reuse it in any script that changes keyframe interpolation.

### EXP-07-K-009: Measured render times
- source: conversation "Open Skydive video creation", 2026-12-21
- topic: speed
- stage: generation
- scope: shared_infrastructure
- authority: implemented_verified
- behavior: observed
- confidence: high
- evidence: render3d.log first and last timestamps; L263; L703
- limitations: simple block scene; the current show is heavier

On the RTX 3070 with Blender 5.3.1:
- 3D: 480 frames at 1920x1080, EEVEE, 48 samples, motion blur: 11 min 39 s, about 1.5 s per frame.
- Assembling the vertical video: 2 min 5 s.
- 2D version: 58 s in total.

### EXP-07-K-010: Open Skydive does not make videos
- source: conversation "Open Skydive video creation", 2026-12-21
- topic: tool check
- stage: research
- scope: global
- authority: implemented_verified
- behavior: observed
- confidence: high
- evidence: README and code search at L70 to L96
- related_files: EXP-07-F-015
- limitations: version of 2026-12-19

It is an open-source assistant that sees the screen and controls mouse and keyboard. It has no video editing, generation or export. It was downloaded but never installed. No reason to look at it again for video work.

### EXP-07-K-012: The reference is the root clip of today's show
- source: conversation "Open Skydive video creation", 2026-12-21
- topic: reference clip
- stage: research
- scope: project_specific:brick-sitcom
- authority: implemented_verified
- behavior: observed
- confidence: high
- evidence: frames of both files compared side by side for this export; same length, 10.03 s
- related_files: EXP-07-F-013

The user's `original_vertical_1080x1920.mp4` shows the same shots as `shot01.mp4` (LOC-A-002), the clip the whole project started from: a figure in a blue jacket tapes up a Yale pennant, then a "MAIN QUEST: GET INTO YALE, 5% COMPLETE" card appears. It is a vertical version with blurred fill; the file itself is different (1080x1920 against 1280x720).

So Leo's Quest was an early retelling of that clip with a chef poster in place of the pennant. Its README calls character, set and story original, but blue jacket, red booths, taping action, card and layout follow the clip closely.

### EXP-07-K-011: Quality request: check everything two or three times
- source: conversation "Open Skydive video creation", 2026-12-21
- topic: checking
- stage: quality_review
- scope: global
- authority: user_approved
- behavior: desired
- confidence: high
- evidence: user wrote "Always double check, always cross check, and make sure everything is perfect. Double check, triple check, whenever it's necessary to make sure that the quality of it is excellent." (L486)

Applies to work and to written context. In the same message: "ensure that the context is clear, condensed, and accurate". This was not withdrawn when the Git rule changed.

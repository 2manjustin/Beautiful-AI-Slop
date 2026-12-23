# EP5 — Decision Day (segments 45, 46, 47, 49, 50)

## LESSONS
1. `look_at` turns heads up to 55°, so in a frontal shot faces show the back of their hair. Use a small fixed `look` (±15-25) and turn the body with the mark `rot` instead.
2. Characters between the camera and the subject come out as big blurred blocks (Mom in 45 v1, Mr. Wu in 46 v1). Keep every cast member at or behind the subject's depth.
3. Arm acts that reach toward the camera (`talk` gesture, `clap`, `think`) read as huge foreground blocks at f/0.16-0.3. In frontal group shots use `idle` / `cross_arms`.
4. Lanterns at y=7 hang in front of back-wall dressing. Hide them per shot (`ep5.hide_lanterns`) wherever they cross a photo or the pennant.
5. A booth between the camera and the set (b3/b4) fills the frame with blurry red. Hide it per shot (`ep5.hide_prefix`).
6. Shoulder-to-shoulder seating (1.1 apart) hides the smaller figure. Use `_back_l` + `_back_r` and put the prop between them.
7. Moving the pennant exposed the red scroll and its rod behind it. Check what sits behind a moved wall prop.

8. (review) Likeness beats headcount: an off-model figure (CHEF's broken toque + black side-hair block) caps the frame at 7, so drop or hide it rather than include it.
9. (review) For a crowd around a seated hero, aim the camera at the hero (`on: TEEN`) and pull the crowd in to the table ends. Aiming at two standing people flattens it into a lineup.
10. (review) Short figures (Mei) in a front row put their pigtails across faces behind them. Stagger them laterally, at least 1.2 units from the head behind.
11. (review) An act whose arms go toward the camera (carry/write) turns into a blurred block when the figure is 3/4 to camera. Check the arm silhouette before using an act for story.
12. (review) Foreground props at the frame edge (teapot) become blurred blobs. Keep props on the table inside the focus plane.
13. (review) figure_ref has no sweat fx. set_ep5 now has `"ep5": {"sweat": [[x,y,z,scale],..], "face_light": [x,y,z,W]}`. Drops sit at the brow line (the hair covers the forehead) about 0.7 in front of the head centre.

## Review (independent QA, see review.json; board = review/mkboard.py with HUD via splice/overlay.py)
Final: 45=8, 46=8.5, 47=9, 49=8.5, 50=8.5. Backups of the pre-review files are in EP5/review_bak/.

## What matches
- Same look as D/combo_shots and HQ i48: warm lanterns, dark wood, red tufted booths, shallow depth of field, figure_ref likeness (Leo, Nai Nai, Mom, Grandpa, Chef, Mei, Mr. Wu).
- Same beat and blocking as each original: 45 wiping the table with Mom watching; 46 the crowd around the laptop; 47 anxious close-up with the GRAND OPENING photo and 福; 49 Leo and Nai Nai with the standing photo; 50 Leo by the YALE pennant (right side left free for the HUD panels).

## What doesn't match yet / engine requests (not edited: shared engine)
- `fx: ["sweat"]` does nothing on figure_ref figures (no sweat decal). Segments 46 and 47 need sweat drops. Request: add sweat-drop decals to figure_ref `extra_toggle`.
- CHEF's toque renders squashed and flat in wide shots. Likeness issue in the figure_ref hat extrusion.
- In `day` light the laptop glow is 1.5 W, so there is no screen light on Leo's face in 47. Request: per-shot `laptop_glow` override.
- Custom props can't go in `shot.props` (director.PROPS is fixed). The photo and pennant moves are handled in set_ep5 and read `--shots`, so render ONE shot per director call.
- Bao-Bot was dropped from 46 because it fell outside the frame.
- Phase 2 motion beats to add: 45 Leo `write` throughout; 47 eyes close at ~4 s (`expr2` flat); 50 `point` for 0-2 s, then smile, then `worried` at 7.2 s. Expression and act switches inside a shot need `expr2`, or splitting the shot in two.

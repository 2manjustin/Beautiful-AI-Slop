# EP3 — "Boss fight: the essay" (segments 21-32, 134.2-186.0 s)

## LESSONS (what made frames fail, and the fix — applied to every later frame)
1. A camera in front of a booth looks through the front bench backrest (the hidden-blocker pass only tests cast heads,
   so empty-cast shots get no help). For table/laptop POVs, shoot from the back-bench side (dir 180).
2. The laptop screen has no UVs and was pure emissive white, so any texture blew out. Fix: add a UV layer, feed the
   image through Gamma 1.9 into Emission only, set Base Color near-black, no clearcoat (it mirrored the lanterns).
3. Macro DOF (fstop 0.2-0.7) turns screen text to mush at close range. Use fstop ~2.0 for inserts with text.
4. Bright emissive screens + OIDN make a speckle patch at the default sample count: render those shots with BRICK_SAMPLES=48.
5. look_at turns heads to 3/4 and GRANDMA's curls / GRANDPA's hair then cover the face. Prefer body rot + a small
   `look` value so faces stay frontal like the reference sheets.
6. CHEF's sheet-extruded hat reads as a flat slab with black blocks off-axis, and the kitchen light blows it out.
   Fix (EP3-only, in set_ep3.py): modelled toque + small side tufts on the head, kitchen light 250 in that shot.
7. Two-subject `on` framing focuses between the subjects, so both go soft. Frame on the speaker and let the other sit
   soft in the background, like the HQ clips do.
8. Props placed where the camera can't see them don't read. Check what floor/table band is really in frame (paper balls).
9. Leave the top of frame clear for the HUD panels (boss bar top-centre, ATTACK MISSED top-right, DAY ONE top-left).

10. (QA review) "close" size + macro fstop turns forearms/laptop in the foreground into big blurred blocks. For seated
    typing shots use "medium", fstop ~0.35, dist ~1.0 so the hands and laptop stay readable.
11. (QA review) Wide boss bars (overlay.BOSS_W, about 260 px tall at 1080) need the top ~25% of frame clear. Use a small cam
    "aim" (0.25) or a wider lens so heads sit below it, and check the composited compare image, not the raw still.
12. (QA review) Two-shots must be close like the HQ clips (dist ~1.1, lens 30-40), not "full". Then put floor props in the floor
    band the camera actually sees (for seg 23 that is y 1.5-3.3, not near the camera).
13. (QA review) Kitchen-pass characters: keep them inside the window opening (mark x 3.6, z 0.85) with a near-frontal camera,
    or the frame cuts them. Turning the Chef toward camera brought his raised hand across his face, so keep rot 0.
14. (QA review) Re-render every still after an engine change (Grandpa pompadour, figure_hq updates) before grading.

## What matches
- Same beats, cast, props and blocking as the originals. Shots: laptop POV with "Personal Essay" (blank, then typed),
  worried Leo, Mom with the dumpling tray and crumpled drafts, Leo reading to Chef at the pass, Nai Nai's story with a teapot
  and the GRAND OPENING photo, a photo insert, the flashback under a GRAND OPENING banner (the YALE pennant is hidden),
  determined typing with the photo propped up, and the cheer with confetti (new V pose).
- Dark wood, red booths, lanterns, shallow DOF and close/medium framing all match the HQ clips.
- The board previews have the HUD (splice/overlay.py) and subtitles composited. Exact text, colour, position and
  time are in manifest.json.

## What doesn't (yet)
- Seg 22: the original ends with Leo slumping face-down on the table. There is no "slump onto table" act, so ours
  goes worried -> sad.
- Seg 28: the original flashback uses YOUNG grandparents (black hair, red jacket, a moustached customer). We use the
  GRANDMA/GRANDPA reference looks, which keeps them on-model. If young variants are wanted, they need hair/outfit
  overrides in the engine.
- Seg 23: Mom's hold_tray forearms look oversized. The new "carry" act might suit her better in phase 2.
- In the HUD previews, overlay.hud() panels are smaller than the originals. The boss bar in the source is about 1290 px
  wide with a long health bar. Suggest a wider "bar" variant (scale ~2 or a fixed width) in splice/overlay.py.

## Engine notes (shared files untouched)
- The set module wraps E.set_lighting and reads the current shot dict from the caller frame (key "ep3":
  {dress:[paper|photo|photo_up|banner], screen:blank|typed, kitchen:<energy>}). director.py needs no change.
- Suggested engine fixes: give lap_screen UVs and a screen-texture hook; let the blocker pass also test cam->aim
  for empty-cast shots; fix the CHEF hat/hair extrusion (or reuse the toque from set_ep3._fix_chef).
- director.py needs an absolute OUT path for --stills (with a relative path, Blender writes elsewhere and grade() fails).

## Independent QA review (see review.json)
Final scores: 21:9 22:8 23:8 24:9 25:8 26:9 27:8 28:9 29:9 30:9 31:8 32:9. Nothing is under 8.
Weakest frame is 23: Mom's hold_tray forearms are still chunky and the tray floats slightly; this is the engine pose.
Boss bars on the board now use overlay.hud(width=overlay.BOSS_W), top-centre, red, progress = HP fraction. The width
is recorded in manifest.json.
Renders: run each shot alone with `r.sh SHOT TAG [samples]` (qa_rev/r.sh). The author's originals are kept in
qa_rev/stills_author, vid_EP3.orig.json and set_ep3.orig.py.

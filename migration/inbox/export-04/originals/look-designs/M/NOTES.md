# DESIGN B notes (reference projection)
Files: skill/scripts/{texb,figure_b,props_b,room,lookdev}.py, textures skill/assets/texb (made by `texb.py`), `bash r.sh W SPP F1 F2 F3` renders to w/ and rebuilds compare.jpg; w/stats.py compares colours.
- R1: new room, 5 figures, props, cameras solved from the originals. ~3 s per 480p draft.
- R2: mitt hands, pennant shear, seat heights, brighter light. Open: orange cast, cuffs facing camera, chain-like Nai Nai curls, knees through table in F3.
- R3: skin/colour neutralised, Figure.place() lines up forearm, cuff and hand, Nai Nai waves replace curls.
- R4: brighter key, grip hand. Open: mitt crease, hair brown.
- R5: neutral black hair, Leo fringe roll, bao pleats, plaster and knit colours.
- R6: lanterns orange, longer tea stream, mitt rebuilt from grip profile.
- R7 (one over the 6-round cap): Mom moved left, Leo raised, awning darker. STOPPED. F1-3.png are 960x540 / 32 spp.
- Checks: turn.jpg (yaw 90/180/-60), motion.jpg (elbow 0/45/90/125, head 0/35/70/-70; `motion.py w sweep`), `motion.py w time`: 9.4-10.2 s render per 1920x1080 24 spp frame, ~6 s scene build extra per process.
- Open: Grandpa mitts cracked/flat in F1, sleeves flare at shoulder/elbow, crease artefact on Leo's left sleeve, Mom's bun not visible in F3 and she is cropped left, F3 ~18% too bright, TEEN L reach short .13 in F1, talking faces and director.py untested.

# DESIGN D (from B). sculpt.py = one-piece hair + hands (SDF -> surface nets, cached in assets/sculpt); w/fit.py solves figure placement from pixel features.
- D-R1: shell hair, mitt hands, solved cameras/positions. Open: hands too big, cuffs, too bright.
- D-R2: skull depth 1.09 -> .94, tapered forearms, smaller hands, light closer. Open: holes in resting hands, Nai Nai curls too soft, table F3 too small, tweed too light.
- D-R3: closed resting mitt, two-sided elbow blend (no folds), bigger F3 table, tweed/lanterns/colour. Open: Grandpa side hair ragged, Nai Nai gaps, Leo mouth hidden, F1 table not wood, Mom skin dark.
- D-R4: arms hang + rest at table height, wood F1 table, Leo mouth clear, smooth Grandpa side. Open: Grandpa side hair drips, Nai Nai curls shallow, F3 right wall bright.
- D-R5: trimmed side hair, deeper curls, shorter bao crowns, more steam. Open: Grandpa side still ragged, Nai Nai needs smaller crisper curls, kitchen dark, shelf hidden.
- D-R6: finer curls, brighter kitchen, cook raised. Reviewer run was cut by usage limit (no scores). Coordinator's interim grade: 7 / 7 / 7.5.
- D-R7: Grandpa hair = smooth shell + combed field + side part; Nai Nai = round cap with scallop rows; lid/knob visible with two separate hands; slimmer square sleeves; hands x.78-.98; cooler black hair; more fill. Next: fresh reviewer.

# MOTION (folder M, from here on: animator's notes)
- Test segment: F1, sample.mp4 196.3-201.3 s, Grandpa "Yale, eh? Class of '78." (f56-77 and f90-116 at 24 fps), Leo pours.
- Measured on the original: camera locked (pennant shift 0.0 px); blink = 5 frames (half, shut x3, reopening), Grandpa f30, Leo f66; hand goes table -> raised in 4-5 frames (f56-60) with no motion blur, then holds; mouth shape changes every 2-4 frames, about 1 frame ahead of the sound; toothy smile between phrases; tea stream is thin, arcs out of the spout and falls left.
- New files in skill/scripts: lipsync.py (text + wav -> mouth curve; checked against the original, within 1-2 frames), texb.py face() got optional lid/gaze/mo/browup (old stickers unchanged), handmorph.py (in-between hands), actor.py (Actor: tracks, IK hands, blinks, speech, bake), fx.py (tea, steam, camera drift), clip.py (prep on CPU -> .blend, render in GPU slices, finish).
- Draft 1 (480 px, every 4th frame): moved cleanly at once. Changed: Grandpa's mouth lower and bigger (moustache hid it), happy resting face, gesture arm now sideways instead of at the camera.
- Rebuild: `PY skill/scripts/clip.py prep w/mo/f1.blend` (CPU, ~15 s), then `bash mk.sh NEWTAG` (GPU slices + grade + original audio -> test.mp4).
## Plan for director.py (shared file NOT edited; nothing below has been run inside director.py)
1. Imports: figure_b.Figure instead of figure_ref/figure_hq for the 5 family members, room.build_room instead of build_restaurant. room.py must register every E.MARKS name the episodes use; other cast (chef, robot...) have no design-B figure yet.
2. voices.py: timing.json already has text, wav, start, end. Per line call lipsync.visemes(load(wav), text, fps, start, N, pause) and actor.speak(). Use the dry Kokoro wav (`*_raw.wav`) unless pitch-shifted length differs. Drop the old "talk every 4th frame" toggle and the `faces` hide_render loop.
3. Replace the per-frame keyframe block for these figures by one Actor per cast member: root_state -> actor x/y/z/rot tracks; look_at -> key("yaw", t, deg, .4-.7); expr/expr2/after -> actor.face(t, expr); blinks -> actor.auto_blink(dur, seed); then actor.bake(1, N, FPS, seqdir).
4. ACTS (angles in degrees today) become lists of hand poses (kind, wrist, fwd, up) in a small acts table: idle, talk, gesture, point, wave, hold, carry, eat, think... Wrist targets for tables/props come from MARKS. Only "rest on table", "talking hand up" and "hold teapot" exist so far. Walk cycle legs stay as they are (Actor does not key legs).
5. Held props: pose dict `on=<prop>` glues hands to the prop and the prop leads. The old code parents the prop to the hand; pick one per prop.
6. Shot cleanup must also delete *_faceseq objects, morph hands can stay (cached). Clear animation on material node trees (tea/steam) and shape keys.
7. Render: save one .blend per shot on CPU, then render frames in GPU slices (clip.py render) instead of render(animation=True); grade with lookdev.finish, not director.grade.
8. Swap rule: any figure works if it has root, torso, head, arms, elbows, props["handL/R"], hands{side:{kind:obj}}, set_hand, L1, L2, faces{(expr,talk):[decal]}, skin, S["aw"], S["ad"]. Grandpa's moustache/brows are looked up as GP_tash / GP_brow-1 / GP_brow1: keep those object names in new hair modules.
## Status: DONE, stopped after one fix pass (coordinator's limit). test.mp4 = v2, frames.jpg = sheet of v2, w/mo/test_v1.mp4 = v1
- 120 frames, 960x540, 24 spp: 2.21 s/frame render (2.3 in v1) + ~15 s CPU build/bake per shot; whole clip about 5 min. 1080p not timed for motion (D's stills: 9.4-10.2 s).
- v1 -> v2: mouth moved up under the moustache (v1 showed a strip of skin between them), arm raise .40 -> .48 s.
- Checked by eye on extracted frames only, never played back with sound; lip sync judged from frame numbers against the original.
- Open flaws: moustache now hides the closed smile, so Grandpa looks a bit glum before he speaks, and his toothy grin is half covered (best fix: moustache mesh with upturned ends / shape key; it only moves and scales now). Leo's hands lie on the pot rather than wrap it. Raised arm is a rounder, higher bend than the original's, cuff underside goes purple. Spout still longer than the original. Tea stream leans less than the original's. Steam and 1.2% camera push are additions: the original camera is locked here (set push=0, side=0). No motion blur (original has none). Only F1, only 2 characters, mouths of the other three seen as flat drawings only.

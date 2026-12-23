# STATE 2026-12-22 00:20 (read this first)
- Episode 1 "Booth Four": 12 stills approved, clips being animated and rendered overnight. Finished clips: samples/ep1_clips/. Sound: samples/ep1_full_sound_your_voice.mp3.
- Working folder (temporary!): C:/Users/justi/AppData/Local/Temp/claude/s/005653541762/scratchpad/swarm/look4 ; rules in BRIEF_EP1.md, scores in REVIEW_LOG.md.
- Episode 2 "Dishes": story_research/scripts/EP2_Dishes.md, first stills in samples/ep2_stills_draft (10 of 11 under 8, being redone). Voices not recorded yet.
- Episode 3 "Crab Rangoon": script plus EP3_tea_changes.md (approved). Not started.
- The PC power plan was switched to High performance for the night: set it back with  powercfg /setactive SCHEME_BALANCED
- Never without the user: spending, posting, script changes, deleting their files.

# Brick sitcom: handoff to a new chat
Status: 2026-12-21, about 8:25 pm. Replaces HANDOFF_render_split.md (outdated).

## NEW GOAL, 2026-12-21 about 9:30 pm (overrides everything below where they differ)
The user writes new scripts and wants a **reusable studio for any video**, not a remake of the old compilation. The old video is only the quality and
style reference. Plan and interface: look4/BRIEF_KIT.md (BRIEF_STAGE.md is obsolete). Helpers, each in its own look4 folder:
N2 characters | S1 set_kit (restaurant from any camera) | S2 cast_kit (new characters from a description) | S3 cam_kit + finish_kit |
S4 props_kit + act_kit | S5 studio.py (story.json to video) | N_mo move_kit (talking, gestures, walking).
Then: merge into one studio folder, outside score, prove it with a short clip from an invented mini script, user approval.
**First production: story_research/scripts/EP1_Booth_Four.md (Episode 1, 60 s, restaurant); shared plan in look4/BRIEF_EP1.md. S7 = sound_kit (music, effects).**
story_research/STORY_RULES.md and its three pilot scripts (later) apply to every video; vertical 9:16 is the main format.
still_mac.sh renders one still on the MacBook; render_farm/ shares whole shots between both computers.

## UPDATE 2026-12-21, 9:20 pm (newer than everything below)
- **Design:** the user moved on with E as the base, plus D's jacket blue and hair white. They asked for the background to be right, faster rendering, and NO quality loss. They allowed helpers ("swarm it if you need").
- **look4/N** = E + new background (N_bg) + new characters (N_ch). Comparison: `samples/merged_look_vs_original.jpg`. Outside score: backgrounds 8/7/8, frames 6/6.5/6, so NOT a pass. Hands, arms and hair hold it back.
- **In progress:** look4/N2 = second character round from that review. look4/N_mo = the 5 s tea clip's motion moved onto the new figures.
- **Fast method:** for locked cameras, render the background once (160 samples) and then only the live layer (16 samples). 1.6 s per frame instead of 2.9, no background flicker, no visible loss. Code: `render_farm/` (layers.py, portable.py, worker.py, farm.py). Moving cameras need full frames.
- **Do not turn the light tree off:** it looks faster but changes the light on faces.
- **MacBook (M4 Pro)** is linked by SSH and renders too: 2.5 s per frame, frames match the PC (0.15/255). `farm.py jobs.json` shares whole shots between both and resumes after a stop. Tested with two short shots.
- Always make shots with portable.py: talking-face image sequences are not packed by Blender and turn magenta on the Mac.
- The new background is laid out only for the camera angles F1, F2 and F3. Every other angle needs its own layout before the full render.
- **Next:** merge N2, outside score, finish the 5 s clip with the farm, user approval, then director.py and the full video.

## The goal
Rebuild the user's roughly 306 s Higgsfield compilation video (1920x1080, 24 fps, 52 segments, 5 episodes) in our own Blender
renderer, matching the original as closely as possible in set, light, camera, acting and above all characters. Keep the ORIGINAL
audio. Subtitles and the game-style HUD boxes are put back on top. The whole video, including the Higgsfield parts, gets one look.

## The user's rules
- Never spend Higgsfield credits or use any paid service. Their existing videos are reference only.
- Samples first: no full render until the user approves the still designs AND a short moving clip.
- Grade every frame 1-10 against the original clips. Redo anything under 8. Have someone who didn't build it double-check.
- Likeness to the original characters matters most. Hair, hands and faces are judged first. Signs must read YALE.
- Movement must be smooth, not choppy.
- Ask before downloading anything, and never enter passwords.
- The user wants to save usage: few agents, short rounds. They have allowed extra agents "if you need".

## What the user chose
Three designs (A, B, C) were shown. The user's words: B is "the best overall" and "captures the faces the best"; "C's dumplings do look
better". They asked for two more designs like these, "a lot better", closer to the Higgsfield original, and double-checked.
Those are D and E. **The user has seen an unfinished D/E board, but has not picked between them.**

## Where D and E stand
New sculpted hair is now in both designs. Board: `samples/designs_D_E_board.jpg`. Frozen frames: look4/check2.
Score from a fresh independent reviewer, new hair included (8 is a pass, **neither passes**):
| | Tea pour | Dumplings | Booth | Grandpa F1/F2 | Leo F1/F2 | Nai Nai F2/F3 | Mom | Mei |
|---|---|---|---|---|---|---|---|---|
| D | 6 | 6.5 | 6 | 5 / 7 | 6 / 7 | 6 / 5.5 | 6 | 6.5 |
| E | 6 | 6.5 | 7 | 5 / 6.5 | 5.5 / 6.5 | 6 / 5.5 | 7 | 7 |
Reviewer: E is closer overall, narrowly (framing, scale, table, arms); D has the better jacket blue and hair white.
Reviewer's fixes for E, most valuable first:
1. Nai Nai's hair: separate, rounded, lighter silver curls framing the face, not one carved mass.
2. Grandpa F1: near-profile, looking down at the cup with lowered lids; smooth combed-back strands instead of the jagged sideburn.
3. Grandpa's hair is blown out to pinkish cream; bring it down to neutral white with visible strand shading.
4. Leo F1: one hand wrapped over the lid and handle, pot tilted as in the original; no block fists at his chin.
5. Leo's jacket: saturated royal blue (as in D). Softer face shading with subtle texture instead of flat plastic.

Still off, by our own side-by-side check:
- **Both:** head corners are too sharp (the originals are rounder); Grandpa's moustache should be bushier and his F1 eyes more squinting;
  Leo's F1 hands should form one arch over the teapot lid; Nai Nai needs bigger, more defined curls; Mom's crown lacks the soft waves.
- **D:** Mom's near forearm is a thick tube; Grandpa's F2 cuffs are big squares; the teapot is too round; the F3 table is too narrow; Mei is about 10% too big.
  Best parts: Leo, lantern colours, softer background.
- **E:** F2 and F3 walls are a bit dark or patchy; Nai Nai and Leo should turn further in F2; Grandpa's near F1 hand hangs in front of the table.
  Best parts: Mom, square sleeves, bao, camera, resting hands.
- Average colour is within about 5% of the original in both, so don't spend more time on that.

## Hair (done, one source for both)
`skill/scripts/newhair.py` in D and in E loads hair_black (Leo, Mom, Mei), hair_grey (Grandpa) and nainai.npz (E's curls).
- Don't show Grandpa from behind: his hair mesh is broken at the back. Fix list in look4/hair_grey/NOTES.md.
- The new Nai Nai curls in hair_grey scored 4.5 and are NOT used.
- Mom's bun side is set with `bun_x` (see hair_black/NOTES.md). The previous versions are in D/before_hair, E/before_hair and *.bak_hair.

## Motion test (done, the user has the clip but has not approved it yet)
`samples/motion_test_side_by_side.mp4`: 5 s of the tea scene, original above ours, made with D before the new hair. Smooth, no hand pops; mouth
shapes land within 1-2 frames of the original's. Never checked by ear. About 2.2 s per 960x540 frame.
Flaws: the moustache hides Grandpa's smile, so he looks glum; Leo's hands rest on the pot instead of gripping it; the raised arm bends too roundly; spout too long;
we added a slow push-in, but the original camera is locked. Code: look4/M/skill/scripts (lipsync.py, actor.py, handmorph.py, fx.py, clip.py, texb.py).
The plan for using it in director.py is in look4/M/NOTES.md. None of it has been run inside director.py yet.

## Next steps
1. Get the user's pick (D, E or a mix) from the board, and their view of the motion clip. Ask for this first; don't polish both.
2. Fix the points above in the chosen design only, then get a fresh outside score. Repeat until every frame scores 8.
3. Re-make the 5 s clip with the final look and get it approved.
4. Put the look and motion into director.py. Then re-stage and render every segment, grade each shot, splice with the original audio, subtitles
   and HUD, get an independent check, and deliver.
5. Afterwards: update the skill zip with the final look. The user also wants to revisit the script at some point.

## Render speed (measured 2026-12-21 on the tea scene, RTX 3070, 1920x1080, persistent data on)
| Setting | Per frame | Whole video (about 7,350 frames, one pass, scene setup not included) |
|---|---|---|
| Old: 24 samples, noise cleanup on the processor | 10.0 s | 20 h |
| Same quality, `denoising_use_gpu = True` | 3.0 s | 6 h |
| **Suggested:** 12 samples, threshold .05, cleanup on the GPU | 1.7 s | 3.5 h |
- GPU cleanup is switched on in the brick_engine.py of D, E and M; engine_v3 still needs it. Samples are unchanged until flicker is checked in a moving clip.
- The OptiX denoiser at 8 samples was speckled, so don't use it. 720p took 1.1 s but softens detail; use it only for previews. Script: look4/speed/bench.py.
- Render one saved .blend per shot in one process. Only render again the shots that fail.

## Files (same PC)
R = C:/Users/justi/AppData/Local/Temp/claude/s/005653541762/scratchpad (temporary folder). If it is gone, unzip everything in
`project_backup/` into that same path, because some scripts use absolute paths.
- R/swarm/look4: BRIEF.md, BRIEF2.md, BRIEF3.md, target/ (full-HD originals), B/ D/ E/ M/ hair_grey/ hair_black/ (NOTES.md in each)
- R/swarm/engine_v3: episode engine (director.py). R/swarm/EP1..EP5, EP4hq, EP5hq: scene staging and timing for each segment
- R/swarm/splice: splice.py and overlay.py (audio, subtitles, HUD). R/ref2/sample.mp4: the original video
- Finished renders in the old look were not backed up; they will all be redone.
Commands (Git Bash, PY = C:/Users/justi/.cache/brick-sitcom/venv/Scripts/python.exe, `export BRICK_GPU=1`):
- D: `cd R/swarm/look4/D; bash r.sh 960 32 F1 F2 F3`    E: `cd R/swarm/look4/E; bash round.sh`
- Characters beside the original, plus colour numbers: `PY R/swarm/look4/crops.py <design dir> <out.jpg>`
- Every GPU job goes through `bash R/swarm/look4/gpu.sh <cmd>` (one at a time, 7 minute cap). One RTX 3070, see Render speed.
- Refresh the backup: `PY R/swarm/look4/pack.py`

## Lessons
- Our own grades run too high. Trust side-by-side crops and an outside reviewer.
- Check file times before grading: old frames were compared by mistake once.
- The other chat, "Continue brick sitcom renders", did independent grading but is no longer reachable. Use one small fresh reviewer agent instead.

## State 2026-12-22, about 03:15
- **Episode 1: picture finished.** `samples/ep1_clips/episode1_full.mp4` (68.7 s, script says 60). All 12 shots passed the independent reviewer at 8+ in every picture category. SOUND NOT SCORED: nobody has listened. Leo's voice was below 8 by measurement; best fix is a slower, clearer re-recording (clips 4, 6, 7, 9), swapped in without a new render.
- For the user to judge: length, bleep in 4c, back of Grandpa's head out of frame in clip 8 (f1-73), tip of Mei's pigtail out in clip 6, no teacup in clip 2 (approved still has none, script mentions one).
- **Episode 2:** 10 of 11 stills passed; still 5 (Grandpa's tea) is 7, to be solved in motion. User has not approved these stills. Motion tests passed: 6, 3a, 2, 2b, 8. Redo: 5, 9. To come: 1, 7, 3, 4. NO final renders before the user records the lines.
- Backups: `project_backup/episode1_look/motion_2026-12-22`, `project_backup/episode2_look/scenes_r3`.
- PC power plan is on High performance; when all renders are done: `powercfg /setactive SCHEME_BALANCED`.

## State 2026-12-22, about 04:00
- **Episode 2 (Dishes): all 11 shots passed as small motion tests** (`samples/ep2_rough_cut.mp4`, 60 s, music and effects, no voices, estimated timing). No final renders made. Clip 1's fright was shortened after the pass; not re-reviewed.
- Still 5 in `samples/ep2_stills` is out of date (old cup grip); the motion test is the right version. Clip 6 shows at most 34 plates while the script's counter says 40: ask the user.
- After the user records Leo and Mom: put measured times into `cues.json`, run `bash go.sh "1 2 2b"` in look4/E2/motion, small tests of 1, 2, 2b, 3, 4, 7, 8, 9 to the reviewer, then finals at 48 samples. Check Mom's walk in 2b for speed. In clip 5 the open eyes must fall on "eye contact".
- PC power plan is back on Balanced. Nothing is rendering.

## State 2026-12-22, later
- User on Episode 1: "looks great but the audio is a bit bad": picture approved, sound being redone in look4/S7/v2 (line timing locked).
- User records Episode 2 lines later. Episode 3 started on the user's word: brief look4/BRIEF_EP3.md, work in look4/E3. Voice-over shots (1a 1b 2 3 5 7) may be final-rendered after passing; lip-sync shots (4 6 8 9) wait for recordings.
- Episode 4 "Projectile Motion": script and EP4_animation_plan.md in story_research/scripts; cast and places built as stills in look4/E4 (backup project_backup/episode4_look), not reviewed, no shots yet. User: baby screams all the way to the sun. Restaurant name is "Golden Lantern" (already on the counter sign in the approved Episode 1 stills).
- Episode 1 v2 sound: S7/v2; video with moved captions being built in S5/episode_v2 -> samples/ep1_clips_v2.
- Episode 3 stills round 1: 1a and 8 passed, others in round 2.
- Covers for Episodes 1-4: samples/thumbnails (1080x1920, text inside the 3:4 grid crop); scripts and clean pictures in project_backup/thumbnails. Not yet approved.
- Episode 1 v2 (new Leo voice, moved captions) sent to the user 2026-12-22: samples/ep1_clips_v2/episode1_full_v2.mp4; waiting for their ear.

## Update 2026-12-22 (Episode 3 animation)
- Final picture (1080x1920, 48 samples, silent, 1.5 s hold) done and passed: Clips 1a, 1b, 3, 5, 7, 8 -> `samples/ep3_clips/`. Clip 2 (shelf, pour, puff, sip, cough) passed as a test; its final is rendering to `look4/E3/final_motion/2/`.
- UPDATE: Clip 2 final is done and passed too (steam fix), in `samples/ep3_clips/clip_2.mp4`.
- Clips 4, 6, 9 passed as motion tests with ESTIMATED lip timing. Finals wait for the user's Leo and Mom recordings. Versions: 4_r2, 6_r3, 9_r2; use still `final/9_r2.png`, not the old 9 (Mom cut into the wall column).
- Voice-over is not recorded either: if a line runs longer than the hold, that shot needs a new render.
- Animation code backup: `project_backup/episode3_look/motion_code/`. Scores: `look4/REVIEW_LOG.md`.
- Episode 1 v2 sound: waiting for the user's verdict on Leo's voice and pacing.
- Episode 4 cast and places: first independent review running; no shots built yet.

## Update 2026-12-22, 11:00 (Episode 4)
- Cast reviewed (3 rounds) and places reviewed: ready for building shots. Code and notes in `project_backup/episode4_look/cast_round3/` and `places_round3/`.
- Stills for Clips 1-5 and 9 are being built in `look4/E4/shots/`; then 6, 7, 8 (staging notes in REVIEW_LOG.md, 10:53 and 10:54).
- The user asked for and got the full recording list (Ep 3: 9 lines, Ep 2: 14, Ep 4: 12). "One-star Yelp review!" is a spoken line plus the phone screen. Waiting for recordings.

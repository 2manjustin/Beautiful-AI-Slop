# STATE 2026-12-22 00:20 (read this first)

**State 2026-12-22, 22:20.** Episodes 1 and 2 are finished and uploaded: nothing left to do. EPISODE 3 is rendering (983 frames): log `render_work/swarm/look4/E3_v3/finals/serve.log`, decisions `render_work/swarm/look4/REVIEW_LOG.md`, build table at the end of `E3_v3/PLAN.md`. When all frames are there: `studio/scripts/render_episode.py ep03 --final`, look at it, independent review, then files to `samples/ep3_final/` with phone copy, cover, title, caption. The user wants Leo's VOICE to feel like screaming but not really (samples `samples/ep3_scream_style/`, the user must pick; approved calm takes stay until then); no hip-hop music. EPISODE 4: first five shots approved ("look amazing"), rest in `E4_v3/PLAN.md`. The user allows another chat to take over if needed; only ONE chat may run the finals. Ep 3 cover: A chosen by the user (`samples/ep3_final/episode3_cover.png`). Ep 5 draft: `story_research/EP5_USER_SCRIPT_DRAFT_2026-12-22.md` (not started).
- Episode 1 "Booth Four": 12 stills approved, clips being animated and rendered overnight. Finished clips: samples/ep1_clips/. Sound: samples/ep1_full_sound_your_voice.mp3.
- Working folder (temporary!): C:/Users/<user>/AppData/Local/Temp/claude/s/005653541762/scratchpad/swarm/look4 ; rules in BRIEF_EP1.md, scores in REVIEW_LOG.md.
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
R = C:/Users/<user>/AppData/Local/Temp/claude/s/005653541762/scratchpad (temporary folder). If it is gone, unzip everything in
`project_backup/` into that same path, because some scripts use absolute paths.
- R/swarm/look4: BRIEF.md, BRIEF2.md, BRIEF3.md, target/ (full-HD originals), B/ D/ E/ M/ hair_grey/ hair_black/ (NOTES.md in each)
- R/swarm/engine_v3: episode engine (director.py). R/swarm/EP1..EP5, EP4hq, EP5hq: scene staging and timing for each segment
- R/swarm/splice: splice.py and overlay.py (audio, subtitles, HUD). R/ref2/sample.mp4: the original video
- Finished renders in the old look were not backed up; they will all be redone.
Commands (Git Bash, PY = C:/Users/<user>/.cache/brick-sitcom/venv/Scripts/python.exe, `export BRICK_GPU=1`):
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

## Update 2026-12-22, 11:40: project folder moved
- The project folder is now `D:\AI slop for claude`. The old path on the C Desktop (OneDrive) is only a link to it, because about 49 scripts still use the old path. Do not delete the link before those are changed.
- Windows reports "Full Repair Needed" for C: (`chkdsk C: /f` needs a restart; user told). The 65 GB work folder is still in the C temp folder.
- Voice redo: Chatterbox speaking model approved by the user on 2026-12-22; samples for clips 1 and 7 in `look4/S7/cb/`, full-episode kit in `look4/S7/cb_full/` (needs a `GO` file).

## Update 2026-12-22, about 13:00: voices and Episode 4
- User rejected the Chatterbox speech samples ("both sound like shit") and wants free models only. Voice app (other chat, "AI voice creation app") is in `D:\AI slop for claude\VoiceStudio` (Qwen3-TTS). First samples: `samples/voice_app_test1/`; no verdict yet, use none in an episode.
- VoxCPM2 test on the MacBook: `~/brick_render/voxcpm` (approved by the user); eight designed Leos plus one from the user's recording.
- Episode 4 animation started: clip 2, 9 and teacup 4c in `look4/E4/motion/`; stills 6-8 and fixes for 1, 3, 5a, 5b in `look4/E4/shots/`.
- 14:05: user picked Leo = leo_new_voice_04 (final, replaced 01; do not change), Mom = mom_cloned_3 + light accent, Grandpa to get a light accent. Leo lines for Ep 1, 3, 4 ordered from the voice app chat into `VoiceStudio/out/`. Ep 4 clip 2 final rendering.
- 14:45: user liked Leo's nine new Ep 1 lines ("Leos voice sounds good"). New Ep 1 version in work: `look4/S7/leo04/` (sound), `look4/S5/episode_v3/` + `samples/ep1_clips_v3/` (clip 1 162 frames, clip 5 191). Ep 4 clip 2 final done: `samples/ep4_clips/clip_2.mp4`.
- 14:45: user asked to move the render work to D: `D:\AI slop for claude\render_work\swarm\...`, a link stays at the old C path (tool: scratchpad `to_d.py`, log `to_d.log`). Never delete those links' targets. E4, S5, S7 move once idle.
- 14:50: Mom = mom_strong_4, Grandpa = grandpa_strong_2 approved (user: "both sound good", some real Mandarin allowed). Mom lines for Ep 1/3/4 queued in the voice app chat, files 3b_mom_t*.wav etc.; as-written versions first.
- 14:55: user: "render it all up for me so I can get ready to upload it" (Ep 1, said in the voice app chat). Ep 1 has priority on both machines; final goes to samples/ep1_clips_v3/episode1_full_v3.mp4.
- 15:00: user: "DO NOT use the C drive", "Use the D drive even if it is slower". cpu.sh/gpu.sh send temp files to D; each helper moves its own folder with render_work/tools/to_d.py.
- 15:05: user (in the voice app chat): "Leta also rendee the complete video of episode 2". Order: Ep 1, Ep 2, then 3 and 4. Ep 2: all shots passed motion tests (look4/E2/motion), 14 lines in the approved voices are being made into VoiceStudio/out/ep2; then retime, lips, 48-sample finals, sound, captions, review.
- 15:15: rule from the user: Mandarin in the voice, ENGLISH in the captions. Ep 1 3b: voice "Leo! 快点! Front counter, now!" (3b_mom_z1_t1), caption "Leo! Hurry up! Front counter, now!".
- 15:20: user: for the next episodes "GIVE me everything you got", as beautiful as possible, see how far it can go. Beauty pass for Ep 2 being prepared in render_work/swarm/look4/BEAUTY/; samples to the user before Ep 2 finals.
- 15:40: Ep 1 v3 built: samples/ep1_clips_v3/episode1_full_v3.mp4 (70.08 s); corrected clip 1 end being swapped in, second reviewer checking, then send to the user. Ep 2 voices restarted; Ep 2 low-res tests allowed.
- 15:46: EPISODE 1 V3 SENT TO USER (samples/ep1_clips_v3/episode1_full_v3.mp4, corrected clip 1 end). Title/caption: same folder, episode1_title_and_caption.txt. User uploads it. Next: Ep 2 voices, beauty before/after, then Ep 2 finals.
- 15:53: USER on Ep 2 (voice chat, verified): "chinglish lines are good to go, render episode 2 dont say 45 seconds later just say it in the captions so its even stronger". So: approved takes in VoiceStudio/out/ep2 (1b_mom_z1_t7, 4_mom_z1_t8 ...), NO voice in shot 3a, big on-screen text instead. Finals shot by shot as soon as each passes; look chosen from BEAUTY samples; ends at samples/ep2_clips_v2/episode2_full.mp4.
- 15:58: Ep 3 voice takes all exist (VoiceStudio/out/ep3), user listening, choosing Mom clip 9 with or without Mandarin. a1d42fb6898146677 plans the longer clip lengths; no Ep 3 rendering before Ep 2 finals are done.
- 16:10: Ep 2 timing measured: 1619 frames, 67.5 s. NEW LOOK chosen (BEAUTY "look" 16:06; before/after sent to user: render_work/tmp/ba_1,4,6.jpg); three small fixes, then "look locked" by ae88573dd34199c55; finals tool: E2_v2/finals/final.py release CLIP "who, when" + serve both go. PC 10-13 s/frame, about 3 h for all on both machines.
- Profile pictures sent: samples/profile_pictures (A red, B lanterns, C phone panic), my pick A; source render_work/profile/.
- Ep 3 plan (E3v/, work/retime.py): 1699 frames; if it gets the new look, everything is rendered again (2-4.5 h PC). User still has to choose clip 9 with/without Mandarin and confirm the takes. Pitch-closer alternatives: 1 t3, 3 t2 (t6 far too low), 4 t2, 6 t4, 7 t5, 8 t1.
- 16:12: Ep 3 takes planned unless user objects: 1 t3, 2 t4, 3 t2, 4 t2, 5 t2, 6 t4, 7 t5, 8 t1; Mom 9 choice open.
- 16:13: USER (voice chat) chose Mom Ep 3 clip 9 WITH Mandarin: 9_mom_z2_t2.wav (5.82 s, clip 184 frames); caption English: "...And who drank Grandpa's tea? Hurry up! Go do the dishes." Leo Ep 3 picks not commented on yet.
- 16:31: Ep 2 LOOK LOCKED (look.json "beauty", all11.jpg sent to user). Motion passed: 1, 2b, 3a, 3, 8, 9; open: 2, 4, 5, 6, 7. Finals run by adfa05522c7354fc4 (passed shots go straight to final after rebuild). PC ~7 s/frame.
- 16:55: Ep 2: all shots passed motion except 6 (plate stack framing, being fixed). Sticker is 0.5% (0.4 spoiled the ending). Finals running, end ~19:20, delivery ~19:40.
- 17:12: Ep 2 finals passed: 3a, 8, 2b. Running: 4 (PC), 9 (Mac); queue 1 3 2 6 5 7; file expected ~18:55. Mac ~10 s/frame, PC 6.6. adfa05522c7354fc4 sends finals to reviewer a68e24000e854b123, then assembles.
- Ep 3 clip 9 built (E3v/motion/work/9_r5_*), waits for its motion test. Ep 3 look: needs a MORNING version of "beauty": keep the strong window shadows of the approved look, take the brighter faces/sleeves from beauty; stickers + cup missing there (laptop has another object name).
- 17:50 NEW: the user pasted a V2 brief: story_research/V2_BRIEF.md (rules for all episodes from Ep 2; NEW Ep 2 script 'The Ten-Minute Timer', 45 s). The 67 s Ep 2 (E2_v2) is the OLD version: its finals finish as a backup, never send it as Ep 2 unless the user asks. New work folder: render_work/swarm/look4/E2_v3.

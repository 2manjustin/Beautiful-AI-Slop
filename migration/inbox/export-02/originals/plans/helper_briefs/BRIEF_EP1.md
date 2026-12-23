# FIRST PRODUCTION: Episode 1 "Booth Four" (60 s, 9 clips), replaces The Last Dryer as first in line

Script, word for word: "C:/Users/<user>/OneDrive/Desktop/AI slop for claude/story_research/scripts/EP1_Booth_Four.md". Read it fully. Follow its beats, times, lines and HUD
text exactly; report problems, never rewrite. All rules of BRIEF_KIT.md still apply (own folder only, quality floor, locks, no downloads, no paid services,
no real logos, bakeable, no coplanar surfaces). Everything stays general kit; the episode itself is only data (story.json) plus marks.

## Shared decisions
- Vertical 1080x1920, 24 fps, 1440 frames. Frame for vertical natively; 16:9 stays possible.
- Cast = the approved five: Leo TEEN, Mom MOM, Mei GIRL, Grandma GRANDMA, Grandpa GRANDPA (brown tweed, red bow tie). Grandma keeps the approved green cardigan
  (the script says olive; the lead asks the user). Figures come from N (N2 has better hands, knees and shoulders on the way).
- VO means the mouth stays CLOSED. Only two lines are spoken on screen: Mom clip 3, Leo clip 5 (first line).
- The user records the voices: story_research/voices/Booth Four/<id>.<ext> with ids 1_leo 2_leo 3a_leo 3b_mom 4_leo 5a_leo 5b_leo 6_leo 7_leo 9_leo.
- Restaurant marks everyone uses: booth4_leo, booth4_opposite, booth4_side (standing beside the table), booth4_wall (below the pennant), table3_grandpa, table3_side,
  counter_staff, counter_customer, counter_phone, door_in, door_line_1..5, wall_phone. Booth 4 sits against the wood-paneled wall, with the YALE pennant above it
  and free wall below the pennant for Grandpa's sign. Clear line of sight from counter_staff to Booth 4.
- Moods: day (3:30 PM, calm), rush (4:05-5 PM, busy, brighter, warmer), closed (10:15 PM, dim, chairs flipped on tables, one warm lantern over Booth 4).

## Parts
- S1 restaurant: the marks and moods above, front door that opens, wall phone, counter with receipt printer spot, flipped chairs.
- S2 cast: five customers (all different, funny silhouettes) first; expressions: focused, frantic, manic wide eyes, exhausted, proud, dead-eyed deadpan, shouting (Mom), huge
  grin (Mei), deadpan sipping (Grandpa).
- S3 camera and finish: whip-pan with motion blur, over-the-shoulder close-up, montage cuts, slow push-in, slow zoom; animated HUD panels with exactly the script's
  texts, bar fill and red flash; subtitles; safe areas; nothing covers faces, the pennant or the sign.
- S4 props and poses: textbook, notebook with neat calculus writing, pencil, teacup, white teapot, brown takeout bag, receipt printer with a growing paper ribbon, desk phone
  handset, bao plate, yellow spelling test, handwritten sign "OR HARVARD (BACKUP)", tape or pin; poses hunched writing, pouring, handing over a bag, phone at the ear, pointing,
  sliding a plate, holding up a paper, pinning a sign to the wall, sipping.
- N_mo motion: the actions of all 9 clips from the general library; Grandpa's clip 8 is the big joke: slow, deadpan, exact timing (hard cut 50.0, sign hits the wall 52.0, slurp 54.0).
- S5 studio: story.json of the episode, stills mode, vertical, sound tracks on their exact times, voices when they exist.
- S7 sound: music and effects.
- S6 laundry room: later episode; wrap up.

## First goals, in this order
1. One still per clip (clip 4: three) for the user's approval. 2. Clip 1 in motion with sound. Full rendering only after the user approves.

## RESTAURANT V1 IS READY (21:52): S1/set_kit.py + S1/set_tex.py (frozen copy in $L/kit/)
S = set_kit.restaurant(mood="day"|"rush"|"closed"|"evening"|"night", focus="booth4_leo", layout="booth4", ceil=7.0)
Marks (x, y, rot; rot 0 faces -Y): booth4_leo .15,2.12,0 seated; booth4_opposite .15,-2.05,180 seated (no chair there); booth4_left -2.02,.1,90 seated (good for Mei);
booth4_side 2.75,.15,-90; booth4_wall 2.55,2.12,-152; table3_grandpa -7.82,-3.9,90 seated; table3_side -6.55,-1.9,0; counter_staff -11.85,1.75,90;
counter_customer -9.62,1.75,-90; counter_phone -11.85,-.15,90; door_in -6.7,-11,180; door_line_1..5; wall_phone -3.6,-11.75,0. Read them from S["marks"], never type them in.
S["spots"]: sign (1.18,3.385,4.12), printer, counter_phone, bag, register (counter top z 2.16), phone. S["phone"] = obj, handset. S["doors"]["street"].rotation_euler.z
opens the front door (+, max 85 degrees). Seated heads come just below the pennant from a level camera 9 units away; closer cameras sit a little low or to the side.
Positions stay as they are; S1 keeps polishing the look, so copy the two files again before final pictures.

## QUALITY STOP (22:08): the user saw the first vertical tests and said the quality dropped badly. They were right.
Cause, tested by the lead with the same room and renderer: NOT the render settings. It was (1) extra lamps on top of the approved light (booth_pool, sun_patch, window_light,
900 W ceiling spots right above the table), (2) outdated figures, (3) stiff frontal passport poses, straight arms, empty tables.
Proof: $L/H1/work/hero_board.jpg (left: Clip 1 in S1's room with the approved light; right: the floor). Copy that recipe from $L/H1/hero2.py (result: H1/work/hero2_board.jpg, the current reference for vertical shots):
- Light on people = room.light_rig (key 470-640, fill 640-740, rim 280) aimed at the head, and nothing else strong. Ceiling spots are turned down
  (x .5, the ones over the action x .28, spot_size 150, blend 1). World .30-.42. A mood changes colour and background level, never burns a face, hand or table:
  no skin, paper or table top above about 245/255, and faces in the "closed" mood still as readable as in the floor.
- Every shot: body turned 10-30 degrees, head another way than the body, hands doing something, real props on the table, a foreground object, depth behind, soft depth of field.
- Lens 42-50, camera near eye height. The pennant must not be covered by a lantern or hair.
- Current figures only: copy from $L/N before every test.
GATE: no picture goes to the user, and no part counts as finished, unless it was put beside the floor with H1/board.py and is at least equal. Below: fix it first.

## SOUND, decided by the user: music A only, restrained mix ("not too much"). S7 is making the lighter mix; use its new defaults, add no extra sounds.

## CUSTOMERS, approved by the user (22:3x): keep all five exactly as in S2/sheets/customers_door_vs_floor.jpg (customer1..customer5). Do not redesign faces, hair, outfits or colours.
Still open in that shot: daylight behind the door (4:05 PM), no teapot in front of the boy, Mom popping out and pointing, the BOSS WAVE panel.

## SOUND MIX APPROVED by the user: S7/ep1_music_sfx.wav and its levels. Do not change levels or add sounds.

## CAMERAS AND STAGING (23:xx): S1/ep.py is now the base for all nine clips (see S1/sheet_ep1.jpg). It beat S5's first draft. Room V2 = $L/kit/set_kit.py + set_tex.py; light only through set_kit.light(S, cam, head).
Approved base: 1, 3b (Mom), 4a, 5, 7, 8. S1 finishes 2, 3a (S2/door.py customers), 4b, 4c, 6, 9. S5 puts panels, captions and sound on top and does not invent own cameras.

## 23:15, THE USER: "stills first, use all our power to finish Episode 1, but do not crash the Mac or the PC"
- Order for everybody: the 11 final stills, then Clip 1 in motion, then the other clips. Anything else waits.
- Processor-heavy work (builds, pose tests, checks, bakes, grading loops) goes through `bash $L/cpu.sh <command>` (4 slots shared, low priority, waits on low memory). PC renders through gpu.sh, Mac renders through still_mac.sh, one at a time each. Never nest them. Both machines should always have a render waiting.
- Cycles on the GPU only, with cycles.denoising_use_gpu=True. Reuse a saved .blend when only camera or light changes. Quality settings and checks stay the same.
- N was merged again: figure_e.py, texb.py, hair_black/hair.py, family faces, knit and rib pictures (N2's Mom, Grandma, Grandpa, Mei). The earlier merge had changed the approved customers; this one restores them. Copy all of these and delete face_K*/facex_K* files that were made after 22:40.

## Files for the MOVING shots (23:3x): N/skill/scripts/figure_e.py has a wider sleeve-to-torso gap (no flicker), and N2/deliver/cast_faces.py plus N2/w/s5copy/skill/scripts/facepaint.py have matching family eyes and brows. The 11 stills keep the figure_e.py they already use, so the set stays consistent.

## STILLS APPROVED BY THE USER ("I approve all of these, these are amazing!"): $L/approved_stills/*.png
These 12 pictures are the look of the episode: cameras, light, characters, staging. Clip 2 stays FRONTAL as approved. Only the small faults already announced to the user may still change
(cup in Grandpa's grip, phone hand, pencil tip, teacup in 2, Mom pointing at Leo, steam, burnt spots, 6 a little closer); everything else stays as in the approved picture. No new ideas.
Next: Clip 1 in motion with sound for approval, then all clips. The full render starts only after the user approves Clip 1.

## TWO CLIPS AT ONCE (user's wish, 23:3x): one whole clip on the PC (gpu.sh), another whole clip on the Mac (still_mac.sh lock, inside ~/brick_render), never one clip split over both
First: Clip 1 (N_mo). As soon as another clip is animated and passes its low-resolution check, it renders on the other machine as a preview; S5 starts with 5 and 8. Final-quality renders of clips 2-9 wait for the user's OK on Clip 1 in motion.

## OVERNIGHT PLAN (23:4x), the user wants Episodes 1 AND 2 by the morning, at EXACTLY the approved quality ("keep the same quality PLEASE")
1. Never lower samples, size, checks or detail to save time. If time runs out, fewer finished clips, never worse ones. Each moving clip is compared with its approved still before and after rendering.
2. No waiting for the user's OK overnight: when a clip passes its low-resolution motion check and the hard checks, render it at final quality at once, one whole clip on the PC and one on the Mac at the same time.
3. VOICES are in: story_research/voices/Booth Four/<id>.wav (user's own acting, already shaped; add no pitch or tempo). The clip lengths follow the voice: speech starts .2-.3 s into the clip and .3 s stay free after it.
   Speech: 1: 5.35 s, 2: 8.54, 3a: 2.57, 3b Mom: 2.74, 4: 9.96, 5a: 3.30, 5b: 3.28, 6: 9.88 (6_leo.wav was replaced: "Grandma"), 7: 7.75, 9: 4.23. New clip lengths: 1 5.9, 2 9.1, 3 6.5, 4 10.5, 5 7.4, 6 10.5, 7 8.3, 8 5.5, 9 5.0 = 68.7 s.
   Music and effect cues move with their clip and keep their offset inside it. In 4_leo the spoken f-word near the end must be fully covered: mute the voice there and put the bleep on it, found by listening to the word position, not by the script time.
   Voice-over = closed mouth. Spoken on screen: 3b_mom, 5a_leo.
4. Episode 2: story_research/scripts/EP2_Dishes.md. Same room, cast, light, panels, sound style. New: laptop, wall clock, sponge, kitchen sink with plates, woks, bubbles and water, kitchen door, trash bag; sounds: own old-computer shutdown sound (not Microsoft's), pop, footsteps, violin swell, scrubbing.
   Voices for it do not exist yet: estimated timing from the script, mouths easy to redo.

## FULL POWER (23:4x): the user is not using the PC for the rest of the night
Measured: processor 96% busy, graphics card 22%. The processor is what holds us back, so more parallel jobs would make it slower.
- The graphics card must never wait: as soon as one clip's scene is built, queue its final render; build the next clip while it renders.
- Processor order: 1. Episode 1 clip builds, 2. Episode 1 sound and assembly, 3. Episode 2. Episode 2 waits whenever Episode 1 needs a slot.
- cpu.sh limits stay (4 jobs, 3 threads = all 12 threads; memory guard 5 GB). Quality stays exactly as approved.
- Voices may still be exchanged for character voices with the SAME timing. Animate to the current files; keep the voice a separate input so the sound can be swapped without rendering again.

## GREEN LIGHT: the user will not be asked tonight
Checklist: story_research/WOULD_JUSTIN_WANT_IT.md in the project. Every clip needs all "must pass" points and 8+ from the reviewer (a0a035ea7ec97328d), who did not build it: send the reviewer each clip's low-resolution motion test before the final render and the finished clip after it. Never report a clip as good with a lower score.

## RULING (00:1x): brightness checks where the approved still itself fails
The user approved the stills, so they set the look. If a "skin too hot" / "face too bright" / "dark face" check fails on the approved still too, the clip's limit becomes the still's own value + .02 (same function, same face box), on every frame. No other check is loosened, S3's file stays unchanged, and the reviewer still needs 8+ in light. Log each use with both numbers in REVIEW_LOG.md so it can be told to the user.

## SAMPLES (corrected 00:2x)
Finals with a moving camera: 48 samples. 32 only for the layered method with a locked camera (BRIEF_KIT.md). Clip 1 was rendered at 32 by a wrong order and is rendered again at 48.

## RULING, extended: whole-picture "too bright" / "too dark"
Same rule: only if the approved still itself fails the check, the limit is the still's own value + .02 (too bright) or - .02 (too dark), on every frame. Measured on ALL frames of the clip, not samples; log both numbers.

## GRAPHICS CARD QUEUE (00:5x)
Low-resolution tests go first: start them with  GPU_TEST=1 bash gpu.sh ...  ; finals without it. Only real tests (540x960 or smaller) may use it. Jobs wait up to 35 min instead of 10. Keep finals in short pieces (24 frames).

## RULING: "burnt" (near-white share of the picture)
Only where the approved still itself fails: limit = the still's share x 1.25, without overlay, on ALL frames. (+.02 would be far too loose for this small number.) The reviewer must also see no lost detail in skin, paper or table. Any later frame above it gets a grade fix on the highlights first, not a new render.

## DISK SPACE (01:4x): 33 GB free, about 10 GB used per hour
- Now, and after every finished clip: each helper deletes ONLY files they created themselves tonight that a newer version has replaced: old test scenes (.blend, .blend1), frames of old low-resolution tests, raw layers of clips that have passed. Look at the list before deleting; when unsure, keep it.
- Never delete: approved stills, finished frames and clips, the scene file of every final render, kits, backups, logs, anything in the user's project folder, anything another helper or the user made.
- Overwrite the same test file instead of numbering new ones; save scenes compressed (compress=True) and without .blend1 copies (bpy.context.preferences.filepaths.save_version = 0).
- Below 12 GB free, cpu.sh and gpu.sh start no new jobs until space is back. Say so if that happens.

# FIRST PRODUCTION: Episode 1 "Booth Four" (60 s, 9 clips), replaces The Last Dryer as first in line

Script, word for word: "C:/Users/justi/OneDrive/Desktop/AI slop for claude/story_research/scripts/EP1_Booth_Four.md". Read it fully. Follow its beats, times, lines and HUD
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

# Pictures and character files: what is approved

Made from `ASSETS.json`, which also holds size, sha256, evidence and the original's path. Check: `python studio/render/check_assets.py`.
All files here are unchanged copies. **No answer** means exactly that; silence is not approval.

## Look pictures
| File | What it shows | Status |
|---|---|---|
| `ep1_approved_stills/clip_1.png` | Episode 1 still. Leo writes in Booth Four, smiling, pennant above him | user_approved |
| `ep1_approved_stills/clip_2.png` | Episode 1 still. Leo deadpan, pencil up, open calculus book | user_approved |
| `ep1_approved_stills/clip_3a.png` | Episode 1 still. Five guests come in: 42 jersey, sunglasses and purple, hard hat, red beret, flat cap | user_approved |
| `ep1_approved_stills/clip_3b.png` | Episode 1 still. Mom at the counter, cross, points at the viewer | user_approved |
| `ep1_approved_stills/clip_4a.png` | Episode 1 still. Leo pours tea for Grandpa and looks worried | user_approved |
| `ep1_approved_stills/clip_4b.png` | Episode 1 still. Leo hands a paper bag to the 42 jersey guest; sign Golden Lantern | user_approved |
| `ep1_approved_stills/clip_4c.png` | Episode 1 still. Notebook sharp in front, Leo with the bag out of focus behind | user_approved |
| `ep1_approved_stills/clip_5.png` | Episode 1 still. Leo at the red wall phone, wide eyes and teeth, long order slip | user_approved |
| `ep1_approved_stills/clip_6.png` | Episode 1 still. Mei shows her 100% spelling test, Leo tired, Grandma leans in with dumplings | user_approved |
| `ep1_approved_stills/clip_7.png` | Episode 1 still. Leo smirks to the side at the table | user_approved |
| `ep1_approved_stills/clip_8.png` | Episode 1 still. Grandpa drinks tea, eyes closed; note OR HARVARD (BACKUP) | user_approved |
| `ep1_approved_stills/clip_9.png` | Episode 1 still. Leo deadpan under pennant and note | user_approved |
| `reference_bank/grandpa.png` | Grandpa stands beside a table in tweed and red bow tie, Leo in the booth behind | implemented_verified |
| `reference_bank/mom.png` | Mom from the front, close, smiling; best view of her face and apron | implemented_verified |
| `reference_bank/sink.png` | Leo washes dishes in the kitchen, foam bubbles, tower of plates | implemented_verified |
| `quality_benchmark/original_F1.png` | Target: frame of the user's own clip. Leo pours tea for Grandpa | user's own original; the target |
| `quality_benchmark/floor_F1.png` | Minimum quality: our render of the same scene. Leo pours tea for Grandpa | user_approved as the minimum |
| `quality_benchmark/original_F2.png` | Target: frame of the user's own clip. Grandma, Grandpa, Leo and a plate of dumplings | user's own original; the target |
| `quality_benchmark/floor_F2.png` | Minimum quality: our render of the same scene. Grandma, Grandpa, Leo and a plate of dumplings | user_approved as the minimum |
| `quality_benchmark/original_F3.png` | Target: frame of the user's own clip. Mom, Mei with a test, Grandma | user's own original; the target |
| `quality_benchmark/floor_F3.png` | Minimum quality: our render of the same scene. Mom, Mei with a test, Grandma | user_approved as the minimum |
| `quality_benchmark/user_benchmark.jpg` | Board: originals above, our renders below. The lower row is the minimum | user_approved as the minimum |
| `covers/episode2_cover.png` | Episode 2 cover: Leo, Mom, red timer 10:00, MOM vs. TIMER | used: delivered with the film the user posted; no separate approval found |
| `covers/episode3_cover.png` | Episode 3 cover A: Leo shocked, sauce packet on his cheek, WHAT DID I WRITE?! | user_approved |
| `ep3_alley/alley_first_look.png` | Episode 3 back alley at night, two views: moon, brick, lantern, blocky white smoke | user_approved |
| `ep4_look/ep4_first_look.jpg` | Episode 4, five pictures: baby, Leo with book, Booth Two, Dad, police light | user_approved |
| `ep4_look/ep4_second_look.jpg` | Episode 4, six pictures: customer with phone, cracked cup, Mom at the kitchen door, Leo, Leo lifts the baby (2) | no answer from the user |
| `design_boards/three_designs_board.jpg` | Second look round: original, designs A, B, C | historical; shows what the user chose from (B's people, C's dumplings) |
| `design_boards/designs_D_E_board.jpg` | Original, designs D and E; E became the base of the current look | historical; neither reached 8 with the outside reviewer |
| `design_boards/design_C_F2_dumplings.png` | Design C, table scene. Use it ONLY for the dumplings; figures and hair are rejected | dumplings user_approved ("C's dumplings do look better"); the button on top was later replaced by a small twisted peak |

## Character files
Eight folders in `../characters/`, each with `dna.json` (words) and `refs/`: `hero.png`, `turnaround.png`, `expressions.png`, `actions.png`, `details.png`, `SOURCES.txt`.
The pictures are cut from the user's own sheets and videos. The two lineup sheets are in `../characters/lineup/`.

## Only on the user's PC
Not in this repository. `<user>` = the Windows user name.

| What | Where | Size | Status | Risk |
|---|---|---|---|---|
| CURRENT Blender kit with Episode 4 cast and places, 8,540 files | D:/AI slop for claude/project_backup/current_kit_2026-12-23/E4 | about 2.1 GB | the kit to use for new shots; its own chat reports the copy is identical to the originals | Only one computer holds it until branch kit/blender-video-kit is on GitHub |
| Blender work folder of the look and Episodes 1 to 4 (scenes, figures, tools), several GB | Windows temporary folder, .../scratchpad/swarm/look4 (partly links to D:/AI slop for claude/render_work/swarm/look4) | about 60.6 GB | needed for new shots | **HIGH**, see below |
| Episode 1 scenes, figures, code (356 files) | D:/AI slop for claude/project_backup/episode1_look | 285 MB | current base: Episode 1 scenes, figures, code | one computer only |
| Episode 4 cast and places (2467 files) | D:/AI slop for claude/project_backup/episode4_look | 560 MB | Episode 4 cast and places | one computer only |
| Episode 4 frames so far (3028 files) | D:/AI slop for claude/render_work/swarm/look4/E4_v3/finals | 1.0 GB | Episode 4 frames, in progress | one computer only |
| Episode 3 finished frames (4589 files) | D:/AI slop for claude/render_work/swarm/look4/E3_v3/finals | 4.9 GB | Episode 3 finished frames | one computer only |
| Reference pictures and 3 reaction clips (138 files) | D:/AI slop for claude/studio/assets/bank | 248 MB | reference pictures and 3 reaction clips | one computer only |
| Episode 1 film | D:/AI slop for claude/samples/ep1_clips_v3/episode1_full_v3.mp4 | 56 MB | user_approved, published | one computer only |
| Episode 2 film, phone copy, cover, texts (5 files) | D:/AI slop for claude/samples/ep2_final | 70 MB | user_approved, published | one computer only |
| Episode 3 film, first complete version | D:/AI slop for claude/samples/ep3_final/episode3_final.mp4 | 40 MB | sound approved; older captions | one computer only |
| Episode 3 film, better captions | D:/AI slop for claude/studio/build/ep03/final/ep03.mp4 | 40 MB | better captions; not looked at by anyone | one computer only |
| Episode 3 phone copy | D:/AI slop for claude/studio/build/ep03/final/ep03_phone.mp4 | 2 MB | damaged: half written, make it again | none, it is broken |
| Old Episode 2 scenes (38 files) | D:/AI slop for claude/project_backup/episode2_look | 442 MB | superseded | one computer only |
| Old Episode 3 scenes (35 files) | D:/AI slop for claude/project_backup/episode3_look | 128 MB | superseded in part | one computer only |
| Older covers Ep 1 to 4 (4 files) | D:/AI slop for claude/samples/thumbnails | 7 MB | no answer from the user | one computer only |
| Three profile pictures, bio text (4 files) | D:/AI slop for claude/samples/profile_pictures | 3 MB | no answer from the user | one computer only |
| User's Higgsfield videos | D:/AI slop for claude/project_backup/original_video.zip | 142 MB | user's own videos; style reference | one computer only |
| The user's 306 s compilation, the quality reference | C:/Users/<user>/AppData/Local/Temp/claude/s/005653541762/scratchpad/ref2/sample.mp4 | 137 MB | user's own 306 s compilation; the quality reference | The working copy is in the Windows temporary folder; the zip above is its backup |
| Full design C working folder | D:/AI slop for claude/project_backup/design_C_dumplings.zip | 97 MB | design C and the chosen dumplings | one computer only |
| Designs B, D and E | D:/AI slop for claude/project_backup/look_designs_1_people_B_D_E.zip | 493 MB | designs B, D, E with textures and meshes | one computer only |
| Hair, motion test and full-HD target frames | D:/AI slop for claude/project_backup/look_designs_2_hair_motion_target.zip | 674 MB | hair, motion test, full-size target frames | one computer only |
| Old episode engine and shot staging | D:/AI slop for claude/project_backup/episode_engine.zip | 499 MB | historical first engine | one computer only |
| brick-sitcom-studio skill, version 2 (the unpacked skill is in originals/brick-sitcom-studio) | D:/AI slop for claude/brick-sitcom-studio-v2.zip | 34 MB | historical | one computer only |
| Original skill zip supplied by the user | C:/Users/<user>/Downloads/brick-sitcom-studio.zip | 3 MB | historical | one computer only |
| Design A texture folder (safe copy; the original is in R/swarm/look4/A/tex, a temporary folder) | D:/AI slop for claude/migration_export_04/safe-copies/design_A/tex | 10 MB | design A textures | one computer only |
| Grind Mode draft in the rejected look | D:/AI slop for claude/samples/ep07_draft_old_look.mp4 | 8 MB | rejected look | none needed |
| Episode 4 preview cut, old look | D:/AI slop for claude/samples/preview_EP4.mp4 | 18 MB | rejected look | none needed |
| Episode 5 preview cut, old look | D:/AI slop for claude/samples/preview_EP5.mp4 | 26 MB | rejected look | none needed |

**HIGH risk:** the Blender work folder lies in the Windows temporary folder, and Windows may clear it. On 2026-12-23 it measured 60.6 GB; for 398 of 440 scene files and 591 of 2,523 code files no copy with the same name and size was found.
The current kit has since been copied to drive D (first row). 369 old scenes still exist only in the temporary folder. The user answered "not now" to copying those, so ask again before any cleanup, and run no cleanup tool on that PC.
Evidence: `migration/audit/pc-check-2026-12-23.md`, `migration/chat-recovery/current-production-updates.md` (CHAT-VIDEO-04, CHAT-RENDERS-02, CHAT-RENDERS-03).

## Does not exist
- Happy or full-body Chef, Bao-Bot with other eye shapes, a sharp back view of Leo (EXP-04-K-062)
- Prompt of the first 10 s pennant clip. The others were found: `migration/inbox/export-06/PROMPTS.md`
- Modern figures of Chef, Bao-Bot and Mr. Wu: only old-look figures were made

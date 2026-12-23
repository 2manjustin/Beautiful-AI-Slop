# Quality: check and grade every video the same way

This folder answers two questions about a picture, a shot or a finished film:
1. Is something broken? The programs in `tools` look for that.
2. Is it good enough? A person or reviewer decides that with `RUBRIC.md`.

A program can say "broken". It can never say "beautiful". You always need both.

## The pass mark

- A reviewer who did **not** build it gives **8 of 10 or more in every category**. One 7 means: not finished.
- Under 8: write down the biggest difference and a fix, repair it, grade it again.
- At most 3 rounds for a picture or shot. After that keep the best one and tell the user openly that it is below the standard. Voices and sound have no such limit.
- The floor is `../blender-kit/quality_benchmark/floor_F1.png`, `floor_F2.png` and `floor_F3.png`. Nothing may look worse than these.
- The goal is `original_F1.png`, `original_F2.png` and `original_F3.png` beside them.

These rules come from `rubric_sources/WOULD_JUSTIN_WANT_IT.md`, which the user approved.

## What is in here

| File | For |
|---|---|
| `RUBRIC.md` | the scoring table: what 5, 8 and 10 look like |
| `LESSONS.md` | faults that really happened, and how to avoid them |
| `NOT_CAUGHT.md` | what no program sees: look at these yourself |
| `tools/` | programs that work in any folder, for any video |
| `originals/` | the older programs, unchanged, for reading (see the end of this page) |
| `rubric_sources/` | the rules the rubric was made from |

## Before you start

You need Python with `numpy` and `Pillow`, and `ffmpeg`. The elbow and cuff checks also need Blender's Python package `bpy`. `PY` below means the Python from `../setup_and_render/SETUP.md`, step 4:

    PY = python -X utf8

Run the commands below from this `quality` folder. Put quotation marks round a path that has spaces. Every check ends with a line that says OK or FAIL. FAULT must be repaired. "look" means: open that frame and decide.

First prove that the checks work on your computer. It takes under a minute:

    PY tools/selftest.py D:/some/work/folder

It must end with `SELFTEST OK`. It makes good and deliberately broken test pictures and sounds, and checks that the broken ones are refused. Use an empty work folder: folders in it called `good`, `bad`, `slow` and `fast` are replaced.

## The order of checks

Do the cheap checks first. Do not go on while a step fails.

**1. The still picture, before anything moves**

    PY tools/side_by_side.py pair OUT.jpg REFERENCE.png NEW.png 0,.1,.4,.7

The reference is on the left. The four numbers cut out a part (left, top, right, bottom, from 0 to 1) and show it larger; use one for each face. Then have it graded, see below.

**2. The scene file, before you render it**

    PY tools/elbow_check.py SCENE.blend
    PY tools/cuff_check.py SCENE.blend

The first finds arms that flip over. The second finds hands that stick out through the sleeve. Its cuff size is Leo's only.

**3. The riskiest frames, at full size.** Render the frames with the most bent arms, the first and the last frame. Look at them at full size. Small previews hid hand faults in at least eight shots.

**4. The small motion test.** Look at every frame, then grade movement and acting:

    PY tools/side_by_side.py sheet OUT.jpg FOLDER_OF_FRAMES all

**5. The finished frames of one shot**

    PY tools/frames_check.py FOLDER_OF_FRAMES --size 1080x1920
    PY tools/flash_check.py FOLDER_OF_FRAMES
    PY ../blender-kit/scripts/beauty/flicker.py FOLDER_OF_FRAMES

And for skin, brightness and colour. Set the benchmark folder first, because the program points to an old place:

    export BRICK_FLOOR=".../blender-kit/quality_benchmark"
    PY ../blender-kit/scripts/studio/scripts/lib/finish_kit.py check FOLDER_OF_FRAMES

This one is strict. It says PROBLEMS for shots that a reviewer passed (measured on episode 3: shots 1, 3, 5a and 7). Read its list as hints. The real rule for light: a face may be at most .02 brighter than in the approved still.

**6. The sound**

    PY tools/sound_check.py MIX.wav --frames 983

Then listen. The program only measures.

**7. The finished film.** Give the length of every shot in frames:

    PY tools/frames_check.py FILM.mp4 --shots 48,53,38
    PY tools/film_check.py FILM.mp4 --out WORK_FOLDER --shots s1:48,s2:53,s3:38 --quick

`film_check.py` also reads the captions in the picture and compares them with the script, if you add `--script SCRIPT.md --overlay overlay.json --tracks FOLDER`. It needs Windows and a 1080x1920 film with 24 pictures a second. Leave `--quick` out to check the spoken words too; that needs the Python package `whisper`, which is in the normal Python 3.13 on this PC and not in PY.

If the film was made with `studio`, also run `qa_check.py` there. It checks the story timing, caption size and safe areas. It writes its result into the studio build folder.

**8. Watch the whole film once with sound and once without.** Is the story clear both times? Go through `NOT_CAUGHT.md`. Watch the phone copy too, to its end.

**9. The last grade, by someone who did not build it.**

## How to grade

    PY tools/grade.py new GRADE.json still "ep5 shot 2" builder-name reviewer-name

Kinds are `still`, `motion`, `final`, `film` and `sound`. The reviewer opens the form and fills it in with `RUBRIC.md`. Then:

    PY tools/grade.py check GRADE.json

It refuses a score under 8, an empty score, a builder who graded their own work, and a form without a comparison picture.

What to tell the reviewer:

> You did not build this. You see only the reference, the new frames and enlarged parts. Do not ask for earlier scores. Give 1 to 10 for each category in RUBRIC.md. For everything under 8 name the most visible difference and one concrete fix. Name the worst frames. Report the scores exactly as you gave them.

## What was tested on 23 December 2026

| Check | Good input | Bad input |
|---|---|---|
| `selftest.py` | 61 answers right, 0 wrong | the broken inputs are part of it |
| `elbow_check.py` | repaired episode 3 shot 5b: OK | same shot before repair: FAIL at frame 64, both of Grandpa's arms |
| `cuff_check.py` | none came out clean, see below | episode 3 shot 7 before repair: FAIL, right hand in 85 frames |
| `frames_check.py` | episode 3 shot 1: OK. Whole episode 3 without `--shots`: OK | the real half-written phone copy of episode 3: FAIL. Test pictures that were black, empty, magenta, missing, repeated, foreign and half-written frames and a hidden cut: all found |
| `flash_check.py` | whole episode 3: OK. Same numbers as the older `flash5.py` | 6 flashes a second: FAIL |
| `sound_check.py` | episode 3: OK, -13.9 LUFS, peak -1.3 dB | too loud, too quiet, too short: FAIL |
| `film_check.py --quick` | episode 1 version 3: runs in 24 seconds, reports 2 points to look at | no broken film was tried |

Know these limits:
- `elbow_check.py` was tried on 50 scene files. It found all four files with the known flip. It also names frame 38 of episode 3 shot 7, which was accepted. A flip that takes three or more frames can slip through.
- `cuff_check.py` still names 11 frames in the repaired, accepted shot 7 (85 before on the right hand, 6 now; 5 on the left). A small overlap may be fine: look at the frame at full size.
- With `--shots`, `frames_check.py` also names a wanted cut inside a shot and a lightning strike. On episode 3 it named frames 190, 757 and 772. Give both parts of such a shot as two shots.
- With `--quick`, the lines of `film_check.py` about heard words and the bleep mean nothing.
- The spoken-words part of `film_check.py` and `qa_check.py` were not run this time.
- `flash_check.py` is home-made. It is not a certified safety test.

## The programs in `originals`

All were compiled without errors. Most cannot run alone: they point to folders of one old episode, or need helper files from there. Use them to see how something was measured.

| File | Came from (in `render_work/swarm/look4` unless noted) | Use |
|---|---|---|
| `flash5.py`, `flash4.py`, `flashmap.py` | `E4_v3` | flashes. The first two were run and work on any folder of PNG files; `flash4` counts small areas |
| `second_reviewer_check.py`, `ocr.ps1`, `second_reviewer_example.sh` | `render_work/review2` | the source of `film_check.py`; `ocr.ps1` is also in `tools` |
| `final_beside_test.py` | `render_work/review3/rv.py` | finished frames above test frames |
| `cuff_any.py`, `cuff3.py` | `E2_v3/b7`, `E2_v3/b3` | older cuff checks. The newest is `cuff3.py` in blender-kit |
| `cupcheck.py` | `E2_v2/motion` | how near hands come to a cup |
| `contacts_two_people_ep4.py` | `E4_v3/motion/c9b/check.py` | touching and cutting between two people, one shot only |
| `coplanar_figures.py`, `coplanar_set.py`, `cmp_hide.py` | `N2`, `E2_v2`, `E4_v3` | surfaces in one plane that flicker; hidden parts between two scene files |
| `precheck_first_last_frames.py`, `build_uses_current_timing.py` | `E2_v3/finals` | first and last frames; is the shot built on the newest timing |
| `skin_box.py` | `E3_v3/skin.py` | brightness of one box. Run, works |
| `sound_words_ep2.py`, `sound_words_ep2_v3.py`, `sound_words_ep3.py`, `sound_shout_levels_ep3.py` | sound folders of episode 2 and 3 | words, gaps and levels in a mix |
| `voice_takes_words.py`, `lip_shut_frames.py` | `VoiceStudio/scripts/check_lines.py`, `render_work/tmp/lipcheck.py` | are the words right; when must the lips be shut |
| `listen_angry_or_calm.py` | `render_work/tools/listen.py` | angry or calm. **Do not choose takes with it**: it liked the takes the user rejected most |
| `captions_on_stills.py`, `verify_assembly_ep1.py` | `E2_v2/sound`, `S5/episode_v3/assembly` | captions on stills; film against its plan |
| `crops_beside_original.py`, `six_frames_sheet.py`, `colour_patches_beside_original.py` | exports 03 and 04 | first comparison tools |

These are already in `blender-kit/scripts` and are not repeated here: `blender-kit/scripts/studio/scripts/qa_check.py`, `blender-kit/scripts/studio/scripts/lib/finish_kit.py`, `beauty/flicker.py`, `beauty/board.py`, `render_farm3/final3.py`, `render_farm3/probe.py`, `render_farm3/crop.py`, and `shot_examples/episode2_modules/contacts.py`.

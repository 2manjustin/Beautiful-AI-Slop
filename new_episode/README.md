# Make a new episode

This folder takes you from a script to a finished film, without the old chats.
The two scene programs were tried on 23 December 2026: they build a real scene and pass their own checks.
**No picture was rendered for this test, so nobody has seen this example shot yet.** Look at a small test picture first.

## What is here

| File | What it is |
|---|---|
| `episode_template.json` | settings file of a whole episode: 11 shots, 40 seconds |
| `episode_template_EXPLAINED.md` | what every part of it means |
| `shot_template.py` | builds one shot: Leo at the table, camera, light, focus |
| `motion_template.py` | the same shot with a head turn, an arm movement and a talking mouth, then measures it |
| `look_template.py` | puts the approved light and surfaces on the shot |
| `render_template.py` | renders and colours one shot on one computer. Does nothing without `--go` |
| `lips_example.json` | mouth shapes and times for shot `s3`. The times are made up |
| `resting_hands.json` | a stored result: how Leo's hands lie on the table without breaking through the cuffs |

## Before you start

1. Set up the computer: `../setup_and_render/SETUP.md`. `check_setup.py` must say READY.
2. Open Git Bash in this folder and write (change the paths to yours):

       PY="python -X utf8"          # the Python environment you made and switched on in SETUP, step 4
       WORK="D:/video_work/ep05"
       mkdir -p "$WORK" D:/video_work/tmp
       export TMP=D:/video_work/tmp TEMP=D:/video_work/tmp

`WORK` is where everything big goes. Keep it outside the repository.
The programs find `blender-kit` by themselves. If it is somewhere else: `export BRICK_KIT=/path/to/blender-kit`.

## The route

**For a new episode use the repaired programs in `../pipeline`** (read its README). Steps 1, 4 to 7 below are used with it. Steps 2, 3, 8 and 9 here describe the older route.

### 1. Script
Write it with `../story_and_publishing/script_template.md` and the rules beside it.
You need: the spoken words, who says them, and what one sees.

### 2. Settings file

    sed "s#EPISODE_FOLDER#$WORK#g" episode_template.json > ../sound_and_captions/config/ep05.json

Now change shots, lines, sounds and boxes in `ep05.json`. This is the only place for times.
See the timing at once. Shots without pictures are grey cards:

    cd ../sound_and_captions/scripts
    $PY render_episode.py ep05 --preview --no-audio
    cd ../../new_episode

Reads `config/ep05.json`. Writes `../sound_and_captions/build/ep05/preview.mp4`.

### 3. Voices
Make them **before** the movement: the mouth needs the real times. See `../voice/README.md`.
Bring in a finished recording:

    cd ../sound_and_captions/scripts
    mkdir -p ../assets/voice_cache
    $PY build_audio.py ep05 --use 1_leo D:/path/line.wav

Without that `mkdir` the first voice stops with "No such file or directory" (tested).
The program writes the voice and its word times to `../sound_and_captions/assets/voice_cache`.
Do this for every line. Until the last one it ends with "these lines have no voice yet"; that is normal. Then `$PY build_audio.py ep05`. It writes `build/ep05/audio/mix.wav` and `timing.json`.
If a line is longer than its shot, change the frames now, not later.
`--make-voices` does not work on a new computer yet (see the list below).

### 4. Stage a shot

    $PY shot_template.py "$WORK/s3" s3

Writes `s3_staged.blend` and drawn pictures in `tex`. About 8 seconds.
The last lines must say `CHECK STAGE OK`.
Copy the file for your own shots. Change `SHOT` (camera, lens, light) and `stage()` (people, poses, things).
A new seat or turn needs new resting hands. The program finds them by itself, about 40 seconds a hand.

### 5. Movement and mouth

    $PY motion_template.py "$WORK/s3" s3 lips_example.json

Writes `s3_motion.blend`, `s3_faces/` (one face per frame) and `s3_motion.json` (what was measured). About 15 to 60 seconds.
Keep `s3_faces` beside the .blend file.
The last check must say `CHECK MOTION OK`. It looks for:

| Check | Limit |
|---|---|
| sudden jumps of any part | 0.12 room units |
| elbow that flips to the other side | 25 degrees in one frame |
| hand in the table, in the body, through the cuff | 0.02, 0.03, 0.02 |

These limits are starting values, not proven rules. They fit this calm shot. A slap or a jump needs higher ones, and your eyes.
Try the check itself: `FAULT=elbow` or `FAULT=jump` before the command puts a mistake in, and it must be found.

**Mouth times:** take the word times from `timing.json`, subtract the start of the shot, and write one shape per sound.
Shapes: `AH EH EE OH OO L ST FV MBP`. `null` = mouth of the acting face. `s3_accents` are the stressed words; the head nods there.

### 6. Light and surfaces

    $PY look_template.py "$WORK/s3/s3_motion.blend" "$WORK/s3/look_a"

Writes `look_a/pack/CODE.blend`, its faces, and `built.json`. Every new try gets a new folder: `look_b`, `look_c`.

### 7. Test pictures and preview (graphics card)

    $PY render_template.py "$WORK/s3/look_a"                       # only looks, renders nothing
    $PY render_template.py "$WORK/s3/look_a" --frames 1,20,40 --go # three small pictures
    $PY render_template.py "$WORK/s3/look_a" --go                  # the whole shot, small

Writes `look_a/motion/0001.png` and so on. `render_episode.py ep05 --preview` finds them when all frames are there.
Compare with `../blender-kit/quality_benchmark`. That picture is the minimum.
Grade every frame from 1 to 10. Under 8: repair it and build again.
**Show samples to the user before any big render.**

### 8. Final pictures (graphics card)

    $PY render_template.py "$WORK/s3/look_a" --final "$WORK/finals/s3" --go

1080 x 1920, 48 samples. Writes `final_raw/`, `graded/` and `check.json`. Run it again if it was stopped; finished frames stay.
`check.json` only knows about missing, empty and wrongly sized pictures. Look at the shot yourself.
For the PC and the Mac together, see `../setup_and_render`.

### 9. Finish the film

    cd ../sound_and_captions/scripts
    $PY build_audio.py ep05
    $PY check_captions.py ep05
    $PY qa_check.py ep05
    $PY render_episode.py ep05 --final

Writes `build/ep05/final/ep05.mp4`, `ep05_phone.mp4` and `ep05.srt`.
`--final` stops when something is missing or a check fails.
Then watch it on a phone, with sound, from start to end.

## How the old episodes did it

| Step | Read this |
|---|---|
| Staging | `blender-kit/scripts/shot_examples/episode4_newest_unreviewed_n3/ep4.py` (function `v3`), `blender-kit/E4/cast/NOTES.md` |
| Movement and mouth | `c3m.py` in the same folder; `episode3/m7/ep3_motion.py` |
| Hands on the table | `shot_examples/episode4_shared/rest_hand.py` |
| Light | `blender-kit/scripts/beauty/episode4_look4.py`, `beauty_v3.py` |
| Finals | `blender-kit/scripts/render_farm3/final3.py` (made by `make.py` from an older file that is not here) |

The two folders named "newest_unreviewed" had not passed a review.

## What was tested, and what was not

Tested on the processor, with tones instead of voices and plain colours instead of pictures:
both scene programs, the light, the check part of `render_template.py`, the settings file with sound, captions and grey-card preview.
The movement check found both mistakes that were put in on purpose, and one real one: the first version of the arm movement pushed the hand through the cuff.

Not tested: every `--go` command, `--make-voices`, and a finished film from this folder.

## What still needs hand work

1. **Acting.** No program turns the script into poses. Every shot is written by hand from the template.
2. **Mouth shapes.** They were typed by hand from the word times.
3. **Limits and camera.** The checks measure. They cannot see if a shot is funny, pretty or clear.
4. **Review.** Someone looks at the frames in full size. The faults most often written down: a hand through the cuff, an elbow that flips, a hand that hides something.
5. **Other rooms and moods.** Day and kitchen need `beauty3.py` or the kitchen part of the look. `look_template.py` was only tried on this evening shot.
6. **Two people.** Check them against each other. `ep4.py` shows how (`cuts`).

## What is only in the old folders or on the old PC

| Missing | Where it is |
|---|---|
| New voices: the program needs VoiceStudio, its models, Whisper, and a waiting-line file in a temporary folder on drive C | `build_audio.py`, lines 12 and 42. Copies of the waiting-line files: `../setup_and_render/queue` |
| Finals on several computers for a new episode | `final3.py` accepts only `ep03` and `ep04` and needs folders of Episodes 2 to 4 |
| Test films with a sheet of all frames | `render_work/swarm/look4/E4_v3/motion4.py`. A copy is `film8.py` in the m8 example |
| Special cameras and light settings of Episode 4 | `render_work/swarm/look4/E4_v3/specs` |
| Tool that repairs old shots with many face objects | `render_work/swarm/look4/E4_v3/oneface.py`. Not needed for shots from this template |
| Notes on what passed and why | `render_work/swarm/look4/REVIEW_LOG.md` |

The kit uses Windows fonts. On a Mac the scene programs stop until the font paths are changed (`../setup_and_render/PATHS.md`). A Mac was not tried.

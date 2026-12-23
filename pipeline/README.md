# Pipeline: from a settings file to a finished film

This folder is the repaired, portable copy of the programs that made Episodes 2 to 4. It works for any episode number.
The older programs in `blender-kit/` stay unchanged as history. The faults that were repaired are listed in `code_review/FINDINGS.md`.

**State on 23 December 2026:** the render service is tested only with painted stand-in pictures. It has not made a real render yet.
See "What is tested" below before the first real night.

## What is where

| Folder or file | What it does | Its own guide |
|---|---|---|
| `paths.json`, `paths.py` | The one place that knows all folders | this page |
| `scenes/` | Builds a shot from a settings file: place, people, moves, camera | `scenes/README.md` |
| `render/` | Renders the finals, colours them, makes the shot videos, checks them | this page |
| `sound_and_checks/` | Voices, sounds, captions, quality floor, final check, the finished film | `sound_and_checks/README.md` |
| `tests/` | Automatic tests, one folder for each part | below |

## Set up once

1. Install Python 3.13, the packages and ffmpeg as in `setup_and_render/SETUP.md`.
2. Choose the work folder. Pictures, sound, locks and logs go there. Plan for several GB for each episode.
   Without a choice it is the folder `work` inside `pipeline`. Another place: set the environment variable `VIDEO_WORK`, or write `paths.local.json`:
   `{"work": "E:/my videos/work", "ffmpeg": "E:/tools/ffmpeg.exe", "ffprobe": "E:/tools/ffprobe.exe"}`. Leave out what you do not need.
3. Look at the result: `python paths.py`.

Files that end in `.local.json` and the folder `work` are never committed (`.gitignore`).
All programs that use the graphics card must use the same work folder, because the lock is there.

## An episode, step by step

`python` means the Python of your own environment. All commands start in the folder `pipeline`. Episode 5 is the example.

1. **Settings file.** Write `WORK/episodes/ep05/episode.json`. It needs a list `shots`; each has an `id` and `frames` (24 for each second).
   `new_episode/` and `sound_and_checks/README.md` explain the rest.
2. **Scenes.** Build each shot (see "Moves and scenes"). Look at the moving test film.
3. **Release.** This freezes a copy of a scene that you have looked at. Its number of frames must equal the settings file, or it is refused:
   `python render/farm.py 5 release s1 "FOLDER OF THE SCENE" "seen by me, 24 Dec"`
4. **Render.** `python render/farm.py 5 serve go` works until every shot is final. The word `go` is your yes to use the graphics card.
   Shots may be released later, while it runs. Only some shots: `python render/farm.py 5 run s1,s3 go`.
5. **Look.** `python render/farm.py 5 status` says for each shot if it is final, and if not, why.
6. **Sound, film, check.** See "Sound and checks".

## The render service

**When is a shot final?** Only when all of this is true: every frame is there, the video is there, and `check.json` has passed.
The check must also belong to exactly these pictures and this scene. Other programs ask `finals.is_final(5, "s1")`.

**What it does by itself**

- It keeps finished frames. A damaged or half written frame is moved away and made again.
- A failed computer starts again with longer waits, at most 10 times in a row.
- A shot that fails 3 times in a row on the main computer is left out. The others go on.
- A render with no new frame for 10 minutes is stopped, and its frames go back to the list.
- If the service is killed, its render on this computer ends too, and the lock is free. Start it again; it goes on where it was.
- A half saved or locked settings file does not stop it. The last good content is used.
- The last step (colour, video, check) is tried up to 3 times.
- At the end it names every shot that is not final. A repair part never counts as a shot.
- One job at a time uses the graphics card. Nothing goes below 1080x1920 and 48 samples.
- Old work is moved to `finals/old`, never deleted. Empty that folder yourself when you need the space.

**Steer it while it runs.** Files in `WORK/episodes/ep05/finals`:

| File | Effect |
|---|---|
| `STOP` (empty) | ends the service after the running batches. Delete it before the next start |
| `s3/HOLD` (empty) | keeps this shot back |
| `order.json`: `["s3", "s1"]` | these shots first |
| `who.json`: `{"s3": "PC"}` | only this computer; `"later"` = nobody for now |

**More commands**

| Command | Use |
|---|---|
| `render/farm.py 5 first s3 12,40` then `rest s3` | see risky frames at full quality before the whole shot |
| `render/farm.py 5 repair s3 FOLDER 10-20 "hand in table"` | new frames for a part of a shot; the service renders and joins them |
| `render/farm.py 5 aside s3` | move a shot away, to release another build |
| `render/farm.py 5 finish s3` | colour, video and check again |
| `render/card.py --show` | who uses the graphics card, who waits |
| `render/card.py --test -- PROGRAM ...` | run a small test or a voice job in the same queue. It is stopped after 7 minutes; change that with `--minutes` |

Settings are in `render/farm.json`: look, waiting times, number of tries. Logs are in `WORK/logs`.

### A second computer (optional)

Without it everything works on one computer. To add a Mac:

1. Copy `render/farm.local.example.json` to `render/farm.local.json` and write in the address. Never write a password; the login uses your SSH key.
2. `python render/farm.py 5 link Mac` looks at it and checks the Blender version (5.3.1).
3. Start the service. The Mac first renders one frame that the PC also makes. It helps only if both pictures match.
   This proof is made again after a new look, grade, renderer or Blender version in the settings.

If the Mac sleeps, its frames go to the PC and it is asked again later.

## Sound and checks

Voices, sounds, captions, the quality floor, the final check and the finished film: read `sound_and_checks/README.md`.
The final check asks the render service if each shot is really final.

## Moves and scenes

Building shots, tested moves and cameras: read `scenes/README.md`.
`release` takes the folder that the scene builder writes (`s1.blend`, `s1_faces`, `s1.json`), and also the older form (`built.json` and `pack`).

## What is tested

Run all tests of the render service, about 5 minutes, without the graphics card:

    python -m unittest discover -s tests/render

| Tested with stand-in pictures | How |
|---|---|
| Fake Episode 5 with crash, frozen render, damaged file and broken settings file | all 3 shots end as final |
| Killed service, then a new start | finished frames are kept, the damaged one is made again |
| Shot without video or check (the real case `h3a`) | not final; the old program still says "final" in the same test |
| Video step fails twice | third try works |
| Repair part while another shot is missing | service keeps waiting |
| Graphics card queue, killed program, work folder with spaces | one job at a time, lock is free again |
| Second computer | commands only, nothing was contacted; two stand-in workers on one PC |

The colour grade, the video and the check in these tests are the real ones.

**Still needs a first real run**

1. One released shot on the graphics card. Compare it with `blender-kit/quality_benchmark`.
2. A real scene from `scenes/` through `release` and a render.
3. The connection to a Mac, including its time limit.
4. The limit of 10 minutes without a new frame. If a very heavy scene needs longer for its first frame, raise `frozen_minutes`.

## Left out on purpose

- The rules only for Episode 2 (sponge check, waiting for Episode 2).
- The second lane that let two small tests share the card. Now it is always one job.
- The comparison with an approved still picture. Look at the picture yourself, or use the tools in `quality/`.

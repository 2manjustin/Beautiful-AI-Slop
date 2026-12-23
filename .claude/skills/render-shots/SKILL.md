---
name: render-shots
description: Make new pictures for an episode in Blender, from staging a shot to finished 1080x1920 frames. Use when a shot needs a still, a motion test, a repair or a final render, or when a render was interrupted. Needs the user's PC; in the cloud it can only prepare.
---

# Render shots

**Stop first if one of these is true**
- `projects/<slug>/STATE.json` says production is paused and the user has not said "continue".
- There is no graphics card (cloud session). You can still plan shots, build and check scenes with `pipeline/scenes`, and assemble finished frames with `studio/pipeline/`. Do not make final frames there.

## What must be there
| Needed | Where | In this repo |
|---|---|---|
| Figures, sets, textures, example scenes | `blender-kit/` | yes. Never edit it |
| Scene builder and checks | `pipeline/scenes/README.md` | yes |
| Approved light on a new scene | `new_episode/look_template.py` | yes |
| Final frames, colour, resume | `pipeline/render/`, see `pipeline/README.md` | yes. Not yet used for a real render |
| Blender 5.3.1, Python 3.13, packages | `setup_and_render/SETUP.md` | no, installed once per computer |

Check the computer (must say READY before pictures are made):

    python setup_and_render/check_setup.py

`studio/render/` holds earlier copies of the look and queue code, to learn from. Work in a new folder outside the kit.

## Read
1. `projects/<slug>/look/README.md` and `projects/<slug>/characters/README.md`: what it must look like.
2. The episode's `plan.md` and `config.json`: length, action, sound times of each shot.
3. `knowledge/production/look-and-light.md`, `knowledge/production/motion.md`, `knowledge/production/rendering.md`.

## Steps for one shot
1. **Sound first.** The voice take and word times exist, or say that timing is a guess.
2. **Build** a new scene in its own new folder with `pipeline/scenes/build_scene.py` and a small shot file. Every check must say PASS. Its ready-made moves were only measured, nobody has looked at them: judge them with your eyes. Then put on the approved light with `new_episode/look_template.py`; add no lamps.
3. **One draft still**, small, one graphics job at a time. Compare with the approved still.
4. **Still at full quality.** Independent review with skill `review-quality`. 8 or more.
5. **Show the user** when the look is new: new place, new figure, new light. Wait for the answer.
6. **Motion test**, small size, all frames. Look at every frame sheet.
7. **Riskiest frames at full size**: bent arms, hands on things, fast turns. Fix cuffs and flips now.
8. **Freeze** with `python render/farm.py EP release SHOT "SCENE FOLDER" "seen by ..."` (in the folder `pipeline`). Never overwrite a passed one.
9. **Final:** 1080x1920, 24 fps, 48 samples, with `python render/farm.py EP serve go`. After a stop start the same command again; finished frames are kept. The first real use is a test: one shot, compared with `blender-kit/quality_benchmark`.
10. **Grade and check** all frames, then review again.
11. **Hand over:** numbered pictures `0001.png` and up, in the folder that the shot's `pictures.final` in `config.json` names. Exactly `frames` pictures. Then use `studio/pipeline/render_episode.py`.
12. **Record** what passed, score, reviewer and date in the project's state.

## Never
Two graphics jobs at once. Lower samples or size to save time. A cleanup tool on that PC. Deleting old scenes. Uploading the Mac's address.

## If something is wrong
| Sign | Likely cause |
|---|---|
| Magenta parts | Picture sequence not packed: `portable.py` |
| Brown or white faces | A lamp too strong or too orange: switch lights off one by one |
| Speckles near a screen | Too few samples or screen too bright |
| "gpu lock timeout" | Another job runs. Look before you remove a lock |
| Figure differs from last week | Wrong kit version. Use the current kit only |

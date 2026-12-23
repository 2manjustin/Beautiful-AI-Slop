---
name: render-shots
description: Make new pictures for an episode in Blender, from staging a shot to finished 1080x1920 frames. Use when a shot needs a still, a motion test, a repair or a final render, or when a render was interrupted. Needs the user's PC; in the cloud it can only prepare.
---

# Render shots

**Stop first if one of these is true**
- `projects/<slug>/STATE.json` says production is paused and the user has not said "continue".
- You are not on the user's PC, or the complete kit is missing. **New shots cannot be rendered from this repository alone.** You can still plan shots, write timing, and assemble finished frames with `studio/pipeline/`.

## What must be there
| Needed | Where | In this repo |
|---|---|---|
| Complete kit | `D:/AI slop for claude/project_backup/current_kit_2026-12-23/E4/` | no |
| Same kit on GitHub | branch `kit/blender-video-kit`, folder `blender-kit/` | expected; look with `git ls-remote --heads origin` |
| Light and grade | `studio/render/look/`, rest in `L/BEAUTY/` on the PC | partly |
| Final render tools | `studio/render/tools/`, rest in `L/farm3/` on the PC | partly |
| Blender 5.3.1 and Python 3.13 | `providers/blender.md` | no |

`L` = `D:/AI slop for claude/render_work/swarm/look4`. Table of every module and its place: `studio/render/README.md`.

Check the computer:

    python studio/render/check_assets.py
    python studio/render/check_modules.py "D:/AI slop for claude/project_backup/current_kit_2026-12-23/E4"

The second command lists what is still missing. Do not patch around a missing module; get it from the place in the table. Never edit the kit copy: work in a new folder on drive D.

## Read
1. `projects/<slug>/look/README.md` and `projects/<slug>/characters/README.md`: what it must look like.
2. The episode's `plan.md` and `config.json`: length, action, sound times of each shot.
3. `knowledge/production/look-and-light.md`, `knowledge/production/motion.md`, `knowledge/production/rendering.md`.

## Steps for one shot
1. **Sound first.** The voice take and word times exist, or say that timing is a guess.
2. **Build** a new scene in its own new folder: room, figures, props, camera. Learn from `studio/render/kits/shots.py` and `studio/render/look/ep3.py`. Use the approved light; add no lamps.
3. **One draft still**, small, `GPU_TEST=1 bash gpu.sh ...`. Compare with the approved still.
4. **Still at full quality.** Independent review with skill `review-quality`. 8 or more.
5. **Show the user** when the look is new: new place, new figure, new light. Wait for the answer.
6. **Motion test**, small size, all frames. Look at every frame sheet.
7. **Riskiest frames at full size**: bent arms, hands on things, fast turns. Fix cuffs and flips now.
8. **Freeze** scene and code in a new folder. Never overwrite a passed one.
9. **Final:** 1080x1920, 24 fps, 48 samples, through `gpu.sh`, in slices under 7 minutes. Existing frames are skipped, so start the same command again after a stop.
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

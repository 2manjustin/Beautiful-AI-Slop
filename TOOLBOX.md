# The video toolbox

Everything needed to make new blocky toy-figure comedy videos: figures, sets, voices, sound, story rules, rendering and quality checks.
Finished videos are **not** in here on purpose. This is for making new ones and for learning from the code.

## Start here

| I want to... | Go to |
|---|---|
| Start on a new computer, one page | [FIRST_DAY](setup_and_render/FIRST_DAY.md) |
| Set up everything in detail | [SETUP](setup_and_render/SETUP.md) |
| Use a Mac | [MAC](setup_and_render/MAC.md) (not tested on a Mac) |
| Make a new episode, step by step | [new_episode](new_episode/README.md) |
| Write a script and post a video | [story_and_publishing](story_and_publishing/README.md) |
| Make or change a character, outfit, place or prop | [characters_and_sets](characters_and_sets/README.md) |
| Make voice lines | [voice](voice/README.md) |
| Add sound, music and captions | [sound_and_captions](sound_and_captions/README.md) |
| Check and grade a video | [quality](quality/README.md) |
| Use the repaired video program | [pipeline](pipeline/README.md) |
| See how good the program is, and what to improve | [code_review](code_review/README.md) |

## One episode, in this order

1. Set up the computer once: [FIRST_DAY](setup_and_render/FIRST_DAY.md).
2. Script: [story_and_publishing](story_and_publishing/README.md).
3. Settings file: copy `new_episode/episode_template.json` to `WORK/episodes/ep05/episode.json` and fill it in. `WORK` is your work folder ([SETUP](setup_and_render/SETUP.md), step 7).
4. Voices **before** movement, because the mouth needs the real times: [voice](voice/README.md), then [pipeline/sound_and_checks](pipeline/sound_and_checks/README.md).
5. Build each shot: [pipeline/scenes](pipeline/scenes/README.md). A shot must have exactly as many frames as the settings file says.
6. Small sample pictures. Look at them, show them, repair.
7. Release, render, sound, film, check: [pipeline](pipeline/README.md).
8. Grade it: [quality](quality/README.md). Then post it.

**Two routes exist.** `new_episode` also describes an older route with its own settings file in `sound_and_captions/config`. Do not mix them: one episode, one settings file. For something new, use the pipeline.
**Which window?** Commands with `export`, `mkdir -p` or `$PY` are for Git Bash. The others also work in PowerShell. First do step 4 of [SETUP](setup_and_render/SETUP.md) in every new window.

## Learn from real shots

Open a `.blend` file from `blender-kit/scenes` in Blender: seven finished shots from Episodes 2 to 4, the Episode 4 cast and the restaurant room.
Keep the folders ending in `_seq` beside them, they hold the talking faces.

## What is what

- **`blender-kit/`** is the kit as it was really used, unchanged. Read it, copy from it, but do not expect every old script to run on another computer: many contain folder names of the original PC. [PATHS](setup_and_render/PATHS.md) lists them.
- **`pipeline/`** is the repaired version for new episodes, without fixed folder names. It was tested with stand-in pictures and tones. **It has not made a real episode yet.**
- The other folders are guides and tools, one per job.
- **`studio/`** came from the joined older chats. For new final renders use `pipeline/render`, not `studio/render/tools/final3.py`: that one only knows Episodes 3 and 4 and needs files that are not here.

## Not in here

- Finished videos and rendered frames.
- The user's own voice recordings, and takes made from them.
- The free voice models and programs. They are large; [voice/MODELS.md](voice/MODELS.md) and [setup_and_render/SETUP.md](setup_and_render/SETUP.md) say where to get them.
- Microsoft fonts. They come with Windows.
- Passwords and addresses. Local addresses go into a settings file that is not uploaded.

## The most important rules

1. Never lower the quality to save time. Final pictures use 48 samples.
2. Show sample pictures before a full render.
3. Characters must look like the approved pictures in `blender-kit/quality_benchmark`.
4. Someone who did not build a shot grades it. Under 8 of 10 means do it again.
5. Voices must not sound robotic or forced. Free tools only.
6. The script's words are not changed without asking.

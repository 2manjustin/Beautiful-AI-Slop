---
name: assemble-episode
description: Build the sound mix, captions, on-screen panels, preview and final video file of an episode from its config.json, and run the automatic check. Use when voices or pictures are ready, when a caption, sound, silence, cut or panel must change, when a preview or final is wanted, or when a build stopped with STOP, FAULT or FAIL. Not for making voices or pictures.
---

# Assemble an episode

**Corner Booth to Yale, Episode 11 and later: use `studio/finish/README.md` instead of the commands below.**

Commands and first setup: `studio/pipeline/README.md`. Every field and time format: `studio/pipeline/HANDOFF.md`. `EP` = `series/episode`.

## First
1. `python3 projects/check_state.py --summary`. Paused: only checking and planning, no new film.
2. `python studio/pipeline/lib/machine.py`. Note a wrong caption font, missing Whisper, or folders on drive C.
3. `python studio/pipeline/check_config.py EP`. Repair every FAULT, read every NOTE.

## Sound and timing
1. `build_audio.py EP --lines`: which voices are there. A missing one goes to skill `voice-lines`. Do not invent a voice.
2. `build_audio.py EP`, then read `timing.json`: real start and end of each word.
3. Fix `frames` and `at` in `config.json` from those numbers. Hang effects, panels and silences on beats and words, not on plain seconds.
4. Complete silence of the music about 0.2 s before a surprise. Reasons and levels: `knowledge/audio/mix.md`.

## Preview
`render_episode.py EP --preview`. Shots without pictures are grey cards. Look at it frame by frame where captions change:
- Is a punchline readable before it is spoken? Set `"strict": true` in `captions`.
- Every caption is English and the user's exact words. Colours belong to the right character.
- Does a caption or panel cover a face, a sign or an app button? Move it with `captions.overrides` or `xy`.
- After a new take, compare the captions with the sound once.

## Final
1. `check_config.py EP --final`, and all shots passed review.
2. `render_episode.py EP --final`. It refuses missing, held or rejected shots.
3. The last line must say `CHECK ... OK`. Read the warnings and tell the user about them.
4. Watch the whole film as pictures: sheet of frames, every cut, first 3 seconds, last second. Then skill `review-quality`.
5. Hand over the film, the phone copy and the subtitles. Say what was measured and what only the user's ears can judge. Captions are already in the picture, so the subtitle file must not be uploaded as well.
6. Update `STATE.json` (stages `sound`, `captions`, `assembly`).

## When it stops
| Message | Do |
|---|---|
| `no voice yet` | find the take, `--use LINE FILE`, or skill `voice-lines` |
| `path of another computer` | set `path_map`; do not edit the settings file |
| `whisper_python is missing` | set it, or give word times (`studio/pipeline/HANDOFF.md`) |
| `not finished yet` | the message names the shot and the folder it looked in |
| `HUD` or `caption free of the app's buttons` | move or shorten it |
| Stopped or crashed | start the same command again; finished shots are kept |

## Never
Change loudness, caption rules or encoder settings to pass a check. Edit files in `build/`. Put a stand-in font, a grey card or a low test render into a film for the user to upload. Post anything.

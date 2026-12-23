# Episode builder: one settings file in, finished film out

`projects/<series>/episodes/<ep>/config.json` is the only place to change an episode. Move a beat there, and sound, captions, panels and silences move with it.
Works for any series. No graphics card, Blender or voice model is needed once pictures and voice files exist.

## Commands
Run from the repository folder. `EP` = `series/episode`, for example `my-series/ep05`. On Windows use `py` or the full path of the right Python instead of `python`.

| I want to | Command |
|---|---|
| See this computer's settings | `python studio/pipeline/lib/machine.py` |
| Start an episode | `python studio/pipeline/new_episode.py EP --title "Title"` |
| Check the settings file | `python studio/pipeline/check_config.py EP` (add `--final` before a final) |
| Give every helper the same shot list | `python studio/pipeline/handoff.py EP` |
| See which voices are there | `python studio/pipeline/build_audio.py EP --lines` |
| Put a chosen take in | `python studio/pipeline/build_audio.py EP --use LINE FILE.wav` |
| Only the sound | `python studio/pipeline/build_audio.py EP` |
| Draft, 540x960 | `python studio/pipeline/render_episode.py EP --preview` |
| Film, 1080x1920, phone copy, subtitles | `python studio/pipeline/render_episode.py EP --final` |
| Only the automatic check | `python studio/pipeline/qa_check.py EP` |
| Write all sounds as files | `python studio/pipeline/build_audio.py --sfx-bank` |
| Collect reference pictures and reaction clips | `python studio/pipeline/bank.py SERIES` (list in `projects/<series>/bank.json`) |

Results are in `studio/pipeline/build/<series>/<ep>/`: `preview.mp4`, `final/<ep>.mp4`, `final/<ep>_phone.mp4`, `final/<ep>.srt`, `audio/`, `qa.json`, `handoff.json`.
**A film counts only when the last line says `CHECK ... OK`.** After a failed last check the file is there but must not be used.
Stopped halfway? Start the same command again. Finished shots, voices and sound are kept; only the shot in progress is repeated.

## First time on a computer
1. Python 3.12 or newer, `pip install -r studio/pipeline/requirements.txt`, and ffmpeg. On the user's PC ask before installing anything.
2. Copy `studio/pipeline/machine.example.json` to `machine.local.json` beside it (git ignores it). Change only what differs. Every setting also works as an environment variable: `STUDIO_` + its name in capitals.
3. On the user's PC put `build_root`, `media_root`, `voice_cache` and `temp_dir` on drive D.
4. **Voices already made on the PC:** copy the files of `D:/AI slop for claude/studio/assets/voice_cache` into `<voice_cache>/<series>/`. The names are the same as before, so those lines and their word times are found and Whisper is not needed.
5. **Fonts:** the approved captions use Segoe UI Semibold and Bold. Windows has them. Elsewhere set `font_semi` and `font_bold`, or a stand-in is used and the check warns. Do not publish with a stand-in.

## What a series provides
| File in `projects/<series>/` | For | Without it |
|---|---|---|
| `episodes/<ep>/config.json` | everything about one episode | nothing works |
| `captions.json` | caption colour per character, optional size or place | white, and a NOTE |
| `voices/pronunciations.json` | written text to spoken text | spoken as written |
| `voices/<character>/voice.wav` and `voice.json` | locked voice | no new lines |
| `voices/takes/<ep>/` with `approved.json` | finished takes, found by line id | use `import_from` or `--use` |
| `sounds/NAME.wav` | own sounds; replaces one with the same name | built-in sounds |

## Old settings files
Settings from the first PC work unchanged. Their full paths (`D:/AI slop for claude/...`) go through the setting `path_map`; do not edit the files.
Traps on the PC: `studio/pipeline/TROUBLESHOOTING.md`.
Details of every field, word times without Whisper, and what each stage hands to the next: `studio/pipeline/HANDOFF.md`.

## What was changed from the original
Original: `migration/inbox/export-02/originals/studio_pipeline/`. **Not changed:** mixing, loudness (-14 LUFS, -1 dBTP), caption rules, panels, sizes and encoder quality.
- Paths, fonts and programs come from `machine.local.json`. Series colours, names and pronunciations come from the project. `templates/style.json` (picture prompt of one series) was left out.
- `lib/sound_kit.py`, `lib/fx3.py`, `lib/fx4.py` and `lib/words.py` are exact copies.
- `lib/tts_local.py` reads the voice folder and models from its job and no longer needs VoiceStudio's `common.py`. Not run here.
- The language of a new voice must be written in the settings; it is no longer guessed from a character's name.
- New: `check_config.py` (runs before every build), `new_episode.py`, `handoff.py`, word times beside a take, the search for approved takes.
- Safer: an interrupted mix is always made again, and so is a mix after word times changed; the phone copy appears only when complete; `--final --no-audio` is refused; a missing graphic is left out of a preview and stops a final; a rejected or held shot stops a final.
- The check also looks at size and picture rate of the film, and warns about a stand-in font and pictures without a passed `check.json`.

## Tests
    python studio/pipeline/tests/run_tests.py          about 40 s, no network, no paid tool
    python studio/pipeline/tests/run_tests.py --long   about 2.5 minutes

Last run 2026-12-23, Linux, ffmpeg 6.1, Python 3.13: all passed.

| Proved here | How |
|---|---|
| Same timing, captions, panels and voice file names as the original for Episodes 2, 3, 4 | both codes ran with the same invented voices |
| Same drawn captions and panels | up to 6 pictures per episode compared pixel by pixel |
| Same sound, sample by sample | small episode; all three old episodes with `--long` |
| Whole way to a checked 1080x1920, 24 fps film; stop and resume; take map; clear stops for a missing voice or picture | invented 4-second episode: drawn shapes, tones as voices |

**Not proved here:** a film from real frames and real voices with this version, the voice model and Whisper themselves (stand-ins were used), Windows, Mac, the Segoe font. First real use: build the Episode 3 preview on the PC and compare it with the existing film.

# Sound, captions and on-screen boxes

This folder makes the music, sound effects, final mix, captions and the glowing game boxes (HUD) for an episode.
Everything comes from one settings file, `config/epXX.json`. Move a moment there and its sound, caption and box move with it.
It works without a graphics card. Only making new voices needs one.

## The rules

| Rule | Who takes care of it |
|---|---|
| Loudness is -14 LUFS (how loud phones play it) | The mixer aims for it. `qa_check.py` warns when it is off by more than 1. |
| True peak at most -1 dB (no crackling) | The mixer limits it. `qa_check.py` stops the final when it is higher. |
| Every caption stays at least 0.7 seconds | Set `"captions": {"strict": true}`. Then run `check_captions.py`. |
| A punchline is never shown before it is said | Same as above. Also put the secret words in `open_loop.hidden` and the moment they may appear in `hidden_until`. |
| Captions are always English, also when someone speaks Mandarin | `text` is what we show. `say` is what is spoken. |
| No hip-hop beats in the background | You. The user turned down the bouncy hip-hop version. The soft `lofi` style was used in Episodes 2 and 3. |
| Music is fully silent just before a big joke | List it in `music_mute_windows`. The program makes it exactly zero. |
| Captions and boxes stay clear of the app's buttons | `check_captions.py` and `qa_check.py`. The button areas are careful guesses, in `templates/safe_zones.json`. |

`qa_check.py` alone is not enough for captions: it only warns below 0.45 seconds. Always run `check_captions.py` too.

## Before you start

- Python with `numpy` and `Pillow`, and `ffmpeg`. On this PC:
  `C:/Users/justi/.cache/brick-sitcom/venv/Scripts/python.exe -X utf8` (called `PY` below).
- The program keeps finished sounds in the computer's temp folder, which is on drive C. To use drive D, set this first in the same window:
  - PowerShell: `$env:TMP="D:/kit_tmp"; $env:TEMP="D:/kit_tmp"` (the folder must exist)
  - Git Bash: `export TMP=D:/kit_tmp TEMP=D:/kit_tmp`

**Test that it works** (about a minute, uses humming tones instead of voices):

    PY scripts/demo_test.py D:/kit_tmp/demo

Six lines with `OK` mean the sound and caption parts work. It works on a copy, so nothing here changes.

## A new episode, step by step

1. Copy `config/demo.json` to `config/ep05.json` (use your number). `examples/ep02.json` shows a full episode.
2. Fill in `shots`: a name, the number of frames (24 = one second) and `beats`, the moments inside the shot in seconds.
3. Fill in `vo_lines`: who speaks, the `text` and when (`at`).
4. Add the voices (see below).
5. Fill in `sfx`, `music`, `music_mute_windows` and `hud_states`.
6. Make the sound: `PY scripts/build_audio.py ep05`
   The result is `build/ep05/audio/mix.wav`, plus one file with only voices and one with only music and effects.
7. Check the captions: `PY scripts/check_captions.py ep05 --sheet D:/kit_tmp/ep05.jpg`
   It lists every caption with its time, names each fault, and draws them all in one picture. Add `--on picture.png` to see them on a real shot.
8. Listen to it on a phone. The programs can measure sound, but cannot tell if it is funny.
9. When the pictures are ready: `PY scripts/render_episode.py ep05 --preview`, then `--final`. This puts pictures, sound, captions and boxes together and writes a subtitle file (`.srt`).

### How to write a time

| You write | It means |
|---|---|
| `12.5` | second 12.5 of the film |
| `s3` or `s3.end` | start or end of shot s3 |
| `s3.slam` | the moment "slam" in shot s3 |
| `4_mom.start` or `4_mom.end` | start or end of a spoken line |
| `4_mom:thing` | when Mom says "thing" (`.end` = when the word ends) |
| `s3.slam+0.1` | a little later. `-0.2` is a little earlier |

### Voices

Each line needs two files in `assets/voice_cache`: the sound (`.wav`) and its word times (`.json`). There are no voices in this folder.

- A finished recording: `PY scripts/build_audio.py ep05 --use 1_leo D:/path/line.wav`. This also finds the word times, using a free program (Whisper) on the processor.
- New voices: `PY scripts/build_audio.py ep05 --make-voices`. This needs `VoiceStudio` and the graphics card.
- A whole line in Mandarin: Whisper is set to English here, so expect wrong word times. Write the `.json` by hand. `demo_test.py` shows what goes in it. One Mandarin word before an English line, like 哎呀, is supported.

Useful settings for a line: `yell` or `yell_from` makes the caption red. `echo` adds an echo.
For a bleep, write `f—[BLEEP]—ing` in `text`, the real word in `say`, and put `bleep_1khz` in `sfx`.

A red caption is never mixed with a white one. So one short yelled word can end up under 0.7 seconds. Make the yelled part two or three words long, or let the shot run a little longer.

### Effects and music

    {"sound": "timer_tick", "at": "s1.slam+0.2", "gain": -12, "until": "s2", "fill": true}
    {"style": "piano", "from": "s3+2.6", "until": "s3.end", "gain": -4}

- `gain` is louder (+) or quieter (-) in dB. All effects start at about the same loudness.
- `until` stops the sound sharply. `fill` makes it exactly long enough.
- `bus` says how the sound behaves when someone talks:
  `sfx` (default) goes down, `amb` goes down the most, `front` goes down less, `free` never goes down.
- Music styles: `lofi` calm, `piano` soft, `violin` soap drama, `organ` space and wonder, `boss` fast game fight.
- Violin under a line: add `"climb_under_voice": true`. It then grows without covering the words.

### On-screen boxes

    {"title": "MOM AGGRO: 80%", "color": "orange", "bar": 0.8, "from": "s2.pop", "to": "s2.end"}

- Colours: cyan, gold, red, orange, green, pink, white.
- `lines` adds small lines, `bar` a bar from 0 to 1, `flash` a red alarm, `xy` your own place (0 to 1, middle of the box).
- Look at every box on the real picture. The program does not know where the faces are.

Sizes and colours of captions and boxes are in `templates/captions.json`. Leo is white, Mom and the grandparents yellow, yelling red.

## Add a new effect

**From a sound file:** save it as `assets/sfx_own/NAME.wav`. If NAME is already in `templates/sfx.json`, your file replaces ours. If it is new, use NAME in `sfx` in your settings file.
Only use files whose licence allows sharing, and note the source in `SOUNDS.md`.

**From code** (tested with this example):

1. In `scripts/lib/fx4.py`, add this above the line that starts with `FX =`:

       def cup_down(length=.4, r=None):
           """small cup set on wood"""
           y = modes([(1900, .10, 1.), (3300, .06, .5), (240, .05, .6)], length, r)
           return fades(reverb(st(y), .10, .4, 6000), .0006, .05)

   `modes` makes something that was hit: tone in Hz, seconds until silent, strength.
2. In `templates/sfx.json`, add `"cup_down": "fx4.cup_down"`.
3. Run `PY scripts/build_audio.py --sfx-bank`. This writes all effects to `assets/sfx`, so you can listen to them.

Use `fx4.py`, not a new file: the mixer does not notice changes in a new file and would keep the old mix.
The files in `assets/sfx` are for listening. The mixer makes its sounds from the code.

## What is in this folder

| Place | What it is |
|---|---|
| `scripts/build_audio.py` | makes the whole sound of an episode |
| `scripts/check_captions.py` | checks the caption rules (new, made for this kit) |
| `scripts/demo_test.py` | tests the kit (new, made for this kit) |
| `scripts/render_episode.py` | puts pictures, sound, captions and boxes together |
| `scripts/qa_check.py` | the general check before a final |
| `scripts/lib/sound_kit.py` | effects, music, mixer and loudness meter |
| `scripts/lib/fx3.py`, `fx4.py` | more effects |
| `scripts/lib/finish_kit.py` | draws captions and boxes |
| `scripts/lib/manifest.py` | reads the settings file, times and caption rules |
| `scripts/lib/words.py`, `tts_local.py` | word times and new voices |
| `templates/` | names of sounds, look of captions, app buttons |
| `config/demo.json` | small starting point for a new episode (new, made for this kit) |
| `pronunciations.json` | how to say difficult words; captions keep the normal spelling |
| `assets/sfx/` | all 39 effects as sound files |
| `SOUNDS.md` | where each sound comes from |
| `examples/ep02.json` | the settings of Episode 2. Its pictures and voices are not here |
| `older/` | an old helper, only for reference |

Apart from the three marked "new", the programs are unchanged copies of the `studio` folder from 2026-12-23. If a program in `studio` is newer, use that one.

## Fonts

No font files are included.

| Font | Used for | Licence |
|---|---|---|
| Segoe UI Semibold and Bold | captions and boxes on Windows | Belongs to Microsoft and comes with Windows. Do not copy it into the repository. |
| Arial Bold | used on a Mac | Comes with the Mac. Do not copy it. |
| DejaVu Sans Bold | used when the others are missing | Free licence, may be shared. Not included. |

On a Mac the letters look different and lines can break in other places. Make finals on Windows.

## Known problems

- `build_audio.py` has fixed paths to this PC for new voices: `VoiceStudio`, a Python with Whisper, and `gpu.sh` in a temporary folder on drive C. If that temporary folder is cleaned, `--make-voices` and `--reroll` stop working. Making the mix does not need it.
- Our check finds two small caption faults in the settings of the finished Episode 2: "Be honest." shows for 0.60 seconds, and "Ten minutes." appears 0.85 seconds before Mom says it. Episode 2 does not use the strict rule. Episode 3 has no faults.
- Episode 4 has no voices yet, so its captions could not be checked.

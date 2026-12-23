# Sound, captions, checks and the finished film

This folder makes the sound and captions of an episode, joins everything into the film, and checks it.
Everything comes from one settings file for each episode. The effects, the mixer and the text drawing are used from
`sound_and_captions/scripts/lib`, so there is only one version of them.

## Try it first

`PY` is your Python with `numpy` and `Pillow`. Start all commands in the folder `pipeline`.

    PY -X utf8 sound_and_checks/demo.py

It takes about a minute and needs no graphics card. It makes a small film (episode 99) with humming tones as voices.
Two people talk at the same time in it. `example_two_speakers.jpg` shows how that looks.
The report at the end says FAIL and NOT CHECKED, because the demo has no finished pictures and no real voices. That is correct.

## A new episode, with the exact commands

Episode 5 is the example. WORK is your work folder (see `pipeline/README.md`).

1. **Settings file.** Copy `new_episode/episode_template.json` to `WORK/episodes/ep05/episode.json` and fill it in.
   You can leave out `pictures`: the finished pictures are then taken from `WORK/episodes/ep05/finals/SHOT/graded`.
2. **Voices.** Give each line its recording. The program measures the word times and compares the words with the script:

       PY -X utf8 sound_and_checks/build_audio.py 5 --use 1_leo "FOLDER/line.wav"
       PY -X utf8 sound_and_checks/build_audio.py 5 --lines

3. **Sound.**

       PY -X utf8 sound_and_checks/build_audio.py 5

4. **Captions.** Lists every caption, names each fault, and draws them all in one picture:

       PY -X utf8 sound_and_checks/captions.py 5 --sheet captions.jpg

5. **Preview.** Needs all voices first. Works before the pictures are finished. Missing shots are shown as a card:

       PY -X utf8 sound_and_checks/make_film.py 5 --preview

6. **Final.** When all shots are rendered. All checks run before and after:

       PY -X utf8 sound_and_checks/make_film.py 5 --final

   A FAIL always stops it. NOT CHECKED stops it too. If you have looked or listened yourself, add `--accept-not-checked`.
   Result in `WORK/episodes/ep05/film`: `ep05.mp4`, a small `ep05_phone.mp4` and the subtitles `ep05.srt`.
7. **All checks again, at any time.** This is the one command for everything:

       PY -X utf8 sound_and_checks/check.py 5

   The report is `WORK/episodes/ep05/check_report.txt`.

## How to read the report

| Word | Meaning |
|---|---|
| PASS | measured and good |
| FAIL | measured and wrong. Repair it |
| NOT CHECKED | could not be measured. It never counts as good. The reason is written below it |

The whole episode is PASS only when every single line is PASS.
No program can judge a face, a hand in a table, a joke or a natural voice. Watch the film once with sound and once without.

## What the checks do

| Part | FAIL when |
|---|---|
| Story | film too long, the question opens after 3 seconds, or the answer comes before 40% of the film |
| Voices | a voice is missing, less than 85% of the heard text is the script, or the recording was changed later |
| Captions | see the rules below |
| Sound | an effect is missing, the mix is old, too loud or too quiet by more than 1, crackles, has the wrong length, or the mixer had a warning |
| Pictures | a shot is not final, does not reach the quality floor, or does not have the released colour grade |
| Film | wrong size, frames missing, black pictures, wrong loudness, or something changed after the film was made |

**Spoken words.** The listener (Whisper, free) writes down what it hears without knowing the script. If nobody listened to a recording,
or it is Mandarin, the report says NOT CHECKED. The older Episode 2 recordings have no such text, so they are NOT CHECKED.

### Caption rules

- Every spoken word is shown when it is said.
- Every caption stays at least 0.7 seconds.
- Two people at once: both are shown in two rows, a little smaller, each in his own colour. Nobody is red then.
  If both normally have the same colour, like Mom and Grandpa, the second one gets another colour. Three at once is a FAIL.
- Captions and boxes stay clear of the app's buttons and of each other. The button areas are careful guesses.
- A punchline is never shown early. The program must know the punchline. Mark it, otherwise this rule is NOT CHECKED:

      {"id": "4_mom", "character": "mom", "text": "Who eats a dumpling at midnight?", "punch": "midnight", "at": "s3+0.4"}

  `punch` makes the word start its own caption. For words that nobody may see before a certain moment, use
  `"open_loop": {"hidden": ["Crab Rangoon"], "hidden_until": "s8a", ...}`. This also watches the boxes.

If a caption is too short, let the yelled part be two or three words long, or start the next line later.

### The quality floor

Every finished picture is measured against the pictures in `blender-kit/quality_benchmark`. If one of those is missing, broken or plain grey,
the check is a FAIL. Tell the program what kind of shot it is, or a night shot will be called too dark:

    {"id": "s3", "frames": 99, "mood": "night"}

| Mood | Use |
|---|---|
| `evening` | the restaurant; used when you write nothing |
| `night` | outside at night |
| `screen` | a laptop page fills the picture, or a bright window by day |

The numbers are explained in `CALIBRATION.md`. The floor finds pictures that are grey, dark, pale, soft, noisy, black or burnt.
It does not know if the picture is beautiful, or if a face is right.

One folder or picture alone: `PY -X utf8 sound_and_checks/quality_floor.py FOLDER --mood night`

## Settings of this computer

Write them into `paths.local.json` in the `pipeline` folder. It is never committed.

| Name | What for |
|---|---|
| `words_python` | the Python that has Whisper, for the word times. See `../../setup_and_render/SETUP.md`, step 10 |
| `voice_studio` | the folder of VoiceStudio, only for `--make-voices` and `--reroll` |

Own effects go into `WORK/assets/sfx_own` as `NAME.wav`. This folder is made by itself.
Voices are kept in `WORK/assets/voice_cache` and `WORK/assets/takes_used`. Keep a copy of them; they are not in the repository.
How to write times, sounds, music and boxes: `sound_and_captions/README.md`. That format has not changed.

## What is tested

    PY -X utf8 tests/sound_and_checks/run_all.py

21 tests, about 90 seconds, with tones and slices of benchmark pictures. Two of them run the old program and prove its faults:
captions that vanish, and a grey picture that passes when the benchmark pictures are missing.

Also tried by hand on 23 December 2026, on copies:

- The caption settings of Episodes 2 and 3 with their real voices: no caption fault.
- The words of Episode 3: 98 to 100% the same in all 7 lines.
- `--use` with a real recording and Whisper: the same word times as in the approved Episode 3.
- The colour grade of three Episode 3 shots: repeated without any difference. A raw picture in its place was found.

**Still needs a first real run**

1. A complete new episode from the settings file to the final film.
2. "Shot is final" together with real shots of the new render service. The tests only have the case "not released".
3. `--make-voices` and `--reroll`. They need the graphics card and were not started.

## Good to know

- Word times are shown to the listener with the words of the script. So they are always "right"; only the heard text can show a wrong word.
- The yell colour changes back to the speaker's colour while somebody else talks. Otherwise two yelling people would both be red.
- Captions may break in other places than in the finished Episodes 2 and 3, because the strict rules are now used for every line.
- Make finals on Windows. A Mac uses other letters, and lines can break differently.

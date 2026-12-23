# Episode 3: putting the real lip timing into clips 4, 6 and 9

The word times now in use are estimates. Leo's lines (4, 6) and Mom's line (9) are not recorded yet.

Work in `look4/E3` (Git Bash). `P=/c/Users/justi/.cache/brick-sitcom/venv/Scripts/python.exe`

| Clip | Name in cues.json | Speaker | Length | Final goes to |
|---|---|---|---|---|
| 4 | `4_r2` | TEEN (Leo) | 7.5 s, 180 frames | `final_motion/4/4.mp4` |
| 6 | `6_r3` (or `6_r2`, the smaller kick) | TEEN (Leo) | 6.0 s, 144 frames | `final_motion/6/6.mp4` |
| 9 | `9_r2` | MOM | 6.0 s, 144 frames | `final_motion/9/9.mp4` |

Do not use the old entries `4`, `6` and `9`.

## 1. Where the times go

File: `cues.json`. Fields, for example for clip 4:

- `clips["4_r2"].lines[0].words` = `[["Wait", start, end], ["a", start, end], ...]`
- `clips["4_r2"].lines[0].t0` and `.t1` = start of the first word, end of the last word
- `clips["4_r2"].beats` = times of the actions (table below)
- `clips["4_r2"].length` = clip length in seconds

All times are **seconds from the start of the clip**, not of the episode or the recording. If the sound starts 0.2 s into the clip, add 0.2 to every measured time.
Keep every word of the script, in order: gestures are tied to words.

The easy way: save the list as a file, for example `work/words_4.json`, then

    $P motion/set_words.py 4_r2 work/words_4.json          # checks only
    $P motion/set_words.py 4_r2 work/words_4.json write    # writes; old file kept as cues_before_4_r2.json

It stops if words differ from the script, times overlap, or the line does not fit into the clip.

## 2. What moves by itself, and what to set by hand

Mouth and these gestures follow the words:

- **4**: Crispy, guarded, outside, Soft, cheesy, Waiting, dipped, Yale
- **6**: They're, statue, me, Time, bed
- **9**: And, who, tea, Go, dishes

These do not. Set them in `beats`:

| Clip | Beat | Now | Belongs to |
|---|---|---|---|
| 4 | `boom` (first lightning) | 1.0 | "I am" |
| 4 | `point` (fingers shoot out) | 1.6 | "Rangoon" |
| 4 | `thunder` (second lightning) | 5.5 | "dipped" |
| 6 | `shut`, `lean` | 0.15, 0.6 | the slam and leaning back, no word |
| 6 | `guns` (thrust; the kick follows about 0.2 s later) | 1.6 | "Haven" |
| 9 | `freeze` | 0.3 | Leo's smile drops as Mom starts |
| 9 | `shutdown` | 4.5 | just after "dishes" |

If `length` changes, the episode timing changes too: tell whoever does the edit.

## 3. Test (432x768, about 2 to 3 minutes each)

    bash motion/one.sh 4_r2
    bash motion/one.sh 6_r3
    bash motion/one.sh 9_r2

Result: `motion/work/<name>.mp4`, frames in `motion/work/<name>/motion/`. This overwrites the earlier test of that name.
Read `motion/work/<name>.txt`: the CUTS lines must show `{}` and `elbow flips: []`. `hands over table` and `lowest over table` must not be below 0.
The test video has no sound. Lay the recording over it to judge the lips.

## 4. Final (1080x1920, 48 samples, graded), only after the test is passed

    $P -X utf8 motion/final.py PC 4_r2
    $P -X utf8 motion/final.py PC 6_r3
    $P -X utf8 motion/final.py PC 9_r2

`Mac` instead of `PC` renders on the Mac, more slowly. The last line starts with FINAL and lists the file checks.
Before rendering a clip again after a new build, rename its folder `motion/work/<name>/final` and delete `motion/work/<name>/final_code.txt`; otherwise it stops with "frames of another build".

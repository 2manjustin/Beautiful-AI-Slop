# Finish kit: sound, texts, camera moves and checks for Episode 11 and later

One shared kit for the user's guide of 2026-12-27. It replaces the copies of these programs in the episode folders. Episodes 9 and 10 stay as they are.
All numbers (zones, colours, loudness, word lists) are in `scripts/lib/rules.py`. Change them there, nowhere else.

## Use
1. `python3 studio/finish/install.py WORK_FOLDER` (the folder with `scripts/`, `config/`, `assets/`). Tables, own sounds, voices and pictures stay. A program that is replaced is kept in `scripts/before_finish/`. Run it from a full copy of the repository: it also takes files from `studio/pipeline/lib` and the series sounds, which it adds to `assets/sfx_own` when they are not there yet.
2. `python3 scripts/mk_epNN.py` makes the settings file. New optional names in the table are listed at the top of `mkkit.py`.
3. `python3 scripts/render_episode.py epNN --preview` (add `--drafts FOLDER` to hold single pictures `ID.png` for shots without film). About a minute for sound and pictures.
4. Show the user `build/epNN/opening_muted.mp4` and `continuity.jpg`. Then `python3 scripts/qa_check.py epNN --approve "his words"`.
5. `python3 scripts/render_episode.py epNN --final`. It stops when a check fails, a picture is missing or the yes is missing.

## What changes in an episode table
| Name | Meaning |
|---|---|
| `TWIST = "i1"` | Shot of the last disaster. Music is off from 0.2 s before it to the end |
| `WHO = dict(e1="mom", g="dev leo")` | Who is seen. The check stops the final when someone speaks and neither they nor a `listener` is seen. Voice over and phone audio are exempt |
| `ROOMS = dict(f="school", e1="kitchen")` | Background of the place under the whole film: guests, wok, school hallway or street, natural sounds from `rooms/` (never people, dishes or cars made by code). It gets louder where the music is off, so set it for every shot. Places (booth4, kitchen, counter, school, street, none). School pictures are also graded cool blue-gray |
| `EGG = dict(shot="f2", what="..", seconds=1.0)` | The hidden joke |
| `CAMERA = False` or `STILL = ["d1"]` | No added push, zoom or shake. **Needed for shots that already use the scene tool kinetics (branch of Episodes 15, 17 and 18)**, or the moves are doubled |
| `SILENT = ["h2"]` | Silence is the punchline here |
| `BED = dict(bpm=128, key=33, gain=0)` or `False` | The driving beat. Sounds with bus "music" take its place while they play |

The new pronunciations change the names of stored voices that contain a listed word. Run `voices.py` once more with the same takes; nothing is recorded again.

Older tables work unchanged: drawn headlines, HUD positions, the black shot "end", caption sizes and old mute windows are ignored or translated.
Final pictures need no text baked in. Do not re-film for captions, counters, the headline, or the school colour.

## What the check blocks and what it cannot see
Blocked: a line that stands in an empty room (no background a phone can play), tags, follow screens, end cards, rewinds, texts outside their zones or over each other, dead air over 0.8 s without music, loudness off by more than 1, a tail over 0.08 s, music in the mute windows, the wrong person in the picture, the disaster seen too early, black pictures, missing pictures, no yes from the user.
Only a warning: length, word count, talking speed, shots over 2.5 s, a missing Easter egg, a relief over 1.5 s.
It cannot judge a joke, a voice, a face or an outfit. `studio/finish/tests/test_finish.py` tests the blocking rules.

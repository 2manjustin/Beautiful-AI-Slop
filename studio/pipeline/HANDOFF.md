# One record from script to film

`config.json` of the episode is the one record. Each stage fills its own fields and reads the rest. Nothing is typed twice.
`handoff.py EP` turns it into `handoff.json` for helpers: every shot with its lines, the words' times inside the shot, expressions, and the boxes to keep clear. Never edit `handoff.json`; it is made again.

| Stage | Reads | Writes into `config.json` | Other output |
|---|---|---|---|
| Script | `script.md` | `open_loop`, `props`, `vo_lines`: `id`, `character`, `text`, `say`, `delivery` | |
| Shot plan | the lines | `shots`: `id`, `frames`, `beats`, `visual`, `speaker`, `expressions`, `lines`, `camera`, `props` | |
| Voices | `vo_lines` | `take`, `import_from` (by `--use`) | takes and `approved.json` in `voices/takes/<ep>/` |
| Timing | measured voices | `frames`, `at`, `sfx`, `music`, silences, `hud_states` | `audio/timing.json` |
| Pictures | `handoff.json` | `pictures`, `approval`, `scores`, `hold` | `0001.png` ... and `check.json` |
| Assemble | all of it | nothing | film, subtitles, `qa.json` |

Blank file with every required field explained: `studio/pipeline/templates/episode_config.json`. `check_config.py` knows all names below and points out typing mistakes.

## Times
`12.5` film second · `s3` start of a shot · `s3.end` · `s3.slam` a beat · `2_anna.start` / `.end` a line · `2_anna:word` / `2_anna:word.end` one spoken word. Each may be followed by `+0.1` or `-0.2`.
Times that hang on a line exist only after its voice is measured. Before that use only shots and beats; anything hanging on a line stops the build, also with `--preview --no-audio`.

## Optional fields of a voice line
| Field | Meaning | Used by |
|---|---|---|
| `say` | spoken words when they differ from the caption, **same number of words** | voice, timing |
| `yell`, `yell_from`, `scream` | red captions: whole line, from a word, or word ranges `[[7, 11]]` counted from 0 | captions, mix |
| `gain`, `file_gain`, `talk`, `loud`, `duck` | dB changes; `file_gain` = one fixed gain for a locked take | mix |
| `echo` | echo on the line | mix |
| `slot`, `speech_seconds` | planned place and length. After measuring, `handoff.json` shows the real length | people |
| `on_camera` | true = the mouth is seen, so lips must match | pictures |
| `level_note`, `bleep_words`, `delivery`, `notes` | text for people | people |
| `approval` | see below | check, final |
| `avoid_takes` | `[{"take": "x_t2.wav", "why": "slurred"}]` | check |
| `caption` | only allowed when equal to `text`; `text` **is** the English caption | check |

A bleep needs three things: `f—[BLEEP]—ing` in `text`, the real word in `say`, and the sound `bleep_1khz` in `sfx` on that word.

## Optional fields of a shot
| Field | Meaning |
|---|---|
| `speaker`, `lines` | who talks, and which lines |
| `expressions` | `{"anna": "smug"}`. Also copied to `timing.json`: expressions were once lost there and a face stayed neutral (EXP-03-K-034) |
| `camera`, `props`, `notes`, `scores` | for builder and reviewer |
| `hold` | `"reason"`: keeps the shot out of a final |
| `cuts_inside` | true = the shot contains its own cuts, so the 2.5 s rule does not apply |
| `approval` | `{"status": "pending / approved / rejected", "by": "", "user_words": "", "date": ""}`. Use the user's exact words. `rejected` stops a final. `pending` does not |

## Pictures
`pictures.final` = folder with exactly `frames` files `0001.png` ..., 1080x1920, graded, without captions. More files are cut off. `check.json` in the folder above says `{"ok": true}` after review; `false` keeps the shot out. No file is accepted, with a warning.
`pictures.tests` = folders with test renders, `*` and `**` allowed, any size with the same shape. A preview takes the newest complete one, else a grey card.
Relative folders are looked for in: the episode folder, the series folder, `media_root/<series>/<ep>`, `media_root/<series>`.

## Where a line's sound file is found
1. The voice cache. 2. `import_from`. 3. In `projects/<series>/voices/takes/<ep>/`: the same file name, then the name in `take`, then the file that `approved.json` names under `lines` > line id > `file`.
So `approved.json` is the take map: an old settings file without `import_from` needs no change.

## Word times without Whisper
Put a file with the same name beside the take, `1_anna_t3.json` beside `1_anna_t3.wav`:

```json
{"words": [["Not", 0.10, 0.34], ["my", 0.39, 0.63], ["letter", 0.68, 0.92]]}
```
- One entry per caption word, in seconds of that file: word, start, end. A bleeped word counts as one.
- Other words than the line's stop the build. `lead` and `end` (first and last sound) are optional.
- Needed when `say` has another number of words than `text`, because Whisper cannot match them.
- Changed the times later? Delete that line's two files in the voice cache, then build again.
- Measure real times, by ear and waveform. Never guess: captions, silences and lips hang on them.

Where the fields come from: EXP-01-W-006, EXP-04-W-010. The record itself is new; no real episode has gone through all stages with it yet.

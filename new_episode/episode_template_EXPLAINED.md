# The settings file, explained

`episode_template.json` is a complete, working example: 11 shots, 960 frames, 40.0 seconds, 4 spoken lines.
Copy it, then change it. Every `REPLACE` and every `EPISODE_FOLDER` must be gone at the end.
`EPISODE_FOLDER` = full path of your work folder, with `/`, no `/` at the end. Example: `D:/video_work/ep05`.

## How to write a time

| You write | Meaning |
|---|---|
| `12.5` | second 12.5 of the film |
| `s3`, `s3.end` | start and end of shot s3 |
| `s7.stop` | the moment "stop" in shot s7 (listed in its `beats`) |
| `2_leo.start`, `2_leo.end` | start and end of a spoken line |
| `3_mom:dishes`, `3_mom:dishes.end` | when Mom says that word, and when the word ends |
| `s7.stop+0.1`, `s7.stop-0.2` | a little later, a little earlier |

Times that point to a spoken line only work when its voice exists. Before that, even the preview stops. Use shot times first.

## The parts

| Part | What to write |
|---|---|
| `episode`, `title` | your number and title |
| `fps`, `size` | leave at 24 and 1080 x 1920 |
| `max_seconds` | the check fails when the film is longer. Episodes so far: 35 to 45 seconds |
| `loudness` | leave it |
| `open_loop` | `question`: what the viewer wants to know. `opens`: before second 3. `second_loop`: a new question, between second 15 and 25. `answered`: in the last third |
| `props` | a thing seen in the first 6 seconds that comes back in the last third |
| `shots` | in film order, see below |
| `vo_lines` | spoken lines, see below |
| `sfx` | sounds. Names are in `templates/sfx.json` |
| `music` | `lofi`, `piano`, `violin`, `organ` or `boss`, with `from` and `until` |
| `music_mute_windows` | short silence of the music before a big moment |
| `hud_states` | the game boxes at the top right. `bar` is 0 to 1 |
| `graphics` | own pictures on top: `{"file": "x.png", "from": "s10.answer", "to": "s10.end", "xy": [0.5, 0.7], "w": 0.5}` |
| `captions` | `strict: true` = the stricter caption rules. `overrides` moves one line: `{"line": "3_mom", "y": 0.7}` |

### One shot

- `id`: short name. Folder names, sounds and boxes use it.
- `frames`: 24 = one second. It must be the same number as `FRAMES` in your motion file.
- `visual`: what one sees. For you; no program draws it.
- `beats`: moments in seconds after the start of the **shot**.
- `pictures.final`: folder with the finished frames `0001.png`, `0002.png` ...
- `pictures.tests`: where to look for small test frames. `**` means any folder in between.
- `hold` (optional): `"hold": "reason"` keeps a shot out of the final.

Shot 3 (`s3`, 60 frames) belongs to `motion_template.py`.

### One line

- `character`: must be a folder in the voices (`leo`, `mom`, `grandpa`).
- `text`: what the caption shows, always English.
- `say` (optional): what is really spoken, if it is different. Same number of words.
- `yell: true`: red caption. `yell_from: "word"`: red from that word on.
- `echo: true`: echo.
- `take`: leave at 1. The program changes it when you choose another take.

## Things to know

- First 10 seconds: no shot longer than 2.5 seconds (60 frames), and two cuts before second 3. The check only warns about this.
- If the check says "music silent before" and FAIL, look where that music starts. Measured here: when it started at a time like 19.8333 the music was about two samples too early and the check failed. Moving the start to a frame number that can be divided by 3 (19.875) repaired it.

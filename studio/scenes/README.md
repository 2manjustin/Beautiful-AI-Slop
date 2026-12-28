# Building scenes and repairing shots faster

Nothing here lowers quality: the final pictures are still filmed and graded as before. These tools save the time that went into looking for mistakes and drawing the same picture again.

| File | What it does |
|---|---|
| `look.py` | Checks every shot, draws test pictures side by side, and puts the mistakes under them in `look/sheet.jpg` |
| `arms.py EPISODE_FOLDER [SHOT ...]` | Finds arms that flip: names every arm that turns more than 32 degrees between two pictures (`look.py` does not see it; found Mom's broken arm in Episode 17, December 27, 2026). Repair a walk by swinging the shoulder instead of `hand()` |
| `check.py` | The check itself: rays from the camera, no drawing needed |
| `fastkit.py` | Keeps finished hands, light guests and fused shapes on disk. Same shapes, same picture |
| `library/` | Rooms of Episodes 5 to 8, the cast, and the moves, props and effects of Episodes 10 to 13. An episode starts with `from moves import *` |

## How to work on an episode
Run these in the episode's scene folder (`shots.py`, `plan.py`, `scr/`) with the Python that has `bpy`.
1. New `shots.py`: put `studio/scenes/library` on the path, then `from moves import *`. **Search `library/moves.py` and the rooms before writing a helper or a prop.** Put good new ones there afterwards.
2. `look.py --draw 0`: only the check, all shots in under a minute (two for a street episode). Repair what it names **before** drawing anything.
3. `look.py`: check plus three pictures per shot. A picture is drawn again only if something in it changed, so just run it for the whole episode after every repair.
4. Look at `look/sheet.jpg` once and repair all shots in one go, not one at a time.
5. `studio/film/export_shot.py`, then film. After a repair, export and film **only that shot**: colours, lights and unchanged pictures are taken over (see `studio/film/README.md`).

In `shots.py` two optional lists help: `SHOW = {"d1": ["duck"]}` for props that the viewer must see (also a part of a figure, such as `TEEN_mittR`), and `FINE = {"c2": ["Leo blocked"]}` for a finding that is meant that way. The names are under `keys` in `look/report.json`.

## Trembling and other jumps
A picture is blended from two moments, a quarter picture before and after it. Movement that jumps with every picture must use the nearest picture, `round(t * 30)`, never `int(t * 30)`: otherwise the two moments land in different positions and the face is doubled (13 shots of Episode 12 had to be exported again, December 26, 2026). `library/moves.py: shake` does it right. `look.py` does not see this fault, so film a few test pictures of every trembling shot and zoom in on the face.
Things that fall need room: check the end position of each one, the check does not find props that pass through each other.

## What the check finds
Face cut off, covered, turned away, too small or never in the picture; something standing in front of the camera; camera inside an object; screens, signs and `SHOW` props that are hidden or cut off; empty picture behind the set (fine for sky); stretched sleeves; dark faces and dark pictures (only when pictures are drawn).

**It does not judge** acting, timing, glare on glasses, a hand that touches the wrong place, or whether the shot is funny. Someone still looks at the sheet, and the outside grade stays.

## Measured on December 26, 2026 (cloud computer, 4 cores)
| | Before | Now |
|---|---|---|
| Find mistakes in 20 shots (Episode 13 draft) | draw 60 pictures, then look | 45 s, names 12 shots; most of the hand-made fix list, not glare or the frozen brick behind the hair |
| Test pictures again after a repair, 8 shots | 64 s | 16 s when nothing changed, plus about 10 s per changed shot |
| Build a room with 15 guests | 37 s | 17 s from the second time |
| Export a repaired kitchen shot | 22 s | 10 s |

Proof that the picture stays the same: `studio/scenes/tests/test_scenes.py`; a crowded Episode 13 shot drawn with and without `fastkit` (largest difference 1 step of 255, the same as drawing it twice); 7 shots of Episodes 11 and 13 built from the library and from their own old files (identical).

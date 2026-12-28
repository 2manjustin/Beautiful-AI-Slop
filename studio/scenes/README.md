# Building scenes and repairing shots faster

Nothing here lowers quality: the final pictures are still filmed and graded as before. These tools save the time that went into looking for mistakes and drawing the same picture again.

| File | What it does |
|---|---|
| `look.py` | Checks every shot, draws test pictures side by side, and puts the mistakes under them in `look/sheet.jpg` |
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

## Acting: figures that do not look stiff
First version, December 27, 2026. The user has not judged it yet.

- **Switch it on for an episode:** `LIFE = True` in its `plan.py`. Then `library/acting.py` works on every pose given with `s.pose` (also through `act` or `play`): movement flows through a pose, a fast move gets a small wind-up and settles after it, holds breathe, heads nod on spoken words, a change of mood gives a start, eyes blink. Without the switch nothing changes. One shot without it: `s.still = True`.
- **Give fewer and stronger poses.** Two to four clear poses in a shot, reached in .12 to .18 s and then held at least .25 s. The settle only shows after a fast move with a hold behind it. Hand-made wobbles every tenth of a second are no longer needed.
- **Whole-body poses:** `from gestures import play` and `play(s, f, [(0, "recoil"), (.20, "slam"), (.84, "throw"), (1.18, "hair")])`. Names: table, lean, slam, slump, recoil, throw, shrug, fists, chest, point, stand, attention, salute, grip, hair, hide. Options: turn, tilt, nod, look, dx, dy, amount, `R=` or `L=` for another gesture of one hand.
- **Limits:** hands held on a moving thing drift a little with the breathing (use a hook for the thing, or `s.still`). A hand in front of an eye hides it: look at the drafts. A wide gesture needs a wider camera. Arms high beside the head stretch the sleeve; the check reports it. Filming with it is not yet tested.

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

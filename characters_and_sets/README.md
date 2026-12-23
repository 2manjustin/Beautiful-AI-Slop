# Characters and sets: the manual

This folder explains the code that builds the people, rooms and props, so that you can make new ones in the same look.
The code itself is in `blender-kit/E4`. Nothing there needs to be changed.

| Read | For |
|---|---|
| [CHARACTERS.md](CHARACTERS.md) | Who is who, and what must never change about them |
| [API.md](API.md) | The functions you need, with tested examples |
| [HOW_TO_ADD.md](HOW_TO_ADD.md) | New person, clothes, face, hair, prop or place |

## Start here

You need Python with the packages `bpy` (Blender as a package), `numpy` and `Pillow`, on Windows (see fonts below).
Lip sync from text also needs `kokoro_onnx`; reading a sound file needs `ffmpeg`. Nothing here needs the graphics card.

```
cd characters_and_sets
python example_load_cast.py          builds the family and checks it
python example_new_character.py      invents a person, changes Leo's clothes, puts a cup in a hand
python example_new_character.py my.blend      the same, and saves a scene you can open in Blender
```

Each prints `CHECK OK` after 10 to 15 seconds. Nothing is rendered.

`load_kit.py` finds the kit from its own place, so the repository can lie anywhere.
It puts new pictures in the folder `_work` beside this page (ignored by git). To use another folder, set `BRICK_WORK`.
Without this loader the kit writes new pictures into its own folders.

## Which file does what

Paths are inside `blender-kit/E4`. `kit` = `shots/kit`, `scripts` = `shots/kit/skill/scripts`.

| File | Job |
|---|---|
| `scripts/brick_engine.py` | Basics: empty scene, colours, simple shapes. Its own figure is the oldest look |
| `scripts/figure_sculpt.py` | Materials, blocks and the bending arm. (Its complete people, "design A", are not used) |
| `scripts/figure_b.py` | Rounded shapes, cloth pictures, body sizes (`SPEC`), hand and arm control, printed faces |
| `scripts/figure_e.py` | **The approved five**, built on figure_b: hands, sleeves, knees, sitting |
| `scripts/cast_kit.py` | **New people**, other clothes, robot, background guests, moods |
| `scripts/cast_faces.py`, `facepaint.py`, `texb.py` | Paint the faces |
| `scripts/cast_outfits.py` | Paints the clothes |
| `scripts/cast_hair.py`, `newhair.py`, `hair_black/`, `hair_grey/` | Hair and hats |
| `scripts/room.py`, `props_a.py` | Parts of rooms, teapot, cups, steam |
| `kit/kit_env.py` | Empty test scene |
| `kit/set_kit.py`, `set_tex.py` | **The restaurant** and its signs |
| `kit/places_kit.py`, `places_tex.py` | **The laundry room**, and pieces for new rooms |
| `kit/props_kit.py`, `props_day.py`, `props_desk.py` | **54 props**. Import only `props_kit`; it brings the others |
| `kit/act_kit.py` | **Poses and grips** for stills |
| `scripts/move_kit.py` | **Motion**: walk, look, talk, gestures |
| `kit/cam_kit.py` | **Camera** and the light that goes with it |
| `scripts/lipsync.py`, `speech.py`, `phonevoice.py` | Mouth shapes from a voice |
| `cast/cast_ep4.py` | Episode 4: more people, baby, high chair, their faces |
| `places/places_ep4.py` | Episode 4: second booth, front door, street, police car, sky, space |
| `kit/studio*.py`, `finish_kit.py`, `sound_kit.py`, `grade_a.py` | From script to finished video. Not part of this manual |

### Kept on purpose, looks like a leftover
`figure_e_approved.py`, `cast_faces_approved.py`, `facepaint_approved.py`, `texb_approved.py` and `cast_lock.json`:
the studio uses them so that approved customers keep the exact hands, ink and clothes they were approved with. Do not delete them.

### Leftovers from earlier looks
Found by following the imports: nothing in today's kit uses these. Do not start new work from them.

- Older people: `figure_ref.py` (design C), `cast.py`, `dna.py`, `character_forge.py`, `character_sheet.py`, `hair_a.py`, `likeness_fixes.py`, `ref_prep.py`. `figure_hq.py` is old too, but `brick_engine.py` still takes one small shape from it. `ref_specs.py` is still imported by a file in use, so keep it.
- Older films: `director.py`, `dual.py`, `assemble.py`, `voices.py`, `set_ep1.py` to `set_ep5.py`, `set_ep4hq.py`, `set_ep5hq.py`, `teafx.py`.
- Test and contact-sheet scripts of one episode: everything in `cast/` except `cast_ep4.py`, everything in `places/` except `places_ep4.py`.

## What fails, and what is missing from the repository

Tested on the CPU on 2026-12-23: the five family members, all presets, all 54 props, both rooms, all 35 poses, every hair, hat and outfit option, most Episode 4 functions, motion, camera and light. These are the problems found.

### Fails when you call it
| Where | What happens | Way round |
|---|---|---|
| `move_kit.bake` (`Actor.sethand`) | Can stop with a "Vector and complex" error when a hand move ends almost exactly on a frame. Tested, cause found: rounding | Use times like .503, see API.md |
| `act_kit` pose `hand_over` with the prop `bag` | Stops with "cannot unpack NoneType": the bag is wide, so two hands are wanted, but its places to hold are all in one spot | Use `takeout_bag`, `cup` or `paper` |
| Pose `hand_over` with `paper`, `letter`, `takeout_bag` | Runs, but the giver's hand stayed .34 to .56 short in the test | Check with `A.check`, bring people closer |
| `props_kit.lay(prop)` | Two functions have the same name; the second one wins, so `at` is required | `K.lay(prop, at, turn)`; for a sheet set `rotation_euler.x = -90 degrees` |
| `props_day`, `props_desk` | Cannot be loaded first: they and `props_kit` load each other | Always `import props_kit` first |
| `kit_env.save(name)` | Needs a folder `blend` next to it, and none is there (read, not run) | Save with Blender's own command, as in the example |
| `from kit_env import *` | Replaces your own variable `H` by the kit's folder | Use `load_kit` |
| `import sync_kit` | Starts copying files at once, from work folders that are not in the repository. Old tool | Do not import it |

### Needs files that are not here (read in the code)
| Where | Missing |
|---|---|
| `texb.py`: `pennant()`, `wood()`, `menus()` | Frames of the original clips (`target/`, or `BRICK_TARGET`). The finished pictures are here, so you only miss the remake |
| `studio_stub.py` | `shots.py` |
| `studio_build.py`, for clips with `"clip"` | `ep1_clips.py` is not beside it. A copy is in `blender-kit/scripts/shot_examples/episode2_modules`; not tested together |
| Studio on several computers | Modules `farm` and `portable`, scripts `cpu.sh` and `gpu.sh` are not beside it. Copies are in `setup_and_render` (`studio_farm`, `queue`); not tested together |
| `finish_kit.py` | Quality pictures at a fixed path on one computer. Set `BRICK_FLOOR` to `blender-kit/quality_benchmark` |
| `cast.py`, `dna.py`, `character_forge.py`, `figure_ref.py` | The folder `characters/` with its descriptions and pictures (old look) |
| `voices.py`, `lipsync.phonemes` | The package `kokoro_onnx`; `voices.py` also needs its voice model |
| `cast/` and `places/` test scripts | Folders `kit`, `E2`, `blend`, `out`, `work`, `approved_stills` of the old work place |
| New texts on signs, props and some clothes | Windows fonts in `C:/Windows/Fonts` (Arial, Georgia, Rockwell, Segoe Print, Cambria and others). On a Mac these functions fail |

## Good habits

- One light on people: `SK.light` or `C.light`, never both, no extra lamps.
- The quality floor is `blender-kit/quality_benchmark`. Every new picture must be at least that good.
- Show samples before a long render.

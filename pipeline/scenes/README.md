# Building a shot from a short text file

You write what happens. The program puts people, room, light, camera and movements into a Blender file and checks it.
It never renders.

**Important: nobody has seen these movements yet.** They were only checked by measuring (production was paused).
Before you use one for an episode, render a few sample pictures and look at them.

## In five steps

1. Copy an example from `examples/` and change it. There is one for every place.
2. Build it: `python -X utf8 pipeline/scenes/build_scene.py my_shot.json my_folder` (10 to 45 seconds).
3. Read the answer. `PASS` or `FAIL` stands before every check. `MISTAKE IN THE SHOT FILE` says what is wrong and where.
4. Put the approved light and surfaces on it: `python -X utf8 new_episode/look_template.py my_folder/my_shot.blend my_folder/look`
5. Look at sample pictures before the whole shot is rendered.

Keep the folder `my_shot_faces` beside `my_shot.blend`. It holds the pictures of the faces.
You need the Python with `bpy` that the kit uses. Folders are set in `pipeline/paths.json`.

## The text file

| Part | What it says |
|---|---|
| `shot`, `seconds` | name and length (.5 to 20 seconds). `fps` is 24 and `size` is 1080 x 1920 if you leave them out |
| `place` | `room` and `mood`, see "The places" |
| `people` | `who` (`leo`, `mom`, `grandpa`, `nainai`, `mei` or a name of the Episode 4 cast), `at` (a place like `booth4_leo`, or `[x, y]`) |
| | also `turn` (degrees), `shift` `[x, y]`, `pose`, `pose_values`, `mood`, `life` (0 to 1.5, how much he breathes), `side` (his main hand) |
| `props` | `what`, `name`, `at` `[x, y]`, `turn`, `values`. It lies on the table; `"on_table": false` puts it on the floor |
| `camera` | `kind` and its values, see the list below |
| `light` | `recipe` (`booth_four`, `booth_two`, `door`, `walk`, `room`, `room_rig`; leave it out for the normal light of the place), `strength` (.9 is normal), `on` (whose face) |
| `moves` | `who`, `move`, `at` (seconds) and its values, see the list below |
| `lines` | who speaks when, see the next part |
| `code` | your own Python file for a special moment, see the end |

A wrong place name gives you the list of all places. Poses: `arms_on_table`, `sit`, `stand`, `arms_crossed`, `hands_on_hips`,
`think`, `lean`.

## The places

| `room` | What it is | `mood` | Useful names for `at` | Example |
|---|---|---|---|---|
| `restaurant` | the whole restaurant, Booth Four in front | all five | `booth4_leo`, `booth4_side`, `counter_staff`, `door_in` | `leo_alone`, `leo_and_mom` |
| `booth_two` | Booth Two of Episode 4, under the east window | not `closed` | `ep4_parent_a`, `ep4_parent_b`, `ep4_leo_scoop` | `booth_two` |
| `street` | front of the restaurant and pavement at night (Episode 4) | only `evening` | `ep4_out_door`, `ep4_punt`, `ep4_out_right` | `street` |
| `kitchen` | back kitchen with the dish sink (Episodes 2 and 3) | `evening`, `day`, `night` | `sink`, or `[x, y]` near `[-40, 1.4]` | `kitchen` |
| `laundry` | laundry room of the kit. We found no finished shot that uses it | `evening`, `day`, `night` | `centre`, `dryer_1`, `bench_2`, `table` | `laundry` |

Moods: `evening`, `day`, `rush`, `closed`, `night`. Props lie on the table of the place; in the kitchen on the sink's edge, on the street on the ground.
`arms_on_table` works in Booth Four and Booth Two only.

Good to know:

- Kitchen: the steel edge is right in front of his hands. Pointing, shrugging or lifting the arms goes through it. Use head movements there.
- Chairs of the free table (`table3_w` ...): the body goes into the posts of the chair back, and the hands go into the laid table.
  At the counter stools and the window tables the hands go into the counter or the dishes. The check says so. We did not repair the kit.
- Two people side by side need room before they shrug or beat time: 3.4 units between them passed, 3.05 did not (Leo and Mom).

Not connected:

- `clock` and `doorway` of `room2.py`. The room behind the kitchen door was built again for Episode 4 (`back_kitchen`), but only in shot files
  that nobody has reviewed.
- The closed U booth (`layout="hero"`, the older look of the first films) and the older kitchen and rooms inside `skill/scripts`.
- `sky` and `space` of Episode 4: separate pictures for the flying baby, without a floor or places for people.
- The full room with clapping guests, the walk to the door, the police light: finished stage plays, not places. Use your own `code` for them.

## Talking

The mouth can be given in three ways. The first is the best.

- `"mouth": [[0.0, "OO"], [0.14, "EH"], [0.72, null]]`: mouth shapes with times, as in `new_episode/lips_example.json`.
- `"words": [["I", 0.0, 0.12], ["did", 0.12, 0.28]]`: every word with start and end. The shapes come from the spelling.
- `"text": "It was open."`: only for a first try. The times are guessed, and the program says so.

All times count from `at` of the line. `"stress": [0.32]` adds a small nod on a stressed word.
Mouth shapes: rest, MBP, FV, ST, EE, EH, AH, OH, OO, L.

## The checks

`python -X utf8 pipeline/scenes/check_scene.py shot.blend` also works alone, on any shot made with this kit.

| Check | Finds |
|---|---|
| `elbow_flip` | an elbow that swings round while the hand hardly moves |
| `jump` | a head, hand, elbow, prop or camera that jumps for one frame |
| `into_table` | hands, sleeves, head or chest inside a table |
| `into_person` | somebody inside somebody else |
| `into_wall` | body, hand or forearm inside a wall, column, partition or door |
| `into_seat` | the same for chairs, benches and booths. Sitting down in a soft cushion is allowed up to .26 |
| `into_thing` | the same for all other things. A hand may close round what it holds (up to .18) |
| `into_self` | a hand inside the own body |
| `face_in_frame` | a face that leaves the picture |
| `face_visible` | a face that is covered or turned away for more than 6 frames |

`LOOK cuff` is only a hint: Leo's hand comes through his white cuff. `build_scene.py my_shot.json my_folder --search-hands`
finds a clean resting pose (about 40 seconds a hand) and remembers it. Leo with `arms_on_table` is already stored, with `wide` .55 and without values, and so is `lean` without values.
The hands may still show a little while they move, so look at those frames.

The limits come from approved shots: hips .23 in a booth cushion, a hand .17 in a held book, a forearm .10 in a laptop.
"Held" means that the thing moves together with the hand, or is not longer than 1 unit.

The checks do not see everything. Not tested: legs (also in chairs), things under .3 units, a small thing that is completely inside a hand,
things hidden from the camera, two things in each other, and an almost straight arm has no elbow side. No check knows whether a movement
looks good.

A `FAIL` is not always a mistake. Of seven finished shots of Episodes 2 to 4 four pass and three fail:

- `episode4_h1`: the shaking baby and the hopping cups are meant to jump.
- `episode3_s5a`: a real fault. Grandpa's chest and hips are .11 to .12 inside the small table beside Booth Four (`table4`) on all 101 frames.
  His hands hide most of it. By geometry the camera can see about 50 of 1080 pixels of the line where chest and table edge meet.
  His chest is also .17 inside the rail and .10 inside the partition behind him, on all frames; the camera cannot see that.
- `episode3_s9`: a real fault. Mom's hair goes through a paper lantern on frames 4 to 6, up to .44 deep. A spot of about 25 pixels is open to
  the camera on frames 4 and 5.

These shots are finished and were not changed. If you want such a moment, look at it and decide.

## What is tested

Run from any folder: `pipeline/tests/scenes/`

- `test_shot_file.py`: mistakes in the text file are found and explained. Needs no Blender.
- `test_checks.py`: every check fails its own deliberately bad scene, and a good scene passes.
- `test_build.py`: all examples are built, opened again and checked; nothing is written into `blender-kit`. About three minutes;
  `test_build.py Build.test_kitchen` tests one place.

- `test_moves.py`: Leo's hands stay in his cuffs, walking and turning, standing up, and no standing up through a table.

All 19 moves were tried at normal, smallest and largest values with Leo and Mom, and passed every check. Grandpa, Grandma and Mei were
tried with `stand_up` only. Every camera was built at least once.

Known weak points: a figure turned more than about 100 degrees away from the camera fails `face_visible`. Leo's hand comes through his cuff by
.11 in `stand_up`, .06 to .08 on the way of `point`, and .03 to .04 in `arms_up` and `shrug`; look at those frames. Mom at `booth4_leo` hits
the table and the column: use `booth4_left` with `shift` [-.6, 0].

Still open: a first real render of every movement and camera, lips against a real voice, and the light in every place:
the normal light of kitchen and laundry room was never measured on skin with this builder.

## Adding a movement

1. Open `moves.py` and copy a short function, for example `tilt_head`.
2. Give it a name, say where the movement comes from, and what it does. Write "new numbers" if no finished shot used it.
3. Give every value as `(normal, smallest, largest, what it means)`.
4. Build a shot with the smallest and one with the largest values. If a check fails, make the limits tighter.
5. Run `python -X utf8 moves.py --markdown`, paste the result over the list below and run `test_shot_file.py`.

For one single special moment you do not need a new movement. Write `"code": "my_moment.py"` in the text file and in that file:

```python
def special(S):
    leo = S.people["leo"]
    S.K.M.move(leo.fig, "yaw", 1.0, 25, .4)      # at 1.0 s turn the head 25 degrees within .4 s
```

`S.K.M` is `move_kit.py`, `S.K.A` is `act_kit.py`, `S.props` holds the props. The code in that file runs, so use only your own.

## List of movements and cameras

Lengths are room units: Leo's whole arm is 1.44 long. "Hit", "start" and "hold" are seconds.

### Movements

**look_at**: eyes, then head go to a person, a prop, the camera or a point and stay there; moving targets are followed. Source: move_kit.look; proven in almost every shot of Episodes 1 to 3.

- `to`: name of a person or prop, "camera", "front", or a point [x, y, z] of the room (must be given)
- `seconds`: seconds the movement takes (normal 0.4; safe 0.12 to 1.5)
- `amount`: how much of the turn the head does; the eyes do the rest (normal 0.86; safe 0.3 to 1.0)

**head_turn**: turns the head to the side and back. Source: motion_template.py (yaw -20 in .45 s); channel move_kit.move.

- `yaw`: degrees, minus = to his right (left in the picture when he faces us) (normal -20; safe -40 to 40)
- `pitch`: degrees, plus = down (normal 0; safe -14 to 16)
- `seconds`: seconds the movement takes (normal 0.45; safe 0.25 to 1.5)
- `hold`: seconds until the head goes back (normal 1.0; safe 0 to 30)

**nod**: nods twice, the second time less. Source: move_kit.react "nod"; proven in Episodes 2 and 3 with .4 to 1.7.

- `amount`: 1 = 9 degrees (normal 0.6; safe 0.3 to 1.7)
- `seconds`: seconds the movement takes (normal 0.9; safe 0.42 to 1.6)

**shake_head**: says no with the head. Source: move_kit.react "shake"; in the engine since Episode 1, not found in a finished shot.

- `amount`: 1 = 12 degrees (normal 0.7; safe 0.3 to 1.2)
- `seconds`: seconds the movement takes (normal 1.15; safe 0.8 to 2.0)

**tilt_head**: leans the head to one side and back. Source: move_kit.move "roll"; proven in Episodes 2 and 3 with 3 to 7 degrees.

- `degrees`: plus or minus = the side (normal 5; safe -8 to 8)
- `seconds`: seconds the movement takes (normal 0.4; safe 0.25 to 1.2)
- `hold`: seconds until it goes back (normal 1.0; safe 0 to 30)

**lean_in**: leans towards the table and back; a minus value leans back. Source: move_kit.move "lean"; proven in Episode 2 (E2_v3/b7c/shots3.py) with 1 to 9 degrees.

- `degrees`: how far (normal 6; safe -5 to 10)
- `seconds`: seconds the movement takes (normal 0.45; safe 0.25 to 1.5)
- `hold`: seconds until the body goes back (normal 1.0; safe 0 to 30)

**flinch**: a small start: hops, leans back, blinks. Source: move_kit.react "flinch"; proven in Episode 2 (E2_v3/b7c/shots7.py) with .8.

- `amount`: strength (normal 0.8; safe 0.4 to 1.0)
- `seconds`: seconds the movement takes (normal 0.7; safe 0.6 to 1.2)

**sigh**: breathes in, then sinks and drops the head. Source: move_kit.react "sigh"; proven in Episode 2 (E2_v3/b7c/shots7.py) with 1.3.

- `amount`: strength (normal 1.0; safe 0.5 to 1.4)
- `seconds`: seconds the movement takes (normal 1.6; safe 1.0 to 2.5)

**idle**: breathing and tiny drift of the body. Runs from the first frame without being asked; use it to change the strength. Source: move_kit.idle; proven in every shot of Episodes 1 to 3 with .5 to 1.

- `life`: 0 = statue (normal 1.0; safe 0 to 1.5)

**blink**: one blink of 5 frames. Without any blink in the file, natural blinks are added. Source: move_kit.blink and its measured lid positions; proven in every shot.


**mood**: changes the face from this moment on (switches within one frame). Source: cast_ep4.show, the painted faces of Episode 4.

- `to`: deadpan, focused, serene, angry, worried, smile, twitch, snap, disbelief, satisfied, uhoh ... (must be given)

**table_slam**: lifts the hand and brings it down flat. `at` is the moment of the HIT, so sound and picture meet. Source: body: Episode 2 "three" (E2_v3/b7c/shots3.py: 9 degrees in .17 s, one hard nod); ease move_kit.slam; the hand itself: new numbers.

- needs: table
- `side`: which hand (free; safe R, L, both)
- `height`: room units over the table (normal 0.55; safe 0.25 to 0.8)
- `lift`: seconds for lifting (normal 0.4; safe 0.3 to 1.0)
- `lean`: degrees the body goes with it (normal 5; safe 0 to 7)

**point**: points at a person, a prop or a point, then the hand goes back. Source: act_kit.pose "point" (hand with one finger; proven as a still pose in Episodes 1 to 4) moved by move_kit.

- `to`: name of a person or prop, "camera", or a point [x, y, z] (must be given)
- `side`: which hand; free = the nearer one (free; safe R, L)
- `stretch`: how straight the arm is; .7 stays inside a close shot (normal 0.8; safe 0.7 to 0.95)
- `seconds`: seconds the movement takes (normal 0.45; safe 0.3 to 1.0)
- `hold`: seconds it points (normal 0.8; safe 0.2 to 30)

**arms_up**: throws both hands up beside the head, palms to the front. Source: cast_ep4.hands_up and n3/c3m.py (Episode 4, Leo's "how is that MY problem"); played by move_kit.

- `height`: arm lengths over the shoulder (normal 0.3; safe 0.1 to 0.52)
- `seconds`: seconds the movement takes (normal 0.3; safe 0.18 to 0.8)
- `hold`: seconds they stay up (normal 0.8; safe 0.1 to 30)
- `side`: both, or one hand (normal both; safe R, L, both)

**shrug**: both open hands out to the sides, shoulders and brows up, head to one side, then back. Source: move_kit.gesture "shrug" (table GEST); in the engine since Episode 1, not found in a finished shot.

- `seconds`: from start to end (normal 1.6; safe 1.1 to 5.0)

**beat**: one hand is lifted in front of the body and beats time while he speaks, then goes back. Source: move_kit.gesture "beat"; proven in Episode 1 (ep1_clips.py, clip5).

- `seconds`: from start to end (normal 1.6; safe 1.1 to 8.0)
- `side`: which hand (free; safe R, L)

**step_to**: walks to a place; the standing foot does not slide. Only for people who stand. Source: move_kit.walk; proven in Episode 1 (ep1_clips.py, clip8, Grandpa steps up).

- needs: standing
- `to`: a mark of the room, or [x, y] (must be given)
- `face`: degrees he is turned to at the end, 0 = towards us (free; safe -360 to 360)
- `seconds`: free = an easy pace; what is possible depends on the way (free; safe 0.6 to 20)
- `style`: kind of walk (normal walk; safe walk, stroll, hurry)

**turn_body**: turns on the spot with two small steps. Only for people who stand. Source: move_kit.turn_to; in the engine since Episode 1, not found in a finished shot.

- needs: standing
- `to`: a person, a prop, "camera", a point, or degrees (0 = towards us) (must be given)
- `seconds`: free = by the size of the turn (free; safe 0.25 to 3)

**stand_up**: gets up from a free seat. Not from a booth: the legs would go through the table. Source: move_kit.stand; exists in the engine, but NO finished shot uses it: look at it very carefully.

- needs: seat without table
- `seconds`: seconds the movement takes (normal 0.8; safe 0.6 to 1.6)
- `forward`: room units he comes off the seat; free = the feet stay where they are (free; safe 0.7 to 1.3)
- `seat`: stool = puts a round stool under him, so low that his feet stand on the floor; as it is = he sits on a chair of the room, feet in the air (normal stool; safe stool, as it is)

### Cameras

**close_up**: locked: does not move, but goes along when the person walks. Face fills most of the width. Source: Episode 4 v5a (ep4.py: lens 86, 2.62 in front of the face, f/5); normal values here are looser (new numbers), so that the whole head fits.

- `who`: whose face (must be given)
- `distance`: room units from the face (normal 5.0; safe 2.4 to 8)
- `side`: room units to the side (normal -0.1; safe -1.5 to 1.5)
- `height`: room units over the middle of the face (normal 0.17; safe -0.6 to 1.2)
- `look_down`: how far it looks under the middle of the face (normal 0.02; safe -0.3 to 0.5)
- `lens`: millimetres (normal 60; safe 45 to 100)
- `fstop`: smaller = softer background (normal 5; safe 2 to 11)

**slow_push**: chest-up view that glides slowly towards the face and goes along when the person walks (with `eye` it only turns). Source: motion_template.py and Episode 4 (c3m.py .55, c8m.py .80): eye (1.05, -7.6, 3.95), lens 40, f/3.6.

- `who`: whose face (must be given)
- `way`: room units it moves during the shot; 0 = locked (normal 0.45; safe 0 to 0.9)
- `eye`: [x, y, z] in the room; free = in front of the person as in Episode 4 (free)
- `look_down`: how far it looks under the middle of the face (normal 0.42; safe 0 to 1.0)
- `lens`: millimetres (normal 40; safe 28 to 70)
- `fstop`: smaller = softer background (normal 3.6; safe 1.4 to 11)

**two_shot**: over the table: both faces and the table. Moves back until both heads fit. Source: Episode 4 v9 (ep4.py: Leo and Grandpa at Booth Four, eye (.85, -8.9, 4.65), lens 35.5, f/5).

- `who`: two names (must be given)
- `way`: room units of slow push (normal 0; safe 0 to 0.6)
- `angle`: degrees to the side, 0 = straight from the front of the room (normal -3; safe -50 to 50)
- `height`: room units over the faces (normal 1.0; safe 0.2 to 2.5)
- `look_down`: how far it looks under the faces (normal 0.65; safe 0 to 1.4)
- `lens`: millimetres (normal 35; safe 26 to 50)
- `fstop`: smaller = softer background (normal 5; safe 2.8 to 11)
- `margin`: free part at the sides (normal 0.06; safe 0.02 to 0.2)

**wide**: the whole place; locked, or a very slow push. Source: Episode 4 v3 (ep4.py: eye (1.35, -11, 4.15), look at (.42, .3, 3.0), lens 30, f/6).

- `eye`: [x, y, z] in the room (normal [1.35, -11.0, 4.15])
- `look`: [x, y, z] it looks at (normal [0.42, 0.3, 3.0])
- `way`: room units of slow push (normal 0; safe 0 to 0.9)
- `lens`: millimetres (normal 30; safe 24 to 40)
- `fstop`: smaller = softer background (normal 6; safe 2.8 to 11)

**whip_turn**: looks at one person, whips round to another one at `at` and rests there. While it whips no face is judged. Source: cam_kit._whip (5 frames, overshoot 1.1 degrees that settles in 5 frames); the soft start is new.

- `who`: two names: from, to (must be given)
- `at`: second at which the turn starts (must be given)
- `frames`: length of the turn (normal 6; safe 5 to 10)
- `eye`: [x, y, z] the camera turns on; free = in front of both (free)
- `look_down`: how far it looks under the faces (normal 0.42; safe 0 to 1.0)
- `lens`: millimetres (normal 45; safe 30 to 70)
- `fstop`: smaller = softer background (normal 3.6; safe 1.4 to 11)

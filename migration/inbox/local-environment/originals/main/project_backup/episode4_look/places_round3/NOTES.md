# Episode 4 PLACES: places_ep4.py
`import places_ep4 as PL` (needs set_kit, props_a and the kit scripts on sys.path; adds things in the open scene, changes no kit file). Pictures it paints go to `tex/`.
Call `PL.night_windows()` BEFORE `SK.restaurant(...)`, mood "night". `*_at` functions only set the state for one moment: key them per frame yourself.

| Clip | Call | Notes |
|---|---|---|
| 1 | `W = PL.waves((6, 2.9, 3.2), (-6, 2.9, 3.4)); PL.waves_at(W, seconds)` | arcs BEHIND Leo, so they never cross his face. `W["hit"](t, point)` 0..1 = front passes: use it to hop cup, hair, pennant |
| 2 | `B = PL.booth_two(S)`; `PL.waves(baby, beside camera, "rings", n=4, every=.24, r0=.55, grow=.20, thick=.05)` | marks parent_a, parent_b, highchair, leo_scoop; cameras cam, whip_from, over_leo |
| 4 | `C = PL.crack_cup(loc, s, face); PL.crack_at(C, crack, split)` | crack 0..1 runs, then split 0..1. One seamless cup until split > 0 |
| 6 | `D = PL.front_door(S); PL.door_open(S, deg 0-85); PL.bell_ring(D, deg)` | opens outwards |
| 7 | `O = PL.outside(S)`; `PL.night_light(S, eye, head)` | built on the real south wall, clip 6 can run straight into 7. cams wide, hero (low punt angle), hero_front, door; marks out_door, punt, punt_runup, out_right |
| 7 | `PL.sky()` + `sky_light()`, `PL.space()` + `space_light()`, `T = PL.trail(path); PL.trail_at(T, head, length)`, `PL.ting(hit)` | own scenes, separate cuts. `T["path"]` = 221 even points for the flying baby |
| 9 | `P = PL.police(S); PL.police_at(P, seconds)` | rate .9, see round 2. More than 3 flashes per second is a risk for photosensitive viewers |

Light: `SK.light(S, eye, head, **PL.rig(S, "booth_two" | "door" | "booth_four"))` keeps skin near the .79 limit; the room's plain rig burnt the baby (.90) and Leo in the door (.84). Measured now (median / brightest 5%): baby .75/.80, Leo with rings .77/.80, door .77/.84 (its brightest patch is still over).
Parents with visible phones: `PL.phone_parent` (round 2). The plain "read" pose hides faces and phones behind the baby.

Test pictures: `bash build.sh "VIEW VIEW" 32 540x960` (own queue check, then cpu.sh / gpu.sh), `skin.py` = face brightness, `sheet.py` = sheet. View `b2cast` needs a copy of E4/cast (cast_ep4.py, kit, tex) in work/castcopy; removed after the test. Since round 2: copy only the kit to work/kitcopy, cast_ep4.py is read live.

## Limits
- Stills only, 540x960 at 32 samples. No motion, no full-size picture, no Mac render tested.
- (solved in round 2) free hand of the parents in the table.
- Clip 2: a ring crosses a parent's eyes for a moment. Clip 9 `polwin`: roof light is small, and half the car is hidden by the sill.
- Sideways views outside: only the angles on the sheet were looked at. Street end and neighbours are simple.
- Leo in the door/outside views is a stand-in pose, not the kick or the punt. The trail has no baby on it yet.
- Restaurant name on the sign, "Golden Lantern", is the name on the counter sign of Episode 1: `outside(S, sign="...")`.

## Round 2 (2026-12-22, after the review)
Sheet: `sheet_places_2.jpg`. cast_ep4.py is used by function: pass the module in (`C4`), nothing is copied.
| Clip | Call | Notes |
|---|---|---|
| 4 | `crack_at(C, 1, split)` | from the first moment of the split only the 4 strokes that start on the broken edge stay, at 55% thickness; stages before are unchanged. Camera for the split is in stage.py (15% further back) |
| 6 | `PL.door_light(S, eye, head)` instead of `SK.light`; `door_open(S, 106)` | after `outside(S)`. At 106 degrees the leaf with the OPEN sign is out of the picture. Leo at x -7.0 |
| 6 | `W = PL.walk_path(S)`; `A.place(leo, W["at"](u))`, `W["cam"](u)`; `PL.walk_clear(S)` | u 0..1, 20.8 units, right to left past Booth Four. Side-on until u .74, then the camera swings behind Leo so that the door shows. Call `C4.hold_out(leo, baby)` after placing. `PL.path_room(S, W)` measures the free way: 1.25 at the tightest spot (chair_e) |
| 7 | `M = PL.arc_marks(kick_point, heading, angle=67, reach=10.4)`; `PL.arc_at(M, p)`; `M["path"](u)` | cams `arc_side` (textbook view) and `hero_arc` (low). No words or numbers |
| 8 | `G = PL.full_room(S, C4, A)`; `PL.guests_at(G, t)`; `PL.FULL["room"]` | t < 0 frozen, t = 0 first clap (clapper), everybody claps from about 2.3 s. Parents stay on their phones, the high chair is empty. Leo is not included. `only=("clapper", ...)` poses just some of them (faster when keying) |
| 9 | `PL.police_key(P, f0, f1)` | keys the flashing on every frame |

**Flash rate, corrected:** the first round's rate 1.2 was NOT under 3: measured on 72 rendered frames, the worst small area reached 3.0 flashes in one second. The default is now .9: worst area 2.0 per second. Do not go above .9. `flash.py render polred`, then `flash.py measure polred`, repeats the test.
Light factors: `PL.rig(S, "walk")` and `PL.rig(S, "room")` are new.
Parents: `PL.phone_parent(S, C4, A, "mum4" | "dad4", mark)` replaces the phone recipe above; the free hand now rests on the table.

### Limits of round 2
- Stills, 540x960, 32 samples. The walk, the claps, the door swing and the arc being drawn were never rendered as motion; only the police light was (3 s, 216x384).
- Walk: `at()` gives position and turn only, no step cycle. Camera swing and lantern hiding are not checked between the stills.
- (changed in round 3) door kick camera.
- (changed in round 3) room positions, camera and light.

## Round 3 (2026-12-22): use these values where they differ from round 2
Sheet: `sheet_places_3.jpg` (made by sheet3.py). `sheet_places_2.jpg` still shows the OLD room, door kick and arc.
- **Clip 8:** same calls, plus `PL.room_clear(S)` after `full_room` (hides table3 and its chairs from the camera). Closer, lower camera in `PL.FULL["room"]`. The clapper now STANDS in front; Customer 2 stands beside Leo's table, Customer 3 behind on the left, Customer 1 at the back right. Leo: `A.pose(leo, "arms_on_table", table=..., wide=.55)`, head to camera with `A.look_at(leo, eye, .8, body_=0)`. Clap sizes are per person in `guests_at`: a full clap put Customer 2's elbow .16 into Leo's sleeve.
- Frozen faces: the kit paints "shock" as a laugh on people with a moustache, so `FROZEN` gives those "worried".
- **Body check:** `PL.bodies(G, [("LEO", leo), ("highchair", G["chair"])])` returns overlaps deeper than .01 and the pair count.
- **Clip 6:** path end and door kick camera changed inside `walk_path`; Leo ends turned 50 degrees. `walk_clear` also hides the lantern in front of the end camera. Path length 21.1, tightest free width 1.27.
- **Clip 7:** use mark `ep4_punt_side` with cam `arc_side`. Dots grow from r .12 to .25 and pass right of the sign.

### Limits of round 3
- Stills only, 540x960, 32 samples. No motion, full size, Mac, HUD or caption test.
- Clip 8: Customer 1's face is hidden behind the clapper. The high chair is only partly visible, between Customer 2 and the clapper. The YALE pennant is cut off at the left edge.
- Clip 8 overlaps left: legs of seated people in bench seats (.33, the two parents .54), knees in table tops (up to .12), two shoes in table legs (.10), hands of mechanic/gardener (.07 while clapping), angry3's arm in a bench cap (.05), Customer 2's hand in Leo's bench end (.03).
- `sweep.py` = body check over 12 moments of the clap (run from this folder; needs work/kitcopy, a copy of ../cast/kit, as stage.py does; removed after the test).

## Round 4 (2026-12-22, after the 10:54 review). Sheet: `sheet_places_4.jpg`
- `arc_marks`: ground line starts 1.6 from the kick point (5 dashes), dots that touch the arrow are left out (dot numbers and timing of the others are unchanged), arrow starts 1.1 from the kick point so that its tail does not show beside the baby. Same function name, arguments and defaults.
- `hero_arc`: eye y -19.3 -> -17.0, look-at y -18.75 -> -18.9. The street lamp now stands between the baby and Leo.
- `police_at`: red roof light glows at .50 at most (was 2.72) so that it reads red. Blue, all lamps that light the room, and rate .9 are unchanged. The flash rate was not measured again.

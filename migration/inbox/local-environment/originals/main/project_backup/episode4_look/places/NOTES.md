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
| 9 | `P = PL.police(S); PL.police_at(P, seconds)` | keep rate at 1.2 or less: 2.4 colour changes per second. More than 3 flashes per second is a risk for photosensitive viewers |

Light: `SK.light(S, eye, head, **PL.rig(S, "booth_two" | "door" | "booth_four"))` keeps skin near the .79 limit; the room's plain rig burnt the baby (.90) and Leo in the door (.84). Measured now (median / brightest 5%): baby .75/.80, Leo with rings .77/.80, door .77/.84 (its brightest patch is still over).
Parents with visible phones: use the FAR hand and hold high: `A._hold(f, phone, "L" for mum4 / "R" for dad4, "chest", face="in", tilt=18, table=T, dz=.42)`. The plain "read" pose hides faces and phones behind the baby.

Test pictures: `bash build.sh "VIEW VIEW" 32 540x960` (own queue check, then cpu.sh / gpu.sh), `skin.py` = face brightness, `sheet.py` = sheet. View `b2cast` needs a copy of E4/cast (cast_ep4.py, kit, tex) in work/castcopy; removed after the test.

## Limits
- Stills only, 540x960 at 32 samples. No motion, no full-size picture, no Mac render tested.
- The parents' free hand reaches .12 into the table (hidden in this camera). Give it a pose.
- Clip 2: a ring crosses a parent's eyes for a moment. Clip 9 `polwin`: roof light is small, and half the car is hidden by the sill.
- Sideways views outside: only the angles on the sheet were looked at. Street end and neighbours are simple.
- Leo in the door/outside views is a stand-in pose, not the kick or the punt. The trail has no baby on it yet.
- Restaurant name on the sign, "Golden Lantern", is my placeholder: `outside(S, sign="...")`.

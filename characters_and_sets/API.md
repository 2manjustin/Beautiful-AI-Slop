# The functions you really need

Every example on this page was run, in this order, on the CPU (2026-12-23). They all start from:

```python
import load_kit as L
from load_kit import bpy, FE, FB, CK, CF, C4, K, A, SK, PK, PL, C, MK, lipsync
cam, target = L.begin((1080, 1920))
```

`L.begin()` empties the scene. Call it again for every new scene.

## Units and directions

| Thing | Rule |
|---|---|
| Length | Blender units, but not real metres. Leo is 4.89 high, Mei 3.43. A table top is at 1.84, a seat at 1.3 |
| Up | +z. The floor is z = 0 |
| Front | A figure or prop with `rot=0` looks towards **-y** |
| Turning | `rot` in degrees around z: 90 looks to +x, -90 to -x, 180 to +y |
| `side="R"` / `"L"` | R is the arm at +x. Seen from the front, R is on the RIGHT of the picture (it is not the person's own right) |
| Angles inside Blender | `rotation_euler` is in radians. The kit's own `rot`, `deg`, `tilt` are degrees |
| Time | `act_kit` uses frames. `move_kit` uses seconds from the start of the shot |
| Colours | `"#RRGGBB"` |

## Figures (`cast_kit` = CK, `figure_e` = FE)

| Call | What you get |
|---|---|
| `CK.make(id, outfit=None, name=None, lite=False, exprs=None)` | A ready person. `id`: leo mei mom nainai grandpa robot, or a name in `CK.PRESETS`. `outfit`: dict of clothing options. `lite=True`: light background version |
| `CK.custom(spec, name=None, lite=False, exprs=None)` | A new person from a dict. All options: `CK.OPTIONS` |
| `CK.extra(seed, name=None)` | A random light background guest. Same seed, same guest |
| `FE.Figure(name, spec=None, cid=None)` | The approved five directly. `cid`: TEEN GRANDPA GRANDMA MOM GIRL |
| `C4.make(id, name=None, lite=False, exprs=None)` | The Episode 4 people. Always make them here, not with CK: this gives them their own face painter |
| `f.show(expr, viseme=None, lid=0., gaze=(0, 0), smile=1., browup=0.)` | Any face for a still. `lid` 0 open .. 1 shut |
| `f.show_face(expr, talk=False)` | One of the 15 printed faces. An unknown name silently gives "smile" |
| `f.set_hand(side, kind)` | `mitt flat slab arch cup` |
| `f.reach(side, target, pole=(0, 0, -1))` | Wrist to a world point. Returns the distance that is missing |
| `f.orient_hand(side, fwd, up)` | Fingers along world `fwd`, back of the hand towards world `up` |
| `f.sit_on(seat, floor=0.0, spread=4, deg=None, knee=True)` | Seat height in world units; sets the height only. x, y and turn are yours |
| `f.bake(f0, f1)` | Turns the sleeve, knee and apron helpers into plain keys. Call it last |

Handles to move or key: `f.root`, `hips`, `torso`, `head`, `arms["L"/"R"]`, `elbows`, `legs`, `props["handL"/"handR"]`.
Move and scale a person only with `f.root`.

`CK.make` gives `f.show(...)`. A figure made straight with `FE.Figure` has no `.show`: use `CK.show(f, ...)`.

```python
leo = CK.make("leo"); leo.root.location = (-1.6, 0, 0)
mom = CK.make("mom"); mom.root.location = (1.6, 0, 0)
leo.show("frantic", gaze=(2, 0)); mom.show_face("angry", talk=True)
left_over = leo.reach("R", (-0.6, -1.0, 3.2)); print("missing", round(left_over, 3))
guest = CK.extra(7); guest.root.location = (0, 5, 0)
dad = C4.make("dad4", exprs=["smile", "blink", "flat"]); dad.root.location = (4, 5, 0); dad.show("scroll")
```

## Props (`props_kit` = K)

| Call | What you get |
|---|---|
| `K.names()` | All 54 prop names |
| `K.get(name, parent=None, loc=None, rot=0, s=None, id=None, **options)` | A prop. Origin = middle of the bottom. Front to -y. `s` = size factor |
| `K.grips(prop)` | The places where a hand can hold it |
| `K.lay(prop, at, turn=0)` | Lays a pen or pencil flat at a world point. `at` is required |
| `K.squash(basket, 0..1)`, `K.timer_set(...)`, `K.clock_set(...)`, `K.ink_set(notebook, 0..1)`, `K.receipt_set(printer, length)` | Moving parts. The `_key` versions store a key |

Names: backpack bag banner bao basket battery book bowl box card chopsticks clock clothes coins confetti cup desk_phone dumpling
glass handset jar laptop letter marker menu money mug note notebook paper paper_ball paper_cup pen phone photo plate punch_card
receipt_curl receipt_printer shirt sign sock socks spelling_test steam stream tablet takeout_bag teapot textbook ticket_punch timer towel tray.

`cup` (.82), `handset` (.9), `notebook` (.86) and `textbook` (.80) are made smaller by default so they fit the hands.

```python
cup = K.get("cup", loc=(3, -2, 0)); page = K.get("paper", title="Essay", text="I am from Booth Four.", loc=(4, -2, 0), rot=20)
print(len(K.names()), "props; the cup has", len(K.grips(cup)), "places to hold it")
```

## Poses for stills (`act_kit` = A)

| Call | What it does |
|---|---|
| `A.place(f, mark, seated=None, table=None, boost=True)` | Stands or seats a person on a mark: `dict(pos=(x, y, z), rot=deg, seated=bool)` |
| `A.pose(f, name, **options)` | A named pose. Options: `side`, `prop`, `table`, `target`, `other`, `look` |
| `A.hold(f, prop, hand="auto", at="chest", **k)` | Real grip. `hand`: R L both auto. `at`: chest low up mouth side, a world point, or None = go to the prop where it stands |
| `A.let_go(f, prop)` | The prop stays where it is |
| `A.look_at(f, target, amount=1.0, body_=.25, max_yaw=62, down=20, up=22)` | Head to a person, object or point |
| `A.check(f, props=(), table=None, others=())` | Measured: `gap` 0 = touching, `in_prop` / `body` = how deep something cuts in, `bend` = wrist angle |
| `A.snap(f)`, `A.load(f, state)`, `A.blend(a, b, t)` | Remember, restore and mix poses |
| `A.key(f, frame, props=())` | Plain keys at a frame |

Poses (`A.poses()`): arms_crossed arms_on_table block carry carry_load catch cheer clap drink eat facepalm hand_over hands_on_hips
hold_up holds hug lean offer phone_call pin_up point pour reach_for read show shrug sit slide slump stand tap think type wave write.

Extra needs: `pour` wants `cup=`, `write` wants `page=`, `hug` and `hand_over` want `other=`, `reach_for` and `point` want `target=`, `pin_up` wants `at=`.

```python
A.place(leo, dict(pos=(-1.6, 0, 0), rot=30, seated=False)); A.pose(leo, "holds", prop=cup, look=mom)
print(A.check(leo, [cup])["R"])
```

Good values: gap under .03, in_prop under .05, bend under about 60.

## Rooms (`set_kit` = SK, `places_kit` = PK, `places_ep4` = PL)

| Call | What you get |
|---|---|
| `SK.restaurant(mood="evening", focus=None, pennant="YALE", signs=None, hero_table=True, dressed=True, lantern_lights=4, layout="booth4", ceil=7.0, chairs="auto")` | The whole restaurant. `mood`: evening day rush closed night |
| `PK.laundry_room(mood="evening", focus=None, rule=..., queue=("NIA", None, None, None), running=("dryer_3",), signs=None, dressed=True)` | The laundry room. `mood`: evening day night |
| `SK.set_sign(S, slot, text=None, image=None, style=None)` | New words on a sign. Slots: pennant board name door tv |
| `SK.clear_view(S, cams, targets, near=1.6, keep=(), head=.62)` | Hides what stands between camera **points** and face **points** |
| `SK.light(S, cam, head, key=None, fill=None, rim=None, key_off=3.5, side=-1, tint=None)` | The approved light on people. `cam` and `head` are points, not objects |
| `PL.night_windows()` | Night street behind the windows. Call it BEFORE `SK.restaurant` |
| `PL.booth_two(S)`, `PL.front_door(S)`, `PL.outside(S)` | The second booth, the door with its bell, the street in front |

A room is a dict `S`. `S["marks"]` = places for people, `S["spots"]` = places for props, `S["tables"]`, `S["doors"]`, `S["signs"]`, `S["lanterns"]`, `S["walls"]`.
Marks used most: `booth4_leo` (0.15, 2.12, seated), `booth4_opposite`, `booth4_left`, `booth4_side`, `counter_staff`, `counter_customer`, `door_in`, `table3_grandpa`, `wall_phone`.

Use one light only. Extra lamps on top of the approved light burnt the faces out before.

```python
L.begin(); PL.night_windows(); S = SK.restaurant(mood="evening", focus="booth4_leo")
leo = CK.make("leo"); A.place(leo, S["marks"]["booth4_leo"]); A.pose(leo, "arms_on_table", table=S["marks"]["booth4_leo"]["table"])
eye, face = (1.2, -4.5, 3.6), leo.head.matrix_world.translation
SK.light(S, eye, face); print("hidden:", SK.clear_view(S, [eye], [face]))
```

## Camera (`cam_kit` = C)

`C.shot(kind, subjects, side="auto", S=None, move="none", frames=None, lens=None, whole=None, strict=False, ...)`
finds a camera. `kind`: wide two_shot over_shoulder medium close_up insert. `move`: none push pull zoom pan drift, or whip_in / whip_out / whip_through.
If no camera is good it prints `CAMERA CANNOT PASS` and still gives the best one; `strict=True` stops instead. In the full restaurant it can take 25 seconds.

`C.light(S=None, subjects=(), mood="evening", shot=None, gain=1.0, side="auto", ...)` is the light that travels with that camera.
With the restaurant use this OR `SK.light`, never both. `C.export_track(shot, path, f0, f1)` writes where the faces are, for captions and checks.

## Motion and lips (`move_kit` = MK, `lipsync`)

| Call | What it does |
|---|---|
| `MK.begin()` | Forget the last shot |
| `MK.idle(f, life=1., blinks=True, seed=None)` | Breathing and blinking |
| `MK.expr(f, name, t, dur=.30)` | Change of face at second `t` |
| `MK.look(f, target, t, dur=.40, amount=.86)` | Eyes first, then the head |
| `MK.gesture(f, name, t0, t1, side="R", target=None)` | raise wave point explain shrug think cheer clap hips heart beat |
| `MK.react(f, name, t, amount=1.)` | nod shake laugh gasp sigh flinch |
| `MK.talk(f, wav=None, t0=0., text=None, words=None, ...)` | Lips. Give a wav plus its text, or `words=[(word, start, end)]`. Returns when the line ends |
| `MK.walk(f, to, t0, t1=None, via=(), face=None)` | Walk without sliding feet |
| `MK.bake(n, fps, seqdir, f0=1)` | LAST step: writes all keys and one face picture per frame into `seqdir` |
| `MK.check(n, fps)` | Prints how smooth it is |
| `lipsync.load(path)` then `lipsync.visemes(samples, text, fps, t0, N)` | Mouth shapes per frame, without Blender. Give it the samples, not the file name |

```python
import os
L.begin((540, 960)); leo = CK.make("leo"); mom = CK.make("mom"); C4.hook()
A.place(leo, dict(pos=(-1.3, 0, 0), rot=30, seated=False)); A.place(mom, dict(pos=(1.3, 0, 0), rot=-30, seated=False))
A.pose(leo, "stand"); A.pose(mom, "stand"); MK.begin(); MK.idle(leo); MK.idle(mom)
MK.look(leo, mom, .203); MK.gesture(leo, "explain", .303, 1.007); MK.react(mom, "nod", .503)
MK.talk(leo, words=[("I", .20, .35), ("got", .35, .55), ("in", .55, .80)], t0=.20)
sh = C.shot("two_shot", [leo, mom], frames=(1, 24), whole=(), verbose=False); C.light(None, [leo, mom], "evening", shot=sh)
print("different faces:", MK.bake(24, 24, os.path.join(L.WORK, "faces")))
```

**Known fault in `MK.bake`:** when a hand move ends almost exactly on a frame, it can stop with
`Element-wise multiplication: not supported between 'Vector' and 'complex' types`. Cause: a rounding error in `Actor.sethand`.
Way round it: use times that are not on a frame, such as .503 instead of .5. That is why the example has such times.
A real fix is `max(0, math.sin(...)) ** 1.5` in `move_kit.py`; it was not made here.

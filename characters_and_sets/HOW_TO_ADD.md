# How to add something new

Rule for everything here: **do not edit the kit first**. Put new things in your own file, import `load_kit`, and add to the kit's lists. The examples were run.

The look has the last word. The likeness to the approved reference pictures counts most: hair, hands and faces are judged first.
Show a sample still and get approval before rendering a whole video.

## A new character

1. Write a dict. Leave out what you do not care about; the age gives sensible defaults.
2. Build it with `CK.custom`. A misspelled option is refused with a clear message.
3. Look at it next to the family. Change the outline first (body, height, build, hair, hat), then the colours. People must be told apart by their outline.
4. Give it a name in `CK.PRESETS`, so every shot uses exactly the same person.
5. Once approved, do not change it. The studio keeps approved customers in `E4/shots/kit/cast_lock.json`.

```python
import load_kit as L
from load_kit import bpy, FE, FS, FB, CK, CF, CO, CH, K, A, SK, E
import math
L.begin()
CK.PRESETS["baker"] = dict(age="adult", body="broad", build=1.12, skin="tan", hair="short", hair_color="brown", moustache="thick",
                           hat="cook", outfit="apron", color="#EFE9DC", accent="#2F6B57", bottom_color="#3A3D48")
baker = CK.make("baker", exprs=["smile", "blink", "flat", "worried"])
```

| Option | Values |
|---|---|
| age | child teen adult old |
| body | broad slim small child |
| build / height | .85 thin .. 1.2 stout / .85 .. 1.12 |
| skin | porcelain fair light tan brown dark, or #hex |
| hair | bald sides buzz short swept tousled spiky messy afro puffs hightop bob long ponytail ponytail_fringe topknot bun pigtails curly |
| hair_color | black brown chestnut auburn red ginger blond platinum grey white blue pink teal purple, or #hex |
| face | brows (bar arc thin thick bushy), brow_color, lashes, lips #hex, blush, freckles, wrinkles 0..2, stubble |
| beard | moustache (thick handlebar pencil), beard (full goatee), beard_color |
| glasses | round square sun, glasses_color |
| hat | chef cook cap beanie beret hardhat driver grad bow headband, hat_color |
| outfit | jacket blazer apron sweater cardigan tshirt hoodie shirt polo suit labcoat chef overalls dress vest coat scrubs turtleneck jersey |
| cloth | color, under, accent, tie, bow_tie, text, pattern (stripes band check dots flowers), sleeves (long short none), scarf |
| below | bottom (pants shorts skirt), bottom_color, shoes, boots |

`face=dict(...)` moves the printed face: `ex ey` eyes, `rx ry` eye size, `by` brow height, `my mw` mouth. Numbers are picture units; a face is 132 wide and 118 high.

## A new outfit

**Other colours or clothes for a person of the family.** Face, skin and hair stay theirs:

```python
leo_shirt = CK.make("leo", dict(outfit="shirt", color="#A9C6E6", tie="#8E2430"), "LEO_SHIRT")
```

**A new kind of clothing.** The front is a drawn picture: u 0..1 left to right, v 0..1 top to bottom. `CO.Art` has `poly line curve stitch button ell soft folds done`.

```python
old_draw = CO.draw
def draw(kind, main, under, accent, skin, tie, text, pattern):
    if kind != "raincoat": return old_draw(kind, main, under, accent, skin, tie, text, pattern)
    a = CO.Art(main); l = CO.line_of(main); a.folds(4)
    a.poly([(.34, -.01), (.5, .16), (.66, -.01)], under, l)                 # opening at the neck
    a.line([(.5, .16), (.5, 1)], l); [a.button(.54, v, c=accent) for v in (.26, .44, .62, .80)]
    CO.pocket(a, .14, .60, .20, .20, main, l); CO.pocket(a, .66, .60, .20, .20, main, l); return a.done()
CO.draw = draw; CO.KINDS += ("raincoat",); CK.OPTIONS["outfit"] = CO.KINDS
rainy = CK.custom(dict(hair="bob", lashes=True, outfit="raincoat", color="#E3B23C", accent="#3A3D48", boots=True), "RAINY", exprs=["smile"])
```

Sleeves come out plain in the main colour. Finished pictures are kept by name, so after changing the drawing give the kind a new name or delete its `torso_kit_<kind>_*.png` in the work folder.
Modelled parts (cuffs, hood, apron flap) are in `Custom._extras` and `Custom._arms` in `cast_kit.py`.

## A new face

15 printed expressions: smile grin open frown flat smirk worried sad shock angry half blink lips grin_closed squint. Moods are made from one of them plus other eyes and another mouth:

```python
CF.MOODS["suspicious"] = dict(base="smirk", eye="cut", lid=.38, gaze=(2.0, 0), browup=-1.5, mouth="flat")
baker.show("suspicious"); CK.show(leo_shirt, "suspicious")
```

`eye`: cut (heavy lid), wide (white eyeball), big, shine, or leave out. `mouth`: press wavy clench strain droop beam flat bigsmile, or numbers `(open, wide, smile)`. `gaze` in picture units. `sweat=1` and `bags=1` are extras.
For moving pictures `move_kit` has its own table, `MK.EX`; a new mood must be added there too. `C4.hook()` in `cast_ep4.py` shows how.
Never repaint the approved faces of the family. A new mood sits on top of them.

## A new hairstyle

Try the 19 styles in other colours first. A truly new style needs a small change inside the kit, in a copy:

1. `cast_hair.py`: write a function like `BUZZ()`. It carves the shape on a standard head and ends with `f.hairline(LINE(...))` and `return f.mesh(3)`.
2. `cast_kit.py`, `OPTIONS`: add the name to `hair`.
3. `cast_kit.py`, end of `Custom.hair`: add `"name": "FUNCTION"` to the table.

The first build takes some seconds, then the shape is kept. These three steps were tried in a copy with a simple flat-top and worked.

## A new prop

A function with the mark `@K.prop`. Build it around (0, 0, 0): bottom at z 0, front to -y. Give it places to hold, or hands cannot take it.

```python
@K.prop
def lantern(g, n, col="#B5342C", **k):
    red = FS.pmat("my_lantern" + col, col, .45, .2); wood = FS.pmat("my_lantern_wood", "#4A2C1A", .6, .1)
    K.lathe(f"{n}_body", [(0, .08), (.22, .08), (.34, .30), (.34, .50), (.22, .72), (0, .72)], red, g)      # (radius, height)
    K.block(f"{n}_foot", (.42, .42, .08), (0, 0, .04), wood, g, .02); K.block(f"{n}_top", (.42, .42, .08), (0, 0, .76), wood, g, .02)
    K.bar(f"{n}_ring", [(-.14, 0, .80), (-.10, 0, .98), (.10, 0, .98), (.14, 0, .80)], .025, wood, g)
    K.body_grips(g, .34, .40)                                       # a hand can close round the body
    for into in ((0, 1, -1), (0, -1, -1), (0, 0, -1)): K.grip(g, (0, 0, .985), (1, 0, 0), into)      # or carry it by the ring
lamp = K.get("lantern"); A.pose(baker, "stand"); A.hold(baker, lamp, "R", "chest"); print(A.check(baker, [lamp])["R"])
```

`K.grip(g, point, axis, into, kind)`: `axis` = the edge the fingers close round, `into` = from the hand into the prop. `kind`: rod (thin edge), wrap (round body), palm (flat side).
Something for two hands needs places at both ends, further apart than half a hand. `K.pic(K.draw("sign", w, h, title="..."))` gives a printed label.

## A new place

A room is a dict with the same names as the restaurant. Then poses, light and `clear_view` work without changes. Walls go **clockwise** seen from above; along a wall, x runs along it and -y points into the room.

```python
from load_kit import PK
def corner_shop(mood="evening"):
    S = PK.blank(mood); M = SK.MOOD[mood]; W = SK.woods(M); mk = PK.marker_fn(S); x0, x1, y0, y1, top = -5, 5, -5, 4, 7.0
    lamps = [(0, 0, 5.4, .5)]                                      # x, y, z, radius of things that glow on the walls
    for n, a, b in (("n", (x0, y1), (x1, y1)), ("e", (x1, y1), (x1, y0)), ("s", (x1, y0), (x0, y0)), ("w", (x0, y0), (x0, y1))):
        S["walls"][n] = SK.Wall(n, a, b, M, W, [], lamps, top)     # holes for doors and windows: [(u0, u1, z0, z1)]
    SK.block("floor", (x1 - x0, y1 - y0, .2), (0, (y0 + y1) / 2, -.1), SK.lit("shop_floor", "floor", 1 / 15.2, .34, .22), None, 0)
    S["shell"] += SK.ceiling(M, W, (x0, x1, y0, y1), top, lamps, [(0, 0)], ())
    counter = SK.block("shop_counter", (4, 1.2, 2.18), (0, 1.6, 1.09), W["panel"], None, .04); S["hide"].append(counter)
    mk("seller", 0, 3.0, 0); mk("customer", 0, -.6, 180); S["spots"]["till"] = (1.2, 1.6, 2.18); SK.seal(S); return S
L.begin(); shop = corner_shop(); mei = CK.make("mei"); A.place(mei, shop["marks"]["customer"]); K.get("jar", loc=shop["spots"]["till"])
SK.light(shop, (0, 3.2, 3.4), mei.head.matrix_world.translation); print(sorted(shop["marks"]))
```

This builds without errors, but nobody has judged its picture. Tune it against `blender-kit/quality_benchmark` before you use it.
Paint the light into the walls (`lamps`), and use one light for the people (`SK.light`). Do not add lamps.
Put everything big that could block the camera into `S["hide"]`. Fuller models to copy from: `laundry_room` in `places_kit.py`, `booth_two` and `outside` in `places_ep4.py`.

## Before you call it done

- Feet on the floor, hand on the prop: `A.check`.
- `L.lost_pictures()` is empty.
- Look at it beside the quality floor picture and the reference sheets `E4/shots/kit/skill/assets/sheet_A.png` and `sheet_B.png`.

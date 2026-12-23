# Episode JSON format (brick-sitcom-studio)

One JSON file per episode in `episodes/epNN.json`. Validate with
`python scripts/director.py episodes/epNN.json /tmp/x --check` (bpy venv). All names are case-sensitive.

```json
{
  "id": "ep02",                       // output file name
  "number": 2,
  "title": "Flashcards & Fillings",   // title card (first 2.4 s)
  "kicker": "MAIN QUEST · EPISODE 2", // small line above the title
  "school": "IVY HALL",               // pennant text
  "end_card": "TO BE CONTINUED…",     // optional, last 2.2 s
  "shots": [ SHOT, SHOT, ... ]        // 8–12 shots, total ~25–35 s
}
```

## SHOT
```json
{
  "dur": 3.0,                 // minimum seconds; auto-extended to fit the dialogue (+0.45 s tail)
  "light": "day",             // day | night | doorway (night + light spilling from the entrance)
  "lantern": 1,               // night only: which lantern stays lit (0-16; 1 = over the family booth, 4 = kitchen side, 10 = near the lone table)
  "music": "day",             // optional override: day | night | triumph | none (defaults to light)
  "cam": CAM,
  "cast": { "NAME": CHAR, ... },        // only these characters are on set
  "props": [ {"p": "plate", "at": "family_table", "dx": 0.6, "dy": -0.3, "rot": 0}, ... ],
  "lines": [ {"who": "GIRL", "text": "Pop quiz, Tenacious!", "expr": "smirk", "after": "smirk"} ],
  "caption": "POP QUIZ",      // optional big yellow hook text at top (use on shot 1 and big beats)
  "hud": {"label": "MAIN QUEST:", "text": "GET INTO IVY HALL", "from": 5, "pct": 15, "at": 0.4, "dur": 3.2},
  "sfx": [ {"s": "ding", "at": 0.3, "gain": 1.0} ],
  "fx": "confetti"            // optional
}
```

### Cast names (see scripts/cast.py)
`TEEN` (Leo, lead, nickname "Tenacious"), `MOM`, `GRANDMA`, `GRANDPA`, `CHEF`, `ROBOT` (Bao-Bot, robot waiter),
`GIRL` (Mei, 8-year-old regular, smug quiz-master), `MR_WU` (the sad customer).

### CHAR
```json
{"at": "family_back_c", "to": "aisle_mid", "walk": [0.1, 0.8], "rot2": 0, "pose2": "stand",
 "act": "talk", "expr": "smile", "expr2": "shock", "expr2_at": 0.6,
 "look": 20, "look_at": "TEEN", "hold": "tray", "fx": ["sweat", "blush"], "pose": "stand", "rot": 0}
```
- `at` (required) mark; `to` optional mark to walk/roll to over `walk` fraction of the shot.
- `act`: idle talk wave cheer hold hold_tray type point gesture shrug facepalm slump sleep walk nod shake eat think
  jump bow cross_arms clap write roll. Speaking characters gesture automatically when act is `talk`.
  Use `hold_tray`+`hold:"tray"`, `hold`+`hold:"carafe"|"teapot"|"cards"|"note"|"letter"|"bowtie"`.
- `expr`: smile grin open frown flat smirk worried sad shock angry. Lines can set `expr` (while talking)
  and `after`. Mouths flap automatically while a character speaks.
- Heads auto-turn toward whoever is speaking unless `look`/`look_at` is set.
- `fx`: `sweat`, `blush` face decals.

### Marks (scripts/brick_engine.py `build_restaurant`)
Booths (table + two benches each): `family` (left, under the pennant), `b2` (right-back), `b3` (left-front), `b4` (right-front).
- `<booth>_back_l | _back_c | _back_r` — seated behind the table, FACING THE CAMERA (best for faces)
- `<booth>_front_l | _front_r` — seated with BACK to camera (use for over-shoulder framing)
- `<booth>_table` — prop surface; `<booth>_aisle` — standing at the table end, angled toward camera
- `window` — behind the kitchen pass-through (CHEF / MOM), `aisle_kitchen` — in front of the window
- `door_in` (just inside entrance, back-right), `door_inside` (a few steps in), `door_out` (outside)
- `aisle_mid`, `aisle_front`, `center_front`, `family_side` (standing beside family booth, profile)
- `lone_seat` (single table, faces camera), `lone_opposite` (back to camera), `lone_side`, `lone_table`

### Props
`tray` (dumplings, held), `carafe`, `teapot`, `cards` (flashcards), `note` (receipt / note), `letter`
(envelope), `laptop` (on a table; use `"rot": 180` when the user sits on a `_back_*` mark), `plates`
(tall stack of empty plates), `plate` (plate of dumplings), `steamer`, `jacket` (draped), `bowtie`, `teacups`.

### CAM
```json
{"on": "TEEN" | ["TEEN","GIRL"] | "window", "size": "wide|full|medium|close|xclose",
 "angle": 0, "dir": 0, "height": 1.6, "dist": 1.0, "move": "static|push|pull|pan_l|pan_r|orbit|rise|drop|handheld",
 "ots": "GIRL", "side": 1, "lens": 42, "fstop": 2.8, "aim_dz": 0}
```
- Camera sits in front of the (first) subject's facing direction; `angle` swings around it (±40 typical).
  `dir` sets an absolute direction instead (0 = from the front of the room).
- `ots`: listener-side 3/4 shot: camera goes ~32° round from the `on`→`ots` line, so the listener sits at
  the frame edge and `on` faces camera. If the two are very close, prefer a plain `dir` medium shot.
- `dir`: absolute camera bearing (rot convention: 0 = camera on −Y side). Use it when auto look-at would turn
  a face away (e.g. a two-shot of a standing and a seated character).
- Multiple `on` subjects auto-widen the framing.
- Variety: mix wide establishing → medium → close-ups; one push-in per episode on the emotional beat.

### Style rules
- Dialogue starts in shot 1 at ~0.3 s. One line per shot is ideal, max 2 short lines. ≤ 12 words per line.
- Cut every 2–4 s. Warm `day` comedy first, then the `night` act, end on a close-up face (sting).
- HUD appears once per episode on the quest beat; `from` = previous episode's %.
- Keep everyone's names consistent: TEEN is "Leo", GIRL is "Mei", ROBOT is "Bao-Bot", MR_WU is "Mr. Wu".

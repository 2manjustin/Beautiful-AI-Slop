# Character creation (Character DNA + the forge)

Characters used to be one line of text plus a spot on a group lineup photo. That is why video models
drifted: Mr. Wu's suit turned into a cape, Leo's hair and the Chef's fringe changed between shots, and
nobody's back view was ever defined. Now each character is built the way Higgsfield's studio workflow
builds a consistent character: **design first, then lock it with reference sheets, then reuse those sheets
in every generation.**

```
brief ──▶ Character DNA (characters/ID.json)
            ├─▶ 01 hero ─▶ 02 turnaround ─▶ 03 expressions ─▶ 04 actions ─▶ 05 details ─▶ 06 lineup
            │      (each stage attaches the images approved before it)
            ├─▶ 07 test clip (Seedance, 8 s: turn 360°, then talk)  ─▶ 08 voice clip
            └─▶ every episode pack: identity lock + Never list + that character's approved refs + voice ref
```

## 1. Character DNA: `characters/<ID>.json`

Single source of truth. `cast.py` (Blender lane A), `dual.py` (Higgsfield lane B) and `character_forge.py`
all read it. Fields:

| Field | What to write | Why |
|---|---|---|
| `display`, `role`, `age`, `personality` | Name on screen, job in the story, age band, 1-line personality | Drives acting and voice |
| `silhouette` | ONE line that makes them recognisable at thumbnail size | Used in short locks for crowded shots |
| `build` | `height` relative to Leo (1.00), body, head | Fixes scale drift (kids, robot, grandma) |
| `head` | skin (+hex), eyes, brows, mouth, nose, extras | The printed face is the identity; be exact |
| `hair` | style (shape, parts, volume), colour (+hex), detail | Hair is the #1 thing that drifts |
| `outfit[]` | item, colour, hex, material, detail (buttons, stripes, pockets) | Every layer, top to bottom, shoes included |
| `hands`, `accessories`, `signature_props` | C-claw hands; always-on items; props they carry | |
| `expressions` | `default` + `range` (smile grin open frown flat smirk worried sad shock angry) | Becomes the expression sheet |
| `signature_poses` | 3+ poses that are "them" | Becomes the action sheet |
| `never[]` | What must never change, written as rules | Sent with every prompt as drift guards |
| `voice` | Kokoro id/speed/cents (lane A) + `higgsfield` description (lane B) | Same voice in both lanes |
| `sheet` | Which lineup sheet they are on and where (`1st from left`) | Anchors the forge to the approved art |
| `blender` | The `figure_hq.Figure` look spec | Lane A render |
| `test_line` (optional) | A line for the test clip | |

Rules for writing DNA:
- Describe what a camera sees, not story facts: "three brown buttons", not "a sharp dresser".
- Name colours in words (`royal blue`) and keep the hex next to them. Video models follow words; the hex is for you and Blender.
- Write every `never` item from a real failure (e.g. "never a cape, poncho or shoulder cloak" came from a Seedance clip).
- Keep the house style: rounded-cube head, printed face, square block torso and arms, block legs, C-claw hands.

## 2. The forge: `scripts/character_forge.py`

```bash
python scripts/character_forge.py new LANDLORD "Mr. Fang" "stingy landlord who wants to raise the rent"
#   -> characters/LANDLORD.json with TODOs. Fill them in (Claude can, from the brief + any reference photos).
python scripts/character_forge.py pack LANDLORD        # or: pack all
#   -> characters/LANDLORD/forge/  01_hero.txt/.json, 02_turnaround..., README.md checklist, refs_in/
python scripts/character_forge.py add LANDLORD hero ~/Downloads/hero.png     # approve, re-packs the next stage
python scripts/character_forge.py status               # who has which approved stage
python scripts/character_forge.py board                # characters/board.html: the whole cast at a glance
python scripts/character_forge.py lock LANDLORD        # print the identity lock + Never list
```

| Stage | Model (Higgsfield) | Aspect | Attaches | Approve when |
|---|---|---|---|---|
| 01 hero | Nano Banana Pro, 2k | 3:4 | lineup sheet (series sheets for a new character) | design matches the DNA exactly |
| 02 turnaround | Nano Banana Pro, 4k | 21:9 | hero + lineup sheet | all 5 views are the same figure |
| 03 expressions | Nano Banana Pro, 4k | 1:1 | hero + turnaround | only the printed face changes |
| 04 actions | Nano Banana Pro, 4k | 16:9 | hero + turnaround | toy-like limbs, claws hold props |
| 05 details | Nano Banana Pro, 4k | 1:1 | hero + turnaround | materials and small parts are right |
| 06 lineup | Nano Banana Pro, 4k | 21:9 | hero + turnaround + both lineup sheets | height and style fit the cast |
| 07 test clip | Seedance 2.5 omni reference, 8 s, 480p draft | 16:9 | turnaround, expressions, hero, details (+ voice) | back view and face hold up in motion |
| 08 voice | local file | | | 5-10 s, one speaker, clean |

Every stage writes a `*_skydive_task.txt` (Open Skydive on the Mac, same as lane B) and stops before
Generate. With the full Higgsfield connector in Claude, Claude can send the prompt and refs directly.

Tips:
- Generate 2-4 variations per stage (batch) and approve the best one; regenerate rather than "fix" a drifted sheet.
- If a stage keeps drifting on one detail, add that detail to `never` and re-pack: the guard goes into every later prompt.
- Re-approving an early stage (e.g. a new hero) means re-doing the later ones, because they were built from the old one.

## 3. How episodes use it (`dual.py plan`)

For each Higgsfield part, `dual.py` now:
1. attaches both lineup sheets, then each on-screen character's approved refs round-robin
   (turnaround, expressions, hero, details, actions) up to Seedance's 30-image limit, renamed `<ID>_<stage>.png`,
   with a `REFERENCES.txt` legend per part;
2. writes each character's identity lock (full when ≤ 3 characters are in the part, one-line otherwise;
   `BRICK_FULL_LOCK_MAX` changes that) plus their Never list;
3. attaches approved voice clips as Seedance audio references, or falls back to the DNA voice description;
4. gives Kling one hero/turnaround image per character (`<<<image_N>>>`), kept to 7 images.

Characters with no approved refs yet still work: they fall back to the lineup sheets, as before.

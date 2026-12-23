---
name: brick-sitcom-studio
description: Make fully local, AI-service-free 3D animated "brick-toy sitcom" episodes (blocky toy minifigures in a miniature diorama set) with Blender-as-a-Python-module, local Kokoro voices, generated music/SFX and ffmpeg. Use when the user wants new episodes, a new series, new characters or sets in this look, character sheets, or to render/re-render videos WITHOUT Higgsfield or any paid generator. Also makes a second, Higgsfield version of the same episode (prompt pack driven by Open Skydive on the user's Mac) so the user can compare A vs B and keep one. Includes the "Main Quest" season (6 episodes) as a working example.
---

# Brick Sitcom Studio (no Higgsfield, no cloud generators)

Everything is procedural and runs on a CPU: characters and sets are built from code in Blender, so
identities never drift between shots or episodes. Pipeline:

```
episodes/epNN.json ──voices.py──▶ OUT/timing.json + voice/*.wav     (Kokoro TTS, local)
                    ──director.py─▶ OUT/shots/sNN/####.png           (Blender Cycles, 12 fps stop-motion look)
                    ──assemble.py─▶ OUT/epNN.mp4                     (music, SFX, ducking, captions, HUD, titles)
```

## Setup (once per machine)
`bash scripts/setup.sh` → prints the venv python to use (`PY`). Needs Python 3.13 (bpy 5.x wheel, ~430 MB),
ffmpeg, sox. Kokoro model (~350 MB) downloads from GitHub releases into `~/.cache/brick-sitcom/models`.
In a cloud sandbox, pypi.org and github.com release assets must be reachable.

## Characters (do this before episodes): Character DNA + the forge
Every character is a DNA file, `characters/<ID>.json` (hair, printed face, every outfit layer with colours,
build/height, expressions, poses, voice, a `never` list of drift guards, and the Blender look). `cast.py` and
`dual.py` read it, so edit characters there. To create or upgrade one, follow `references/character-creation.md`:
```bash
python scripts/character_forge.py new ID "NAME" "brief"   # new character: fill in the DNA's TODOs
python scripts/character_forge.py pack ID|all             # staged Higgsfield prompt packs -> characters/ID/forge/
python scripts/character_forge.py add ID hero FILE        # approve each stage: hero, turnaround, expressions,
                                                          #   actions, details, lineup, test_clip, voice
python scripts/character_forge.py status | board          # progress table / characters/board.html
```
Approved refs are attached automatically to every lane-B episode pack (per character, with their identity lock,
Never list and voice), so do turnaround + expressions for the main cast first: they fix most drift.
When the user gives reference photos for a character, describe them in the DNA (camera-visible facts only),
then run the forge stages with those photos added to `refs_in/`.

## Make an episode
1. Plan: read `references/season-main-quest.md` (series bible) — or write a new bible for a new series.
2. Write `episodes/epNN.json` following `references/episode-format.md` (marks, acts, expressions, props,
   camera grammar). Validate: `PY scripts/director.py episodes/epNN.json OUT --check`.
3. Voices + timing: `PY scripts/voices.py episodes/epNN.json OUT` (shot lengths stretch to fit dialogue).
4. QA framing fast: `PY scripts/director.py episodes/epNN.json OUT --stills --preview` → `OUT/stills/sNN.png`
   (~2 s per shot). Look at every still; fix cameras/marks before the full render.
5. Render: `PY scripts/director.py episodes/epNN.json OUT` (~5–8 s/frame at 960×540 on 4 cores, 8 samples
   adaptive + denoise; ~45–60 min per 40 s episode). `--shots 3,4` re-renders only some shots.
6. Assemble: `PY scripts/assemble.py episodes/epNN.json OUT` → `OUT/epNN.mp4`.
   Batch: `scripts/render_season.sh SKILL_DIR OUT_ROOT PY ep01 ep02 …` (nohup it).

## Two outputs, then choose (A local vs B Higgsfield)

Every episode can come out two ways from the same episode JSON. The user picks the keeper.

| Lane | What | Where it runs |
|---|---|---|
| **A** local | this skill's Blender render (`render_season.sh`) | anywhere with the venv, incl. cloud sessions |
| **B** Higgsfield | Seedance 2.5 / Kling 4.5 prompts + both lineup sheets (`assets/sheet_A.png`, `sheet_B.png`), typed into higgsfield.ai by **Open Skydive** (github.com/Anil-matcha/open-skydive) driving the user's browser | the user's Mac only (needs a real screen) |

```bash
D=scripts/dual.py; ROOT=~/brick-sitcom
python3 $D where                       # which lanes this machine can run
python3 $D plan   $ROOT ep06           # B prompt pack + Open Skydive tasks, link A, build ROOT/compare.html
python3 $D render $ROOT ep06           # lane A here (BRICK_PY=<venv python> if not ~/.cache/brick-sitcom/venv)
# on the Mac: bash ROOT/ep06/dual/B_higgsfield/run_on_mac.sh   (or paste partN_seedance.txt by hand)
python3 $D add-b  $ROOT ep06 ~/Downloads/part1.mp4 ~/Downloads/part2.mp4   # parts are joined
python3 $D choose $ROOT ep06 A         # copies the pick to ROOT/final/ep06.mp4, records choices.json
python3 $D status $ROOT
```

- Episodes are ~40-47 s; Higgsfield caps a generation near 28-30 s, so `plan` splits B into parts at
  shot boundaries (real voice timing from `timing.json` when lane A has run).
- `run_on_mac.sh` runs `openskydive run --live --check-steps --provider claudecode:` (the user's
  Claude plan through the Claude Code CLI; override with `SKYDIVE_PROVIDER=`). Each task tells it to
  **stop and ask before Generate** (it spends Higgsfield credits); Esc twice stops Open Skydive.
  Task paths are filled in from the script's own folder, so the pack can be copied to the Mac.
- With the full Higgsfield connector in Claude, lane B can skip Open Skydive: send `partN_seedance.txt`
  and `partN_settings.json` straight to the generator.
- `compare.html` shows A and B side by side per episode with the keep command; it refreshes on every
  `plan` / `add-b` / `choose`.

## Files

- `scripts/dual.py`: the two-lane A/B planner and chooser; `assets/`: the user's lineup sheets (lane B references).
- `scripts/figure_hq.py` — the minifigure: Roblox/brick proportions (square flush arms, block legs, C-slot
  hands, rounded-cube head), sculpted hair (ellipsoid union → voxel remesh → smooth), clothing kit
  (open jacket + collar + flap pockets + striped hem/cuffs, notched-lapel blazer, cardigan with V-neck,
  apron, bow tie, tie, chef double-breasted), printed face (eyes w/ glints, brows, 10 mouths, blush, sweat,
  wrinkles), procedural materials (denim, tweed herringbone, knit, fabric, glossy ABS, hair grooves), robot.
- `characters/<ID>.json` — Character DNA (the cast's single source of truth); `characters/<ID>/refs/` approved
  reference images, test clip and voice; `characters/<ID>/forge/` generated prompt packs; `characters/board.html`.
- `scripts/dna.py` — loads DNA, builds identity locks and drift guards; `scripts/character_forge.py` — the staged
  character-creation workflow; `references/character-creation.md` — how to write DNA and run the forge.
- `scripts/cast.py` — the cast as lane A needs it (look spec + Kokoro voice + on-screen name), built from the DNA files.
- `scripts/brick_engine.py` — materials, primitives, the restaurant diorama (`build_restaurant`, named
  marks), day/night/doorway lighting, props.
- `scripts/director.py` — per-frame animation (acts, walking, lip flap, head look-at, expressions),
  camera grammar (sizes, moves, OTS), "fourth-wall" occluder hiding, rendering.
- `scripts/voices.py`, `scripts/assemble.py` — audio + final mix/overlays.
- `references/look-and-qa.md` — READ FIRST for Lane A: look bible (likeness, set, framing, HUD) and the 1-10 frame QA loop.
- `references/episode-format.md` — JSON spec; `references/season-main-quest.md` — series bible.
- `episodes/ep01…ep06.json` — Season 1 "Main Quest".

## Quality rules learned the hard way
- Match the user's character sheets side by side: render `character_sheet.py` at the reference's resolution and
  `vstack` it under the reference image. Reference proportions (x torso width): head ~0.85 incl. hair, torso ~1.05 tall,
  legs+shoes ~1.08, arms ~0.42 wide. Hair is one fused sculpt (crown as wide as the sides) — separate side blobs read
  as earmuffs. Kids keep an adult-size head (`"head": 1.38` with `"scale": 0.78`).
- Colour: the engine uses the Khronos PBR Neutral view transform (saturated toy plastic like the references).
  The bpy wheel's enum listing is broken, so colour settings are set directly with try/except (`BRICK_VIEW`, `BRICK_LOOK`).
- Mouth aliases (`sad` == `frown`) share objects: toggle visibility by object identity, never by key.
- Always check `--stills --preview` before a full render; booths can block faces (the occluder pass hides
  set pieces between camera and cast, but check anyway).
- Two characters on adjacent marks: set `dir` so the camera sees both faces rather than using `ots`.
- Kitchen-window shots: `{"on": "CHEF", "size": "medium", "height": 0.0, "aim": 0.4}`.
- Keep hair off the eyes in 3/4 view; render a head-turn test (`0°, -40°, -75°`) after changing hair.
- One HUD beat per episode; dialogue starts in shot 1; end on a close-up face.
- Character sheets (thumbnails, posts, design review): `PY scripts/character_sheet.py TEEN,MOM,GRANDMA,GRANDPA 64 sheet.png`.
  Compare against the user's reference art and iterate on `figure_hq.py` until it matches.

## New series / new look
Make new characters with `character_forge.py new` (or copy a DNA file and change clothing/colours/hair); add a new set function next to
`build_restaurant` (keep the `mark()` naming pattern) and point episodes at it. Keep the formula:
cold open line at 0 s → warm comedy → quest HUD → tonal flip to night → close-up sting.

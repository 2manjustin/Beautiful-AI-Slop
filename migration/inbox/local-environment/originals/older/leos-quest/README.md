# Leo's Quest

A multi-part vertical (9:16) animated series. Leo is a blocky toy-style character, and video-game
"quest" cards drive the story. Style reference: a 1080×1920 short with a wide 16:9 shot centered
in the frame, a blurred zoom of the same shot above and below, and a pop-up "MAIN QUEST … % COMPLETE"
card. The character, set and story here are original.

## Status (2026-12-20)

| Item | State |
|---|---|
| Part 1, 2D version (`leos_quest_part1.mp4`) | Done: 20 s, 1080×1920, 24 fps, no audio |
| Part 1, 3D version (`leos_quest_part1_3d.mp4`) | Done: 20 s, 1080×1920, 24 fps, no audio (Blender EEVEE, 48 samples; quest card on the right, over the poster) |
| Leo character file (`leo_character.blend`) | Done and verified (see below) |
| Audio | Not started (visuals only so far) |

## Part 1 story (20 s)

| Time | Shot | What happens |
|---|---|---|
| 0–3 s | Wide | Leo holds a "CHEF CHAMPIONSHIP" poster on a wooden pillar in a diner at night. The "LEO'S QUEST / PART 1" title pops in at the top. |
| 3–8 s | Poster close-up | He tapes both top corners, smooths the poster, then steps back. |
| 8–13 s | Medium | He turns to camera and smiles. The blue MAIN QUEST card "WIN THE CHEF CHAMPIONSHIP" counts 0→5%. He fist-pumps and looks determined. |
| 13–17.5 s | Wide | The orange SIDE QUEST card "WASH 300 DIRTY DISHES" appears. Three plate towers crash down, the camera shakes, and Leo panics with a sweat drop. |
| 17.5–20 s | Push-in | Slow zoom on his shocked face. "TO BE CONTINUED..." types on, then "PART 2 SOON". |

## Files

| File | Purpose |
|---|---|
| `render.py` | 2D renderer (Pillow), and shared code for both versions: quest cards (`hud`), vertical layout and title/ending text (`finish`) |
| `assets.py` | Makes `tex/` images (poster, night city, wall art) for the 3D scene |
| `scene3d.py` | Builds the whole 3D scene in Blender: set, Leo, props, lights, 5 cameras, all animation |
| `composite3d.py` | Turns the Blender frames (`frames3d/`) into the final vertical MP4 |
| `export_leo.py` | Saves Leo alone, in a neutral pose, as `leo_character.blend` plus `leo_preview.png` |
| `leo_character.blend` | The reusable character (60 objects in the `Leo_Character` collection, plus a `Preview` collection with a camera and lights) |

## Leo (character rig)

- **Whole character:** the root empty `Leo`. About 3 units tall (hair top ≈ 3.0), feet at z=0, facing −Y.
- **Head:** rotate the empty `head` (Z turns, X nods).
- **Arms:** each arm aims at its target empty (`armR_target`, `armL_target`). Move a target to pose that arm.
- **Mouths:** toggle visibility between `m_smile` (default), `m_det` (smirk), `m_neu` (neutral) and `m_shock` (open, with tongue).
- **Eyes:** `eye-1`/`eye1` are normal (default); `eyeS-1`/`eyeS1` are shocked.
- **Brows:** `brow-1`/`brow1`; rotating them on Y changes the mood.
- **Blink:** scale the normal eyes on Z, from 0.085 down to 0.01.
- **Extras:** `sweat` (drop), `tape_roll` (in left hand).
- **Materials:** plain Principled BSDF toy plastic, so the file needs no external textures.

The same notes are inside the .blend file as the text block `LEO_README`.

## How to render

Requirements: Python 3.12 with Pillow and NumPy, FFmpeg, and Blender 5.3 (EEVEE). Tested on an RTX 3070.

```powershell
python render.py leos_quest_part1.mp4                      # 2D version (~1 min)
python assets.py                                           # textures for 3D
& "C:\Program Files\Blender Foundation\Blender 5.3\blender.exe" -b --factory-startup --python scene3d.py -- --anim --samples 48
python composite3d.py leos_quest_part1_3d.mp4              # final 3D vertical video
& "C:\Program Files\Blender Foundation\Blender 5.3\blender.exe" -b --factory-startup --python scene3d.py --python export_leo.py
```

Test stills: `scene3d.py -- --stills 1.5,10.5 --samples 16`. With `PREVIEW=1,5,10` set, `render.py` or
`composite3d.py` writes PNG stills instead of a video.

## Known limits

- A thin seam shows at Leo's neck, below the head, in close shots.
- No audio yet.
- Generated folders (`frames3d/`, `stills3d/`) are rebuilt by the scripts and are not meant for Git.

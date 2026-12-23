# Render code: from a Blender scene to finished frames

> **New shots cannot be rendered from this folder alone.** 14 Blender helper modules, the textures and the scenes are not in this repository. The code here shows how it is done and is ready for the day they arrive. Existing finished frames can be assembled without it: `studio/pipeline/`.

> **The kits belong to one series.** `kits/` and `look/` build the cast, restaurant and light of Corner Booth to Yale. For another series reuse the queue (`tools/`), grading, checks, cameras and the way of working, and build a new cast and set.

**Where the complete kit is**
1. On the user's PC: `D:/AI slop for claude/project_backup/current_kit_2026-12-23/E4/` (8,540 files, about 2.1 GB). Take the whole folder; it loads through `kit_env.py`. Its own chat says this is the current one (CHAT-VIDEO-04, CHAT-VIDEO-16).
2. On GitHub: branch `kit/blender-video-kit` (452 MB, seen 2026-12-23 at 4f44a0a). Rendering code, scenes, textures, voices, 39 sounds, setup guide and code review. **Its own chat is still repairing and testing it, so it is not in `main` yet.** To use it, get that branch into its own folder and start with setup_and_render/README.md there.
3. More episode code, not run: `migration/inbox/local-environment/originals/main/project_backup/` (closes most of the gap in export 02).

The files here are the Episode 1 kit and the Episode 2 and 3 light code from export 02. Where the complete kit has a newer file, use the newer file.

## What is in this folder
All copies are byte for byte the originals (`SOURCES.json`). Nothing was rewritten, because Blender is not available here to test it.

| Folder | File | What it does |
|---|---|---|
| `kits/` | `figure_e.py` | Builds a figure of the cast. Needs Blender and the textures |
| | `act_kit.py` | Named poses, hands that really hold things, measured overlap check |
| | `set_kit.py`, `set_tex.py` | The restaurant as one room, moods, signs, the approved light |
| | `props_kit.py` | Props: cups, books, phones, signs, with grip points |
| | `cam_kit.py` | Cameras by name (wide, two_shot, close_up, insert), face light, `track.json` |
| | `hair_black.py` | Sculpted hair for Leo, Mom, Mei |
| | `texb.py` | Cuts faces and clothes from the lineup sheets into textures |
| | `shots.py` | Rebuilds the three benchmark pictures F1 to F3: the best worked example |
| | `finish_kit.py` | After rendering: grade, captions, check, encode. No Blender needed |
| | `sound_kit.py` | Makes sounds and music from code. No Blender needed |
| `look/` | `look.py`, `look.json` | The one switch for light and grade. Now `beauty_v3` |
| | `beauty_v3.py`, `beauty3.py` | The beauty light, and its Episode 3 moods |
| | `post3.py` | Episode 3 colour grades: morning, evening, night, kitchen, screen |
| | `ep3.py` | How Episode 3 was staged: a worked example |
| `tools/` | `gpu.sh`, `cpu.sh` | Queue: one graphics job at a time, four processor jobs |
| | `worker.py`, `layers.py` | Render one shot; locked camera = background once, then the moving layer |
| | `portable.py` | Packs a scene so another computer can open it |
| | `final3.py`, `farm.py` | Share final frames between the PC and MacBooks, check them, resume |
| | `still_mac.sh`, `to_d.py` | One still on a MacBook; move work folders to drive D safely |
| `covers/` | `cover.py`, `crop.py` | Cover text; one full-detail picture from a scene |
| `review/` | `crops.py`, `sheets.py` | Compare a design with the original; build reference sheets with ffmpeg |
| `base_older/` | 10 files | **Older versions** (design E) of modules the kits import. For reading only |
| here | `check_modules.py` | Lists what is missing on this computer |
| here | `check_assets.py` | Proves that copies still equal their originals |

`finish_kit.py` and `sound_kit.py` also exist, newer, in `studio/pipeline/lib/`. Use those for episodes; these two belong to the kit.

## Modules the code needs
`L` = `D:/AI slop for claude/render_work/swarm/look4`. `K` = the kit copy above, `motion/kit/`. `B` = `D:/AI slop for claude/project_backup/episode4_look/cast/kit/skill/scripts`.
The places are as reported by the chats on the PC, newest by date; nobody proved that each one is the version used.

| Module | In this repo | On the PC |
|---|---|---|
| `kit_env`, `studio_build`, `props_day`, `props_desk` | no | `K` |
| `move_kit` | no | `B` |
| `beauty`, `dress`, `post` | no | `L/BEAUTY/` |
| `ep2`, `acts_ep2`, `props_ep2`, `room2` | no | `L/E2_v2/` |
| `props_ep3` | no | `L/E3_v3/` |
| `farm3` | no | `L/farm3/` |
| `brick_engine`, `figure_b`, `figure_sculpt`, `hairshell`, `props_a` | older, `base_older/` | `B` |
| `newhair` | older; lacks `nainai()` | `B` |
| `room` | older; lacks `baked`, `painted`, `paper_mat`, `ungrade` | `B` |
| `grade_a` | older, `base_older/` | `K` |

Also missing: `tex/` and `assets/texb/` (faces, clothes, walls), `nainai.npz` (Grandma's hair), the frames `t44.5`, `t197.5`, `t211` that `texb.py` and `crops.py` read, `still_mac.py`, `workers.json` (holds a private address, never commit it), and every `.blend` scene.

    python studio/render/check_modules.py "D:/AI slop for claude/project_backup/current_kit_2026-12-23/E4"

## Fixed paths to change on another computer
| File | What is fixed |
|---|---|
| `look/ep3.py`, `covers/crop.py`, `tools/still_mac.sh`, `tools/to_d.py` | The work folder in the Windows temporary folder |
| `tools/gpu.sh` | Same; override with `GPU_DIR`. Temp folder on D |
| `tools/cpu.sh`, `tools/final3.py` | Temp folder and free-space test on D; Git Bash in `C:/Program Files` |
| `tools/farm.py` | Python folder; `<mac-user>@<mac-address>` is a placeholder |
| `kits/finish_kit.py` | Benchmark folder; override with `BRICK_FLOOR` |
| `kits/texb.py`, `set_tex.py`, `props_kit.py`, `finish_kit.py`, `covers/cover.py` | Windows fonts |
| `covers/cover.py` | Output folder on the user's desktop |

Switches: `BRICK_FLOOR` (benchmark folder), `BRICK_TARGET` (original frames), `LOOK` (look entry), `EP` (`ep03` or `ep04` for `final3.py`), `RES` and `SPP` (size and samples in `shots.py`), `GPU_TEST=1` (small test lane), `GPU_DIR`.
`worker.py` was written for 1920x1080 and stops on other colour settings. The vertical finals went through `final3.py`.

## Tested here on 2026-12-23 (Linux, no Blender)
- All 36 copied Python files parse; the 3 shell scripts pass `bash -n`.
- `finish_kit.finish()` and `check()` ran on a still; one `sound_kit` effect was made. Not listened to.
- `check()` passes 10 of the 12 approved stills. See `knowledge/production/grading.md`.
- **Not tested:** everything that needs Blender, Windows, a graphics card or a MacBook.

How to work with it: skill `render-shots`. Settings and speed: `knowledge/production/rendering.md`, `providers/blender.md`.

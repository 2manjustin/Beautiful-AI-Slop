# Rendering: quality, speed, safety

Measured on the user's PC (RTX 3070, 8 GB) and a MacBook M4 Pro. Not repeatable in the cloud. How to install and call it: `providers/blender.md`.

## Settings
| | Value |
|---|---|
| Final | 1080x1920, 24 fps, 48 samples, graphics-card denoise |
| Draft | small size, 16 samples, never shown as final |
| Locked camera | Background once at 160 samples, then only cast and props on top (32 samples allowed) |
| Colour | "Khronos PBR Neutral", exposure 0, gamma 1 |

Quality never drops to save time (approved, EXP-02-K-002).

## Speed
| Change | Result | Decision |
|---|---|---|
| Denoise on the graphics card (24 samples, old look) | 10.0 to 2.97 s a frame, difference 0.07 of 255 | keep; `denoising_use_gpu = True` |
| Layers for locked cameras | 2.9 to 1.6 s a frame | keep |
| 12 samples with threshold 0.05 | 1.74 s | flicker not checked: do not use |
| 8 samples with OptiX denoise | speckles, difference 1.03 | rejected |
| 1440 wide, enlarged | difference 1.04 | possible, never adopted |
| 1280 wide, enlarged | difference 1.14, softer | previews only |
| 720 lines | soft | rejected |
| Light tree off | faces change by 16 to 19 of 255 | rejected |
| Fewer bounces, fast prefilter, balanced denoise | visible loss | rejected |

The three differences come from the correction to EXP-04-K-040. The beauty look costs 7 to 14 s a frame on the PC, about 10 on the Mac.

## Keep the computer alive
- **One graphics job at a time.** Always through `gpu.sh`. Each job stops after 7 minutes, so render in slices.
- Up to 4 processor jobs through `cpu.sh`, 3 threads each. Build first, then render. Never put one queue inside the other.
- Wait below 12 GB free disk or 5 GB free memory. All new files, temp and cache go to drive D.
- Never run cleanup tools on that PC while work lies in the temporary folder.

## Resume without losing work
- Every frame is its own file. A restart skips frames that exist.
- Freeze a shot before its final: own folder with scene, code and a record. Never overwrite a passed folder.
- Do not change shared figure files while a final runs.
- Save scenes compressed and without automatic backups (`save_version = 0`).
- Damaged frames after a crash or copy are deleted and rendered again.

## Two computers
- Pack the scene with `portable.py`. Picture sequences such as talking faces are not packed by Blender and turn magenta on the other computer.
- Compare the same frame from both first. Limits: average difference under 1.0, colour shift under 0.25, worst patch under 4. Measured PC against Mac: 0.15.
- Check the frames where one computer took over from the other for a jump.
- The Mac's address is private and never goes into the repo.

Tools: `studio/render/tools/`. Longer history: `migration/inbox/export-02/originals/plans/REVIEW_LOG.md`.

## Small Blender techniques (EXP-07, Blender 5.3.1, simple test scene)
- `action.fcurves` can be missing: use `bpy_extras.anim_utils.action_get_channelbag_for_slot(action, action_slot).fcurves`.
- Hiding a parent does not hide its children: switch face parts through all children.
- One camera per timeline marker, and Blender cuts by itself.
- After saving a character file, reopen it in a new Blender process and check object count, leftover animation, visible faces and missing pictures.
- Render to numbered PNG files, never straight to video.

## Two computers
Same test frame on the PC and the MacBook: difference 0.15 of 255 (LOC-K-004). Split by whole shots, compare one frame first (LOC-W-002).

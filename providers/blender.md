# Blender (free, runs on the user's computers)

**Status: in use.** Makes every picture of the series. Free, local, no account. Not available in cloud sessions, so new pictures need a session on the user's PC.

| | |
|---|---|
| Version | Blender / `bpy` 5.3.1, Cycles renderer (EXP-02, EXP-04) |
| Python | 3.13, own environment at `C:/Users/<user>/.cache/brick-sitcom/venv` |
| PC | RTX 3070 with 8 GB, OptiX |
| MacBook | M4 Pro, Metal, Blender app, reached over SSH |
| Our code | `studio/render/`; the complete kit is on the PC, see `studio/render/README.md` |
| Settings, speed, safety | `knowledge/production/rendering.md` |

## Know before you use it
- Always start graphics jobs through `studio/render/tools/gpu.sh`: one at a time.
- Set `cycles.denoising_use_gpu = True`. The first engine lacks it and is three times slower.
- Pictures inside a scene can be packed, picture sequences cannot. Use `portable.py` for another computer.
- A clean start (`--factory-startup`) avoids surprises from personal settings.
- Installing or updating Blender on the user's PC needs their go-ahead.

## Not tested
Other Blender versions. The kit relies on names that may change between versions; keep 5.3.1 until a test picture from a new version matches.

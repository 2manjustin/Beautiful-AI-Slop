# Set up a computer and render

Start here on a new computer. You need Windows with an NVIDIA card, or a Mac with an Apple chip.

1. Follow `SETUP.md`, steps 1 to 5.
2. Run `python check_setup.py`. It must end with `READY`.
3. Look into a scene: `python render_one_frame.py ../blender-kit/scenes/places/restaurant_room.blend --check`
4. Make one small test picture: the same command, but with a file name and `--low` instead of `--check`.

| File | What it does |
|---|---|
| `SETUP.md` | Installing, approved picture settings, measured speeds, two computers, queues, traps |
| `PATHS.md` | Every fixed path of the old PC in the code, and what to put there |
| `requirements.txt` | The exact package versions |
| `check_setup.py` | Says OK, NOTE or MISSING for everything needed. Never renders |
| `render_one_frame.py` | Looks into a scene (`--check`) or renders one frame |
| `find_paths.py` | Writes `PATHS.md` again after the code has changed |
| `kit_files.txt` | List of the kit files that `check_setup.py` compares with |
| `queue/gpu.sh`, `queue/cpu.sh` | Waiting lines for heavy jobs. Unchanged copies from 23 December 2026 |
| `studio_farm/` | Shares a render between the PC and a Mac. The current version; `blender-kit/scripts/render_farm` is older |

If a kit file is changed on purpose, `check_setup.py` shows a NOTE for it. That is not a fault.

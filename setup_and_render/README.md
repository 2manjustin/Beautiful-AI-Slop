# Set up a computer and render

Start here on a new computer. You need Windows with an NVIDIA card, or a Mac with an Apple chip.

1. **First day:** follow `FIRST_DAY.md`. One page, from an empty computer to a built example shot.
2. On a Mac read `MAC.md` first.
3. Everything in detail: `SETUP.md`.

All commands start in the top folder of the repository.

| File | What it does |
|---|---|
| `FIRST_DAY.md` | The shortest way to a first built shot |
| `MAC.md` | What works on a Mac, what does not, what to do instead. Not tested on a Mac |
| `SETUP.md` | Installing, approved picture settings, measured speeds, two computers, queues, traps |
| `PATHS.md` | Every fixed path of the old PC in the code, and what to put there |
| `requirements.txt` | The exact package versions |
| `check_setup.py` | Says OK, NOTE or MISSING for everything needed. Never renders |
| `render_one_frame.py` | Looks into a scene (`--check`) or renders one frame |
| `mac_fonts.py` | Mac only: gives the kit the fonts it asks for |
| `find_paths.py` | Writes `PATHS.md` again after the code has changed |
| `kit_files.txt` | List of the kit files that `check_setup.py` compares with |
| `queue/gpu.sh`, `queue/cpu.sh` | Waiting lines for heavy jobs. Unchanged copies from 23 December 2026 |
| `studio_farm/` | Shares a render between the PC and a Mac. The current version; `blender-kit/scripts/render_farm` is older |

If a kit file is changed on purpose, `check_setup.py` shows a NOTE for it. That is not a fault.

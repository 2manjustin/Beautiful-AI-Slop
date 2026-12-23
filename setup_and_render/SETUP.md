# Setup and rendering

Words used here: **measured** = we timed or compared it. **Read** = taken from logs or code. **Not tested** = should work, nobody tried.

## The computer everything was made on (measured 23 December 2026)

| Part | Version |
|---|---|
| System | Windows 10 Pro, 32 GB memory, 12 processor threads |
| Card | NVIDIA GeForce RTX 3070, 8 GB, driver 610.47 |
| Python | 3.13.17, 64 bit |
| Blender | 5.3.1 as a Python package (`bpy` 5.3.1). No Blender window is needed |
| Main packages | numpy 2.5.5, pillow 13.0.0. All others are in `requirements.txt` |
| ffmpeg | 9.1 full build from gyan.dev, installed with winget (`Gyan.FFmpeg`). The code finds it through PATH |
| Shell for `.sh` files | Git Bash |
| Second computer | MacBook M4 Pro, 24 GB (read), with the normal Blender 5.3.1 app |

## Prepare a new computer

Only want the shortest way? Follow [FIRST_DAY.md](FIRST_DAY.md). On a Mac read [MAC.md](MAC.md) too.
Plan about 5 GB of free space for the start (repository 1.4 GB, Python packages 0.9 GB), and at least 12 GB more before you render.

**Step 1. Programs.**

Windows: open PowerShell (Start menu, type `powershell`) and write:

    winget install -e --id Git.Git
    winget install -e --id Python.Python.3.13
    winget install -e --id Gyan.FFmpeg

Also install the driver of your NVIDIA card (nvidia.com, Drivers). Then **close the window and open a new one**, or the programs are not found.
Git also brings **Git Bash**, a second kind of command window. Some guides need it; they say so.

Mac: see [MAC.md](MAC.md), part 1.

**Step 2. Get this repository.** Go to a drive with space first (`cd D:\` or `cd C:\`).

    git clone https://github.com/2manjustin/Beautiful-AI-Slop
    cd Beautiful-AI-Slop

A window may ask you to log in to GitHub.
You have the right version when `TOOLBOX.md` is there.

**Step 3. A separate Python for this project.** It must be Python 3.13. Version 3.12 is refused by `bpy` (that is Blender as a Python package).

Windows (PowerShell), in the folder of this repository. No drive D? Write `C:\brick\venv` everywhere:

    py -3.13 -m venv D:\brick\venv
    D:\brick\venv\Scripts\python.exe -m pip install -r setup_and_render\requirements.txt

Mac:

    python3.13 -m venv ~/brick/venv
    ~/brick/venv/bin/python -m pip install -r setup_and_render/requirements.txt

This install was not tried on an empty computer. The versions are the ones that work here.
If pip cannot find `bpy`, add this at the end of the same line (Blender's own package page, not tried either):
`--extra-index-url https://download.blender.org/pypi/`

**Step 4. Make `python` mean this Python.** Do this in **every new window**. All guides rely on it.

| Window | Command |
|---|---|
| PowerShell | `$env:Path = "D:\brick\venv\Scripts;$env:Path"` |
| Git Bash | `export PATH="/d/brick/venv/Scripts:$PATH"` |
| Mac Terminal | `source ~/brick/venv/bin/activate` |

Test: `python -c "import sys; print(sys.executable)"` must show the `brick` folder.
Do not use `Activate.ps1`: a new Windows refuses to run it. Some guides write `PY` instead of `python`; it is the same program.

**Step 5. Check.**

    python setup_and_render/check_setup.py

The last line must be `READY`. `MISSING` has to be repaired. `NOTE` is only information.

**Step 6. Look into a scene.** This does not render.

    python setup_and_render/render_one_frame.py blender-kit/scenes/places/restaurant_room.blend --check

**Step 7. Choose the work folder.** Everything big goes there. Write the file `paths.local.json` in the folder `pipeline` with your own folder, using `/`:

    {"work": "D:/video_work"}

`python pipeline/paths.py` shows the result. Without this file it is the folder `work` inside `pipeline`.

**Step 8. Build the example shot.** This does not render. It takes about half a minute.

    python -X utf8 pipeline/scenes/build_scene.py pipeline/scenes/examples/leo_alone.json D:/video_work/first_shot

It must say `CHECK RESULT: PASS`.

**Step 9. One small test picture, then one at full quality.** This uses the graphics card. Skip it while production is paused.

    python setup_and_render/render_one_frame.py blender-kit/scenes/finished_shots/episode4_h2.blend test.png --frame 20 --low
    python setup_and_render/render_one_frame.py blender-kit/scenes/finished_shots/episode4_h2.blend full.png --frame 20 --samples 48

The render part of this script has **not been run yet**, because rendering was paused when it was written. `--check` was tested on all nine scenes. The picture is raw: the final colour finish is a separate step (`blender-kit/scripts/beauty`).

**Step 10. A Python that listens** (only when you get to voices). The free program Whisper finds the time of every word. Give it its own Python:

    py -3.13 -m venv D:\brick\words
    D:\brick\words\Scripts\python.exe -m pip install openai-whisper==20250625 numpy

Then add it to `paths.local.json` in the folder `pipeline`:

    {"work": "D:/video_work", "words_python": "D:/brick/words/Scripts/python.exe"}

Not tried on an empty computer. Making new voices needs more: `../voice/MODELS.md`.

**What next?** `../new_episode/README.md` for the order of work, `../pipeline/README.md` for the programs.

### Only for the old programs

You do not need this for a new episode.
- **`studio.py`** (`blender-kit/E4/shots/kit/studio.py`): copy the folder `setup_and_render/studio_farm` into `blender-kit/E4/shots/kit/`. Without it `studio.py` does not start rendering jobs. In that copy, save `config.example.json` as `config.json` and fill it in. A shot with a `clip` entry also needs `ep1_clips.py` from `blender-kit/scripts/shot_examples/episode2_modules/`, beside `studio.py`.
- **Fixed paths.** Much old code still names folders of the old PC. Look up the file you want to run in `PATHS.md`.

### With the Blender app (no Python packages needed)

    /Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup -P setup_and_render/render_one_frame.py -- SCENE.blend --check

This is how the Mac rendered the episodes. `render_one_frame.py` itself was only tested on Windows.
The app is enough for looking and rendering. **Building** a shot needs the Python of step 3, because the app has no Pillow (assumed).

### Scenes that can be rendered as they are

`--check` result on 23 December 2026 (measured):

| Scene | Ready? |
|---|---|
| All nine scenes in `scenes/` | Yes, nothing missing (checked by opening each one) |

Keep the `..._seq` folders beside the `.blend` files: they hold the talking-face pictures. Blender does not pack picture sequences into the file. Without them the faces come out magenta, and `render_one_frame.py` refuses to render.

`restaurant_room` and `episode4_cast` are saved with 12 frames per second. Set 24 before you animate in them.

## Approved picture settings

| Setting | Value |
|---|---|
| Engine | Cycles, on the graphics card (Windows: OptiX, Mac: Metal) |
| Size | 1080 x 1920, upright |
| Samples | **48** for finals. The scenes are saved with 32; the render scripts raise it |
| Noise limit | 0.03 |
| Noise cleanup | OpenImageDenoise, **on the graphics card** (`denoising_use_gpu = True`) |
| Light bounces | 5 in total, 3 diffuse, 2 glossy, 8 transparent. One finished scene, `episode2_s1`, has 8 in total |
| Light tree | On. Never turn it off |
| Speed of the film | 24 frames per second |
| Colour view | `Khronos PBR Neutral`, exposure 0, gamma 1 |
| Noise pattern | Changes with every frame (`use_animated_seed`) |
| Between frames | Scene stays loaded (`use_persistent_data`) |

`studio_farm/worker.py` stops when a final is asked for with less: under 1080 on the short side, under 48 samples with a moving camera, or under 32 with a still camera. Episodes 2 to 4 always asked for 48.
For tests: half size with 32 samples (stills), or quarter size with 12 samples (movement).

## Speed

### What helped (measured on the RTX 3070, tea scene, 1920 x 1080)

| Setting | Seconds per frame | Difference from the reference (of 255) | Decision |
|---|---|---|---|
| 24 samples, cleanup on the processor | 10.0 | reference | old |
| 24 samples, cleanup on the card | 3.0 | 0.07 | **use** |
| Still camera: background once with 160 samples, then only the moving part with 16 | 1.6 instead of 2.9 | no visible loss | **use for still cameras** |

The background trick is in `studio_farm/layers.py`. It is used for a still camera and more than 8 frames. A moving camera needs whole frames.

### What was rejected

| Idea | Result |
|---|---|
| OptiX cleanup with 8 samples | 1.22 s, but speckles |
| 1280 x 720 | 1.1 s, but soft. Fine for previews |
| Light tree off | Faster, but light on faces changed by 16 to 19 of 255 |
| Fewer bounces, fast prefilter, balanced cleanup | Rejected in the tests. The notes keep no single numbers |
| 12 samples, noise limit 0.05 | 1.74 s, difference 0.60. Never checked for flicker in motion, so **not approved** |
| 1440 wide, 16 samples | 1.34 s. Not chosen |
| Two renders on one card at once | Each runs at about half speed. Nothing is won |

### Real speed of the finals (read from the render logs)

1080 x 1920, 48 samples, full look. Middle value of all batches, in seconds per frame:

| Episode | PC (RTX 3070) | Mac (M4 Pro) |
|---|---|---|
| 2 | 8.7 | 14.1 |
| 3 | 8.6 | 10.5 |
| 4 (unfinished) | 11.2 | 15.8 |

- With loading, copying and waiting, Episode 3 took 13.2 s (PC) and 14.6 s (Mac) per frame.
- The richer look costs time: 7.4 s instead of 4.9 s per frame (12 frames of one shot, PC).
- Older notes say 1.6 s (PC) and 2.5 s (Mac). That was the simple tea scene. Do not plan with it.
- Rough plan: 1,000 frames take about 3.7 hours on the PC alone at 13.2 s per frame.

## Two computers

Both computers give the same picture: the difference was 0.15 of 255 (measured). Each new look must still pass a comparison first. `final3.py` allows an average difference under 1.0.

**Which code?**
- **`pipeline/render/`: use this for new episodes.** Its README has a part "A second computer". It has only been tested with stand-in pictures.
- `setup_and_render/studio_farm/`: the worker the pipeline was made from. Its `farm.py` runs only on Windows. `farm.py` shares jobs, `worker.py` renders, `layers.py` does the background trick, `portable.py` packs a shot.
- `blender-kit/scripts/render_farm3/`: the service for whole episodes. `final3.py` is the command, `farm3.py` talks to the computers, `workers.json` lists them. **It does not run from this repository alone.** It needs `studio_farm`, the look files and the folders of Episodes 2 to 4. Use it as a model.
- `blender-kit/scripts/render_farm/`: the first, older version.

**Prepare the Mac.**
1. Install Blender 5.3.1 in Applications. It must be the same version as on the PC.
2. Turn on Remote Login in the Mac's settings (General, Sharing).
3. On the PC make a login key (`ssh-keygen -t ed25519`). Put the line from the `.pub` file into `~/.ssh/authorized_keys` on the Mac. Never write a password into a file.
4. Write the address only into your own `farm.local.json` in the folder `pipeline/render` (for the old `studio_farm`: `config.json`): `<REDACTED:MAC_USER>@<REDACTED:MAC_ADDRESS>`. Do not put that file into the repository.
5. Test: `ssh <REDACTED:MAC_USER>@<REDACTED:MAC_ADDRESS> "/Applications/Blender.app/Contents/MacOS/Blender --version"`

**How work is shared.** The PC sends a packed shot, the Mac renders a batch, the PC fetches the pictures. In `final3.py` the PC takes 8 frames at a time and the Mac 12. One works from the front of a shot, the other from the back. Missing or damaged frames are done again.

**Rules that saved us trouble.**
- Pack every shot with `portable.py`. Otherwise faces are magenta on the other computer.
- Keep the Mac on its charger and awake (`caffeinate` is in the scripts). Battery and weak Wi-Fi caused dropouts.
- Give every build its own folder name. Never write over a build that passed. One was lost that way.

## Waiting lines: `gpu.sh` and `cpu.sh`

**New episodes do not need them:** the pipeline has its own line, `python pipeline/render/card.py`, on Windows and Mac. The two do not know each other. Never use both at the same time.

They stop many jobs from fighting over one computer. Run them in Git Bash on Windows; they will not run on a Mac.

    bash gpu.sh COMMAND               one heavy card job at a time
    GPU_TEST=1 bash gpu.sh COMMAND    a small test, goes before the finals
    bash cpu.sh COMMAND               at most 4 processor jobs, 3 threads each, low priority

- A job is stopped after 7 minutes. Write jobs so that they skip finished frames, then simply start them again.
- A lock older than 8 minutes counts as dead and is removed.
- Build first with `cpu.sh`, then render with `gpu.sh`. Never put one inside the other.
- Exit code 75 = waited too long. 124 = stopped after 7 minutes.

**Change before use** (they are unchanged copies):
- `gpu.sh`, line 4: set the variable `GPU_DIR` to your own folder. Otherwise it uses an old folder on drive C.
- Both, line 2: the folder for temporary files. It is fixed to a folder of the old PC.
- Both: `df -Pk /d` measures drive D. Change `/d` if you work on another drive.

## Memory limits

| Limit | Value | Where from |
|---|---|---|
| Free disk | The queues wait below 12 GB | in the code |
| Free PC memory | `cpu.sh` waits below 5 GB | in the code |
| Second small test beside a final | Only with 4,000 MB free on the card and 6 GB in the PC | in the code |
| Voice model on the card | 4.9 GB for one line, 6.5 GB for three at once | measured |

So on an 8 GB card, do not make voices while a final renders. It made each frame many times slower.

## Things that look like a freeze, and real traps

- **Nothing happens, no error.** Look at the disk first. A big file copy on a slow drive made loading crawl. A restart loses the progress.
- **A queue seems stuck.** It may be waiting for disk space or memory. `gpu.sh` prints a line only for disk space.
- **No new pictures and an idle card.** Then the job really has ended. Start it again; finished frames are skipped.
- **Do not change kit files during a render.** Every shot loads them when it starts, so the look can change between shots.
- **Do not keep work in a temporary folder.** Windows can empty it.
- **Old pictures under a new name.** Check the file times before you judge a picture.
- **ffmpeg subtitles.** The filter needs a plain file name. Run it from the output folder.
- **Orange light turns skin brown,** and a lamp close to the set burns faces out. Change the light, not the skin.

# Using the toolbox on a Mac

**NOT TESTED ON A MAC.** This page comes from reading the code. Only the font problem and its repair were imitated on Windows.
One thing is known from the old logs: a MacBook M4 Pro rendered finished scenes of Episodes 2 to 4 with the Blender 5.3.1 app.
You need a Mac with an Apple chip (M1 or newer).

## 1. First day on the Mac

Open Terminal. If `brew` is unknown, install it from brew.sh first.

    brew install git gh python@3.13 ffmpeg
    gh auth login
    cd ~
    git clone https://github.com/2manjustin/Beautiful-AI-Slop
    cd Beautiful-AI-Slop
    python3.13 -m venv ~/brick/venv
    source ~/brick/venv/bin/activate
    python -m pip install -r setup_and_render/requirements.txt
    python setup_and_render/mac_fonts.py
    python setup_and_render/check_setup.py
    python -X utf8 pipeline/scenes/build_scene.py pipeline/scenes/examples/leo_alone.json ~/video_work/first_shot

- `check_setup.py` must end with `READY`, the last command with `CHECK RESULT: PASS`.
- To see the shot, install the Blender **5.3.1** app from blender.org and open `~/video_work/first_shot/leo_alone.blend`.
- In every new window: `cd ~/Beautiful-AI-Slop` and `source ~/brick/venv/bin/activate`.
- If pip finds no `bpy` for your Mac, try the extra line in [SETUP.md](SETUP.md), step 3. If that fails too, build on Windows and use the Mac only for rendering (part 4).

## 2. What should work, and what does not

| Part | On a Mac | Instead |
|---|---|---|
| Building shots (`pipeline/scenes`, `new_episode`, `characters_and_sets`) | Stops with `cannot open resource` when it draws a book, sign or screen: the code asks for `C:/Windows/Fonts` | Run `mac_fonts.py` once |
| Some old room texts (`set_ep2.py` to `set_ep5.py`, `brick_engine.py`, `dress.py`) | No stop, but they use a plain default font. Chinese signs may be empty | Build these on Windows |
| Rendering (`render_one_frame.py`, `render_template.py`, `pipeline/render`) | Should work. The code chooses Metal, Apple's way to use the graphics chip | Compare one frame with the PC first |
| Waiting line of the pipeline (`pipeline/render/card.py`) | Should work, it has its own Mac part | |
| `setup_and_render/queue/gpu.sh`, `cpu.sh` | **Do not work.** They need `nvidia-smi`, `/proc/meminfo`, `timeout` and drive `/d` | `python pipeline/render/card.py -- PROGRAM` |
| `setup_and_render/studio_farm/farm.py` | **Does not work.** It starts `ssh.exe` and is made for the PC | `pipeline/render/farm.py` |
| Sound, mix, captions (`pipeline/sound_and_checks`) | Should work. Captions use Arial Bold, so lines can break in other places | Make the final film on Windows |
| Word times (Whisper) | Should work, on the processor | SETUP.md, step 10, with the Mac commands below |
| New voices (`voice/tools/make_line.py`, `design_voice.py`, `--make-voices`) | **Do not work.** The code asks for `cuda:0`, which means an NVIDIA card | Make voices on the PC, copy the `.wav` files, use `build_audio.py 5 --use LINE FILE` |
| Angry guide (`voice/tools/convert_acting.py`) | Should work, it uses the processor. It is of little use without the voices above | PC |
| Checks in `quality/tools` | Should work, except one | |
| `quality/tools/film_check.py` | **Stops when it reads captions**, also with `--quick`: it needs PowerShell and `ocr.ps1`, the text reader of Windows | Run it on Windows, or use `pipeline/sound_and_checks/check.py` and read the captions yourself |
| Covers (`story_and_publishing/covers/code`) | Ask for `C:/Windows/Fonts/impact.ttf` | `mac_fonts.py` brings Impact too |
| Everything in `blender-kit/scripts`, `voice/originals`, `quality/originals` | Written for the old PC | Only for reading |

## 3. Commands that look different

| In the guides | On the Mac |
|---|---|
| `PY`, `python -X utf8` | `python -X utf8`, after the `source` line |
| `D:/video_work` | `~/video_work`. In `paths.local.json`: `{"work": "~/video_work"}` |
| `$env:NAME="value"` (PowerShell) | `export NAME="value"` |
| Git Bash | Terminal |
| `TMP`, `TEMP` | `TMPDIR`. You can leave it out |
| `D:/brick/words/Scripts/python.exe` | `~/brick/words/bin/python`, but write the full path (`/Users/...`) in `paths.local.json` |

The word-time Python: `python3.13 -m venv ~/brick/words`, then `~/brick/words/bin/python -m pip install openai-whisper==20250625 numpy`.

## 4. Best use today: the Mac helps the PC

The PC builds, speaks and finishes. The Mac only renders. It then needs just the Blender 5.3.1 app, no Python and no fonts:
letters are already pictures inside the packed scene.
Set it up with [SETUP.md](SETUP.md), part "Two computers", and `../pipeline/README.md`, part "A second computer".

Keep the Mac on its charger. For a long render started on the Mac itself, put `caffeinate -is` before the command, so it does not sleep.

## 5. The first three things to try

1. Part 1, up to `CHECK RESULT: PASS`.
2. Look at the book in that shot: its letters are Georgia instead of Cambria.
3. When rendering is allowed again: one frame on the PC and the same on the Mac, side by side. Old measurement: 0.15 of 255 apart.

Then write here what really happened.

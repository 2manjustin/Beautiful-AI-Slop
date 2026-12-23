# First day: from an empty Windows computer to a built example shot

You need Windows with an NVIDIA card and about 7 GB of free space. On a Mac use [MAC.md](MAC.md), part 1.
No drive D? Write `C:` instead of `D:` everywhere. Copy the grey lines one by one.

**1. Install the programs.** Open PowerShell (Start menu, type `powershell`):

    winget install -e --id Git.Git
    winget install -e --id Python.Python.3.13
    winget install -e --id Gyan.FFmpeg
    winget install -e --id BlenderFoundation.Blender --version 5.3.1

Install the driver of your card from nvidia.com. **Close PowerShell and open it again.**

**2. Get the toolbox.** Log in to GitHub if a window asks for it.

    cd D:\
    git clone https://github.com/2manjustin/Beautiful-AI-Slop
    cd Beautiful-AI-Slop

**3. Make its own Python.**

    py -3.13 -m venv D:\brick\venv
    $env:Path = "D:\brick\venv\Scripts;$env:Path"
    python -m pip install -r setup_and_render\requirements.txt

**4. Check.** The last line must be `READY`. `NOTE` lines are fine.

    python setup_and_render\check_setup.py

**5. Build the example shot.** Half a minute. Nothing is rendered.

    python -X utf8 pipeline\scenes\build_scene.py pipeline\scenes\examples\leo_alone.json D:\video_work\first_shot

Good: `CHECK RESULT: PASS` and a line that starts with `BUILT`.

**6. See it.** Double-click `D:\video_work\first_shot\leo_alone.blend`. In Blender: View > Cameras > Active Camera. Space plays it.

**Next time**, in every new window: `cd D:\Beautiful-AI-Slop` and the `$env:Path` line of step 3.
**Problem?** Read [SETUP.md](SETUP.md). **Go on:** [new_episode](../new_episode/README.md). Steps 1 to 4 were not tried on an empty computer; step 5 was tested.

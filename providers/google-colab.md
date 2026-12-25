# Google Colab (free version)

**Allowed by the user** (2026-12-24 and 25: "lets make s etup with google co lab", "alright lets use ghoogle colab now"). Free version only, never buy units. One project uses it at a time; ask the coordinator for a turn.

## Measured on 2026-12-25 (five Episode 7 frames, 1080x1920, 48 samples)
| | Colab, Tesla T4 | The user's PC |
|---|---|---|
| Seconds per frame | about 34 | about 9 |
| First frame with loading | 3.5 min | not compared |

The pictures match the PC: average difference 0.03, colour shift up to 0.001, worst patch 1.0 (limits 1.0, 0.25, 4). So frames from both may be used in one film.

## Good for
Whole shots on the side while the PC's card is busy. Not for quick tests or anything urgent.

## How
- Google's tool `colab-mcp` is installed on the PC. It opens a notebook in the browser and can write and run cells. It cannot add files.
- Blender is installed there as `bpy` 5.3.1 from PyPI. First switch on Runtime, Change runtime type, T4 GPU: switching wipes uploaded files.
- The user adds one zip by hand (folder icon, upload button). "Upload notebook" takes only `.ipynb`. A cell with `files.upload()` blocks every cell after it while it waits.
- Files in the notebook go to Google: ask the user before each kind of file.

## Limits (Google's FAQ, read 2026-12-24)
At most 12 hours a session, a graphics card is not guaranteed, idle machines are closed. No remote control, no render farm workers, no second account to get around limits.
https://research.google.com/colaboratory/faq.html

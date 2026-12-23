# Toolchain evaluation (free / open-source only)

Rules:

- No purchases. No paid services or subscriptions without the owner's explicit approval.
- Free trials and promotional credits are **not** counted as a permanent solution.

| Job | Chosen | Licence / cost | Status here | Alternatives considered |
|---|---|---|---|---|
| 3-D modelling, rigging, animation, layout | **Blender 4.0.2** (Ubuntu apt) | GPL, free | Used for everything | Blender 4.2 LTS from blender.org (free, adds Cycles + OIDN; recommended on the production PC) |
| Rendering | **EEVEE** (Blender) | GPL, free | Works headless under `xvfb-run` on CPU (llvmpipe). Timings are in the README. | Cycles: this Ubuntu build lacks OpenImageDenoise, so it is impractical here. It is fine with the blender.org build plus a GPU. |
| Scripting | Python 3.12 (Blender) and system Python 3 | PSF, free | Used | — |
| Video encode, mux, captions, transitions | **ffmpeg 6.1** with libass and xfade | LGPL/GPL, free | Used | — |
| Text-to-speech (placeholder) | **espeak-ng 1.51** | GPL, free | Used. Robotic but intelligible. | **Piper TTS** (MIT, free, natural voices; not tested here). Recorded voice-over (best). |
| Lip-sync visemes | Built-in aligner: espeak phonemes distributed over the voiced segments | Ours | Used | **Rhubarb Lip Sync** (MIT, free). Supported through the `RHUBARB` env var. Downloading worked, but running the binary was blocked by this session's sandbox policy, so it is **untested**. |
| Motion analysis | OpenCV (opencv-python-headless) and numpy | Apache-2 / BSD, free | Used | — |
| Image composition (sheets, atlases) | Pillow | HPND, free | Used | — |
| Versioning of binaries | git-lfs | MIT, free | Installed. `.gitattributes` covers `.blend`, `.png`, `.mp4` and `.wav`. | — |
| Music | Procedural placeholder beds (`pipeline/audio.py`) | Ours | Used | Licensed music, or CC0 / CC-BY libraries chosen by the owner |

## Hardware guidance

- **Minimum (proven):** 4 CPU cores, 15 GB RAM, no GPU. It runs everything, slowly:

  | Quality | Time per frame |
  |---|---|
  | draft | ≈ 2.4 s |
  | preview | ≈ 8.5 s |

- **Recommended:** any desktop with a discrete GPU, Blender 4.2 LTS from blender.org, and EEVEE Next or Cycles. Expect EEVEE preview at well under 1 s per frame.
- **Disk:** each character `.blend` is a few MB. Frames are temporary and are not committed.

## Connected services: what they are and are not used for

- **Higgsfield** (read-only connector in this session). Used to list and download the owner's existing generations and the model catalogue. It **cannot** generate here. The engine never calls it.
- **No other service is required.** The engine runs offline once installed.

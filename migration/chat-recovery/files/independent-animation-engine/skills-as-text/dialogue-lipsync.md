---
name: dialogue-lipsync
description: Generate dialogue audio (placeholder TTS or recorded VO), viseme timing and lip-sync on the decal mouths.
---

# dialogue-lipsync

## Purpose
Characters speak in sync with audio using the 9-viseme mouth set.

## When to use
Any scene with dialogue.

## Inputs
Scene `dialogue` [{t, char, text, audio?}], canon/voices.json.

## Outputs
OUTDIR/audio/*.wav, visemes.json (per-line viseme timing), mix.wav, captions.srt.

## Dependencies
espeak-ng (placeholder voices), ffmpeg; optional Rhubarb (set RHUBARB=/path/to/rhubarb) - not tested here.

## Workflow
1. produce.py synthesises each line (or loads `audio`), loudness-normalises, computes visemes, checks overlaps.
2. Blender keys mouth_u/v per viseme; expressions resume after each line (`expression_after`).
3. For real VO: record per line, set `audio` on the line; timing comes from the file.

## Commands
```bash
python3 scripts/produce.py SCENE.json --quality draft --still 200   # runs TTS+visemes, checks overlap, renders one frame
```

## Examples
SC02: CHAR_03 at 7.0 s 'It's late, sweetheart. You worked so hard.' (~4.0 s), CHAR_01 at 11.3 s 'Thanks, Grandma. Just one more page.' (~3.0 s).

## Verification
visemes.json covers each line; mouth closes (X) between lines; captions.srt matches audio.

## Common mistakes
Treating espeak voices as final; overlapping lines.

## Troubleshooting
Mouth not moving → visemes.json not passed (produce.py does it; render_scene needs --visemes). Rhubarb ignored → RHUBARB env var not set or binary not executable.

---
name: scene-writing
description: Turn a script beat into a scene JSON (blocking, performance, dialogue, audio, shots) and validate it - the storyboarding step of the pipeline.
---

# scene-writing

## Purpose
The scene file is the single editable source for a shot sequence; everything else is generated from it.

## When to use
Every new scene; any change of timing, staging or coverage.

## Inputs
Script beat, configs/scene.schema.json, environment marks, motion/camera/lighting libraries.

## Outputs
episodes/<EP>/scenes/<SCENE>.json.

## Dependencies
python3.

## Workflow
1. Copy the closest existing scene (SC01 = celebration/pull-out, SC02 = quiet dialogue).
2. Block characters at marks or explicit pos/heading; props on surfaces.
3. Write performance events in time order per character; leave room for slow walkers.
4. Dialogue: one line at a time; produce.py refuses overlapping lines and lines past the scene end.
5. Shots: contiguous coverage; choose angles that show faces.
6. Validate, then review draft stills at each shot and beat before any full render (storyboard = stills).

## Commands
```bash
python3 pipeline/validate.py episodes/EP00_pilot/scenes/SC02_late_night.json
python3 scripts/produce.py episodes/EP00_pilot/scenes/SC02_late_night.json --quality draft --still 220
# after a full draft: storyboard sheet (3 panels per shot + beats + dialogue)
python3 scripts/make_storyboard.py episodes/EP00_pilot/scenes/SC02_late_night.json outputs/EP00_pilot/SC02_late_night/draft/frames docs/storyboards/SC02_storyboard.jpg
```

## Examples
See episodes/EP00_pilot/scenes/SC01_acceptance.json (recreation of clip 070050) and SC02_late_night.json (new scene).

## Verification
validate prints VALID (exit 0); stills tell the story without sound.

## Common mistakes
Gaps between shots; gestures timed before a character arrives; dialogue overlap (TTS length is only known after synthesis - produce.py checks).

## Troubleshooting
'unknown mark' → check layout.json; 'DIALOGUE OVERLAP' → move the later line or shorten text.

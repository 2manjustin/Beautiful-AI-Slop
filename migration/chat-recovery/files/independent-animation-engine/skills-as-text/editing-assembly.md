---
name: editing-assembly
description: Assemble rendered scenes into an episode with cuts, fades and whip transitions using ffmpeg.
---

# editing-assembly

## Purpose
Episode-level edit from scene mp4s, reproducible from an edit JSON.

## When to use
After scenes are rendered at the same quality preset.

## Inputs
Edit JSON: {episode_id, clips:[{file, transition?, duration?, trim?}]}.

## Outputs
outputs/<EP>/<EP>_assembled.mp4 + .edl.json (resolved inputs, filter graph).

## Dependencies
ffmpeg with xfade/acrossfade.

## Workflow
1. Render all scenes with one quality preset (same size/fps - enforced).
2. Write the edit JSON; transitions: cut, fade/dissolve, fadeblack, whip (slideleft), wipeleft, ... any ffmpeg xfade name.
3. Assemble; review; adjust trims/transitions.

## Commands
```bash
python3 scripts/assemble_episode.py episodes/EP00_pilot/edit.json
```

## Examples
{"episode_id": "EP00_pilot", "clips": [{"file": "outputs/EP00_pilot/SC01_acceptance/draft/SC01_acceptance_draft.mp4"}, {"file": "outputs/EP00_pilot/SC02_late_night/draft/SC02_late_night_draft.mp4", "transition": "fadeblack", "duration": 0.6}]}

## Verification
Output duration = sum of clips − transition durations (printed); audio continuous.

## Common mistakes
Mixing preview and draft clips (different resolution → refused).

## Troubleshooting
xfade timebase errors → clips are normalised with fps+settb in the script; if a clip has no audio a silent track is generated.

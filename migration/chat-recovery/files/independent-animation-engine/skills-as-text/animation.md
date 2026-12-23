---
name: animation
description: Write character performance: the parameterised motion library, per-character movement profiles, expressions, gaze, prop hand-offs.
---

# animation

## Purpose
Animate the family with consistent personality using reusable motions instead of hand keying.

## When to use
Writing or revising the `performance` list of a scene; adding a new motion to the library.

## Inputs
Scene JSON `performance` events; animations/profiles.json; engine/motion.py.

## Outputs
Keyframed rigs inside the scene build (no files of its own); animations/library.json catalogue.

## Dependencies
Blender 4.x.

## Workflow
1. Each event: {t, char, motion, params} or {t, char, face|mouth|gaze} or prop {attach, bone | release, settle_to}.
2. Motions return their end frame and insert hold keys at their start, so events can overlap channels safely.
3. Personality comes from profiles.json: CHAR_01 tempo 1.08 (energetic), CHAR_02 1.12 efficient, CHAR_03 0.8 gentle (posture +3°), CHAR_04 0.85 deliberate (upright).
4. New motion: add a function in engine/motion.py, register in REGISTRY, regenerate the catalogue.
5. Always check a still at the peak of the motion and the QC foot/intersection lines.

## Commands
```bash
python3 scripts/produce.py SCENE.json --quality draft --still 150      # look at one frame
blender -b -P scripts/gen_motion_library.py                            # regenerate animations/library.json
```

## Examples
{"t": 0.8, "char": "CHAR_03", "motion": "walk", "params": {"to": [0.98, 1.52], "speed": 1.25, "face": -70}}
{"t": 6.9, "char": "CHAR_03", "motion": "comfort_shoulder", "params": {"hand": "R", "duration": 4.0}}
{"t": 2.25, "char": "CHAR_01", "face": "surprised"}

## Verification
QC: no character_intersection, floor_penetration ok, foot_sliding warnings understood; stills at key beats read clearly.

## Common mistakes
Starting a gesture before a walk/turn has finished (walks are slow for CHAR_03/04: probe the end frame); targeting a character by position instead of ID; rotating limbs with XYZ (limbs use ZYX so abduction happens before flexion).

## Troubleshooting
Head turns from frame 1 → motion not wrapped by start_motion; blink restores the wrong face → set expressions via events (face timeline); foot slide at walk ends → step-turns (rigid legs) - lengthen the turn or reduce the angle.

---
name: episode-production
description: End-to-end: script beat → scene JSON → validate → draft stills → preview → final → assembled episode, with manifests for reproducibility.
---

# episode-production

## Purpose
The repeatable production loop any agent or person can run.

## When to use
Producing or revising an episode.

## Inputs
Script, the libraries in this repo.

## Outputs
outputs/<EP>/<SCENE>/<quality>/ {frames/, qc.json, visemes.json, audio/, mix.wav, captions.srt, <scene>_<quality>.mp4, manifest.json}; assembled episode.

## Dependencies
See README setup.

## Workflow
1. scene-writing skill → JSON; validate.
2. Draft stills at every beat; fix acting (animation skill) and coverage (camera skill).
3. Draft full scene; watch with sound.
4. Preview (or final on a GPU machine).
5. Assemble (editing-assembly skill). Commit scene JSON + edit JSON + manifests; frames are not committed.
6. Reproduce anywhere: same commit + same command ⇒ same frames (deterministic: no random seeds outside Actor.rnd).

## Commands
```bash
python3 scripts/produce.py episodes/EP00_pilot/scenes/SC01_acceptance.json --quality preview
python3 scripts/produce.py episodes/EP00_pilot/scenes/SC02_late_night.json --quality draft
python3 scripts/assemble_episode.py episodes/EP00_pilot/edit.json
```

## Examples
EP00_pilot: SC01 (recreation of Higgsfield clip 070050) and SC02 (new scene, dialogue).

## Verification
manifest.json present with commit + fingerprints; QC pass; video plays with audio and captions.

## Common mistakes
Rendering final before stills are approved; editing assets inside scene files.

## Troubleshooting
Exit 2 → validation/dialogue; exit 3 → QC (read qc.json); exit 1 → blender.log.

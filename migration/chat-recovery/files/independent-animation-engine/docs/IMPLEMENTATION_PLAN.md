# Technical implementation plan and status

## 1. Audit findings (start of work)

- **No repository was attached to this session.** `list_repos` returned nothing, so there was no existing production system to preserve or branch from. The engine was built in a new folder, `production-engine/`, on a dedicated branch, `independent-animation-engine`. See "Getting this into your GitHub repo" below.
- **Higgsfield (read-only connector):**
  - 7 generations in one private workspace: 6 made with seedance_2_5 and 1 with kling_4_5_preview, all 480p at 24 fps.
  - Downloaded to `references/higgsfield-videos/` and analysed (`references/motion-analysis/REPORT.md`).
  - The connector cannot generate.
- **Machine:**
  - 4 CPU cores, 15 GB RAM, no GPU.
  - Installed: Blender 4.0.2, ffmpeg 6.1, espeak-ng, xvfb, git-lfs, OpenCV and Pillow. All are free.
  - Cycles is not usable with this Blender build. EEVEE works on the CPU.
- **Reference images:**
  - The lineup was measured in pixels to give landmarks, widths and palette swatches (`canon/characters.json`). Heights are normalised to CHAR_01 = 1.80 m.
  - Three sheet-versus-lineup conflicts were resolved in favour of the lineup.

## 2. Architecture

| Layer | What | Where |
|---|---|---|
| Canon | Measured proportions, palette, face parameters, voices | `canon/` |
| Frozen assets | Characters (rig, face atlas, lock fingerprint), environment and marks, props | `assets/` |
| Libraries | Motions and profiles, camera presets, lighting and render presets | `animations/`, `cameras/`, `lighting/`, `engine/` |
| Scene definition | One JSON per scene: blocking, performance, dialogue, audio, shots | `episodes/`, `configs/scene.schema.json` |
| Pipeline | validate → TTS/visemes → build → perform → lip-sync → cameras → QC gate → render → mix → captions → encode → manifest | `scripts/produce.py`, `scripts/render_scene.py` |
| Edit | Scenes to episode with transitions | `scripts/assemble_episode.py` |
| Knowledge | Skills, guides, reports | `.claude/skills/`, `docs/`, `references/motion-analysis/REPORT.md` |

Design decisions:

- **Rigid block anatomy.** Every part is weighted 100 % to one bone, matching the lineup's toy-like figures. The design cannot deform, so it cannot drift.
- **Faces are 2-D decal atlases.** The upper and mouth layers are switched by driver-controlled UV offsets. This gives 19 expressions, 9 visemes and gaze, and keeps the exact lineup face style.
- **Cameras are built after the performance.** Re-shooting a scene never changes the acting.
- **Determinism.** No unseeded randomness (`Actor.rnd`). The same commit and the same command give the same frames.
- **Manual intervention at every stage.** Every intermediate is a file: JSON, wav, visemes, qc.json, frames, `--save-blend`. Any stage can be edited and re-run alone with `--still`, `--frames`, `--shots` or `--skip-render`.

## 3. Status

| Phase | Status | Evidence |
|---|---|---|
| Audit, tools, clip download | Done | This document, `docs/TOOLCHAIN.md` |
| Motion analysis of all 7 clips | Done | `references/motion-analysis/*/analysis.json`, `REPORT.md` |
| Canon measurement (lineup) | Done | `canon/characters.json`; palette mean ΔE ≈ 8.2 |
| 4 character models, rig, face controls | Done, **PROPOSED** (awaiting owner approval) | `assets/characters/*/lock.json` |
| Reference sheets from the models | Done | `reference-sheets/` |
| Motion library (36 motions, 6 categories) and personality profiles | Done | `animations/library.json`, `animations/profiles.json` |
| Camera library (12 moves, 21 presets) | Done | `cameras/presets.json` |
| Lighting (12 looks) and render presets (6) | Done | `lighting/presets.json` |
| Restaurant set (14 marks) and 10 props | Done | `assets/environments/restaurant/`, `assets/props/` |
| Script-to-video pipeline with QC gate and manifests | Done | `scripts/produce.py` |
| Episode assembly with transitions | Done (tested with test clips) | `scripts/assemble_episode.py` |
| PoC SC01: recreation of clip 070050 | Rendered at draft and preview. Camera move matches the measured reference (scale 0.47 vs 0.45; timing within 0.13 s; curve correlation ≥ 0.99). | `outputs/EP00_pilot/SC01_acceptance/`, `docs/POC_RESULTS.md` |
| PoC SC02: new scene with dialogue | Rendered at draft; storyboard made | `outputs/EP00_pilot/SC02_late_night/`, `docs/storyboards/` |
| Skills (13) | Done | `.claude/skills/` |
| Reproducibility by another agent | **Passed**: 6/6 stills pixel-identical from a fresh clone | `docs/POC_RESULTS.md` |

## 4. Next steps (proposed, in priority order)

1. **Owner review of the four models and sheets.** Approve them, or list changes. On approval, set `status: APPROVED` in each lock.json and tag the commit.
2. **Voices.** Record voice-over, or evaluate Piper voices (free, MIT). espeak is a placeholder.
3. **Render machine with a GPU** and Blender 4.2 LTS from blender.org (free). Re-time the presets there and enable Cycles for finals if wanted.
4. **More sets:** home kitchen, the protagonist's bedroom/study, school, street. Each is a builder in `engine/environment.py` plus `layout.json` marks.
5. **Motion polish:**
   - better step-turns (planted-pivot foot) to clear the foot-slide warnings;
   - a sit-in-booth slide-in;
   - more hand props (tray carry with attach).
6. **Script-to-scene helper.** A tool that drafts scene JSON from a screenplay beat for a human to edit. Text generation is optional and outside the render path.
7. **Rebuild the characters once (`build_character.py`)** so the saved `.blend` limb rotation mode (ZYX) matches the code. `Actor` already sets this at runtime, so renders are unaffected. A rebuild re-freezes the models, so do it together with the approval in step 1.
8. **Episode-level QC:** loudness, caption timing, and continuity between scenes (prop and expression carry-over).

## 5. Getting this into your GitHub repo

This session has no GitHub repository, so nothing was pushed. To publish:

1. Connect GitHub to Claude and allow the repository.
2. Start a session with the repository selected.
3. Have the work copied in, or push the local branch: `git remote add origin … && git push -u origin independent-animation-engine`.

The existing production system is not touched: everything lives on its own branch under `production-engine/`.

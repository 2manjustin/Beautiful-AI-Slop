# Workflows: local environment

### LOC-W-001: Assemble an episode with studio
- source: project memory notes on the PC, 2026-12-21 to 2026-12-23
- topic: episode assembly
- stage: editing
- scope: project_specific:brick-sitcom
- authority: implemented_unverified
- behavior: observed
- confidence: high
- evidence: originals/main/studio/README.md; originals/main/memory-notes/studio-pipeline.md

1. Put shots, lines, sounds, silences, HUD and captions in `studio/config/epXX.json`. Change timing only there.
2. Run `build_audio.py`.
3. Run `render_episode.py --preview`, then `--final`.
4. Run `qa_check.py`.

Blender finals stay at 48 samples. Most scripts are already in EXP-02; the ones here differ or are extra.

### LOC-W-002: Share a render between PC and Mac
- source: read-only inventory of the PC, 2026-12-23
- topic: render farm
- stage: generation
- scope: shared_infrastructure
- authority: implemented_unverified
- behavior: observed
- confidence: medium
- evidence: originals/main/render_farm/farm.py; originals/main/memory-notes/macbook-second-renderer.md
- limitations: Not run for this export. The Mac was not visible.

Split by whole shots, never inside one shot. Compare the same frame from both machines first. `farm.py` holds the queue. The Mac address is redacted and must be set again.

### LOC-W-003: Make the mad voice
- source: project memory notes on the PC, 2026-12-21 to 2026-12-23
- topic: voice acting
- stage: voice
- scope: project_specific:brick-sitcom
- authority: implemented_unverified
- behavior: observed
- confidence: medium
- evidence: originals/main/memory-notes/upbeat-sound.md

1. The user records the line angry.
2. Convert the recording locally as acting reference.
3. Leo's locked voice speaks it.
4. Put the recording's loudness curve on top (volume only) and do no dynamic loudness normalising afterwards.
5. The user's ear decides; the Earshot score cannot tell "forced".

### LOC-W-004: Keep likeness and quality while building shots
- source: read-only inventory of the PC, 2026-12-23
- topic: quality checks
- stage: quality_review
- scope: project_specific:brick-sitcom
- authority: implemented_unverified
- behavior: observed
- confidence: medium
- evidence: originals/main/render_work/swarm/look4/REVIEW_LOG.md; originals/main/render_work/BRIEF_ALL.md

Compare each moving shot with its approved still, have someone who did not build it score it, redo anything below 8, and test the riskiest bent-arm frames at full size first. The review and profile helpers are in `originals/main/render_work`.

### LOC-W-005: Older run order for Main Quest
- source: conversation "Video tutorial with Higgsfield connector", 2026-12-20 to 2026-12-21
- topic: older automation
- stage: generation
- scope: project_specific:main-quest
- authority: superseded
- behavior: observed
- confidence: medium
- evidence: originals/older/quest-kit/kit/yale-quest-kit/START_HERE.md; originals/older/quest-kit/studio
- superseded_by: LOC-W-001

`series_plan.json` was the source of truth, with a manual Higgsfield queue and a local ComfyUI plus LTX-2.3 route started by the word "go". The local route was never proven on the 8 GB card.

### LOC-W-006: Rebuild Leo's Quest Part 1
- source: conversation "Open Skydive video creation", 2026-12-21
- topic: older render steps
- stage: generation
- scope: project_specific:leos-quest
- authority: superseded
- behavior: observed
- confidence: medium
- evidence: originals/older/leos-quest/README.md
- superseded_by: LOC-W-001

Run `render.py` for 2D. For 3D run `assets.py`, then `scene3d.py` in Blender 5.3, then `composite3d.py`. Exact commands are in the README.

# Workflows: EXP-06

`[L123]`-style numbers are lines of the session record 751a10c1. Clock times are UTC on 2026-12-20 unless stated.

### EXP-06-W-001: From characters to a finished long scene
- source: conversation "Video tutorial with Higgsfield connector" (local Claude Code session 751a10c1), 2026-12-20 to 2026-12-21
- topic: whole pipeline
- stage: cross_stage
- scope: project_specific:brick-toy sitcom
- authority: implemented_verified, superseded
- behavior: observed
- confidence: high
- evidence: episode 1, 74.6 s, finished at L3473 with this workflow
- superseded_by: the studio pipeline with the Blender kit (local-environment LOC-W-001)

1. Cut a clean picture of the hero and the set from the user's clip.
2. Make one line-up picture per character group (EXP-06-P-002, P-003).
3. Write the scene as three timed parts with exact lines; fill in the four directing rules.
4. Generate with the line-ups as references, 480p draft, sound on, no text.
5. Look at a contact sheet (about one still every 1.7 s) against the line-ups.
6. Cut good stills as start pictures for later shots.
7. Lay panels, music and effects over the clip on the PC; enlarge to 1080p.
8. Assemble title card, original clip, scenes and progress card; make wide and vertical versions.

Steps 1, 3, 5 and 7 carry over to the Blender pipeline unchanged.

### EXP-06-W-002: Turn a 30 s script scene into short shots
- source: conversation "Video tutorial with Higgsfield connector" (local Claude Code session 751a10c1), 2026-12-20 to 2026-12-21
- topic: shot breakdown
- stage: storyboard
- scope: reusable_creative
- authority: implemented_unverified
- behavior: desired
- confidence: medium
- evidence: studio/local_scenes/*.json, SPEC.md, check_scene.py
- related_files: local-environment package, originals/older/quest-kit/studio/check_scene.py

1. Copy every quoted line in order; add none.
2. Split where the speaker or place changes.
3. Give each shot its start picture and its length from the word count.
4. Write the wind-up, contact sound, light and camera end for each.
5. Run a check that every line is present, in order, and that lengths add up.

`check_scene.py` does step 5 and is easy to adapt to other scene files.

### EXP-06-W-003: Build a scene with local HyperFrames
- source: conversation "Video tutorial with Higgsfield connector" (local Claude Code session 751a10c1), 2026-12-20 to 2026-12-21
- topic: HyperFrames build
- stage: animation
- scope: shared_infrastructure
- authority: implemented_verified
- behavior: observed
- confidence: high
- evidence: Ep 2 scene A, L3942 to L4242
- related_files: local-environment package, originals/older/quest-kit/studio/hyperframes/

1. Write the scene as code in `scene.js`; `build.sh SCENE` bundles it into one page.
2. Take one still per shot with `hyperframes snapshot --at ...` and look at the contact sheet.
3. When a figure is missing, print its position at that time instead of guessing.
4. Render: `hyperframes render SCENE --fps 24 --quality high --workers 2 --browser-gpu`.
5. Check the finished file for frozen parts with ffmpeg `freezedetect` and a contact sheet.
6. Make a phone copy under 30 MB.

### EXP-06-W-004: Let several helpers animate at once
- source: conversation "Video tutorial with Higgsfield connector" (local Claude Code session 751a10c1), 2026-12-20 to 2026-12-21
- topic: parallel work
- stage: animation
- scope: shared_infrastructure
- authority: implemented_verified
- behavior: observed
- confidence: medium
- evidence: L212 to L428; the helper instructions in the session record

One person owns the engine. Each helper owns one episode and writes only its own scene, lines, extra-shot and sound files, looks at the preview once, fixes only clear faults, renders and reports in one line. Voices, sound and assembly stay with the lead. It worked for simple 3D. The single graphics card stays the limit, and later chats ask for few helpers.

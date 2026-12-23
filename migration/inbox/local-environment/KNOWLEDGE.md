# Knowledge: local environment

### LOC-K-001: Where the video work is stored on this PC
- source: read-only inventory of the PC, 2026-12-23
- topic: storage map
- stage: infrastructure
- scope: project_specific:brick-sitcom
- authority: implemented_verified
- behavior: observed
- confidence: high
- evidence: folder listing and sizes measured 2026-12-23

The main project is `D:/AI slop for claude`. Old paths on the C: Desktop are links to it. Main parts: `studio` (1.34 GB, episode assembly), `render_work` (66.7 GB, render scratch), `VoiceStudio` (22.9 GB, voices and models), `project_backup` (look code and zips), `samples` (what the user was shown), `story_research`, `render_farm`, `mac_render_test`. Only text, code and small pictures are in this package.

### LOC-K-002: Live render files sit in a Windows temp folder
- source: read-only inventory of the PC, 2026-12-23
- topic: at-risk files
- stage: infrastructure
- scope: project_specific:brick-sitcom
- authority: implemented_verified
- behavior: observed
- confidence: high
- evidence: originals/listings/look4-no-copy-summary.txt
- limitations: Name and size only; contents were not hashed. A backup that appeared at 01:23 on 2026-12-23 (project_backup/current_kit_2026-12-23, 2.1 GB, Episode 4) is counted.

`C:/Users/justi/AppData/Local/Temp/claude/s/005653541762/scratchpad/swarm/look4` holds 106,446 files, 60,630,339,629 bytes. Windows cleanup can delete it. By relative path and size:

| Result | Files | Bytes |
|---|---|---|
| Same path and size on D: (all in `N2`) | 9,659 | 6,985,770,103 |
| Same name and size inside a backup zip | 4,629 | 1,120,599,802 |
| Same name and size somewhere else on D: | 47,792 | 25,205,649,995 |
| No copy found | 44,334 | 27,318,319,729 |
| Empty | 32 | 0 |

Most of the uncopied bytes are rendered PNG frames (16.1 GB) and Blender files (8.0 GB in 316 files). The largest uncopied folders are `s5` and `e3`.

### LOC-K-003: Some render code has no identical loose copy
- source: read-only inventory of the PC, 2026-12-23
- topic: at-risk files
- stage: infrastructure
- scope: project_specific:brick-sitcom
- authority: implemented_verified
- behavior: observed
- confidence: high
- evidence: originals/listings/look4-code-without-identical-copy.sha256.txt
- limitations: Backup zips were not opened for this check, so some design A to D files may be inside them.

Of 3,055 `.py`, `.md` and `.sh` files in `look4`, 409 (368 distinct contents, 2.3 MB) have no byte-identical copy in `render_work/swarm`, `project_backup`, `studio` or `migration_master`. The list gives path, size and SHA-256. The files are listed and not committed, because the user declined copying `look4` for now.

### LOC-K-004: PC and Mac render the same test frame
- source: read-only inventory of the PC, 2026-12-23
- topic: render speed
- stage: generation
- scope: shared_infrastructure
- authority: implemented_unverified
- behavior: observed
- confidence: medium
- evidence: originals/main/mac_render_test/results_pc/timing.txt; originals/main/mac_render_test/results_mac/timing.txt
- limitations: Timing files read; the test was not run again.

Seconds per frame in the kept test: PC (RTX 3070) plate 13.69, layer 1.61, full 2.86. MacBook (M4 Pro) plate 21.76, layer 2.51, full 4.71. The notes say the frames differ by 0.15 out of 255.

### LOC-K-005: YouTube result that drove the shorter format
- source: project memory notes on the PC, 2026-12-21 to 2026-12-23
- topic: retention
- stage: research
- scope: project_specific:brick-sitcom
- authority: implemented_unverified
- behavior: observed
- confidence: medium
- evidence: originals/main/memory-notes/v2-brief-retention.md
- limitations: Numbers come from a note; the YouTube account was not opened.

Episode 1 (70 s) had 27.96% "stayed to watch" and a 20 s average view on YouTube Shorts. After that the user asked for "more retention and more likes", and episodes went to 35 to 45 s.

### LOC-K-006: Viral research package
- source: story_research folder, given by the user on 2026-12-21
- topic: hooks and retention research
- stage: research
- scope: reusable_creative
- authority: proposed
- behavior: not_applicable
- confidence: medium
- evidence: originals/main/story_research/research/Research_Methodology.md; originals/main/story_research/research/Independent_QA_Report.md

394 candidate videos, 27 narrative reviews, hook tables, scoring rubric, anti-patterns and a scriptwriting playbook, supplied by the user as "Viral Content Intelligence". It suggests; it is not a forecast of views. `Internal_Content_Performance.jsonl` in the source is empty.

### LOC-K-007: How Higgsfield prompts were studied
- source: conversation "Video tutorial with Higgsfield connector", 2026-12-20 to 2026-12-21
- topic: prompt structure
- stage: generation
- scope: reusable_creative
- authority: superseded
- behavior: observed
- confidence: medium
- evidence: originals/older/quest-kit/kit/yale-quest-kit/HOW_HIGGSFIELD_DOES_IT.md
- superseded_by: local Blender pipeline, LOC-W-001

Historical notes on prompt order, reference pictures and limits. One lesson that still matters: a quest panel in a reference picture gets copied into the clip, so references must be clean and panels are added afterwards.

### LOC-K-008: Leo's Quest rig and films
- source: conversation "Open Skydive video creation", 2026-12-21
- topic: older character rig
- stage: character_design
- scope: project_specific:leos-quest
- authority: superseded
- behavior: observed
- confidence: high
- evidence: originals/older/leos-quest/README.md; originals/older/leos-quest/leo_character.blend
- superseded_by: approved design B people, see EXP-03 and EXP-04

Part 1 exists in 2D and 3D: 20 s, 1080x1920, 24 fps, no audio. `leo_character.blend` is a self-contained Leo with documented controls. The user preferred the 3D look. It is an earlier Leo than the approved design B.

### LOC-K-009: Corner Booth pipeline
- source: conversation "Corner Booth to Yale video pipeline", 2026-12-20
- topic: older generator pipeline
- stage: generation
- scope: project_specific:corner-booth-pipeline
- authority: superseded
- behavior: observed
- confidence: high
- evidence: originals/older/corner-booth-pipeline/README.md
- superseded_by: local Blender pipeline, LOC-W-001

Four planned parts of about 58 s with narrator, overlays and a posting kit, using paid or cloud video providers through adapters. Only Part 1 was finished. The user said it was not up to their standard and pointed at stutters, then ended with "cancel everything stop please".

### LOC-K-010: AI SLOP TIME folder
- source: Desktop folder AI SLOP TIME; originating conversation not found
- topic: older Blender series
- stage: animation
- scope: project_specific:ai-slop-time
- authority: superseded
- behavior: observed
- confidence: medium
- evidence: originals/older/ai-slop-time/README.md; originals/older/ai-slop-time/scripts/series_bible.md
- superseded_by: current brick sitcom, EXP-02
- limitations: Videos were not watched; contact sheets were seen at small size.

"Leo's Night Shift" / "Yale or Bust", made with a tool called Antigravity: five generations of a Blender EEVEE engine, an 88 s first episode, a 46.6 s second episode chosen by a vote, Edge TTS voices and a $90,000 against $14 hook.

### LOC-K-011: The file named as style reference is the user's own season
- source: read-only inventory of the PC, 2026-12-23
- topic: provenance
- stage: research
- scope: project_specific:ai-slop-time
- authority: implemented_verified
- behavior: observed
- confidence: high
- evidence: equal SHA-256 a3081056 and equal size 137,054,609 bytes

`AI SLOP TIME/style refrences/HOUzYLN7ht4Z06yfV6Y2sA.mp4` is byte-identical to `FULL_SEASON_1080p.mp4` from the Main Quest workspace. It is not third-party footage.

### LOC-K-012: Kinora prototypes
- source: conversation "Higgsfield clone for video generation", 2026-12-20
- topic: older storyboard tool
- stage: storyboard
- scope: reusable_creative
- authority: superseded
- behavior: observed
- confidence: medium
- evidence: originals/older/kinora/kinora/index.html; originals/older/kinora/kinora-local/index.html
- superseded_by: local Blender pipeline, LOC-W-001

Two single-file browser tools for storyboards and rendering, one with an OpenRouter option. No key is inside the files.

### LOC-K-013: Installed plugins and skills
- source: read-only inventory of the PC, 2026-12-23
- topic: tools inventory
- stage: infrastructure
- scope: shared_infrastructure
- authority: implemented_verified
- behavior: observed
- confidence: high
- evidence: plugin list on the PC, 2026-12-23

Plugins: adobe-for-creativity, canva, caveman, ffmpeg-llm, omniout, vercel, vercel-plugin, video-to-code-skill. There is no personal skills folder. The only own video skill is `brick-sitcom-studio`; its SKILL.md is identical to the copy in exports 03 and 04 and is not committed again.

### LOC-K-014: Third-party material left out
- source: read-only inventory of the PC, 2026-12-23
- topic: licences
- stage: infrastructure
- scope: shared_infrastructure
- authority: implemented_verified
- behavior: observed
- confidence: high
- evidence: folder review 2026-12-23

Referenced or left out: ComfyUI and models (LTX-2.3, Gemma 3, Qwen-Image-Edit-2511, WanVideo, ACE-Step), Chatterbox, Earshot (MIT, 613c867), open-skydive (ccca466), free-elevenlabs, three.js, GSAP and HyperFrames boilerplate. Get them from their publishers.

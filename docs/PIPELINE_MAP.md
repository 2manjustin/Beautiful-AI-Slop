# From idea to analytics

Status words
- **Tested**: ran in this repository, or produced a finished episode on the user's PC. The last column says which.
- **Partly**: some of it is tested; the gap is named.
- **Guide only**: written method, no tool, or a tool never used for real.
- **Missing**: not here.

| # | Stage | Guide or tool | Hands over | Status and evidence |
|---|---|---|---|---|
| 1 | Viral content research | `knowledge/research/`, skill `find-ideas` | small CSV tables | Partly. Data of 20 Dec 2026, Instagram only, no retention data. New research needs a session with web access |
| 2 | Competitor analysis | `knowledge/research/reference-breakdowns.md`, `knowledge/research/inspiration-videos.csv` | patterns to borrow | Partly. Three videos studied closely; view counts partly second-hand |
| 3 | Hook selection | `knowledge/story/story-rules.md`, `knowledge/research/database/` | opening and its question | Guide only. No opening test has been run yet |
| 4 | Content ideas | skill `find-ideas` | scored list, the user chooses | Guide only |
| 5 | Script | the user writes; skill `write-script-notes`, `knowledge/story/script-format.md` | `script.md` | Tested. Episodes 1 to 3 |
| 6 | Storytelling check | `knowledge/story/script-checklist.md`, `knowledge/story/check_words.py` | approved script, exact words in `config.json` | Tested on Episodes 2 to 4 |
| 7 | Character management | skill `design-character`, `projects/<slug>/characters/` | character facts plus reference pictures | Tested for 8 characters, up to stills |
| 8 | Creative direction | `projects/<slug>/look/`, `projects/<slug>/rules/` | the approved look | Tested. Look approved for Episode 1 and Episode 4 stills |
| 9 | Storyboard | shots in `config.json`, skill `make-episode` | shot list with times | Tested on the PC, Episodes 2 to 4 |
| 10 | Pictures | skill `render-shots`, `blender-kit/`, `pipeline/scenes`, `pipeline/render` | numbered PNG frames | **Partly.** The older programs made Episodes 1 to 4 on the PC. From a fresh copy, two example scenes were built and passed their checks. The repaired render service ran only with stand-in pictures |
| 11 | Motion | skill `render-shots`, `pipeline/scenes/README.md`, `knowledge/production/motion.md` | numbered PNG frames | **Partly**, as stage 10. The ready-made moves were measured, not looked at |
| 12 | Voices | skill `voice-lines`, `studio/voice/` | WAV per line, approval by ear | Partly. Method made Episodes 1 and 2. The new portable tools were tested only with stand-in models |
| 13 | Sound design | `studio/pipeline/build_audio.py`, `sound_and_captions/assets/sfx/`, `knowledge/audio/` | `mix.wav`, timing file | Partly. The 39 sound files are here; the user approved 16 and the organ by ear |
| 14 | Editing | `studio/pipeline/render_episode.py`, skill `assemble-episode` | MP4 1080x1920 and phone copy | Tested, see `studio/pipeline/README.md` |
| 15 | Captions and panels | same tool | burned-in captions, SRT | Tested, as stage 14 |
| 16 | Quality control | skill `review-quality`, `studio/pipeline/qa_check.py` | scores, list of faults | Tested. Measures cannot judge humour or a natural voice |
| 17 | Upload pack | skill `publish-and-learn`, `knowledge/publishing/post-package.md` | title, caption, cover, clean file | Tested for Episodes 1 to 3. The user uploads |
| 18 | Analytics | `knowledge/publishing/performance-log.csv`, `knowledge/publishing/log_report.py` | numbers after 24 hours, 7 and 30 days | Partly. Only one early reading of Episode 1 exists |
| 19 | Improvement | `knowledge/publishing/analytics.md`, back to stage 1 | changed rules, new tests | Guide only. No full loop has been completed |

## One file carries an episode
`projects/<slug>/episodes/<ep>/config.json` holds lines, shots, sounds, captions and panels. Every tool reads it, so moving a beat moves everything with it.
Progress and approvals are in `projects/<slug>/STATE.json`. Field by field: `studio/pipeline/README.md` and `projects/STATE_SCHEMA.md`.

## Three stops for the user
1. The script is approved. 2. Voices are chosen by ear. 3. Stills, then a short moving sample, are approved before the full render.

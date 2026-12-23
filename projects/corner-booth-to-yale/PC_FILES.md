# Files that exist only on the user's PC

Not in this repo because of size or privacy. `<project>` is `D:/AI slop for claude`. Listed on 23 Dec 2026; checksums are in `migration/inbox/export-02/manifest.json` under the ids below.
**Never upload the private ones.** Never delete anything here without asking.

## The computers
PC: RTX 3070 (8 GB), Ryzen 5 5600X, 32 GB memory, Windows 10. Drive D is slow but roomy, C is nearly full. Second machine: MacBook M4 Pro, 24 GB (EXP-01-S-006).
Install leftovers in `<project>/VoiceStudio` (`dl-venv`, `dl-tmp`, `pip-cache`) could go after a check. Ask first.

## Films and samples
| Id | Path | What | State |
|---|---|---|---|
| F-153 | `<project>/samples/ep1_clips_v3/episode1_full_v3.mp4` | Episode 1 film | published |
| F-154 | `<project>/samples/ep2_final` | Episode 2 film, phone copy, cover, texts | published |
| F-155 | `<project>/samples/ep3_final/episode3_final.mp4` | Episode 3, first complete film | fallback, older captions |
| F-156 | `<project>/studio/build/ep03/final/ep03.mp4` | Episode 3, better captions | captions not looked at |
| F-157 | `<project>/studio/build/ep03/final/ep03_phone.mp4` | Episode 3 phone copy | **damaged, make again** |
| F-158 | `<project>/samples/ep3_final/episode3_cover.png` | Episode 3 cover A | user chose it |
| F-159 | `<project>/samples/ep3_mad_voice/ep3_full_mad_v4.mp3` | Episode 3 full sound | user approved |
| F-160 | `<project>/samples/ep3_v3_voices/ep3_voices.mp3` | Episode 3 calm voices | user approved, shouts replaced later |
| F-161 | `<project>/samples/ep3_ep4_sounds/sounds_ep3_ep4.mp3` | 16 effects and organ | user approved |
| F-162 | `<project>/samples/ep1_music_and_effects_lighter.mp3` | Music A, level reference | recorded as approved |
| F-166 | `<project>/samples/ep1_stills` | 12 Episode 1 stills | user approved |
| F-167 | `<project>/samples/ep3_alley` | Alley stills and film | stills approved by the user, film not separately |
| F-168 | `<project>/samples/ep4_v3_samples` | Episode 4 looks | first approved, second no answer |
| F-169 | `<project>/samples/thumbnails` | Older covers, Episodes 1 to 4 | no answer; Ep 2 and 3 replaced |
| F-170 | `<project>/samples/profile_pictures` | Three profile pictures (red, lanterns, phone panic) and bio | no answer |

## Needed to make more
| Id | Path | What | State |
|---|---|---|---|
| F-150 to F-152 | `<project>/VoiceStudio/voices/` (`leo`, `mom`, `grandpa`) | Locked voice clips | user approved |
| F-165 | `<project>/quality_benchmark` | Quality floor pictures | user approved |
| F-171 | `<project>/studio/assets/sfx` | 39 own sound effects | can be made again from code |
| F-172 | `<project>/studio/assets/bank` | Reference pictures, 3 reaction clips | reuse not proven |
| F-173 | `<project>/studio/assets/voice_cache` | Finished voice lines | local only |
| F-177 | `<project>/render_work/swarm/look4/E4_v3/leo_voice` | Episode 4 Leo takes | not heard by the user |
| F-185 | `<project>/render_work/swarm/look4/E3_v3/finals` | Episode 3 finished frames, 4.9 GB | the frames the film uses |
| F-186 | `<project>/render_work/swarm/look4/E4_v3/finals` | Episode 4 frames so far, 1 GB | in progress |
| F-178 | `<project>/project_backup/episode1_look` | Episode 1 scenes, figures, code | verified |
| F-181 | `<project>/project_backup/episode4_look` | Episode 4 cast and places | verified |
| F-163, F-164 | `<project>/story_research/research`, `<project>/story_research/Viral_Content_Intelligence_Database.xlsx` | The user's research on 27 stories | the user's own data |
| F-187 | Windows temporary folder, `.../scratchpad/swarm/look4` | Blender work folder, 60.6 GB | **AT RISK:** a Windows cleanup can delete it, and most of it had no backup found |
| none | `<project>/project_backup/current_kit_2026-12-23/E4` | Copy of the current Blender kit, 8,540 files, 2.1 GB | seen in chat, not checked (CHAT-VIDEO-04) |

The user said "Not now" to copying the whole work folder (CHAT-VOICE-01). 369 old Blender scenes exist only there, so **no cleanup tool may run on that PC** (CHAT-RENDERS-03).

## Private: never upload
| Id | Path | What |
|---|---|---|
| F-174 | `<project>/voice_check` | Voice references from the user's old videos |
| F-175 | `<project>/story_research/voices` | The user's own recordings |
| F-176 | `<project>/render_work/swarm/look4/E3_v3/user_mad` | Angry recordings and takes made from them |

## History only
| Id | Path | What |
|---|---|---|
| F-179, F-180 | `<project>/project_backup/episode2_look`, `<project>/project_backup/episode3_look` | Old Episode 2 and 3 scenes |
| F-182 | `<project>/project_backup/original_video.zip` | The user's Higgsfield videos, 306 s compilation. Style reference. Seven source clips are also in `migration/inbox/export-04/originals/higgsfield-clips/` |
| F-183 | `<project>/project_backup/episode_engine.zip` | First Blender engine |
| F-184 | `<project>/brick-sitcom-studio-v2.zip` | Old skill. Do not install it |

Ids are short for EXP-02-F-nnn. Details of the risk: `migration/audit/pc-check-2026-12-23.md`.

## Measured risk (LOC-K-002, LOC-K-003)
Work folder `look4`: 60.6 GB in a Windows temporary folder. For **44,334 files (27.3 GB)** no copy was found by name and size, among them 316 Blender files, and 409 code files have no identical loose copy. Lists: `migration/inbox/local-environment/originals/listings/`.

## Old videos that exist only inside app session folders
They disappear when that chat is deleted (EXP-06-A-005, EXP-05-S-004): "Video tutorial with Higgsfield connector" (first season films) and the first Corner Booth pipeline chat (two rejected films). All replaced; keep the chats if the user wants the films.

## Leftovers on drive C, the user decides (EXP-06-S-003, EXP-05-S-003)
`C:/Users/<user>/ComfyUI-Local` (unfinished model downloads), `C:/Users/<user>/HyperFrames-Local`, and the switched-off Windows task CornerBoothToYale-Daily. Do not switch it on.

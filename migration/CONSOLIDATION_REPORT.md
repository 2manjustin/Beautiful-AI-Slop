# Consolidation report, 2026-12-23

## 1. Result
One repository that a new session can work from: ideas, script checks, voices, scenes, pictures, sound, captions, assembly, checking and upload packs. The Blender kit was added later the same day (see section "Later on 2026-12-23"). **No real picture has been rendered with the repaired programs yet.**

## 2. Included
| Source | Commit | Entries |
|---|---|---|
| EXP-01 voices | cc8b062 | 92 |
| EXP-02 production chat | 115ccb1 | 181 |
| EXP-03 look and rendering | 2ef6795 | 69 |
| EXP-04 characters | b69a435 | 137 |
| EXP-05 first pipeline (rejected) | 8e5133f | 49 |
| EXP-06 Higgsfield tutorial | ddb403f | 62 |
| EXP-07 Leo's Quest | 22e1631 | 33 |
| EXP-08 Kinora | 07beae3 | 19 |
| LOC, the PC | 2d2ac33 | 59 |
| Notes recovered from other chats | `migration/chat-recovery/` | pages, not counted |
| One research page from `claude/project-thread-2owar2` | 3b97d76 | `knowledge/research/roblox-studio-workflow.md` |

Every entry has a place in `migration/ledger/LEDGER.csv` (701 rows). The packages are stored unchanged; their git checksums are compared by `tests/check_repo.py`.

## 3. Left out, and why
| Branch | Reason |
|---|---|
| `kit/blender-video-kit` | Left out at first; joined into `main` later the same day |
| rest of `claude/project-thread-2owar2` (pull request 2) | Videos by other creators, older story rules |
| `migration/export-09`, `migration/export-10` | Never used |

## 4. Structure
`CLAUDE.md` sends each request to one of 11 skills. `projects/` = one folder per series. `studio/` = tools. `knowledge/` = lessons for any video. `providers/` = outside tools. `migration/` = archive, never instructions. Stages and handoffs: `docs/PIPELINE_MAP.md`.

## 5. Where knowledge lives
| Subject | Page |
|---|---|
| The user's rules | `projects/USER_RULES.md` |
| Decisions, rejections, conflicts of this series | `projects/corner-booth-to-yale/DECISIONS.md` |
| Progress, approvals, open questions | `projects/corner-booth-to-yale/STATE.json` |
| Story, research, picture, sound, publishing | `knowledge/` |

## 6. Conflicts
Rule used: the user's newest words win; Claude's suggestions never count as approval. Solved and open conflicts are listed in the project's DECISIONS.md. Main ones: free tools only (over "I have credits now"); 35 to 45 s vertical (over long scenes); locked AI voices (over recording lines); 24 fps (over 12 and 30).

## 7. Approved assets
Cast sheets, approved stills, quality pictures, locked voices and released voice lines are byte-for-byte copies with checksums. Nothing was remade or resized. `studio/render/check_assets.py` compares them with the originals.
Missing here: 3D scenes and textures, sound files, Episode 3 and 4 voice lines, finished films. Places on the PC: `projects/corner-booth-to-yale/PC_FILES.md`.

## 8. Reading cost
| Task | Characters read |
|---|---|
| Before: all export pages | about 500,000 |
| Start of a session | 3,600 |
| "Where are we?" | 7,600 to 17,800 |
| One voice line, one shot, ideas | 20,000 to 70,000 |

Lower numbers: only the main pages. Higher: the reviewer's estimate with settings files.

## 9. Tests
| Test | Result |
|---|---|
| Episode builder | all pass; same timing, captions and full sound as the original code for Episodes 2, 3 and 4 with stand-in voices |
| Dry run from settings to a checked 1080x1920 film, with a forced stop and restart | passes with invented pictures and tones; nothing posted, no credits used |
| Voice tools | 24 pass, with a stand-in voice model |
| Project state checker | 19 pass |
| All packages | validator: 0 errors |
| Passwords, keys, e-mail addresses | none found; the scanner was proven with a planted test key |
| Fresh copy: Claude Code finds the skills | 11 of 11 |

## 10. Review and score
Three passes: knowledge, structure, reliability. The reviewer did not build anything, saw the state before the fixes and before exports 05 to 08 and LOC were added, and read 84 of the then 479 entries. No critical finding, 4 major ones. All 4 were repaired, with tests where a test was possible.

| Area | Score |
|---|---|
| Knowledge kept | 93 |
| Structure | 85 |
| Reading cost | 90 |
| Approved pictures and voices | 88 |
| Pipeline | 80 |
| Progress and handover | 91 |
| Safety | 88 |

Average 88. **The goal of 99 is not reached.** The scores were not raised after the repairs, because nobody independent scored again. **Not production-ready as a whole:** when this was scored the Blender kit was missing. Now the repaired render programs have not made a real picture, and the new voice tools never made a real line.

## 11. Open
1. Blender kit: it is in. Its first real render is still to be done.
2. First real voice line and first real assembly on the PC. Suggestion: an Episode 3 preview, compared with the existing film.
3. 27.3 GB of Blender work has no known copy and sits in a Windows temporary folder. The user said "Not now".
4. A secret key was pasted into an old chat (EXP-08-S-002). It is not in this repository. **The user must cancel it.**
5. The MacBook: `~/brick_render` was added after this report (LOC-S-008). Nobody has graded those frames.
6. The user's 22 open questions: `projects/corner-booth-to-yale/STATE.json`.
7. The archive contains the user's Windows user name in paths, and seven old voice clips of unclear origin. Keep the repository private.

## 12. Undo
Nothing was deleted, and all branches are kept. To take the merge out of `main`, make a new commit that reverses it (never a force-push):

```bash
git revert -m 1 MERGE_COMMIT
```

`main` before: `c0974ad450cc68c970267a5d468b8f7d022cdafb`.

## Later on 2026-12-23
Other chats added the Blender kit, the MacBook records, the character sheets of the series "In this ___" and the user's answers for episodes 4 and 5 to `main`. Checked afterwards in a fresh copy on Linux, with Blender 5.3.1 as a Python package:

| Check | Result |
|---|---|
| Two example scenes (Leo alone; Leo and Mom) | built, all their checks PASS |
| Approved light put on a new scene | runs; the result was not looked at |
| All 9 example scenes of the kit | open, no missing files |
| Scene, render service, sound, caption and film tests | pass |
| Film program on Linux | hung for ever; repaired (`pipeline/sound_and_checks/make_film.py`). Windows and Mac start helpers in another way |
| Setup list | said Kokoro is only for sound; talking scenes need it too. Corrected |

The Linux test used stand-in letters for the Windows fonts. **Not tested:** a real picture, a graphics card, Windows, a Mac, anything by eye or ear.

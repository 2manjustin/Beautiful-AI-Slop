# Verification of all branches, 2026-12-23

Done by the session that wrote EXP-04. EXP-04 therefore still needs a different reader.
Baseline for all counts: initialization commit `b9de296`. `main` is unchanged at `c0974ad`.

| Branch | ID | Topic | Commit | Date (local) | Files | Contents | Pushed | Assets | Class |
|---|---|---|---|---|---|---|---|---|---|
| migration/export-01 | EXP-01 | Free local character voices | cc8b062 | 12-23 00:59 | 48 added | 92 entries, 39 files: locked voices, voice scripts, takes | yes | 11 on the PC, 1 missing | READY |
| migration/export-02 | EXP-02 | Vertical episodes and studio pipeline | b9de296 (empty) | none | 0 | Local package only: 388 files | NO | unknown | INCOMPLETE |
| migration/export-03 | EXP-03 | Look, rendering, independent grading | ffb45b2 | 12-23 01:07 | 545 added | 67 entries, design C code, skill, character sheets, original frames | yes | present on the PC | READY |
| migration/export-04 | EXP-04 | Characters, look matching, grading, splicing, render speed | b69a435 | 12-23 01:02 | 227 added | 137 entries, code, briefs, 7 original clips, verbatim user messages | yes | present on the PC, 3 missing | REQUIRES REVIEW |
| migration/export-05 to 10 | EXP-05 to 10 | none known | b9de296 (empty) | none | 0 | reserved only | no content | none | INCOMPLETE |
| migration/local-environment | LOC | The user's PC | b9de296 (empty) | none | 0 | reserved only | no content | not inventoried | INCOMPLETE |
| claude/project-thread-2owar2 | none | Reference reels and research on what to post | 3b97d76 | 12-23 00:54 | 21 changed | videos, transcripts, research, viral database | yes | in the branch | REQUIRES REVIEW |

## Checks
- **Isolation:** exports 01, 03 and 04 changed nothing outside their own folder.
- **Secrets:** pattern scan for keys, tokens, private keys, personal e-mail addresses and local network addresses found nothing in the pushed branches. A pattern scan cannot prove absence.
- **Size:** export 03 is 95.9 MiB, just under the 100 MiB limit. 377 of its files (51.2 MiB) are byte-identical to files in `brick-sitcom-rebuild`.
- **Duplicates:** exports 03 and 04 share 20 identical files; one GPU lock script is in all three. No export duplicates another as a whole.

## Points for consolidation
- Exports 01 and 03 name export 02 as owner of the later production state. Without it, the current pipeline, episode state and look are known only second-hand.
- In export 03, K-002, K-003 and K-010 are marked user_approved on second-hand evidence. The user's own words are in export 04 (U09, U13, U19).
- Leo's voice: export 04 K-063 describes old clips; export 01 K-032 holds the current locked voice.
- `STORY_RULES.md` says the user records the lines; export 01 shows later approval of AI voices (EXP-01-C-009).
- "That's my boy!" speaker: open in both 03 and 04.

## Found on the PC, in no export
- `Desktop/AI SLOP TIME` (18,331 files): an earlier video engine with series bible, Episode 1 and 2 versions, and "antigravity" renders.
- `Downloads`: `yale-quest-kit.zip` (series plan, 5 episodes of prompts), `part1-handoff.zip` (script, silent video), `SERIES_SCRIPT.md`, three original screen recordings (144 to 283 MB).
- `D:/AI slop for claude`: `studio/`, `render_work/`, `render_farm/`, `mac_render_test/`, `samples/` and most of `VoiceStudio/`. Export 02 may cover part of these.
- Skills: only `brick-sitcom-studio` is the user's own video skill (in exports 03 and 04). `earshot` and `real-sound` are third-party. No personal skills folder exists in `.claude`.

## Conversations with no export
Listed as candidates in the registry: Higgsfield clone for video generation, Video tutorial with Higgsfield connector (two), Open Skydive video creation, Making It Out of the Hood animation engine, Open-skydive repo clone, HANDOFF new chat continuation. A session named "GPU" also exists. Their relevance was not judged; only the user can decide.

## Update, later on 2026-12-23
The table above is the first pass. Newer results replace its rows for exports 02 and 04; details in [export-02.md](export-02.md) and [export-04.md](export-04.md).

- **Export 02** is pushed at `115ccb1` (158 files added, 181 entries, 189 assets, 0 errors): READY. "Package exists only on the PC" no longer applies.
- **Export 04** has been read by two sessions that did not write it: READY.
- **Fix during consolidation:** EXP-02-K-051 "Natural speed only" is marked `rejected`, with a reason copied from the render test in K-062. Its text is a current rule and agrees with EXP-01-K-018 and EXP-01-D-011. Treat it as active; what was rejected is sped-up and pitch-shifted voices.
- **EXP-02-P-012** leaves open which description made Leo 04. EXP-01-P-001 answers it: number 4.
- **EXP-03-F-060** is marked missing. The clips are not there, but the old-look frames are, in the Windows temporary folder `scratchpad/swarm/final`: Episode 4 shots 1 to 4, Episode 5 shots 1 to 5, and 13 frames of Episode 2. Completeness was not checked for every shot.
- **At risk:** the temporary folder `scratchpad/swarm` holds the Blender work folder (EXP-02-F-187) and those old frames. A Windows cleanup can delete them.
- **Byte-identical files between exports:** 01/02 6, 01/03 1, 01/04 1, 02/03 7, 02/04 1, 03/04 20.
- **Limits of the secrets scan:** text inside zip, xlsx, pdf and image files was not covered.
- **Not inventoried by any export:** `Desktop/AI SLOP TIME`, the video files in Downloads, `D:/CornerBoothAI`, `mac_render_test`, the MacBook's `brick_render` folder. Export 02 holds the code of `studio/` and `render_farm/`; their large files are only referenced.

### Second update
- **Export 03** is now `2ef6795` (69 entries): a normal follow-up commit with corrections. READY.
- **Export 02** is back to REQUIRES REVIEW: some of its code imports modules that no export contains. See [export-02.md](export-02.md).
- **Export 01**, reported by the EXP-03 session: rerunning Mom's accent recipe needs `VoiceStudio/voices/unused/mom_no_accent`, because `voices/mom` now holds the accented voice. The folder exists.
- **brick-sitcom-rebuild** must be kept: export 04 references files in it.
- **Local export (LOC)** is being made by another session, with the scope the user chose.

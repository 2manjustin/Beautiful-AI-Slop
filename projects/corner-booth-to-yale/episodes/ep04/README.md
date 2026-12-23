# Episode 4: Projectile Motion

**In production.** Planned length 45.0 s (1080 frames). Comes after Episode 3.

| File | What |
|---|---|
| `script.md` | The user's scripts for Episodes 3 and 4, exact. **For this episode use the Episode 4 table in Part 2 with "Fix 2"** |
| `config.json` | Settings so far. Not verified, voice takes are placeholders |
| `plan.md` | Shot table, timing, builders, story limits |
| `publishing/` | Draft title, caption and pinned comment. Not approved |

**The replaced line (0:01.8):** "This screaming baby is the reason I just caught a felony while studying for Yale." The older "air-raid siren" line is dead.

**Approved by the user:** script; 45.0 s instead of 43 s (2026-12-23); first look at scream, Leo studying, Booth Two, Dad scrolling and police light ("episode 4 shots look amazing"), so keep that look; the sound effects.
**Not approved:** any voice; the second look, which got no answer.

## Shots
Reported from the PC on 2026-12-23, 12:20 UTC: 21 of 23 shots final, 936 of 1,080 frames.

| State | Shots |
|---|---|
| Final, passed on 22 Dec, that log has no scores | h1, h2, h3a, h3b, h3c |
| Final, independent review 8 or more in all parts | c4b, c4c, c4d, c5a, c5b, c6a, c6b, c6c, c7a to c7e, c8a, c8c, c9 |
| Scored under 8, third versions being tested | c3a, c3b |

For the user to review, on the PC in `D:/AI slop for claude/samples/morning_review_2026-12-23`: whole-episode preview, voice picks with the other takes, Episode 5 places and figures.

**Voice picks: measured, heard by nobody.** All other takes are kept on the PC for the user.

| Line | Pick | Alternates |
|---|---|---|
| 1 Leo | sa5 | s2, s8, sa1 |
| 2 Leo | c8 | c3, c7 |
| 3 Customer 1 | r2b | r1c, r2a, r2c |
| 4 Leo | s3 | s2, sa5, s6 |
| 5 Customer 2 | e0 | e3, f4, g1 |
| 6 Mom | m1 | m7, m6 |
| 7 Leo | c8, calm and quiet: the tool cannot really whisper | c4, c2 |
| 8 Leo | changed at 10:00 UTC to a take that stands out more in the mix, see `E4_v3/VOICE_PICKS.md` on the PC | y1, y4, s4, s8 were the earlier choices |
| 9 Leo | c5 | c8 |
| 10 Leo | c5 | c2, c3 |

Speed that night: PC 7 to 9 s a frame, Mac 11 to 13 s for most shots; h3b 20 to 22 s, space 1.5 to 2 s.

**Known fault:** Leo's resting hands cut into his cuffs. Proposed fix: one shared resting-hand pose for all shots, `D:/AI slop for claude/render_work/swarm/look4/E4_v3/shared/rest_hand.py` on the PC.
`plan.md` is older (22 Dec, 22:00) and lists h3a and c9 as passed. The state above wins.

**Checked in the cloud on 2026-12-23:** the settings file has 0 faults (23 shots, 45.00 s) and a silent preview with grey cards builds. Twelve raw h3b frames (34 to 41 and 43 to 46) and its packed scene are in the GitHub release `macbook-brick-render-2026-12-23`, shot code b2c490906c. No other Episode 4 shot was found there.

## What remains
1. Let the user hear the voice picks and the alternates above. The sound must be better than Episode 3's (EXP-02-D-021).
2. Customer voices are new and need the user's ear.
3. Fix frame counts from the real takes. 45.0 s is the hard limit: extra time comes from shots without speech.
4. Finish and review the open shots, then finals, captions, assembly, whole-film review.
5. Cover and subtitles do not exist yet, only an older cover without an answer. Title and caption: draft in `publishing/`.

**Story limits:** before 0:18 nothing hints at the kick or the sun except the word "felony". The baby stays a hard toy. See `projects/corner-booth-to-yale/rules/STORY_RULES.md`.
**Questions for the user:** baby shaking strength, second look, real app names in the lines. All in `projects/corner-booth-to-yale/STATE.json`.
Older drafts stay in `migration/inbox/export-02/originals/scripts_and_rules/`.

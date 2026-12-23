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
Reported from the PC on 2026-12-23: all 23 shots final, 1,080 frames, film built (45.0 s). Automatic check: 0 faults, 1 warning (one cut in the first 3 seconds, the rule asks for two).
Independent review: 8 or more in every part for all shots from c3a on. h1 to h3c passed on 22 Dec, and that log has no scores. The user has not seen or heard it.

**Whole-film review of version 1: 7 of 10, so it does not pass.** Story 8, pictures 8, movement and cuts 7, captions and boxes 7, sound 7 (measured). Fixed, not scored again: last caption over the PASSED stamp, scream level, door-kick timing, louder flight and applause, two captions over a mouth, larger odds box. In work: Leo's book and cracked cup are missing in c8a and c8c, the cup also in c3b. Left as small: book cover differs between opening and end, Grandpa's white cuff in c9.

On the PC in `D:/AI slop for claude/samples/morning_review_2026-12-23`: `ep4_full_film.mp4`, the phone copy (16 MB), and the voice picks with the other takes.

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
1. Build version 2 and have the whole film scored again.
2. The user watches it with sound and decides on the voices. The customer voices are new. The sound must be better than Episode 3's (EXP-02-D-021).
3. Cover: the user chooses A (scream), B (Leo, arms out) or C (twitching eye), in the review folder. Title and caption: draft in `publishing/`. Subtitles: copy the SRT of the final build there.

**Story limits:** before 0:18 nothing hints at the kick or the sun except the word "felony". The baby stays a hard toy. See `projects/corner-booth-to-yale/rules/STORY_RULES.md`.
**Questions for the user:** baby shaking strength, second look, real app names in the lines. All in `projects/corner-booth-to-yale/STATE.json`.
Older drafts stay in `migration/inbox/export-02/originals/scripts_and_rules/`.

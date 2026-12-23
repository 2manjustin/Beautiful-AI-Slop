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
Seen in chat, not checked on the PC (CHAT-VIDEO-11, CHAT-VIDEO-12).
Checked on the PC on 2026-12-23, about 08:05 UTC.

| State | Shots |
|---|---|
| Finals there, automatic check passed | h1, h2, h3c |
| All frames there, final check never completed | h3a (58 frames). The video step crashed |
| Partly rendered | h3b: 17 of 46. c8a: 15 of 24, frames 16 to 24 to repair |
| Repaired version built, not reviewed | c9 (3 final frames) |
| Built, small motion test complete, no review found | c7a to c7e; older versions of c4b, c4d |
| Built, motion test missing or partial, no review found | c3a, c3b, c4c, c5a, c5b, c6a, c6b, c6c, c8c; newest c4b, c4d |

Speech on camera, so they wait for voices: c3a, c3b, c4b, c4d, c7b. Leo takes: 5 of line 1 (3.5 to 4.8 s), 10 of line 4 (2.7 to 3.5 s), 6 of line 8 (0.7 to 1.0 s), none heard by the user. No other Episode 4 takes were found.

**Known fault:** Leo's resting hands cut into his cuffs. Proposed fix: one shared resting-hand pose for all shots, `D:/AI slop for claude/render_work/swarm/look4/E4_v3/shared/rest_hand.py` on the PC.
`plan.md` is older (22 Dec, 22:00) and lists h3a and c9 as passed. The state above wins.

**Checked in the cloud on 2026-12-23:** the settings file has 0 faults (23 shots, 45.00 s) and a silent preview with grey cards builds. Twelve raw h3b frames (34 to 41 and 43 to 46) and its packed scene are in the GitHub release `macbook-brick-render-2026-12-23`, shot code b2c490906c. No other Episode 4 shot was found there.

## What remains
1. **Voices first, but ask.** The user stopped the voice and sound helpers: do not restart them without the user. Leo takes exist and nobody approved them (CHAT-VIDEO-13). After the go: make one Leo sample and let the user hear it. Proposed shouts: line 1 "CAUGHT A FELONY", line 4 "MY FUCKING PROBLEM", line 8 "FOR YALE!"; line 7 whispered, line 10 deadpan (EXP-02-S-005, never heard by the user). The sound must be better than Episode 3's (EXP-02-D-021). Try one natural take instead of joined pieces.
2. Voices for Mom and Customer 2 do not exist. Whether Customer 1 has a usable take is unknown. Customer voices need the user's ear.
3. Fix frame counts from the real takes. 45.0 s is the hard limit: extra time comes from shots without speech.
4. Finish and review the open shots, then finals, captions, assembly, whole-film review.
5. Cover and subtitles do not exist yet, only an older cover without an answer. Title and caption: draft in `publishing/`.

**Story limits:** before 0:18 nothing hints at the kick or the sun except the word "felony". The baby stays a hard toy. See `projects/corner-booth-to-yale/rules/STORY_RULES.md`.
**Questions for the user:** length, baby shaking strength, second look, real app names in the lines. All in `projects/corner-booth-to-yale/STATE.json`.
Older drafts stay in `migration/inbox/export-02/originals/scripts_and_rules/`.

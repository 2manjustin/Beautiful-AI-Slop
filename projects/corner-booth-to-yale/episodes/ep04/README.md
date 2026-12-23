# Episode 4: Projectile Motion

**In production, paused.** Planned length 45.0 s (1080 frames). Comes after Episode 3.

| File | What |
|---|---|
| `script.md` | The user's scripts for Episodes 3 and 4, exact. **For this episode use the Episode 4 table in Part 2 with "Fix 2"** |
| `config.json` | Settings so far. Not verified, voice takes are placeholders |
| `plan.md` | Shot table, timing, builders, story limits |

**The replaced line (0:01.8):** "This screaming baby is the reason I just caught a felony while studying for Yale." The older "air-raid siren" line is dead.

**Approved by the user:** script; first look at scream, Leo studying, Booth Two, Dad scrolling and police light ("episode 4 shots look amazing"), so keep that look; the sound effects.
**Not approved:** 45.0 s instead of the script's 43 s (Claude's choice, because line 1 needs about 4.6 s); any voice; the second look, which got no answer.

## Shots
Seen in chat, not checked on the PC (CHAT-VIDEO-11, CHAT-VIDEO-12).

| State | Shots |
|---|---|
| Finals passed | h1, h2, h3c |
| All frames there, no final check | h3a (58 frames) |
| Partly rendered | h3b: 17 of 46 raw. c8a: 15 of 24, frames 1 to 15 good, 16 to 24 to repair |
| Waiting | c9 for a repair, c8c for a new pose |
| Open | c3a, c3b, c4b, c4c, c4d, c5a, c5b, c6a, c6b, c6c, c7a, c7b, c7c, c7d, c7e |

**Known fault:** Leo's resting hands cut into his cuffs. Proposed fix: one shared resting-hand pose for all shots, `D:/AI slop for claude/render_work/swarm/look4/E4_v3/shared/rest_hand.py` on the PC.
`plan.md` is older (22 Dec, 22:00) and lists h3a and c9 as passed. The state above wins.

## What remains
1. **Voices first, but ask.** The user stopped the voice and sound helpers: do not restart them without the user. Leo takes exist and nobody approved them (CHAT-VIDEO-13). After the go: make one Leo sample and let the user hear it. Proposed shouts: line 1 "CAUGHT A FELONY", line 4 "MY FUCKING PROBLEM", line 8 "FOR YALE!"; line 7 whispered, line 10 deadpan (EXP-02-S-005, never heard by the user). The sound must be better than Episode 3's (EXP-02-D-021). Try one natural take instead of joined pieces.
2. Voices for Mom and Customer 2 do not exist. Whether Customer 1 has a usable take is unknown. Customer voices need the user's ear.
3. Fix frame counts from the real takes. 45.0 s is the hard limit: extra time comes from shots without speech.
4. Finish and review the open shots, then finals, captions, assembly, whole-film review.
5. Cover, title, caption, subtitles. None exist for this episode yet, only an older cover without an answer.

**Story limits:** before 0:18 nothing hints at the kick or the sun except the word "felony". The baby stays a hard toy. See `projects/corner-booth-to-yale/rules/STORY_RULES.md`.
**Questions for the user:** length, baby shaking strength, second look, real app names in the lines. All in `projects/corner-booth-to-yale/STATE.json`.
Older drafts stay in `migration/inbox/export-02/originals/scripts_and_rules/`.

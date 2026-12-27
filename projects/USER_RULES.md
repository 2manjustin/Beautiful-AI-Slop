# The user's standing rules, for every project

The one place for rules that apply whatever the video is about. Series rules live in `projects/<slug>/rules/`.
Status: **approved** = the user said or confirmed it. **practice** = Claude's working habit, never confirmed as a rule.
EXP ids: `migration/inbox/`. CHAT ids: `migration/chat-recovery/current-production-updates.md`.

## Never without asking first
Evidence: EXP-02-K-006 (checklist confirmed by the user), EXP-03-K-005, EXP-04-D-002.

- Post or upload anything. The user uploads.
- Spend money or credits. No paid service, no Higgsfield credits, no ElevenLabs (EXP-02-K-005, EXP-01-C-010). ElevenLabs settings inside pasted briefs do not change this (EXP-02-C-001). Exception since 2026-12-27: ElevenLabs voices for Corner Booth to Yale; the user bought the subscription.
- Change a word, beat or ending of a script (EXP-02-K-010). Report problems as suggestions.
- Delete the user's files.
- Download or install software on their PC. Never type passwords.
- Lower quality to save time.

## How to work
| Rule | Status | Evidence |
|---|---|---|
| The user writes the scripts. Claude builds the video. | approved | EXP-02-K-009, K-010 |
| Samples first: stills and a short moving or sound sample, then the full render. | approved | EXP-02-K-001, EXP-04-K-002 |
| Someone who did not build it scores 1 to 10. Under 8 is redone. Sound counts too. Builders score themselves too high. | approved | EXP-02-K-003, EXP-04-D-008 |
| A new version must look different at thumbnail size, not only on paper. | approved | EXP-03-K-001 |
| The user's ear decides voices. No tool here can hear: say "measured" or "heard by the user". | approved | EXP-02-K-004 |
| Voices run at natural speed. No speeding up, stretching or pitch shifting. If a line is too long, move the cuts. | current rule | EXP-02-K-051 (marked `rejected` by mistake; the rejected thing was sped-up voices), EXP-01-K-018 |
| Quality never drops to save time. Speed-ups are welcome when nothing visible is lost. | approved | EXP-02-K-002 |
| One look through the whole video. Never mix two render styles. | approved | EXP-04-K-006, EXP-04-D-009 |
| Smooth motion at 24 fps. The user found 12 fps choppy; 24 is Claude's answer to that. | approved in use | EXP-02-K-033 |
| Captions are in English. | approved | EXP-01-D-009 |
| "Audio" may mean the voice, not the music. Check which. | approved | EXP-02-K-012 |
| New files, temp files and caches go on drive D:, even if slower. | approved | EXP-02-K-007 |
| Full computer power is fine, but the computers must not crash. | approved | EXP-02-K-008 |
| Build tools that work for any video. The series and its name may change. | approved | EXP-02-K-009, EXP-02-D-001 |
| The repo holds the tools to make more videos, not the videos themselves. | approved | CHAT-VIDEO-03, CHAT-VOICE-02, CHAT-RENDERS-02 |
| Claude pushes branches. The user does the merging, unless they ask Claude to merge that time. | approved | EXP-03-K-007 |

## Privacy
The user's voice recordings, e-mail, computer addresses and passwords stay on their computers. Never commit or upload them (EXP-02-K-011, practice; treated as binding).

## How to ask the user (practice, EXP-01-K-009 and EXP-03-K-004)
- Plain words, one question at a time, 2 to 4 lettered options and your recommendation.
- Say what you found and what comes next before starting anything long.
- If the answer is vague, say which option you took and how to change it.
- **Silence is never approval.**

## How far Claude may approve on its own
For Episodes 1 and 2 the user allowed Claude to approve finished clips at 8 or more. Whether that covers later work was never settled (EXP-03-C-004).
Until they say so: independent review at 8+ for single shots, and the user still approves the look, the voice sample and the cover.

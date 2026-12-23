---
name: review-quality
description: Judge a still, clip, voice mix or finished film before the user sees it, with scores from 1 to 10 by someone who did not build it. Use after every build step, before a final render, before sending a film, or when asked "is this good enough".
---

# Review quality

Rule: **8 or more passes, by someone who did not build it.** Reasons and tables: `knowledge/production/grading.md`.

## Read
- The project's pass list, for example `projects/corner-booth-to-yale/rules/ACCEPTANCE_CHECKLIST.md`.
- `projects/<slug>/look/README.md` for the minimum and target pictures.
- `projects/USER_RULES.md` for what Claude may approve alone.

## 1. Prepare
1. Write down the file path, time and checksum of what is judged. Old copies have been graded by mistake.
2. Put the approved still or the benchmark next to it, same crop.
3. Give the reviewer the originals, the new frames and the script beat. **Not** earlier scores or the builder's opinion. Best is a fresh helper; if there is none, say that the review is not independent.

## 2. Automatic check
- Frames: `finish_kit.check()`, or for an episode `python studio/pipeline/qa_check.py SERIES/EPISODE`.
- An approved still wins over the general light limits.
- Film: size, length, loudness, black or frozen parts, words, bleeps, captions. List in `knowledge/production/grading.md`.

A clean automatic check is a start, not a pass.

## 3. Look
- **Still:** likeness 3, set and light 2, framing 2, polish 2, story 1.
- **Clip:** every frame on contact sheets, then risky frames at full size: bent arms, hands on things, quick turns, first and last frame.
- **Film:** likeness, light and set, acting, movement, camera, sound, story without sound. Watch it once muted.

For every score: the biggest visible difference and one concrete fix.

## 4. Decide
| Result | Do |
|---|---|
| All 8 or more | Pass. The main session still looks at a sample itself |
| Under 8 | Fix, review again with a fresh eye, at most 3 rounds |
| Under 8 after 3 rounds | Keep the best and tell the user openly which part is weak |
| Sound under 8 | Keep fixing, no round limit |
| Tiny fault, only visible with zoom | List it, do not redo |

## 5. Report
Score per part as given, reviewer, file checksum, faults left, and what was **not** checked. Always say that nobody here can hear: sound is measured, the user's ear decides.
The user still approves the look, the voice sample, the cover and the finished film. Silence is not approval.

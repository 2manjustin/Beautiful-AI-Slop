# How to judge a still, a clip or a film

The pass list of a series is in its project, for ours `projects/corner-booth-to-yale/rules/ACCEPTANCE_CHECKLIST.md`. Steps: skill `review-quality`.

## The rule
**1 to 10 by someone who did not build it. 8 passes. Under 8 is redone** (approved, EXP-02-K-003, EXP-04-D-008).
Practice around it: at most 3 rounds for pictures, then keep the best and say openly that it is below 8. Sound has no limit. A visible off-model detail caps a picture at 7.
How far Claude may approve alone: `projects/USER_RULES.md`.

## Picture score (EXP-03-P-005)
| Part | Points | Question |
|---|---|---|
| Likeness | 0 to 3 | Face, hair, clothes, glasses, proportions as in the reference? |
| Set and light | 0 to 2 | Same room and warmth, nothing burnt or black? |
| Framing | 0 to 2 | Close enough, faces readable, nobody cut off? |
| Polish | 0 to 2 | Nothing floating, poking through, noisy or stretched? |
| Story | 0 to 1 | Is this the beat in the script? |

A clip or film is scored in seven parts, each 8 or more: likeness, light and set, acting, movement, camera, sound, story without sound.

## Rules for the reviewer
- Did not build it. Sees only the originals and the new frames, not earlier scores.
- Looks at every frame sheet, and at risky frames in full size: bent arms, hands on objects, quick turns.
- For each score names the biggest visible difference and a concrete fix. Changes no files.
- Checks that the file is fresh: time and checksum. Once a graded picture was an old copy of another design (EXP-03-K-031).

## Why outside eyes
Builders gave themselves 8 to 9 where outsiders gave 5 to 7.5 (EXP-04-C-008). In one round the maker of a design also graded it, so those scores do not count as independent (CHAT-CHARACTER-03).
Reviewers also passed faults by mistake. The main session looks at a sample itself.

## What stops a shot (EXP-02-K-034)
A fault visible at normal size without zoom, a hand through a cuff in a held pose, or a jumping arm. Smaller things are listed, not redone.

## What the automatic check can and cannot do
`finish_kit.check()` finds burnt areas, wrong brightness, jumps, missing or damaged frames.
- The approved still wins over the general limit. Run on the 12 approved stills on 2026-12-23, it passed 10. `clip_4c` (white notebook close up) and `clip_5` (white order slip) broke the light limits, although the user approved them.
- So for a shot with an approved still: allowed = the still's own value plus 0.02, or 1.25 times its value for burnt areas.
- It cannot judge likeness, acting, a joke, or whether a hand looks natural.
- A top-band flicker number above about 5 is a hint of a jump. Look.
- **Nobody here can hear.** Loudness, pitch and words can be measured. "Forced" or "robotic" cannot (EXP-02-K-057). Voice checks: `knowledge/audio/`.

## Finished film (EXP-01-W-005)
| Check | How |
|---|---|
| Size, length, frame rate | `ffprobe` |
| Loudness | ffmpeg `ebur128` |
| Black or frozen picture | ffmpeg `blackdetect=d=0.1:pix_th=0.05`, `freezedetect=n=0.0005:d=1.2` |
| Every shot present, in order | contact sheet, looked at |
| Words | transcribe the finished mix and compare with the script |
| Bleeps | cover the whole word, in sound and caption |
| Mouths | move only when that figure speaks |
| Captions | on time, inside the safe area. If burned in, do not upload the subtitle file too |
| Phone copy | plays to the end |

A film passes only when the user has watched it.

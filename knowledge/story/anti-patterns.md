# Script anti-patterns

Two sources, kept apart. The first table is about our own videos. The second is from the research and shows
**possible** risks: nearly all have low confidence, and none was measured with retention data.

## Seen in our own scripts

| Problem | What happened | Repair |
|---|---|---|
| Slow start | An opening of about 14 s with narration about the world. 27.96% stayed to watch in the first 1.5 h | Start with the conflict on frame 1 |
| Too long for its story | 70 s film, about 20 s watched on average, early numbers | 35 to 45 s in the current series |
| Answer too early | A draft showed the secret object at 0:00 and said the joke at 0:13 | Hide it until 0:27, in picture, words, HUD, cover and post text |
| Soft question | A draft opened with something annoying, but with no question until 0:18 | One line at 0:02 that names the strange outcome, not how it happens |
| Words do not match the picture | Orders were shouted over a tea-pouring shot | Put a picture beside every line in the script table |
| Literal recap | "Last time on..." | One 2-second line that also carries the joke |

These are the user's and the analytics tool's readings. The numbers are early and small: `knowledge/publishing/analytics.md`.

## From the research (X001-X008)

| ID | Pattern | Ask yourself | Confidence |
|---|---|---|---|
| X001 | Ending unrelated to the setup | Which exact earlier image does the ending turn? | Medium for the contrast, low for the cause |
| X002 | Complaint without a new action | What does the lead do that changes something? | Medium for the contrast, low for the cause |
| X003 | Repetition without a new cost | What is worse the second time? | Low |
| X004 | Only makes sense to returning viewers | Can a stranger say who wants what? | Low |
| X005 | Mood without a readable object | What is disturbed in frame 1, and who is affected? | Low |
| X006 | Every payoff left to a vote or part two | What is solved in this video? | Low |
| X007 | Judging a story by reach alone | Is this even a story, or an advert or demo? | High, but only as a research rule |
| X008 | Generic shock line | Would this first line fit any other video? Then replace it | Low |

Corrections, exceptions and examples: `knowledge/research/database/anti-patterns.csv`.

## Add to this list

When a published video or a review shows a new fault, add one row to the first table: what happened, the number or
the reviewer's words, the repair. Do not write a cause as a fact when only one video shows it.

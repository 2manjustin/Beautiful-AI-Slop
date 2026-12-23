# Reading the numbers

## What to write down

Three times per video **and per app**: about **24 hours, 7 days and 30 days** after upload (user rule, `EXP-02-K-026`).
Numbers from other moments go in as `early`, and are not compared. Log: `knowledge/publishing/performance-log.csv`.

| Column | Where to find it | Tells you |
|---|---|---|
| `stayed_to_watch_pct` | YouTube Shorts: viewed against swiped away | Does the opening stop people? |
| `retention_3s_pct` | Instagram, TikTok: people still there after 3 s | The same question. **Not the same number as YouTube's** |
| `avg_view_s`, `avg_viewed_pct` | All apps, under different names | Does the story hold? |
| `completion_pct` | Where shown | Does the ending arrive? |
| `shares`, `reach` | Instagram: sends for each person reached. Others: shares | Do people send it on? |
| `views`, `engaged_views`, `likes`, `comments`, `saves`, `new_followers` | All | Size, and later interest in the series |
| `notes` | The retention curve: **the exact second** with the biggest drop | The most useful fact for the next script |

A screenshot of the analytics page is enough for the user to give. Claude copies the numbers.
**Leave unknown cells empty.** Never write 0 for unknown, and never work out retention from views.

## Read it in this order

| What you see | Probable weak part | Try next |
|---|---|---|
| Low stayed-to-watch or 3 s number | Frame 1 and the first line | Another opening, same body |
| Good start, then a drop before 0:10 | The question is unclear, or the picture stands still | Faster lock-in, clearer stakes |
| Drop near 0:20 | No second question | A rehook that flips the situation |
| Drop just before the end | The answer was guessed, or the ending drags | Hide the answer better, cut the tail |
| People watch, few share | Nobody comes to mind to send it to | An everyday problem with a clear "that is you" |
| Good percentages, few views | Reach, not story | Do not change the script for this. Wait for 7 days |

Watch that second of the film before you name a cause. Say "probably" until a second video shows the same.

## Targets

From the user's V2 brief for the current series, set after Episode 1: **stayed to watch above 55 to 65%, average
viewed above 45 to 55%.** They are goals, not market averages. A shorter film gets a higher average percentage more
easily, so look at seconds too.

## What we know today

| Video | Known |
|---|---|
| Episode 1, 70 s, YouTube Shorts, after about 1.5 h | 462 views, 144 engaged, 5 likes, 27.96% stayed, 29.38% average viewed, about 20 s |
| Episodes 1 and 2, Instagram, under 1 day old | 23.3 s of 70 s (33%) against 21.8 s of 43 s (51%). The shorter film raised the share, not the seconds watched. Shares: 19 against 2 |
| Episodes 1 and 2, TikTok, under 200 views each | 14.9 s (21%) against 8.8 s (21%) |
| Slow spots timed on the films | Episode 1: first cut at 6.8 s. Episode 2: no speech from 0:23 to 0:38. Probable causes, no retention curve seen yet |

Very early and one video only, so it is a starting point, not proof. The user's brief also says "about 500 views across
platforms". That has no split by app or time, so it is not in the log. The analytics tool advised starting in the
middle of the action and shorter episodes (45 to 55 s). The user chose 35 to 45 s.
**The new format holds a larger share on Instagram, but not more seconds, in these early numbers.**

## Compare fairly

- Same app, same moment (24 h with 24 h), and a similar length.
- Fewer than about 5 videos: describe, do not conclude.
- One very big or very small video is not a pattern. Look at the middle value.

```
python knowledge/publishing/log_report.py
```

It checks the log for mistakes, lists missing snapshots, and shows each video beside the middle value of the others.

## Feed it back

After each 7-day row, write in the episode's own folder, in five lines or less: what held, where people left, the one
change for next time. Then:

1. A fault seen in the film: add a row to `knowledge/story/anti-patterns.md`.
2. A test finished: write the result in `knowledge/publishing/open-tests.md`.
3. After about six videos: compare engines and kinds of opening. Make more of the kind with the best stayed-to-watch
   and most shares per 100 likes, and keep one in four videos for something new. (Proposal, not a user rule.)
4. Change a story rule only when several videos agree **and the user says yes**.

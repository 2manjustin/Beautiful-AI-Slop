# Research

What is known about short story videos made by others. It feeds ideas and openings. **It suggests tests; it does not
prove what goes viral.** Our own numbers (`knowledge/publishing/performance-log.csv`) beat this folder as soon as there are enough.

## Load only what you need

| Need | File | Size |
|---|---|---|
| A story shape for an idea | `knowledge/research/database/frameworks.csv` | 16 rows |
| A kind of opening | `knowledge/research/database/hook-families.csv` | 19 rows |
| Ready ideas with three openings each | `knowledge/research/database/priority-opportunities.csv` | 10 rows |
| Mistakes to avoid | `knowledge/research/database/anti-patterns.csv` | 8 rows |
| How to score an idea | `knowledge/research/database/scoring-weights.csv` | 10 rows |
| Why people keep watching | `knowledge/research/database/psychology-retention.csv` | 13 of 60 rows, those with a definition |
| Strong against weak videos of one creator | `knowledge/research/database/comparisons.csv` | 8 pairs |
| Example videos to look at | `knowledge/research/database/top-videos.csv` | 47 of 394 rows: the 27 watched stories, and others from 1M views |
| Blocky 3D examples by category, with sources | `knowledge/research/inspiration-videos.csv` | 23 rows |
| How three strong videos are built | `knowledge/research/reference-breakdowns.md` | 1 page |
| Ten ideas and a four-week plan (proposal) | `knowledge/research/what-to-post.md` | 1 page |

Do not open the full workbook for a normal idea session. It is large. IDs link the files: H = hook family,
F = framework, O = idea, V = video, X = mistake, P = comparison.

## Originals

- `knowledge/research/Viral_Content_Intelligence_Database.xlsx`: the user's workbook, version 1.0, 20 December 2026, 18 tabs. Exact copy.
- `knowledge/research/Viral_Content_Intelligence_Research_Brief.pdf`: its 3-page summary. Exact copy.
- Both came from branch `claude/project-thread-2owar2`, commit `3b97d76`. The only names inside are public creator accounts.
  The user's zip had more files (a hook rubric, a compact context). They are on the user's PC, not here (`EXP-02-A-014`).

After changing the workbook, write the small files again (needs the free package `openpyxl`):

```
python knowledge/research/export_database.py
python knowledge/research/export_database.py --check
```

## What it found

| Finding | Evidence | Trust |
|---|---|---|
| Show one visible threat | Two 35 s protector stories of one creator: 8.2M against 19.3K | Low for the cause |
| Bring the same object back at the end | 834K and 755K against 59.2K, both compared with the same weaker video | Low for the cause |
| Pay off care with visible proof | 3.6M against 112K, but different genres | Low |
| Give the lead a real decision | 4.9M against 138K, two stories of about 141 s | Low for the cause |
| No single opening formula | 5.2M and 2.8M with different pace | A counterexample only |
| Everyday problems get shared more | 66 and 52 shares per 100 likes against 34 for a fantasy story | Three videos only |

## Limits, say them when you use this

- Instagram workbook: 394 videos found, 151 screened, **27 stories really watched and described**. 20 of those have
  view counts: 10 above 1M, 3 between 500K and 1M, 7 below 500K.
- Many come from a few creators. The highest three (about 100M) are pinned hits of one studio.
- **No retention data, no reach, no traffic source.** Nothing here shows why a video did well.
- It is a chosen set, not a fair sample. It gives no hit rate, trend, saturation or best length.
- Most hook families rest on one or two videos. A score such as 82.2 is an editor's opinion, not a forecast.
- It has none of the three reference creators and no blocky Roblox-style videos.
- In `inspiration-videos.csv`, many view counts come from articles, some of them selling tools. They were not checked at the source.

## Reading the idea scores

`Priority score` uses only the factors that could be scored. `Known weight` says how much of the 100 points that was.
`Floor score` counts the unknown ones as zero. Example: 74 of 90 known points = 82.2, floor 74. Look at both.
Tiers: S 90+, A 80+, B 70+, C 60+, D below 60. The workbook puts an idea with weak evidence lower, whatever its score.

## The master research prompt

`knowledge/research/viral_research_master_prompt.md` is the long prompt the user pasted at the start of an older chat
(`EXP-04-P-001`), copied byte for byte. **It is a template and a proposal, not a set of rules and not a task to run.**

- That chat never ran it (`EXP-04-K-070`). There is no record here of anyone running it.
- But the workbook has the file name, main tabs, IDs and score weights that the prompt asks for. So it was
  **probably** made from this prompt, or a close version, in another tool. Ask the user if it matters.
- It names another project title and another AI tool. Ignore both. Its size targets were not reached (19 of 30 to 50 hook families).
- Reuse it only when the user wants new, large research. Take the parts you need: views, not likes; weak examples
  beside strong ones; compare a creator with their own average; no invented numbers.
- Its extra ideas live on here: feed back our own numbers (`knowledge/publishing/analytics.md`), test openings
  (`knowledge/publishing/open-tests.md`), keep a list of mistakes (`knowledge/story/anti-patterns.md`).

## Adding research

1. Write the date read, the link and who reported the number. Mark a number you did not see at the source.
2. Add new examples to `inspiration-videos.csv`. Use the workbook only for a planned larger update, and keep old rows.
3. Study structure only. Do not store other creators' videos, pictures or full transcripts.

Other tool research: `knowledge/research/roblox-studio-workflow.md`, a proposal for making the blocky look in Roblox Studio. Not tried; see `providers/roblox-studio.md`.

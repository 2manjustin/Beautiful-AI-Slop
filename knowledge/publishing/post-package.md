# Post package

Everything the user needs to upload one episode. Texts and
subtitles go in `projects/<slug>/episodes/<ep>/publishing/`. Films stay on the user's computer.

| Item | Rule | Status |
|---|---|---|
| Full film | MP4, 1080x1920, vertical | Used for Episodes 2 and 3 |
| Phone copy | Same film, under 30 MB, kept beside the full file | Used (`EXP-02-K-068`) |
| Subtitles | SRT, English, exact words of the film | Used |
| Cover | 1080x1920 picture, three variants, the user chooses | Used (`EXP-02-W-008`) |
| Text file | Titles, caption, hashtags, YouTube title and description, pinned comment | Used |

Examples: `projects/corner-booth-to-yale/episodes/ep02/publishing/` and `projects/corner-booth-to-yale/episodes/ep03/publishing/`.

## Title and caption

The pattern below was used for Episodes 1 to 3. It is **in use, not proven**.

- **Title:** the situation as one plain sentence, from the viewer's side. Example: "POV: You set a timer on your own mother".
  Offer two others.
- **YouTube title:** the same line, then `| Episode N`.
- **Caption, line 1:** exact numbers or objects from the film. **Line 2:** who to send it to ("Send this to someone who...").
  Then the series name and episode.
- **YouTube description:** two or three short sentences: who wants what, what is in the way.
- **Pinned comment:** one easy question about the viewer's own life. Reply to early comments.
- **Hashtags:** five on Instagram and TikTok, three on YouTube. About the topic, not general ones.
- Promise only what the film shows. No generic shock lines.
- **Never give away the open loop** in the title, caption, hashtags, cover or pinned comment.

## Cover

- One clear face or object, readable at thumbnail size. Two to five words, large.
- The profile grid shows only the 3:4 middle. On 1080x1920 keep face and words between **y = 240 and y = 1680**.
- It may show the question, never the answer.
- Make three variants, look at each at phone size and in the 3:4 crop, then let the user choose.

## Safe zones

Parts of the picture that the apps cover. These are cautious estimates of ours, not official numbers, and apps change.

| Zone | Share of the picture | On 1080x1920 |
|---|---|---|
| Top bar | top 7.5% | above y = 144 |
| Bottom text | bottom 20% | below y = 1536 |
| Right buttons | right 12%, from 52% to 80% of the height | x over 950, y 998 to 1536 |

Captions sit in the lower middle with their lower edge at 77.6%. HUD goes in the top corners.
The values the tools use are the `studio/pipeline/templates/safe_zones.json`. Change them there.

## Before the user uploads

1. The film passed review at 8 of 10 or more, by someone who did not build it.
2. The automatic check has no FAIL.
3. The user has seen the film and chosen the cover.
4. Watch the phone copy once with sound and once without.
5. The SRT, title and caption match the film, and nothing spoils it.
6. No watermark. No brand or game names that should not be there.
7. Words about drugs, violence or strong swearing are pointed out to the user: they may limit reach. The user decides.
8. `knowledge/publishing/platform-rules.md` was checked in the last three months, also for AI labels.

## While uploading (the user)

1. Upload the clean full file to each app separately. Use the phone copy only if an app refuses the full one.
2. Add cover, title, caption, subtitles and the AI label where it applies.
3. Pin the comment.
4. Tell Claude the app, date, time and version. Then the log can start.

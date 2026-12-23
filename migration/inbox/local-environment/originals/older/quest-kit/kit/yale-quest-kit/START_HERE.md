# Start here

## 1. Unzip this folder somewhere easy
For example `Documents/yale-quest-kit`.

## 2. Open Claude Code in the folder
In a terminal:
```
cd Documents/yale-quest-kit
claude
```
Claude Code reads `CLAUDE.md` in this folder automatically, so it already knows the project.

## 3. Paste this as your first message to Claude Code

```
Read CLAUDE.md and do the "First run" steps for me. Check that ffmpeg and Python are installed
(ask me before installing anything). Make my original video 4K and a vertical version, then build
a placeholder preview of the whole series so I can see it. Tell me where the files are. After that,
help me make the missing clips. Ask me whether I want to make them myself in my video tool or use
the paid Veo API.
```

## 4. Other things you can ask Claude Code
- "Make episode 1 in 4K."
- "Make vertical versions of every episode for TikTok."
- "I put my new clips in the inbox folder. Sort them into the right shots and rebuild."
- "Change episode 3 so Leo's essay is about his little sister instead." (it edits `series_plan.json`)
- "Add a 6th episode where Leo moves into his dorm."
- "Give me the prompts for episode 2 so I can paste them into Flow."

## Without Claude Code
Install ffmpeg and Python 3, then:
```
python3 upscale.py clips/ep01/shot01.mp4 --size 4k
python3 make_series.py status
python3 make_series.py build --placeholders --season
```

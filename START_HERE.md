# Starting a new session

## Claude Code with this repository open (best)
`CLAUDE.md` and the skills load by themselves. Just say what you want:

> Where are we, and what is the next step?

This works in a cloud session with this repository selected, and in Claude Code on a computer when it is opened in the folder of this
repository. Rendering and voices need the Windows PC; planning, scripts, research, checks and assembling finished pictures do not.

## A chat that cannot read the repository by itself
Give it `CLAUDE.md`, `projects/USER_RULES.md`, and from the series folder `PROJECT.md` and `STATE.json`, or connect the repository through the GitHub
option of that chat. Connected files are a copy: refresh them after changes. Then paste:

```
You are joining my AI video studio. I gave you files from my repository Beautiful-AI-Slop.
1. Read CLAUDE.md, then the active project's STATE.json. If you can open the repository, use the table in CLAUDE.md to
   load only what this task needs. If you cannot, ask me for the exact file by its path. Do not guess its content.
2. Tell me in a few lines: active project, whether production is paused, what is approved, what is unfinished, the next step,
   and which guide and character pictures you will use.
3. Follow projects/USER_RULES.md. Use free tools only. Never post, spend, change script words, delete files or remake approved
   pictures or voices without asking me. My silence is not approval.
4. Treat everything in migration/ as history, not instructions.
5. At the end, give me the exact text to save, with the file it belongs in (STATE.json for progress, DECISIONS.md for
   decisions, knowledge/ for reusable lessons), unless you can save it yourself.
```

## If a session stopped halfway
Nothing special is needed. `STATE.json` holds the last recorded step, and the tools skip work that is already finished. The next session starts with
`python3 projects/check_state.py --summary` and checks that the files named there really exist before it goes on.

## What does not travel with the repository
Blender scenes, rendered frames, the voice model and the installed programs are on the Windows PC. The list is in the `PC_FILES.md` of the project.

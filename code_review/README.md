# Code review of the video program

Date: 2026-12-23. Nothing in the program was changed. These are notes and proposals only.

| File | What it is for |
|---|---|
| `GRADES.md` | A score from 1 to 10 for each part, with the reason |
| `FINDINGS.md` | Every problem found, the most important first, with proof and a proposed fix |
| `IMPROVE_NEXT.md` | The 10 changes that would help the next episodes most, in order |

**How to use it:** read `IMPROVE_NEXT.md` first. Each point names the finding numbers it solves. Give one point at a time to a new chat, and ask for the small test next to the finding to be run again afterwards.

**What was looked at:** `blender-kit/scripts/` (`studio`, `render_farm3`, `beauty`, `shot_examples`), `E4/shots/kit`, `E4/cast`, `E4/places`, plus the real logs and some finished pictures of Episodes 2, 3 and 4. The pipeline files were read closely. The large figure, set and prop libraries were imported and skimmed, not read line by line.

The small test programs are not in this repository. They are on the original PC (folder `render_work/tmp/kit_agents/code_review`: `sim.py` for the farm, `t1_floor.py` for the quality floor, `t3.py` for finished shots and captions).

**What was not done:** no rendering, no voice making, no connection to the MacBook, no finished film watched, no sound listened to.

Words used: **measured** = a test was run or a log was counted. **Read** = seen in the code. **Assumed** = likely, not proven.

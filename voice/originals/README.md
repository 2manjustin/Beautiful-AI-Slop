# Original scripts (for looking things up)

They have fixed paths to `D:/AI slop for claude`. Use `../tools/` for new work.

| Folder | State | Needs, not in this kit |
|---|---|---|
| `voicestudio/` | made the locked voices and the lines of Episodes 1 and 2 | the models; `voice_check/*.mp3` for `refs.py`; earlier takes in `VoiceStudio/takes` for `accent.py`, `clone.py` and the check scripts; `check_acted.py` needs the user's recordings |
| `shouting_ep3/` | made the approved screams | **the user's recording and clips made from it**; Episode 3 takes; Chatterbox. `kit.py` must run from a folder with `pick_functions.txt` beside it. `alt.py` and `alt5.py` were tries at one natural take. |
| `shouting_ep3_mix/` | Episode 3 mix | the `studio/` program and the Episode 3 files. `lock.py` and `build_mad.py` are tied to that one episode; `lock.py` writes into `studio/`, do not run it again. |
| `shouting_ep4_UNREVIEWED/` | first Episode 4 tries, not heard by the user, stopped by its time limit | guide clips made from the user's recording |
| `REJECTED_high_pitched_shouting/` | the user said no | - |
| `listen.py` | anger score | Earshot |
| `tts_local.py` | how the `studio/` program asks for takes | `studio/` and the models |

In `leo_lines.py` and `mom_lines.py` only the `ep1` lines match a finished episode. The other lines belong to replaced scripts.

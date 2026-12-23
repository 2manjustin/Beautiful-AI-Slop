---
name: studio-pipeline
description: Fast episode pipeline in D:/AI slop for claude/studio (one settings file per episode); use it for every episode from Ep 2 on
metadata:
  type: project
---

Since 2026-12-22 every episode is assembled with `D:/AI slop for claude/studio` (read its README.md first): `config/epXX.json` holds shots, lines, sounds, music silences, HUD and captions; `build_audio.py`, `render_episode.py --preview/--final`, `qa_check.py`, `bank.py`.

**Why:** the user asked for a way "to make production faster but not losing quality" (directive of 2026-12-22, which also puts Episode 2 first, then Episodes 3 and 4).
**How to apply:** change timing only in the settings file; Blender finals stay at 48 samples. The directive mentions ElevenLabs, but the free-local-voices rule stands ([[approved-voices]]). Related: [[episode-status]], [[quality-floor]].

2026-12-22 about 20:00: the user listened to the 16 new effects and the organ for Episodes 3 and 4 (`samples/ep3_ep4_sounds/sounds_ep3_ep4.mp3`): "the sample sounds sound great!" So these sounds (`fx4.py`, synthesised by us) are approved; do not remake them.

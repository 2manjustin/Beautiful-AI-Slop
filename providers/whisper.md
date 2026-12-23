# Whisper (openai-whisper)

**Status: allowed, in use for word times and for checking words.** Free, local, runs on the processor. (EXP-01-K-026, EXP-02-W-002)

- Working choice: `openai-whisper 20250625`, model `base`, in the PC's normal Python 3.13. Keep the model on drive D.
- Set `whisper_python` in `studio/pipeline/machine.local.json` to that Python. Ask before installing it anywhere else; the first run downloads the model.
- **Rejected: `faster-whisper`.** It failed on opening files and crashed on longer clips.
- Accuracy: within 0.12 s of hand-checked times on 3 test lines. Look at the captions of every new take once.
- It is told the script's words and only finds their times, so it does not prove that the words were really said. `studio/voice/check_words.py` listens freely for that.
- It handles English. A foreign exclamation before an English word is timed as "Aiya". Other spellings: `"_sounds": {"foreign word": "English sound"}` in the series' `voices/pronunciations.json`. Whole foreign phrases need word times by hand.
- Without Whisper: `studio/pipeline/HANDOFF.md`, "Word times without Whisper".
- It has not run in this repository; the tests use a stand-in.

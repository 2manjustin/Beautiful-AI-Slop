# Export 01: free local voices for the user's videos

**Source.** The conversation "AI voice creation app", 2026-12-22 to 2026-12-23. The user asked for an app like ElevenLabs without a subscription. It became the voice department for their vertical video series.

**What matters most**

1. Qwen3-TTS runs free on the user's own PC and made voices the user accepted after rejecting several other engines.
2. Three voices were chosen by the user's ear and locked: Leo (04), Mom (strong accent 4) and Grandpa (strong accent 2). The clips, transcripts and exact recipes are in this package.
3. A working routine exists: design voices, let the user pick, clone the lines, check them, get approval, hand over to picture. It supplied the released Episodes 1 and 2.
4. The user's ear decides. Word and closeness checks only catch broken takes, and a separate pitch check is needed.
5. Captions stay in English even when a character speaks Mandarin. Takes stay raw: no speeding up, cutting or pitch shifting.

**Unfinished.** The voice app itself was never built. Mandarin pronunciation was never checked by a native speaker.

**Handle with care**

- Line lists for Episodes 2 to 4 in `leo_lines.py` and `mom_lines.py` come from scripts the user has replaced.
- Engine, routines and checks suit any series. The characters and their story belong to one project, and the content direction is not final.
- The live graphics card lock script existed only in a temporary folder; this package holds a copy.
- The user's own voice recordings were left out on purpose. Ask before adding them.

**Reading order.** CURRENT_STATE, DECISIONS, KNOWLEDGE, WORKFLOWS, then PROMPTS, ASSETS and CONFLICTS as needed. References such as `L1190` point to lines of the local transcript.

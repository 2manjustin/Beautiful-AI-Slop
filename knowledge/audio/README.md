# Audio knowledge

Lessons for any series. Facts about one series (its voices, spelling, delivery) are in `projects/<slug>/voices/`.

| File | Read it when |
|---|---|
| `knowledge/audio/voices.md` | making or changing a voice, or making lines |
| `knowledge/audio/checks.md` | judging takes or a finished mix |
| `knowledge/audio/mix.md` | placing music, effects, silences, bleeps |
| `knowledge/audio/rejected.md` | before you suggest an engine, a voice or a music style |

Tools: `studio/voice/README.md` (voices), `studio/pipeline/build_audio.py` (mix). Engines: `providers/`.

## The rules that matter most
1. **The user's ear decides.** (user-approved for choosing voices, EXP-02-K-004.) The assistant cannot hear. Say "measured", never "sounds good".
2. **Natural speed only. CURRENT rule.** Whole sentences; no speeding up, stretching, pitch shifting or cutting of pauses. If a line does not fit, move the cuts, or ask the user for a shorter line. (EXP-02-K-051, EXP-01-K-018, EXP-01-D-011.)
   *Wrong label in the archive:* EXP-02-K-051 is marked `rejected` there, with a reason copied from a render test. What the user rejected was sped-up and pitch-shifted voices.
3. **Voice first, pictures second.** Measure real takes before frame counts and lips. (EXP-01-K-019)
4. **Free and local.** No paid voice service. (EXP-01-K-001)
5. **Never use a voice or a take the user has not heard.** Silence is not approval.
6. **Recordings of a real person stay private.** Never in this repository, never sent to a service. (EXP-01-A-004, EXP-02-K-011)
7. **"Audio" may mean the voice, not the music.** Ask which. A request for "more engaging, more upbeat" sound was once answered with new music; the user meant the voice. (EXP-02-K-012)

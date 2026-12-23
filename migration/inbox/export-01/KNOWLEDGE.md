# Knowledge

- `<project>` = `D:\AI slop for claude` on the user's Windows PC.
- `L123` = line 123 of this conversation's transcript, `ea821687-3185-4625-95bd-d5fcd0fd16d2.jsonl`. Times are UTC.
- "Episode chat" = the Claude session "Video rendering model selection" (export 02), which owned picture, lip sync, mix, captions and rendering. What it relayed is marked as relayed.
- "Standing" lines give detail; the `authority` field is the classification.

### EXP-01-K-001: Free, local, no subscription
- source: conversation "AI voice creation app", 2026-12-22
- topic: cost, tools
- stage: voice
- scope: global
- authority: user_approved
- behavior: desired
- confidence: high
- evidence: user, L4: "so i dont hav e to buy an eleven voice labs subscrbison"

The original request: an app "like elven labs for creating ai voices so i dont hav e to buy an eleven voice labs subscrbison" (L4). The episode chat reports the user wants only completely free models (L343). A later pasted brief contained ElevenLabs settings; they are not used (V2_BRIEF.md, "Our standing rule").

### EXP-01-K-002: The user's ear decides; measurements do not
- source: conversation "AI voice creation app", 2026-12-22
- topic: judging voices
- stage: quality_review
- scope: global
- authority: implemented_verified
- behavior: desired
- confidence: high
- evidence: rejections by ear relayed at L343 although word checks were clean; every voice since was chosen from audio samples (L793, L876, L1190)
- limitations: the user never stated this as a rule; it is inferred from repeated behaviour

Voices that scored nearly perfectly in speech recognition were rejected as "robotic" and "both sound like shit" (user's words as relayed by the episode chat, L343). Use measurements only to discard broken takes, and always send audio before using a new voice. Claude cannot hear audio and must say so.

### EXP-01-K-003: Captions are always English
- source: conversation "AI voice creation app", 2026-12-22
- topic: caption language
- stage: captions
- scope: global
- authority: user_approved, implemented_verified
- behavior: desired
- confidence: high
- evidence: user, L1628: "keep the captiosn as english so vioewers can understnad"; caption checked in the finished Episode 1

"keep the captiosn as english so vioewers can understnad" (L1628). When a character speaks another language, the caption carries the English meaning at that moment: voice "Leo! 快点! Front counter, now!", caption "Leo! Hurry up! Front counter, now!".

### EXP-01-K-004: A little real Mandarin is welcome for Mom and Grandpa
- source: conversation "AI voice creation app", 2026-12-22
- topic: Mandarin in dialogue
- stage: script
- scope: project_specific:corner-booth-to-yale
- authority: user_approved
- behavior: desired
- confidence: high
- evidence: user, L1190: "u can also add some real chinese if you need to add some authenticity"; user, L2018: "With Mandarin"

"u can also add some real chinese if you need to add some authenticity" (L1190). The user then chose the Mandarin version each time it was offered: Ep 1 (L1544, L1628), old Ep 2 lines 1b and 4 (L1908), old Ep 3 line 9 (L2018), new Ep 2 speech ("B", reported by the episode chat). Pattern that works: a short Mandarin phrase beside English that carries the same meaning, so the joke survives for non-speakers. Offer it as a choice; do not change a script silently.

### EXP-01-K-005: Prefer showing a joke in text when that is stronger
- source: conversation "AI voice creation app", 2026-12-22
- topic: jokes in on-screen text
- stage: script
- scope: reusable_creative
- authority: user_approved
- behavior: desired
- confidence: medium
- evidence: user, L1908: "dont say 45 seconds later just say it in the captions so its even stronger"
- limitations: one gag, in a script that was later replaced

Standing: User-approved for one gag.
"dont say 45 seconds later just say it in the captions so its even stronger" (L1908). A time-skip gag ran as on-screen text over a ticking clock with no voice.

### EXP-01-K-006: Work on D:, not C:
- source: conversation "AI voice creation app", 2026-12-22
- topic: disk use
- stage: infrastructure
- scope: global
- authority: user_approved, implemented_verified
- behavior: desired
- confidence: high
- evidence: user, L259; user as relayed by the episode chat, L1422: "DO NOT use the C drive"

User asked to move the project to the D: version (L259). The episode chat relays "DO NOT use the C drive" and "Use the D drive even if it is slower" (L1422). Implemented by `originals/VoiceStudio/scripts/env.sh`.

### EXP-01-K-007: Prefers parallel work, but wants the priority item fastest
- source: conversation "AI voice creation app", 2026-12-22
- topic: parallel work
- stage: infrastructure
- scope: global
- authority: user_approved
- behavior: desired
- confidence: medium
- evidence: user, L396: "just do it all at once"; pause explained to the user at L1623
- limitations: the pause for urgent renders was explained, not explicitly approved
- related_decisions: EXP-01-D-012

Standing: User-approved, with a practical limit.
"No start the voices too at the same time just do it all at once" (L396). Later, voices were paused because sharing 8 GB of graphics memory made each render frame many times slower (L1587, L1623). Rule in practice: run processor work and downloads in parallel; give the graphics card to one heavy job when a deliverable is urgent, and tell the user why.

### EXP-01-K-008: The user uploads; Claude never posts
- source: conversation "AI voice creation app", 2026-12-22
- topic: who publishes
- stage: publishing
- scope: global
- authority: implemented_verified
- behavior: desired
- confidence: high
- evidence: user, L1264: "render it all up for me so I can get ready to upload it"

Standing: Implemented. The user said "so I can get ready to upload it" (L1264). Deliver upload-ready files plus a small phone preview.

### EXP-01-K-009: Plain language, options with a recommendation
- source: conversation "AI voice creation app", 2026-12-22
- topic: how to ask the user
- stage: cross_stage
- scope: global
- authority: proposed
- behavior: not_applicable
- confidence: medium
- evidence: none

Standing: Proposed (inferred, never stated).
The user answers fastest when given 2 to 4 numbered or lettered audio files in one message and one clear question. Vague answers happen ("That all sounds good", L1665): state which option you took and how to change it.

### EXP-01-K-010: Chosen engine: Qwen3-TTS 1.7B
- source: conversation "AI voice creation app", 2026-12-22
- topic: engine choice
- stage: voice
- scope: shared_infrastructure
- authority: implemented_verified
- behavior: observed
- confidence: high
- evidence: model pages checked at L107; more than 300 takes generated
- dependencies: Qwen3-TTS 1.7B, PyTorch, NVIDIA card

- `Qwen/Qwen3-TTS-12Hz-1.7B-VoiceDesign` (4.52 GB): creates a new voice from a text description.
- `Qwen/Qwen3-TTS-12Hz-1.7B-Base` (4.54 GB): clones a voice from a short clip plus its transcript.
- Licence Apache-2.0, not gated; checked on Hugging Face (L107).
- Software: Python 3.12.10, `qwen-tts==0.1.1`, `torch==2.8.0+cu128`, `torchaudio==2.8.0+cu128`, `transformers==4.57.3`. Exact list: `originals/generated/requirements.lock.txt`.
- Loads with `device_map='cuda:0', dtype=torch.bfloat16`. SoX and flash-attn warnings appear and were harmless here.

### EXP-01-K-011: Measured speed and memory (RTX 3070 8 GB)
- source: conversation "AI voice creation app", 2026-12-22
- topic: speed and memory
- stage: voice
- scope: shared_infrastructure
- authority: implemented_verified
- behavior: observed
- confidence: high
- evidence: measured by the scripts and printed in their logs (L697, L1052)
- limitations: one PC, RTX 3070 8 GB

4.9 GB peak for one line at a time, 6.5 GB peak for batches of 3, about 2.5 s of work per second of audio with the card free. Batches of 4 also ran. 56 short takes ran inside one 7-minute card slot. Model loading takes 1 to 2+ minutes when the D: disk is busy, so never set a short time limit on a voice run.

### EXP-01-K-012: "Design, then clone" gives a consistent character
- source: conversation "AI voice creation app", 2026-12-22
- topic: creating a voice
- stage: voice
- scope: reusable_creative
- authority: implemented_verified
- behavior: desired
- confidence: high
- evidence: Leo voice 04 was made this way and approved, L876
- related_decisions: EXP-01-D-004

Design several voices from descriptions, let the user pick by ear, then use the winner's clean clip and exact transcript as the permanent clone source. Beats cloning a poor reference: the original Leo clip (`voice_check/TEEN.mp3`) is about 3 s with music under it and gave slurred results. That the music caused it is a suspicion, not proven.

### EXP-01-K-013: Cloning copies the clip's mood and takes no acting directions
- source: conversation "AI voice creation app", 2026-12-22
- topic: acting limits of cloning
- stage: voice
- scope: shared_infrastructure
- authority: implemented_verified
- behavior: observed
- confidence: high
- evidence: the call has no direction argument; takes of flat lines leaned cheerful
- dependencies: Qwen3-TTS Base

The Base model accepts only text, language and the voice prompt. Takes differ by random seed and lean toward the mood of the source clip (Leo 04 is bright and smiling), so flat, tired or shouted lines are the weak spot. Workarounds: make 8 to 12 takes and choose the lowest, most falling one; or another engine (EXP-01-K-016); or a second approved clip in the needed mood (Proposed).

### EXP-01-K-014: `language` controls accent strength when cloning
- source: conversation "AI voice creation app", 2026-12-22
- topic: accent control
- stage: voice
- scope: shared_infrastructure
- authority: implemented_verified
- behavior: observed
- confidence: high
- evidence: Mom takes from L1478 onward; approved by the user at L1190
- limitations: tested on one character

Standing: Implemented and verified for Mom.
`language='Chinese'` with English text keeps and strengthens Mom's Chinese accent, and lets Mandarin and English mix in one line. Leo uses `language='English'`.

### EXP-01-K-015: Chatterbox voice conversion ("act it out")
- source: conversation "AI voice creation app", 2026-12-22
- topic: voice conversion
- stage: voice
- scope: shared_infrastructure
- authority: experimental
- behavior: observed
- confidence: medium
- evidence: word comparison at L522: "study desk" became "study nest"
- dependencies: Chatterbox VC

Turns a recorded performance into a character voice while keeping timing. MIT licence; adds an inaudible AI watermark. Runs on the processor. Results: Mom's short line about as clear as the user's recording; Leo slurred even in short pieces with TEEN.mp3 as the target ("study desk" became "study nest"), and 3 of 5 lines hit maximum volume (L522). Not retried with the clean Leo 04 clip. It was used successfully to transfer an accent (EXP-01-W-002). Script: `originals/project_backup/episode1_look/voice_tools/vc.py`; its software and model were still on C: at `~/.cache/brick-sitcom/chatterbox`.

### EXP-01-K-016: VoxCPM2 is the fallback for directed acting
- source: conversation "AI voice creation app", 2026-12-22
- topic: directed acting
- stage: voice
- scope: shared_infrastructure
- authority: proposed
- behavior: not_applicable
- confidence: medium
- evidence: setup and speed reported by the episode chat, L778
- limitations: not run in this conversation

Standing: Proposed here; samples reported by the episode chat.
Apache-2.0, 4.96 GB, needs about 8 GB of graphics memory, so it ran on the user's MacBook (M4 Pro, 24 GB) instead. Accepts directions such as "(tired, flat, deadpan)". Reported setup: `voxcpm 2.0.3` needs torch 2.8.0, torchaudio 2.8.0, torchcodec 0.7.0; no seed argument, so call `torch.manual_seed` first; 3 to 13 s of work per second of speech while also rendering (L778).

### EXP-01-K-017: Engines ruled out
- source: conversation "AI voice creation app", 2026-12-22
- topic: engines turned down
- stage: voice
- scope: shared_infrastructure
- authority: rejected
- behavior: not_applicable
- confidence: high
- evidence: relayed by the episode chat, L343
- reason: sounded robotic to the user, or licence not suitable for commercial use

Kokoro (`am_puck`, `am_michael`) and Windows voices: "robotic". Chatterbox text-to-speech, whole lines: rejected by ear. Fish S2 Pro (research licence) and IndexTTS-2.x (commercial use requires contacting them): licence. Seed-VC: GPL-3.0 code, not tried. Ear verdicts and most licence checks relayed by the episode chat (L343).

### EXP-01-K-018: Keep takes raw
- source: conversation "AI voice creation app", 2026-12-22
- topic: processing of takes
- stage: voice
- scope: reusable_creative
- authority: implemented_verified
- behavior: desired
- confidence: high
- evidence: raw takes used in Episodes 1 and 2; user as relayed, L1126: "Leos voice sounds good"
- limitations: the user approved results, not the rule itself

Standing: Implemented; the user liked the results.
Natural speed, whole sentences, no speeding up, no pause cutting, no pitch shifting, no music baked in. Only loudness is changed. If a line is too long, give the shot more time or shorten the text; earlier processed voices were rejected.

### EXP-01-K-019: Speech usually runs longer than the script's estimate
- source: conversation "AI voice creation app", 2026-12-22
- topic: timing
- stage: voice
- scope: reusable_creative
- authority: implemented_verified
- behavior: observed
- confidence: high
- evidence: 54 Episode 1 takes measured against their slots, L1042

In Ep 1, 5 of 9 Leo lines never fit their slot (over by 0.2 to 0.7 s). In the old Ep 3 one speech ran 9.9 to 10.6 s against 7.3 s planned. Therefore make and measure voices before final pictures and mouth movement. The V2 brief later made audio-first a rule.

### EXP-01-K-020: Mom's raw files are quiet
- source: conversation "AI voice creation app", 2026-12-22
- topic: loudness
- stage: music_sound
- scope: project_specific:corner-booth-to-yale
- authority: implemented_verified
- behavior: observed
- confidence: high
- evidence: peak levels measured while building the listening file, 2026-12-22

Peaks near −11 to −12.6 dB against −4.5 to −5.2 dB for Leo. Raise the level in the mix. Level listening copies before comparing takes, or loudness biases the choice.

### EXP-01-K-021: What each check can and cannot catch
- source: conversation "AI voice creation app", 2026-12-22
- topic: what checks can catch
- stage: quality_review
- scope: reusable_creative
- authority: implemented_verified
- behavior: observed
- confidence: high
- evidence: Episode 3 take 3_leo_t6 passed words and closeness but was far too deep, L1990
- related_files: originals/VoiceStudio/scripts/check_any.py, originals/VoiceStudio/scripts/pitch.py

| Check | Tool | Catches | Misses |
|---|---|---|---|
| Words | Whisper `base` (`check_any.py`) | Missing or wrong words, broken takes | Whether it sounds human; writes numbers as digits; unreliable on Mandarin inside English |
| Voice closeness | speaker embedding (`like` in `takes.json`, `like.py`) | A different-sounding speaker | **A take about 70 Hz too deep still scored about .99** |
| Middle pitch | `pitch.py` | Too-deep or too-high takes | Acting quality |
| Speech length | `check_any.py` | Lines that do not fit | — |

### EXP-01-K-022: Always check pitch against the locked voice
- source: conversation "AI voice creation app", 2026-12-22
- topic: pitch check
- stage: quality_review
- scope: reusable_creative
- authority: implemented_verified
- behavior: desired
- confidence: high
- evidence: pitch.py: locked Leo 182 Hz, bad take 111 Hz, replacement 184 Hz
- related_files: originals/VoiceStudio/scripts/pitch.py

Locked middle pitch: Leo 182 Hz, Mom 222 Hz. The Ep 3 take sent to the user by mistake read 111 Hz; its replacement 184 Hz. The episode chat found this (L1990) after the closeness score missed it. Prefer Leo takes within roughly 160 to 210 Hz; that range is a working guess, not a tested limit.

### EXP-01-K-023: Whisper never wrote 快点 correctly
- source: conversation "AI voice creation app", 2026-12-22
- topic: Mandarin pronunciation
- stage: quality_review
- scope: project_specific:corner-booth-to-yale
- authority: unresolved
- behavior: observed
- confidence: medium
- evidence: speech checker output for four takes, reported at L1583

In four takes it heard near-sounding syllables. The user was told twice and suggested asking a Mandarin speaker was offered; no answer is recorded. Ep 1 was uploaded with it.

### EXP-01-K-024: Final-video check used for Episode 1
- source: conversation "AI voice creation app", 2026-12-22
- topic: final video check
- stage: quality_review
- scope: reusable_creative
- authority: implemented_verified
- behavior: observed
- confidence: high
- evidence: measurements of episode1_full_v3.mp4, L1720 to L1836

Result for `episode1_full_v3.mp4`: 1080x1920, 24 fps, 70.08 s, H.264 and AAC 48 kHz, −14.1 LUFS, −1.3 dBFS peak, no black or frozen spots, words clear over the music, bleep at 31.0 to 31.4 s, captions correct, Mom's mouth in time frame by frame. Steps in EXP-01-W-005.

### EXP-01-K-025: Git Bash mangles comma-joined Windows paths
- source: conversation "AI voice creation app", 2026-12-22
- topic: path handling
- stage: infrastructure
- scope: shared_infrastructure
- authority: implemented_verified
- behavior: observed
- confidence: high
- evidence: failed at L459, worked after the fix at L494

Fix: `export MSYS2_ARG_CONV_EXCL='*' MSYS_NO_PATHCONV=1`. A pipe into `grep` also hid the failure as success; use `set -o pipefail`.

### EXP-01-K-026: Speech-checker crashes
- source: conversation "AI voice creation app", 2026-12-22
- topic: speech checker
- stage: infrastructure
- scope: shared_infrastructure
- authority: implemented_verified
- behavior: observed
- confidence: high
- evidence: crashes at L639 and L669; later checks ran cleanly

`faster-whisper` failed on opening files (PyAV `metadata_errors`); passing audio arrays helped, but it then crashed on longer clips. Working choice: `openai-whisper 20250625` with the `base` model under the system Python (`py -3.13`), one process per share of the files, model cache on D:.

### EXP-01-K-027: `librosa.pyin` crashes in this environment
- source: conversation "AI voice creation app", 2026-12-22
- topic: pitch library
- stage: infrastructure
- scope: shared_infrastructure
- authority: implemented_verified
- behavior: observed
- confidence: high
- evidence: segmentation fault twice on 2026-12-22; replacement passes its own tone test

It segfaulted (numba 0.68.1, numpy 2.5.5) in threads and in separate processes. Use `pitch.py`, a numpy-only tracker that tests itself on 120, 180 and 250 Hz tones first.

### EXP-01-K-028: Do not treat pip retry warnings as failure
- source: conversation "AI voice creation app", 2026-12-22
- topic: watching installs
- stage: infrastructure
- scope: shared_infrastructure
- authority: implemented_verified
- behavior: observed
- confidence: high
- evidence: false alarm at L581

A watcher matched the word "ProtocolError" in a retry message and cancelled two queued jobs. Test exit codes, or whether the needed import works.

### EXP-01-K-029: Sharing one graphics card between chats
- source: conversation "AI voice creation app", 2026-12-22
- topic: sharing one graphics card
- stage: infrastructure
- scope: shared_infrastructure
- authority: implemented_verified
- behavior: observed
- confidence: high
- evidence: voice run queued through the lock on 2026-12-22 between render batches
- related_files: originals/look4/gpu.sh

Heavy jobs go through a lock script (`gpu.sh`, owned by the episode chat; one job at a time, 7-minute cap). Prefix `GPU_TEST=1` to go before final frames. The live version is only in a temporary folder on C:; the backup on D: is older (EXP-01-C-001). The live version is preserved in this package.

### EXP-01-K-030: A saturated D: disk looks like a hang
- source: conversation "AI voice creation app", 2026-12-22
- topic: slow disk
- stage: infrastructure
- scope: shared_infrastructure
- authority: implemented_verified
- behavior: observed
- confidence: high
- evidence: diagnosed at L1458, fixed at L1478

A large file copy by one chat made model loading crawl in the other. Check disk activity before restarting; restarting loses progress. Pausing the copy fixed it.

### EXP-01-K-031: Two copies of the project existed
- source: conversation "AI voice creation app", 2026-12-22
- topic: duplicate project folder
- stage: infrastructure
- scope: shared_infrastructure
- authority: unresolved
- behavior: observed
- confidence: medium
- evidence: two different handoff files compared at L306
- limitations: state after 2026-12-22 not checked

On 2026-12-22 the C: project folder was a full, older 4.6 GB copy although a note called it a link. Nothing was changed on C:. A handoff note also says Windows reported "Full Repair Needed" for C:; this chat did not verify it.

### EXP-01-K-032: Locked character voices
- source: conversation "AI voice creation app", 2026-12-22
- topic: locked character voices
- stage: voice
- scope: project_specific:corner-booth-to-yale
- authority: user_approved, implemented_verified
- behavior: desired
- confidence: high
- evidence: user, L876: "Leos best voice is this please"; user, L1190, on mom_strong_4 and grandpa_strong_2: "both soudn good"
- related_files: originals/VoiceStudio/voices/

| Character | Listening file | Locked source | How made |
|---|---|---|---|
| Leo | `leo_new_voice_04.mp3` | `takes/leo_design_3.wav` (byte-identical) | VoiceDesign, seed 3, prompt EXP-01-P-001 no. 4 |
| Mom | `mom_strong_4.mp3` | `takes/accent/mom_S0.wav`, +3.3 dB | EXP-01-P-004 route S |
| Grandpa | `grandpa_strong_2.mp3` | `takes/accent/grandpa_T1.wav` | EXP-01-P-004 route T |
Leo's "dont chagne it at all" (L793) was said about voice 01; 04 is locked in the same spirit. All in `originals/VoiceStudio/voices/`, each with its transcript, which cloning needs.

### EXP-01-K-033: Takes used in finished episodes
- source: conversation "AI voice creation app", 2026-12-22
- topic: takes in finished episodes
- stage: voice
- scope: project_specific:corner-booth-to-yale
- authority: implemented_verified
- behavior: observed
- confidence: high
- evidence: studio/config/ep02.json read on 2026-12-23; Leo Episode 1 takes as reported at L1111

Standing: Implemented and verified for Ep 1 Mom and Ep 2 (`studio/config/ep02.json`); Leo's Ep 1 takes as reported by the episode chat.
- Ep 1 Leo: 1 t3, 2 t3, 3a t1, 4 t4, 5a t6, 5b t2, 6 t3, 7 t6, 9 t4. Mom: `3b_mom_z1_t1`.
- Ep 2 "The Ten-Minute Timer": `mom_1_t3`, `leo_1_t4`, `mom_2_t4`, `mom_3_MANDARIN_t7`, `leo_2_t1`, `mom_4_t8`.
- Ep 3 final uses newer lines made outside this conversation.

### EXP-01-K-034: Reading rule for lines that get bleeped
- source: conversation "AI voice creation app", 2026-12-22
- topic: swear words
- stage: music_sound
- scope: project_specific:corner-booth-to-yale
- authority: implemented_verified
- behavior: desired
- confidence: high
- evidence: bleep and [BLEEP] caption checked in Episode 1

Voice the swear word normally; the mix adds a 1 kHz bleep and the caption shows [BLEEP]. Warn the user when a listening file is unbleeped.

### EXP-01-K-035: Retention facts seen here
- source: conversation "AI voice creation app", 2026-12-22
- topic: retention numbers
- stage: research
- scope: project_specific:corner-booth-to-yale
- authority: implemented_unverified
- behavior: observed
- confidence: medium
- evidence: figures in story_research/V2_BRIEF.md
- limitations: supplied by the user, not verified here

Standing: User-supplied, not analysed in this conversation.
The user's V2 brief gives Ep 1 as about 500 views, 27.96% stayed to watch, 20 s average of 70 s, and moves to 35 to 45 s episodes. Full rules belong to `<project>\story_research\V2_BRIEF.md` and export 02; not copied here to avoid duplicates.

### EXP-01-K-036: Voice rights
- source: conversation "AI voice creation app", 2026-12-22
- topic: voice rights
- stage: voice
- scope: shared_infrastructure
- authority: proposed
- behavior: desired
- confidence: medium
- evidence: advice given at L168
- limitations: origin of the MOM and GRANDPA clips not verified

Guidance given to the user: clone only their own voice, invented characters, or people who gave permission. Leo is fully designed. Mom and Grandpa began as clones of `voice_check/MOM.mp3` and `GRANDPA.mp3`, the project's own character clips; this conversation did not verify how those clips were first made.

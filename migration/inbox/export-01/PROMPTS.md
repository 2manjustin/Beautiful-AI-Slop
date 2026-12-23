# Prompts

Exact text as used with Qwen3-TTS 1.7B. The scripts named here are the authoritative copies.

### EXP-01-P-001: Ten Leo voice descriptions (VoiceDesign `instruct`, `language='English'`)
- source: conversation "AI voice creation app", 2026-12-22
- topic: voice descriptions
- stage: voice
- scope: project_specific:corner-booth-to-yale
- authority: user_approved, implemented_verified
- behavior: observed
- confidence: high
- evidence: common.py; number 4 approved at L876
- related_files: originals/VoiceStudio/scripts/common.py

Source: `originals/VoiceStudio/scripts/common.py`, `LEOS`; seed = number − 1. **No. 4 is the approved Leo.** No. 1 was picked first and replaced. The other eight were not chosen; the user gave no reasons.
1. Male, 17, American teenager, light tenor. Quick, lively comedic narration, big pitch movement, strong starts, dry falling endings.
2. Male, 16, slightly nasal, nerdy and fast-talking, nervous energy, self-deprecating humor, natural conversational American English.
3. Male, 18, relaxed and deadpan, dry sarcastic narrator, slightly low and breathy, close to the microphone.
4. **Male, 17, bright and earnest, smiling while he talks, storyteller energy, small laughs under the words.**
5. Male, 17, stressed and exhausted student, a little hoarse, cracking voice, comic desperation building through the speech.
6. Male, 17, confident sitcom lead, warm mid tenor, crisp comic timing, pauses before punchlines.
7. Male, 16, youthful, slightly high voice, excitable, rushing and then stopping short for the joke.
8. Male, 18, casual Californian teenager, loose and playful, talking to a friend on a video call.
9. Male, 17, Chinese American teenager from New York, quick, wry, streetwise, natural city rhythm.
10. Male, 17, soft-spoken but animated, thoughtful start and sharp sarcastic finish, intimate voiceover.

Pattern: gender, age, background, vocal quality, energy, comic delivery, one behaviour detail.

### EXP-01-P-002: Designed Mom and Grandpa (not chosen)
- source: conversation "AI voice creation app", 2026-12-22
- topic: voice descriptions
- stage: voice
- scope: project_specific:corner-booth-to-yale
- authority: rejected
- behavior: not_applicable
- confidence: medium
- evidence: common.py; the user picked other takes at L793
- related_files: originals/VoiceStudio/scripts/common.py
- reason: the user preferred the cloned Mom and gave no reason; no designed Grandpa was chosen

Source: `common.py`, `DESIGN`. Standing: Rejected in favour of the cloned versions; reasons not given.
- Mom: "Female, late 40s, Chinese American restaurant owner with a light Chinese accent. Sharp, rapid-fire, mock-offended, pitch rising as she builds a guilt trip. Expressive comedic acting, natural speech."
- Grandpa: "Male, late 70s, Chinese grandfather with a gentle Chinese accent. Low, warm, slightly raspy voice. Calm, slow and deadpan, with a half second pause between the two sentences."

### EXP-01-P-003: Light accent acting (too weak for the user)
- source: conversation "AI voice creation app", 2026-12-22
- topic: accent prompt
- stage: voice
- scope: project_specific:corner-booth-to-yale
- authority: rejected
- behavior: not_applicable
- confidence: high
- evidence: user, L1065
- related_files: originals/VoiceStudio/scripts/accent.py
- reason: accent too weak for the user

Source: `accent.py`, `D`. Standing: Rejected ("the accent should bne strongert please").

### EXP-01-P-004: Strong accent
- source: conversation "AI voice creation app", 2026-12-22
- topic: accent prompt
- stage: voice
- scope: project_specific:corner-booth-to-yale
- authority: user_approved, implemented_verified
- behavior: observed
- confidence: high
- evidence: user, L1190
- related_files: originals/VoiceStudio/scripts/accent2.py

Source: `accent2.py`. Standing: User-approved results.
- Grandpa, route T, seed 21: "Male, late 70s, Chinese immigrant grandfather speaking English as a second language with a strong, thick Mandarin Chinese accent: Mandarin vowels and rhythm, clipped syllables, softened final consonants, tonal pitch. Low, warm, slow and deadpan. Every word understandable. Real person, not a caricature." Then converted to `grandpa_clone_0.wav`.
- Mom, route S, seed 5: reference clip speaks "你什么时候洗碗？我一天工作十二个小时，就问你一件小事。", then reads the English line with `language='Chinese'`.
- Mom, route T (made, not chosen): same wording as Grandpa's for "Female, late 40s, Chinese immigrant mother ... Sharp, rapid-fire, mock-offended, building a guilt trip."

### EXP-01-P-005: Mandarin phrases and English captions
- source: conversation "AI voice creation app", 2026-12-22
- topic: Mandarin phrases
- stage: script
- scope: project_specific:corner-booth-to-yale
- authority: user_approved, implemented_unverified
- behavior: observed
- confidence: medium
- evidence: approvals at L1544, L1908, L2018 and "B" as relayed
- limitations: not checked by a native speaker

Standing: phrases marked ✔ were approved in use. No native speaker has checked any of them.
| Mandarin in the voice | Meaning | English caption | Status |
|---|---|---|---|
| 快点！ | hurry up | Hurry up! | ✔ Ep 1 |
| 哎呀！ | aiyah, exasperated | none; caption the English line | ✔ Ep 2 |
| 你什么时候洗碗？ | when are you washing the dishes? | When are you doing the dishes? | ✔ old Ep 2 |
| 什么时候洗碗？ | when are you washing the dishes? | when are you doing the dishes? | ✔ old Ep 2 |
| 快去洗碗！ | hurry and wash the dishes | Hurry up! | ✔ old Ep 3 |
| 好好好。 / 好， | okay okay / good | Okay, okay / good | offered, not used |

### EXP-01-P-006: Audition text
- source: conversation "AI voice creation app", 2026-12-22
- topic: audition text
- stage: voice
- scope: project_specific:corner-booth-to-yale
- authority: implemented_verified
- behavior: observed
- confidence: high
- evidence: common.py and each voice.json
- related_files: originals/VoiceStudio/scripts/common.py

Source: `common.py`, `LINES`. The Leo, Mom and Grandpa texts are also the transcripts of the locked clips and must stay unchanged beside them.

### EXP-01-P-007: Text formatting that affected delivery
- source: conversation "AI voice creation app", 2026-12-22
- topic: text formatting for speech
- stage: voice
- scope: reusable_creative
- authority: implemented_unverified
- behavior: observed
- confidence: low
- evidence: impressions from single runs

Standing: Implemented but unverified (seen in single runs). Full stops between short phrases gave clearer stops ("Dishes. Now."). Write numbers as words. Ellipses gave hesitation. Contractions were sometimes swapped ("I am" became "I'm"), so check the words.

### EXP-01-P-008: Working episode lines
- source: conversation "AI voice creation app", 2026-12-22
- topic: episode lines
- stage: voice
- scope: project_specific:corner-booth-to-yale
- authority: implemented_verified
- behavior: observed
- confidence: high
- evidence: line lists in the three scripts
- related_files: originals/VoiceStudio/scripts/leo_lines.py, originals/VoiceStudio/scripts/mom_lines.py, originals/VoiceStudio/scripts/v3_lines.py

Full text for every line made: `leo_lines.py`, `mom_lines.py`, `v3_lines.py`. **Only `ep1` in the first two and all of `v3_lines.py` match released episodes.** The `ep2`, `ep3` and `ep4` entries belong to replaced scripts.

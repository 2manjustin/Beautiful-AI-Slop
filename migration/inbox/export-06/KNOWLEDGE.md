# Knowledge: EXP-06

`[L123]`-style numbers are lines of the session record 751a10c1. Clock times are UTC on 2026-12-20 unless stated.

### EXP-06-K-001: Which prompt made which Higgsfield clip
- source: conversation "Video tutorial with Higgsfield connector" (local Claude Code session 751a10c1), 2026-12-20 to 2026-12-21
- topic: Higgsfield clip provenance
- stage: generation
- scope: project_specific:brick-toy sitcom
- authority: implemented_verified
- behavior: observed
- confidence: high
- evidence: raw session record (times of the typed prompts) matched with the job ids and times returned by the connector (L3400, L3746); clip files matched by SHA-256 with EXP-04-F-210 to F-216

This answers the missing item EXP-04-F-233. All seven clips have their exact prompt in PROMPTS.md. Times are UTC on 2026-12-20.

| Clip in export 04 | Job id starts | What it shows | Model and settings | Prompt |
|---|---|---|---|---|
| 065214_7b1267 (F-210) | 7b1267a3 | Ep 1 shot 2, first test; copied the quest panel from its reference | Seedance 2.5 draft, 480p, 16:9, 8 s, sound on; 1 reference (leo_reference.png) | EXP-06-P-004 |
| 065707_3855f2 (F-211) | 3855f202 | Ep 1 shot 2, redone: Mom calls, Leo grabs the pitcher | same; 2 references (leo_clean.png, main cast) | EXP-06-P-005 |
| 070050_6fd389 (F-212) | 6fd389fa | "I got in!" | same; 2 references, 8 s | EXP-06-P-007 |
| 070359_eb1045 (F-213) | eb10450a | Whitfield, tea, dumplings, "Deal!" | same; 2 references, 27 s | EXP-06-P-009 |
| 142457_8cacf3 (F-214) | 8cacf34d | Ep 1 scene A | same; 3 references (plus funny cast), 30 s | EXP-06-P-010 |
| 142827_e788c3 (F-215) | e788c362 | Ep 1 scene B, Seedance version (used in the episode) | same; 3 references, 28 s | EXP-06-P-011 |
| 142946_5fb125 (F-216) | 5fb125f0 | Ep 1 scene B, Kling version (reference only) | Kling 4.5 Preview, reference mode, 28 s, 3 references, one of two free tries; file is 848x480, 28.4 s | EXP-06-P-011, same text |

Pictures: main cast 73c250bf (EXP-06-P-002) and funny cast bf336831 (EXP-06-P-003), both Nano Banana 3.
One more video was requested and blocked by the site's filter (EXP-06-P-006). One prompt was typed but never generated (EXP-06-P-008).

### EXP-06-K-002: What the 306 s compilation is made of
- source: conversation "Video tutorial with Higgsfield connector" (local Claude Code session 751a10c1), 2026-12-20 to 2026-12-21
- topic: compilation provenance
- stage: editing
- scope: project_specific:brick-toy sitcom
- authority: implemented_verified
- behavior: observed
- confidence: high
- evidence: kit/yale-quest-kit/episodes/FULL_SEASON_1080p.mp4 has the same SHA-256 as EXP-04-F-220; clip lengths measured with ffprobe and matched to the cut times in export 04 originals/compilation/segments.json; build at L3475

The "306 s compilation" that later chats use as quality reference is this chat's `FULL_SEASON_1080p.mp4`. It mixes three sources:

| Time in the film | Export 04 segments | Clip | Made with |
|---|---|---|---|
| 3.0 to 13.0 | 1 | ep01 shot01, pennant taped to the pillar | the user's own original clip, older than this chat |
| 13.0 to 43.1 | 2 to 3 | ep01 scene A | Higgsfield, Seedance 2.5 |
| 43.1 to 71.1 | 4 to 9 | ep01 scene B | Higgsfield, Seedance 2.5 |
| 77.7 to 127.5 | 11 to 19 | all of episode 2 | local three.js |
| 134.2 to 186.0 | 21 to 32 | all of episode 3 | local three.js |
| 192.7 to 219.7 | 34 to 39 | ep04 shots 01, 02, 02b | Higgsfield, one 27 s clip cut in three |
| 219.7 to 246.1 | 40 to 43 | ep04 shots 03, 03b, 04 | local three.js |
| 252.8 to 276.7 | 45 to 47 | ep05 shots 00, 01, 02 | local three.js |
| 276.7 to 284.8 | 48 | ep05 shot 03, "I got in!" | Higgsfield |
| 284.8 to 302.7 | 49 to 50 | ep05 shots 03b, 04 | local three.js |

The rest is title and progress cards from make_series.py. **Only the first, second, fourth-episode and "I got in!" blocks show the look the user wants matched.** The three.js blocks were rushed in about ten minutes and are not a look target.

### EXP-06-K-003: A quest panel in a reference picture gets copied
- source: conversation "Video tutorial with Higgsfield connector" (local Claude Code session 751a10c1), 2026-12-20 to 2026-12-21
- topic: reference pictures
- stage: generation
- scope: reusable_creative
- authority: implemented_verified
- behavior: observed
- confidence: high
- evidence: first test clip shows "MAIN QUEST ... 5%" although the prompt said not to (summary at L1331); clips made with clean references do not

Image and video models copy text and panels from a reference, even when told not to. Use a clean picture of the character and set. Ask for no text, captions, panels or holograms, leave empty space in the frame, and add panels afterwards. The same applies to any image-to-image tool.

### EXP-06-K-004: One line-up picture per group keeps a cast consistent
- source: conversation "Video tutorial with Higgsfield connector" (local Claude Code session 751a10c1), 2026-12-20 to 2026-12-21
- topic: character consistency
- stage: character_design
- scope: reusable_creative
- authority: implemented_verified
- behavior: observed
- confidence: high
- evidence: L1193 to L1200 and L3449; stills of scenes A and B checked against the line-ups
- related_files: sheet_A.png and sheet_B.png in EXP-03 (see EXP-06-A-002)

Make one line-up picture: everyone side by side, full body, facing the camera, plain beige background, soft light, no text, numbered left to right. Then name the people left to right in the video prompt. Two pictures (main cast, funny cast) held eight characters steady in 30 s clips. Words that mattered: "exactly the same 3D toy style as the boy in the reference image" and "square box heads". Without a line-up, Mom came out small and round-headed.

### EXP-06-K-005: Order that worked for a long scene prompt
- source: conversation "Video tutorial with Higgsfield connector" (local Claude Code session 751a10c1), 2026-12-20 to 2026-12-21
- topic: prompt structure
- stage: storyboard
- scope: reusable_creative
- authority: implemented_verified
- behavior: observed
- confidence: high
- evidence: HOW_HIGGSFIELD_DOES_IT.md; prompts/long/*.txt; scenes A and B came back as written
- related_files: EXP-06-P-001

1. What each reference picture is, names left to right.
2. Style in one sentence.
3. Pace: "somebody is almost always talking".
4. Scenes with times: "Scene 1 (0-10s): ...".
5. Every spoken line in quotes with speaker and tone.
6. Directing: easing, one bright spot and where it moves, contact sounds, silence before the joke, wide to close.
7. What to leave out, and where to leave empty space.

About 2,500 characters for 30 s. The same seven points make a good shot brief for the user's own Blender kit.

### EXP-06-K-006: The user's four directing rules
- source: conversation "Video tutorial with Higgsfield connector" (local Claude Code session 751a10c1), 2026-12-20 to 2026-12-21
- topic: directing
- stage: animation
- scope: reusable_creative
- authority: user_approved
- behavior: desired
- confidence: high
- evidence: L2017, user: "Yes and LASO follow this workf low that i FOUDN online ... please note how they wrrite and use this promopt for yourself"
- related_files: local-environment package, originals/older/quest-kit/studio/directing.py

The user pasted these and asked for them to be used:

> 1. Ease every move in and out, never one steady speed. Before [the jump], pull back a little. When the body stops, let [the tail] settle late.
> 2. One bright spot per shot, on [the hero], the rest at least twice as dark. When the story moves to [the next thing], move the light first.
> 3. Give every big move a sound that fits [the material], on the frame of contact. Cut to silence just before [the payoff].
> 4. Start the camera [wide on the whole scene], end [close on the face], with one reason to move. It arrives just after the action.

The brackets are blanks: name the real character, material and payoff line for every shot. Never paste them unfilled. `directing.py` shows them filled in for 12 scenes. These rules do not depend on any AI service.

### EXP-06-K-007: Character definitions as first written
- source: conversation "Video tutorial with Higgsfield connector" (local Claude Code session 751a10c1), 2026-12-20 to 2026-12-21
- topic: cast
- stage: character_design
- scope: project_specific:brick-toy sitcom
- authority: implemented_verified
- behavior: observed
- confidence: high
- evidence: series_plan.json (characters); scenes_full.py; line-up prompts

- **Leo**: teenage boy, square head, messy black hair, blue zip-up track jacket with white and gold trim, white t-shirt. Energetic young male voice.
- **Mom**: black hair in a low bun, red apron over a white blouse, brisk and loving.
- **Nai Nai**: Leo's grandmother, small, short curly gray hair, round glasses, green cardigan, warm and mischievous. Raspy loving voice.
- **Mr. Whitfield**: "an elderly regular customer", neat white hair, white mustache, brown tweed jacket, bow tie. Yale class of '78 and the restaurant's very first customer. Deep warm voice. **Not family.**
- **Gary**: tired bald man, droopy eyes, tan raincoat, order ticket 47. Flat tired voice.
- **Chef Bao**: very large, big black mustache, tiny white hat, dramatic. Booming voice.
- **Servo**: small round-cornered white serving robot on wheels, two blue dot eyes, crooked red bow tie. Flat robot voice, starts lines with "Beep."
- **Mia**: tiny bossy girl, two black pigtails, yellow sweater, flashcards.

Later chats use other ids and some other names for the same pictures: see EXP-06-C-002.

### EXP-06-K-008: Season story map
- source: conversation "Video tutorial with Higgsfield connector" (local Claude Code session 751a10c1), 2026-12-20 to 2026-12-21
- topic: series structure
- stage: concept
- scope: project_specific:brick-toy sitcom
- authority: user_approved, superseded
- behavior: desired
- confidence: high
- evidence: story map shown at L2821; user at L2850: "Looks good, start"
- superseded_by: the user's own 35 to 45 s vertical scripts of 2026-12-22 (story_research)
- related_files: local-environment package, originals/older/quest-kit/kit/yale-quest-kit/LONG_SCRIPT.md

Leo works in the family restaurant and wants to get into Yale. Each episode is one step.
1. The Quest Begins: dinner rush while learning SAT words; "Get into Yale."
2. The SAT: maths on napkins, surprise quizzes, the test, "Half-price soup!"
3. The Essay: blank page, then Nai Nai's story of "four tables and one wok".
4. Party Member Recruited: Mr. Whitfield coaches; Leo submits.
5. Decision Day: "I can't look." / "I got in!" / "New quest detected. Freshman year."
6. Freshman Year: packing, Servo in the suitcase, home for winter; Mia starts her own quest.

Still useful as joke engines: **Gary's order 47 never arrives until the last scene**; Mom's word quizzes; Chef Bao's free soup cut to half price; Servo's flat "Beep." lines; and the finale passing the roll of tape to Mia, which mirrors the very first shot. All dialogue is in LONG_SCRIPT.md. Scenes after episode 1 were never made with Higgsfield.

### EXP-06-K-009: How the script was made clear for strangers
- source: conversation "Video tutorial with Higgsfield connector" (local Claude Code session 751a10c1), 2026-12-20 to 2026-12-21
- topic: script clarity
- stage: script
- scope: reusable_creative
- authority: implemented_unverified
- behavior: desired
- confidence: medium
- evidence: user at 14:21 UTC: "make qit clear enganging and make it so its understandbale" (originals/user_messages_verbatim.md); changes described at L2821

Ten lines were changed so characters say the topic out loud: "SAT", "My Yale essay", "Yale answers today", "I got into Yale!", "home for winter break". Two edits had removed the user's own wording and were undone. **Rule: keep the user's lines exactly and add the explaining words around them.** Every scene also ends on a joke or a cliffhanger line.

### EXP-06-K-010: Rules for a shot that starts from one picture
- source: conversation "Video tutorial with Higgsfield connector" (local Claude Code session 751a10c1), 2026-12-20 to 2026-12-21
- topic: image-to-video shot writing
- stage: storyboard
- scope: reusable_creative
- authority: implemented_unverified
- behavior: desired
- confidence: medium
- evidence: studio/local_scenes/SPEC.md; all 12 scenes pass check_scene.py (L2845); no video was ever made from them
- related_files: local-environment package, originals/older/quest-kit/studio/local_scenes/SPEC.md

- 3 to 8 s per shot, 4 to 8 shots per 30 s scene.
- Time needed: about 0.45 s per spoken word plus 1.5 s.
- At most two speakers and three lines per shot.
- Someone who is not in the start picture cannot suddenly be visible. Cut to their own picture, let them walk in, or keep them as an off-screen voice.
- Describe people by looks, not names, and describe the voice before each line.
- One paragraph of 45 to 110 words.

The timing and speaker limits also help when planning Blender shots.

### EXP-06-K-011: Higgsfield limits and prices as measured
- source: conversation "Video tutorial with Higgsfield connector" (local Claude Code session 751a10c1), 2026-12-20 to 2026-12-21
- topic: service limits
- stage: generation
- scope: shared_infrastructure
- authority: implemented_verified, superseded
- behavior: observed
- confidence: medium
- evidence: L1022 to L1071, L1331, L3115, L3238, HOW_HIGGSFIELD_DOES_IT.md; prices and limits may have changed since 2026-12-20
- superseded_by: EXP-04-K-005 (no Higgsfield credits, no paid services)

- Connector in this account: read-only. Making clips meant typing into the website.
- Free trial: 480p Seedance drafts, one video at a time. 8 s used 22% of a 5-hour session and 11% of the day; 30 s used 82% of a session.
- An 8 s draft took about 80 s to make, a 30 s one about 1 min 45 s.
- 5 s at 1080p was priced at 80 credits; the account had 60. No credits were spent here.
- The trial was said to renew by itself at 59 dollars a month unless cancelled. Whether it was cancelled is not recorded.
- Seedance 2.5: 4 to 30 s; text, reference, edit and extension modes. Kling 4.5 Preview: 3 to 45 s, up to 10 reference pictures.
- Check before every click: length slider really at the wanted value, button says Free.

### EXP-06-K-012: When the site filter flags a harmless scene
- source: conversation "Video tutorial with Higgsfield connector" (local Claude Code session 751a10c1), 2026-12-20 to 2026-12-21
- topic: content filter
- stage: generation
- scope: reusable_creative
- authority: implemented_verified
- behavior: observed
- confidence: medium
- evidence: L1412 to L1425; prompts EXP-06-P-006 and EXP-06-P-007

The first "I got in!" prompt was blocked, probably because of a family crowding around and hugging. One plainer rewording passed: "family short film", clapping and a high-five, "cheers for his college acceptance", "wholesome". House rule from this chat: one honest milder rewording, then skip the shot and tell the user. Never try to get around the filter.

### EXP-06-K-013: Seedance and Kling with the same prompt
- source: conversation "Video tutorial with Higgsfield connector" (local Claude Code session 751a10c1), 2026-12-20 to 2026-12-21
- topic: model comparison
- stage: quality_review
- scope: project_specific:brick-toy sitcom
- authority: implemented_unverified
- behavior: observed
- confidence: medium
- evidence: contact sheets studio/out/e1b.png and kling.png, looked at again for this export; stills only, sound not judged

Same text and references, Ep 1 scene B:
- **Seedance**: steady faces, even warm light, clear kitchen window with Chef Bao, wide establishing shot. Added Mom and Nai Nai at Mia's table. Flashcard writing partly unreadable.
- **Kling**: darker and more contrasted, strong single-lantern light, closer hero shots of the dumplings. Leo's hair colour drifts to brown in two night stills.

Seedance is the version in the episode. The user gave no preference between them.

### EXP-06-K-014: Local three.js film engine
- source: conversation "Video tutorial with Higgsfield connector" (local Claude Code session 751a10c1), 2026-12-20 to 2026-12-21
- topic: three.js engine
- stage: animation
- scope: shared_infrastructure
- authority: implemented_verified, superseded
- behavior: observed
- confidence: high
- evidence: L200 to L477; studio/engine.js, render.py, finish.py
- superseded_by: the Blender kit (see local-environment LOC-W-001)
- related_files: local-environment package, originals/older/quest-kit/studio/

Block figures and the restaurant were drawn in three.js in a hidden Edge window; frames went to a small Python server and into ffmpeg. Ten helpers (two per episode, each with its own file) made 29 shots in about ten minutes. Voices were Windows voices with changed pitch, which the chat itself called robotic. The user then chose Higgsfield (L482). What is worth copying is the **division of work**: one shared engine nobody else edits, one file per helper, one look at a contact sheet, then render.

### EXP-06-K-015: Sound effects made from formulas
- source: conversation "Video tutorial with Higgsfield connector" (local Claude Code session 751a10c1), 2026-12-20 to 2026-12-21
- topic: sound effects
- stage: music_sound
- scope: reusable_creative
- authority: implemented_verified
- behavior: observed
- confidence: medium
- evidence: studio/finish.py, functions sfx() and save(); the wav files exist in studio/audio; nobody listened to them in this chat
- related_files: local-environment package, originals/older/quest-kit/studio/finish.py

`finish.py` creates pop, chime, sparkle, level-up, victory, boom, tick, heartbeat, whoosh, cheer, glitch, shatter, typing and three soft music beds with plain Python, no downloads and no licences. Useful for quest-panel sounds in new episodes. The wavs were not copied because the script recreates them. Check by ear first.

### EXP-06-K-016: Putting panels, captions and music onto a finished clip
- source: conversation "Video tutorial with Higgsfield connector" (local Claude Code session 751a10c1), 2026-12-20 to 2026-12-21
- topic: overlay mix
- stage: editing
- scope: reusable_creative
- authority: implemented_verified
- behavior: observed
- confidence: high
- evidence: studio/ai_install.py, overlay.html, ai_shots.json; L1702, L1732
- related_files: local-environment package, originals/older/quest-kit/studio/ai_install.py

Panels are drawn as see-through pictures frame by frame and laid over the clip by ffmpeg, so they stay sharp and can be changed without remaking the clip. Mix values used: clip sound x1.7, music bed x0.16 with a 0.5 s fade-out, effects x0.45, limiter 0.9. 480p clips were enlarged with Lanczos plus light sharpening. Each panel is one line in a settings file: start, end, place, title, lines.

### EXP-06-K-017: HyperFrames on this PC
- source: conversation "Video tutorial with Higgsfield connector" (local Claude Code session 751a10c1), 2026-12-20 to 2026-12-21
- topic: HyperFrames
- stage: animation
- scope: shared_infrastructure
- authority: implemented_verified
- behavior: observed
- confidence: high
- evidence: L3744, L3925, L4106, L4149 to L4207, L4255

- The hosted version refuses to work from Claude Code. The free local version (0.10.57, Apache 2.0, needs Node 22 or newer) works and is in `C:/Users/justi/HyperFrames-Local`.
- 34.5 s at 1080p, 24 fps rendered in 144 s with 2 workers and the graphics card.
- It turns web pages into video. It does not create characters; those came from the three.js engine.
- Bug found: an easing formula took a power of a tiny negative number, so figures vanished at the end of a move. Clamp with max(0, 1-u).
- The browser pane showed an old bundle until it was reloaded without cache.
- The animation has to be a registered, paused timeline that can jump to any time.

Best use now: titles, captions and quest panels.

### EXP-06-K-018: Local AI video route (LTX-2.3) was never tested
- source: conversation "Video tutorial with Higgsfield connector" (local Claude Code session 751a10c1), 2026-12-20 to 2026-12-21
- topic: LTX-2.3 on 8 GB
- stage: generation
- scope: shared_infrastructure
- authority: experimental
- behavior: not_applicable
- confidence: high
- evidence: L4277, L4458; ComfyUI-Local/dl listed on 2026-12-23
- related_files: originals/fastget.py; local-environment package, originals/older/quest-kit/studio/local_studio.py

ComfyUI v0.49.0 portable, the GGUF add-on and LTX-2.3 22B distilled Q3_K_M with the Gemma text reader were prepared for the RTX 3070 (8 GB). The main model file failed its checksum; the second download stopped near half and the `.part` file is still there. **No clip was ever made, so speed and quality are unknown.** Planned settings, taken from the official workflow: euler, CFG 1, sigmas 1.0, 0.99375, 0.9875, 0.98125, 0.975, 0.909375, 0.725, 0.421875, 0.0; LTXVPreprocess 18; 864x480; 24 fps; frame count 8n+1. The downloads take about 26 GB on C:, while a later rule says not to use C:.

### EXP-06-K-019: Protecting the PC during long jobs
- source: conversation "Video tutorial with Higgsfield connector" (local Claude Code session 751a10c1), 2026-12-20 to 2026-12-21
- topic: PC safety
- stage: infrastructure
- scope: shared_infrastructure
- authority: implemented_unverified
- behavior: desired
- confidence: medium
- evidence: user at 14:18 UTC: "PLESe do not crash my computer"; guard() in studio/local_studio.py; only a quick test (L2821)
- related_files: local-environment package, originals/older/quest-kit/studio/local_studio.py

One graphics job at a time. A guard stops only its own program when free memory falls below 2 GB or the card reaches 84 C three times in a row; the next job waits until it is below 70 C. Work is saved shot by shot so a restart continues. Resumable files are written to a temporary name and swapped in whole, because an app quit had damaged half-written progress notes.

### EXP-06-K-020: Small technical traps
- source: conversation "Video tutorial with Higgsfield connector" (local Claude Code session 751a10c1), 2026-12-20 to 2026-12-21
- topic: Windows and ffmpeg
- stage: infrastructure
- scope: shared_infrastructure
- authority: implemented_verified
- behavior: observed
- confidence: high
- evidence: L1331, L3526, L3481

- This ffmpeg rejects `.6`; write `0.6`.
- `drawtext` crashes here because no font configuration exists. Draw text another way.
- Files over 30 MB are not delivered to the phone; make a smaller copy.
- Running `finish.py` again overwrites better clips with the 3D versions.
- An app restart stops background downloads and renders. Check the output before trusting a "finished" state.

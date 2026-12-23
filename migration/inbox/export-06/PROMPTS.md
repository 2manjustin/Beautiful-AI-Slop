# Prompts: EXP-06

`[L123]`-style numbers are lines of the session record 751a10c1. Clock times are UTC on 2026-12-20 unless stated.

### EXP-06-P-001: Template for long scene prompts
- source: conversation "Video tutorial with Higgsfield connector" (local Claude Code session 751a10c1), 2026-12-20 to 2026-12-21
- topic: scene prompt template
- stage: storyboard
- scope: reusable_creative
- authority: implemented_verified
- behavior: observed
- confidence: high
- evidence: studio/long_scenes.py, scenes_full.py, directing.py; produced EXP-06-P-010 and P-011

```text
[what reference picture 1, 2 and 3 are, names left to right]. Keep the square box heads. [style, set, light, camera, 24fps]. Fast, funny back-and-forth conversation: somebody is almost always talking. One continuous story in three scenes with clean cuts.
Scene 1 (0-10s): [action and quoted lines] Scene 2 (10-20s): [...] Scene 3 (20-30s): [...]
Directing: every move eases in and out, with a small wind-up before each jump, turn or throw; hair, jacket and steam settle a moment late. One bright spot at a time, everything else at least twice as dark: light [who, then who], and the light moves there just before the story does. Sounds land exactly on contact: [sounds]. Half a second of silence just before "[payoff line]" Camera starts wide on the whole scene, arrives just after each action, and ends close on [name]'s face.
Any pennant on the pillar is navy and reads YALE in large white letters. Leave some empty space in the upper part of the frame. No captions, no interface panels, no holograms. Sound: natural ambience, every quoted line is spoken out loud, exactly as written, one speaker at a time, no long pauses, no music.
```
The brackets are this export's shortening; full examples follow.

### EXP-06-P-002: Main cast line-up picture
- source: conversation "Video tutorial with Higgsfield connector" (local Claude Code session 751a10c1), 2026-12-20 to 2026-12-21
- topic: exact prompt
- stage: character_design
- scope: project_specific:brick-toy sitcom
- authority: implemented_verified
- behavior: observed
- confidence: high
- evidence: typed at 06:55 UTC, picture 73c250bf (L1170, L1193)

Nano Banana 3, 16:9, 1K, medium thinking, reference leo_clean.png. This is `sheet_A.png` in later packages (compared by eye).

```text
Character lineup sheet in exactly the same 3D toy style as the boy in the reference image: blocky square box heads with rounded edges, rectangular block bodies, simple block hands, glossy plastic, same simple eyes and eyebrows. Four characters standing side by side, full body, facing the camera, plain warm beige background, even soft light, no text. From left to right: 1) Leo, the exact boy from the reference, messy black hair, blue zip-up track jacket with white and gold trim, white t-shirt. 2) Leo's mom, square box head, black hair in a low bun, red apron over a white blouse. 3) Nai Nai, the grandmother, noticeably shorter, square box head, short curly gray hair, round glasses, green cardigan. 4) Mr. Whitfield, elderly man, square box head, neat white hair, white mustache, brown tweed jacket, red bow tie.
```

### EXP-06-P-003: Funny cast line-up picture
- source: conversation "Video tutorial with Higgsfield connector" (local Claude Code session 751a10c1), 2026-12-20 to 2026-12-21
- topic: exact prompt
- stage: character_design
- scope: project_specific:brick-toy sitcom
- authority: implemented_verified
- behavior: observed
- confidence: high
- evidence: typed at 14:23 UTC, picture bf336831 (L2926)

Nano Banana 3, 16:9, reference: the main cast picture. This is `sheet_B.png` in later packages (same SHA-256).

```text
Character line-up in exactly the same glossy plastic blocky toy style, square box heads and block hands as the reference picture, but four NEW characters, full body, standing side by side on the same plain beige background, left to right: (1) Gary, a tired bald man with droopy eyes, a tan raincoat, holding a small paper order ticket; (2) Chef Bao, a very large wide cook with a big black mustache, a tiny white chef hat and a white apron, proud dramatic pose; (3) Servo, a small round-cornered white serving robot on wheels with two blue dot eyes and a crooked red bow tie, carrying a tray; (4) Mia, a tiny little girl with two black pigtails, a yellow sweater and a bossy smile, holding a blank card. None of the characters from the reference picture appear. Even soft studio light. No text.
```

### EXP-06-P-004: Clip 065214: Ep 1 shot 2, first test
- source: conversation "Video tutorial with Higgsfield connector" (local Claude Code session 751a10c1), 2026-12-20 to 2026-12-21
- topic: exact prompt
- stage: generation
- scope: project_specific:brick-toy sitcom
- authority: rejected
- behavior: observed
- confidence: high
- evidence: typed at 06:52 UTC, job 7b1267a3 (L931)
- reason: panel copied from the reference; Mom off-model

Seedance 2.5 draft, 480p, 16:9, 8 s, reference leo_reference.png, which contains the quest panel. The panel was copied. Do not repeat this setup.

```text
Use the reference image for Leo's exact look and the restaurant's style. Do not show the MAIN QUEST panel from the reference. Stylized 3D animated short film. Blocky toy-figure characters with square heads, rectangular block bodies and simple stud-like hands, glossy plastic look. A cozy family-run Chinese restaurant with glowing red paper lanterns, red leather booths, dark wood panels, round tables with white teapots. Warm cinematic lighting, shallow depth of field, smooth camera movement, 24fps. Leo, a teenage boy toy figure with a square head, messy black hair, and a blue zip-up track jacket with white and gold trim over a white t-shirt. Leo's mom, a toy figure with a square head, black hair in a low bun, a red apron over a white blouse, brisk and loving. Medium shot. Mom leans through the steamy kitchen pass-through window and calls out, "Leo! Table six needs water!" Leo spins around from the booth with the Yale pennant behind him, says "On it!" and grabs a metal water pitcher. A small glowing cyan holographic HUD notification with clean white text pops up beside him reading "SIDE QUEST: REFILL TABLE 6". Background restaurant chatter, sizzling wok sounds.
```

### EXP-06-P-005: Clip 065707: Ep 1 shot 2, redone
- source: conversation "Video tutorial with Higgsfield connector" (local Claude Code session 751a10c1), 2026-12-20 to 2026-12-21
- topic: exact prompt
- stage: generation
- scope: project_specific:brick-toy sitcom
- authority: implemented_verified
- behavior: observed
- confidence: high
- evidence: typed at 06:57 UTC, job 3855f202 (L1247)

Seedance 2.5 draft, 480p, 16:9, 8 s, references leo_clean.png and the main cast.

```text
First reference image: the restaurant's exact look and Leo's exact look. Second reference image: the exact look of the cast, left to right Leo, Mom, Nai Nai, Mr. Whitfield. Keep the square box heads. Stylized 3D animated short film, glossy plastic blocky toy figures, cozy family-run Chinese restaurant at dinner, red paper lanterns, red leather booths, dark wood, warm cinematic lighting, shallow depth of field, 24fps. Only Leo and Mom are featured. Shot 1, medium close-up: Mom, in her red apron, leans far out through the steamy kitchen pass-through window, large in frame, and calls out, "Leo! Table six needs water!" Shot 2, medium shot: Leo, in front of the pillar with the Yale pennant, spins around to face us, says "On it!", clearly picks up a metal water pitcher by its handle and hurries off with it. Leave some empty space in the upper right of shot 2. No on-screen text, no captions, no interface panels, no holograms. Sound: restaurant chatter, sizzling wok, clear spoken dialogue, no music.
```

### EXP-06-P-006: "I got in!", version blocked by the filter
- source: conversation "Video tutorial with Higgsfield connector" (local Claude Code session 751a10c1), 2026-12-20 to 2026-12-21
- topic: exact prompt
- stage: generation
- scope: project_specific:brick-toy sitcom
- authority: rejected
- behavior: observed
- confidence: high
- evidence: typed at 06:59 UTC (L1283, L1412)
- reason: flagged by the site filter

Same settings. No clip came back.

```text
First reference image: the restaurant's exact look and Leo's exact look. Second reference image: the exact look of the cast, left to right Leo, Mom, Nai Nai, Mr. Whitfield. Keep the square box heads. Stylized 3D animated short film, glossy plastic blocky toy figures, cozy family-run Chinese restaurant at night, red paper lanterns, red leather booths, dark wood, warm cinematic lighting, shallow depth of field, 24fps. Shot 1, close-up: Leo sits in the red booth, face lit by the glow of a laptop we see only from behind, the family crowded around him holding their breath. He opens his eyes, stares, and his face breaks into an enormous grin. Shot 2, wide shot: Leo leaps up with both arms in the air and shouts, "I got in!" The whole restaurant erupts in cheers. Mom wraps him in a huge hug, Nai Nai throws white paper napkins in the air like confetti, Mr. Whitfield raises his teacup, cooks in white hats cheer behind them. Joyful, warm. Leave some empty space at the top of shot 2. No on-screen text, no captions, no interface panels, no holograms. Sound: a beat of silence, then loud cheering, clear spoken dialogue, no music.
```

### EXP-06-P-007: Clip 070050: "I got in!"
- source: conversation "Video tutorial with Higgsfield connector" (local Claude Code session 751a10c1), 2026-12-20 to 2026-12-21
- topic: exact prompt
- stage: generation
- scope: project_specific:brick-toy sitcom
- authority: implemented_verified
- behavior: observed
- confidence: high
- evidence: typed at 07:00 UTC, job 6fd389fa (L1425)

Seedance 2.5 draft, 480p, 16:9, 8 s, same two references. The pennant in the clip reads "YEY".

```text
First reference image: the restaurant's exact look and Leo's exact look. Second reference image: the exact look of the cast, left to right Leo, Mom, Nai Nai, Mr. Whitfield. Keep the square box heads. Stylized 3D animated family short film, glossy plastic blocky toy figures, cozy family-run Chinese restaurant, red paper lanterns, red leather booths, dark wood, warm cinematic lighting, 24fps. Shot 1, medium shot: Leo sits at a restaurant table reading good news on his laptop, and smiles a huge proud smile. Shot 2, wide shot: Leo stands up with both arms raised and shouts, "I got in!" Everyone in the restaurant cheers for his college acceptance. Mom claps and gives him a high-five, Nai Nai tosses white paper napkins in the air like confetti, Mr. Whitfield raises his teacup, cooks in white hats applaud behind them. Cheerful, wholesome, proud. Leave some empty space at the top of shot 2. No on-screen text, no captions, no interface panels, no holograms. Sound: happy cheering and clapping, clear spoken dialogue, no music.
```

### EXP-06-P-008: Whitfield at the table, short version, never generated
- source: conversation "Video tutorial with Higgsfield connector" (local Claude Code session 751a10c1), 2026-12-20 to 2026-12-21
- topic: exact prompt
- stage: generation
- scope: project_specific:brick-toy sitcom
- authority: superseded
- behavior: observed
- confidence: high
- evidence: typed at 07:03:09 UTC (L1485); replaced after the user asked for bigger clips (L1532)
- superseded_by: EXP-06-P-009

Kept only so that it is not mistaken for the prompt of clip 070359.

```text
First reference image: the restaurant's exact look and Leo's exact look. Second reference image: the exact look of the cast, left to right Leo, Mom, Nai Nai, Mr. Whitfield. Keep the square box heads. Stylized 3D animated family short film, glossy plastic blocky toy figures, cozy family-run Chinese restaurant, red paper lanterns, red leather booths, dark wood, warm cinematic lighting, shallow depth of field, 24fps. Only Leo and Mr. Whitfield are featured. Mr. Whitfield sits in the red booth beside the wooden pillar with the navy pennant that reads YALE in large clear white letters. Leo stands next to him pouring tea from a white teapot into a cup. Mr. Whitfield points at the pennant with a knowing smile and says, "Yale, eh? Class of '78." Cut to Leo, frozen mid-pour, jaw dropping in amazement, tea overflowing the cup. Comic beat. Leave some empty space in the upper part of the frame. No captions, no interface panels, no holograms. Sound: quiet restaurant ambience, pouring tea, clear spoken dialogue, no music.
```

### EXP-06-P-009: Clip 070359: Whitfield, tea and dumplings
- source: conversation "Video tutorial with Higgsfield connector" (local Claude Code session 751a10c1), 2026-12-20 to 2026-12-21
- topic: exact prompt
- stage: generation
- scope: project_specific:brick-toy sitcom
- authority: implemented_verified
- behavior: observed
- confidence: high
- evidence: typed at 07:03:52 UTC, job eb10450a (L1565)

Seedance 2.5 draft, 480p, 16:9, 27 s, same two references. Cuts at 8.79, 10.1 and 17.0 s.

```text
First reference image: the restaurant's exact look and Leo's exact look. Second reference image: the exact look of the cast, left to right Leo, Mom, Nai Nai, Mr. Whitfield. Keep the square box heads. Stylized 3D animated family short film, glossy plastic blocky toy figures, cozy family-run Chinese restaurant, red paper lanterns, red leather booths, dark wood, warm cinematic lighting, shallow depth of field, 24fps. Scene 1: Mr. Whitfield sits in the red booth beside the wooden pillar with the navy pennant that reads YALE in large clear white letters. Leo stands pouring him tea from a white teapot. Mr. Whitfield points at the pennant with a knowing smile and says, "Yale, eh? Class of '78." Cut to Leo, frozen mid-pour, jaw dropping, tea overflowing the cup. Scene 2: Mr. Whitfield gestures to the seat across from him and says, "Sit down, son. Let's practice." Leo slides into the booth, nervous but excited. Scene 3: Nai Nai walks up and slides a plate of steaming dumplings to Mr. Whitfield, saying, "Coaching fee. Six dumplings." He replies, eyes wide, "Madam, I'd have done it for three." Leo throws a hand up and says, "Deal!" Everyone smiles. Comic timing. Leave some empty space in the upper part of the frame. No captions, no interface panels, no holograms. Sound: quiet restaurant ambience, clear spoken dialogue, no music.
```

### EXP-06-P-010: Clip 142457: Ep 1 scene A
- source: conversation "Video tutorial with Higgsfield connector" (local Claude Code session 751a10c1), 2026-12-20 to 2026-12-21
- topic: exact prompt
- stage: generation
- scope: project_specific:brick-toy sitcom
- authority: implemented_verified
- behavior: observed
- confidence: high
- evidence: typed at 14:24 UTC, job 8cacf34d; same text as prompts/long/ep01_sceneA.txt

Seedance 2.5 draft, 480p, 16:9, 30 s, references leo_clean.png, main cast, funny cast.

```text
First reference image: the restaurant's exact look and Leo's exact look. Second reference image: the exact look of the cast, left to right Leo, Mom, Nai Nai, Mr. Whitfield. Third reference image: the funny side characters, left to right Gary, Chef Bao, Servo the robot, Mia. Keep the square box heads. Stylized 3D animated family short film, glossy plastic blocky toy figures, cozy family-run Chinese restaurant, red paper lanterns, red leather booths, dark wood, warm cinematic lighting, shallow depth of field, smooth camera, 24fps. Fast, funny back-and-forth conversation: somebody is almost always talking. One continuous story in three scenes with clean cuts. Scene 1 (0-10s): this continues the moment after Leo taped the pennant to the wooden pillar; he stands by it, smiling, eyes closed. Mom leans out of the steamy kitchen window: "Leo! Table six needs water!" Leo spins around and grabs a metal pitcher: "On it!" Gary, a tired man toy figure with a bald square head, a tan raincoat and an order ticket, at the door: "I ordered takeout forty minutes ago." Leo, running past: "Also on it!" Scene 2 (10-20s): Leo fills Mr. Whitfield's glass: "Table six, one ice water!" Mr. Whitfield: "Fastest service in town, son." Leo, proud: "I'm grinding XP." Mr. Whitfield, worried: "Is that contagious?" Scene 3 (20-30s): Leo weaves between tables with a dumpling tray and a flashcard, muttering: "SAT words. Ubiquitous... ubiquitous..." Servo, a small round-cornered white serving robot on wheels with two blue dot eyes and a crooked bow tie, flat robot voice, rolls beside him: "Beep. You dropped a noodle." Leo lights up: "Found everywhere." Servo: "The noodle?" Leo: "The word!" Directing: every move eases in and out, with a small wind-up before each jump, turn or throw; hair, jacket and steam settle a moment late. One bright spot at a time, everything else at least twice as dark: light Leo, then Gary at the door, then Servo, and the light moves there just before the story does. Sounds land exactly on contact: metal pitcher clanks, ice clinks in the glass. Half a second of silence just before "The word!" Camera starts wide on the whole scene, arrives just after each action, and ends close on Leo's face. Any pennant on the pillar is navy and reads YALE in large white letters. Leave some empty space in the upper part of the frame. No captions, no interface panels, no holograms. Sound: natural ambience, every quoted line is spoken out loud, exactly as written, one speaker at a time, no long pauses, no music.
```

### EXP-06-P-011: Clips 142827 and 142946: Ep 1 scene B
- source: conversation "Video tutorial with Higgsfield connector" (local Claude Code session 751a10c1), 2026-12-20 to 2026-12-21
- topic: exact prompt
- stage: generation
- scope: project_specific:brick-toy sitcom
- authority: implemented_verified
- behavior: observed
- confidence: high
- evidence: typed at 14:28 UTC, jobs e788c362 (Seedance) and 5fb125f0 (Kling); the text in the Kling box was checked before the click (L3268)

Seedance 2.5 draft, 480p, 28 s; then the same text and references in Kling 4.5 Preview, 28 s.

```text
First reference image: the restaurant's exact look and Leo's exact look. Second reference image: the exact look of the cast, left to right Leo, Mom, Nai Nai, Mr. Whitfield. Third reference image: the funny side characters, left to right Gary, Chef Bao, Servo the robot, Mia. Keep the square box heads. Stylized 3D animated family short film, glossy plastic blocky toy figures, cozy family-run Chinese restaurant, red paper lanterns, red leather booths, dark wood, warm cinematic lighting, shallow depth of field, smooth camera, 24fps. Fast, funny back-and-forth conversation: somebody is almost always talking. One continuous story in two scenes with clean cuts. Scene 1 (0-16s): Mia, a tiny bossy little girl toy figure with pigtails and a yellow sweater, holds up a flashcard at her table: "Pop quiz! Tenacious." Leo's dumpling tray tips and he catches it: "Never letting go!" Mia: "Correct! More dumplings, please." Chef Bao, a very large dramatic cook toy figure with a big black mustache and a tiny white chef hat, leans out of the kitchen window, outraged: "Tiny customer! That is plate number nine!" Mia, calmly chewing: "I am tenacious." Scene 2 (16-28s): after closing, chairs on tables, one lantern lit. Leo sits alone at his laptop and cracks his knuckles: "Okay. Let's do this." Servo, a small round-cornered white serving robot on wheels with two blue dot eyes and a crooked bow tie, flat robot voice, rolls up: "Beep. Do what?" Leo: "Get into Yale." Gary, a tired man toy figure with a bald square head, a tan raincoat and an order ticket, still waiting in the dark by the door: "Is my order also in Yale?" Directing: every move eases in and out, with a small wind-up before each jump, turn or throw; hair, jacket and steam settle a moment late. One bright spot at a time, everything else at least twice as dark: light Mia, then Chef Bao in the window, then Leo's laptop glow, then Gary in the dark, and the light moves there just before the story does. Sounds land exactly on contact: tray rattles as Leo catches it, knuckles crack. Half a second of silence just before "Is my order also in Yale?" Camera starts wide on the whole scene, arrives just after each action, and ends close on Gary's face. Any pennant on the pillar is navy and reads YALE in large white letters. Leave some empty space in the upper part of the frame. No captions, no interface panels, no holograms. Sound: natural ambience, every quoted line is spoken out loud, exactly as written, one speaker at a time, no long pauses, no music.
```

### EXP-06-P-012: HyperFrames scene brief, Ep 2 scene A
- source: conversation "Video tutorial with Higgsfield connector" (local Claude Code session 751a10c1), 2026-12-20 to 2026-12-21
- topic: exact prompt
- stage: animation
- scope: project_specific:brick-toy sitcom
- authority: implemented_unverified
- behavior: desired
- confidence: medium
- evidence: raw session record at L3734; the hosted service refused it (L3744)

Never run by HyperFrames itself, but the local scene was built to the same shot list. A good model for a complete 33 s shot brief with subtitles. Picture addresses were removed.

```text
Make a 33-second, 1920x1080, 24fps animated comedy scene. This is character animation for a family cartoon series, NOT an explainer, slideshow or branded graphic. Completely SILENT: no narration, no voice-over, no music, no sound effects (audio is added later).

REFERENCE PICTURES (public, match these character designs exactly):
Main cast, left to right Leo, Mom, Nai Nai, Mr. Whitfield: [picture address left out]
Side cast, left to right Gary, Chef Bao, Servo the robot, Mia: [picture address left out]
Do not simply show these pictures on screen with their beige background.

LOOK: real-time 3D (three.js, deterministic and seekable) with glossy plastic blocky toy figures: rounded square box heads, block arms and hands, simple printed faces (black oval eyes, brows, changing mouth shapes). Soft shadows, warm light, shallow-focus background. Set: cozy family-run Chinese restaurant with dark wood walls, red leather booths, glowing red paper lanterns, and one navy pennant on a wooden pillar reading YALE in large white letters. No brand style preset look, no cream paper, no cards.
Leo: teen boy, messy black hair, blue denim jacket, white t-shirt. Mom: black hair in a low bun, white shirt, red apron. Nai Nai: small grandmother, curly gray hair, round glasses, green cardigan. Gary: tired bald man, droopy eyes, tan raincoat, paper order ticket. Servo: small white robot on wheels, black face screen with two cyan dot eyes, red bow tie, tray.

DIRECTING: every move has a small wind-up, eases in and out, and settles late. One bright spot on whoever is speaking, the rest about twice as dark, and the light moves there just before the line. Each shot starts wider and pushes in to the speaker's face. Clean hard cuts between shots. The speaker's mouth flaps open and closed while their line is on screen, and eyes blink. Someone is always moving.
Show each spoken line as a small clean white subtitle with dark outline at the bottom centre, only while it is spoken. No other text.

SHOTS
1 (0-5.5s) Counter. Leo scribbles on a napkin with a pencil. Leo: "Carry the two... x equals six." Gary waits beside him holding his ticket. Gary: "My order is number forty-seven."
2 (5.5-11s) Leo proudly slides a brown paper bag across the counter. Leo: "Order up!" Gary pulls out a napkin covered in equations, stares at it, then slowly looks at us. Gary: "This is math."
3 (11-16s) Leo hurries past carrying a tray of dumplings. Mom pops up from behind a booth with a flashcard. Mom: "SAT pop quiz! Ubiquitous." Leo, without stopping: "Found everywhere! Like your opinions."
4 (16-22s) Mom: "Correct. Table nine!" Leo skids to a stop and turns: "That was an insult!" Mom, very proud: "That was vocabulary!"
5 (22-27s) Booth. Leo is bent over a thick book. Nai Nai slides a plate of steaming dumplings to him. Nai Nai: "Brain food. Eat." Leo: "Thanks, Nai Nai."
6 (27-33s) Servo rolls in beside the booth and tilts its head. Servo: "Beep. I also want a brain." Half a second of stillness. Nai Nai pats its head. Nai Nai: "You want batteries." Push in on Servo, whose eyes blink once. Hold to the end.
```

### EXP-06-P-013: Prompts written but not used for a Higgsfield clip
- source: conversation "Video tutorial with Higgsfield connector" (local Claude Code session 751a10c1), 2026-12-20 to 2026-12-21
- topic: unused prompts
- stage: generation
- scope: project_specific:brick-toy sitcom
- authority: implemented_unverified, superseded
- behavior: not_applicable
- confidence: high
- evidence: prompts/*.txt (38) and prompts/long/*.txt (12); autorun_state.json shows only ep01 scenes A and B done
- superseded_by: newer episode scripts; use only as a source of ideas

Ten long scene prompts (Ep 2 A and B, 3 A and B, 4 B, 5 A and B, 6 A, B and C) and 38 single-shot prompts exist as files in the local-environment package under `originals/older/quest-kit/kit/yale-quest-kit/prompts/`. The single-shot prompts still ask for quest panels inside the picture, which this chat found to be a mistake.

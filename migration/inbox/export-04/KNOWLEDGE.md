# Knowledge

`L1234` in evidence = line in the local session record 8b2be8ac-2549-44a7-a91a-4c59ed103d17. `R` = the temporary folder `C:/Users/justi/AppData/Local/Temp/claude/s/005653541762/scratchpad`.

### EXP-04-K-001: Character likeness comes first
- source: conversation "Brick-toy sitcom pipeline (local Claude Code session 8b2be8ac)", 2026-12-21 to 2026-12-23
- topic: character design
- stage: character_design
- scope: project_specific:brick-toy sitcom
- authority: user_approved
- behavior: desired
- confidence: high
- evidence: U09, U12, U13, U14, U25. (U = message in originals/user-source/user_messages_verbatim.md)

"really, really big emphasis on the idea of how we want a character's look as much as we want similar". Characters must match the user's Higgsfield clips and lineup sheets, not a generic block figure. Any visible off-model detail (hair, face print, outfit, glasses, proportions) caps a frame at 7.

### EXP-04-K-002: Samples and approval before full renders
- source: conversation "Brick-toy sitcom pipeline (local Claude Code session 8b2be8ac)", 2026-12-21 to 2026-12-23
- topic: cross stage
- stage: cross_stage
- scope: global
- authority: user_approved
- behavior: desired
- confidence: high
- evidence: U09. "Start the render" (U16) shows the go-ahead pattern. (U = message in originals/user-source/user_messages_verbatim.md)
- limitations: status on 2026-12-23: yes, with a later relaxation in other chats

"make me double check when you want to render all of these photos and give me samples each time". Show several samples; wait for a clear go. Later chats record that the user let Claude approve individual clips itself at 8+ for Episodes 1 and 2 (memory note `episode1-approved-stills`, not from this chat).

### EXP-04-K-003: Grade every frame, redo anything under 8
- source: conversation "Brick-toy sitcom pipeline (local Claude Code session 8b2be8ac)", 2026-12-21 to 2026-12-23
- topic: quality review
- stage: quality_review
- scope: global
- authority: user_approved
- behavior: desired
- confidence: high
- evidence: U13. Rubric: EXP-04-P-005. (U = message in originals/user-source/user_messages_verbatim.md)

Grade 1 to 10 against the sample videos and the reference sheets, redo that specific frame if under 8, learn from the mistake, have agents double-check, and take time.

### EXP-04-K-004: The builder's own scores run high
- source: conversation "Brick-toy sitcom pipeline (local Claude Code session 8b2be8ac)", 2026-12-21 to 2026-12-23
- topic: quality review
- stage: quality_review
- scope: reusable_creative
- authority: implemented_verified
- behavior: observed
- confidence: high
- evidence: L4388, L6693, L6984; `originals/look-designs/*/review*.json`.

Builder scores of 8 to 9 fell to 5 to 7.5 under independent review, repeatedly: the Ep 4 cheer 8 to 5.5; Ep 1 stills 8 to 5-7; finished clips 8-8.5 to 6-7.5. A reviewer who saw earlier scores is not blind. Use a fresh reviewer who sees only the originals and the new frames, and report the scores as given.

### EXP-04-K-005: No Higgsfield credits, no paid services
- source: conversation "Brick-toy sitcom pipeline (local Claude Code session 8b2be8ac)", 2026-12-21 to 2026-12-23
- topic: infrastructure
- stage: infrastructure
- scope: global
- authority: user_approved
- behavior: desired
- confidence: high
- evidence: U03; memory note `approved-voices` (other chat). (U = message in originals/user-source/user_messages_verbatim.md)
- limitations: extending the rule to all paid services was the assistant's cautious reading

"Do not use any higgs field credit ... just use the assets i have as refrence". Existing videos are references only. Extending this to all paid services was Claude's cautious reading here; later chats record the user asking for free models only.

### EXP-04-K-006: One continuous quality across a video
- source: conversation "Brick-toy sitcom pipeline (local Claude Code session 8b2be8ac)", 2026-12-21 to 2026-12-23
- topic: cross stage
- stage: cross_stage
- scope: global
- authority: user_approved
- behavior: desired
- confidence: high
- evidence: U19. (U = message in originals/user-source/user_messages_verbatim.md)

"it's all just the same continuous quality ... drill in one type of quality". Never cut between two render styles. Former Higgsfield segments must be rebuilt in our style.

### EXP-04-K-007: Smooth motion
- source: conversation "Brick-toy sitcom pipeline (local Claude Code session 8b2be8ac)", 2026-12-21 to 2026-12-23
- topic: animation
- stage: animation
- scope: global
- authority: user_approved
- behavior: desired
- confidence: high
- evidence: U09; preview clip in B's sample, L2626. (U = message in originals/user-source/user_messages_verbatim.md)

The 12 fps stop-motion look was rejected as "choppy". Use 24 fps with eased movement.

### EXP-04-K-008: Keep the game-style indicator boxes
- source: conversation "Brick-toy sitcom pipeline (local Claude Code session 8b2be8ac)", 2026-12-21 to 2026-12-23
- topic: captions
- stage: captions
- scope: project_specific:brick-toy sitcom
- authority: user_approved
- behavior: desired
- confidence: high
- evidence: U14. Exact text, colour, position and time of every box: `originals/compilation/*/manifest.json`. (U = message in originals/user-source/user_messages_verbatim.md)
- limitations: status on 2026-12-23: for the compilation style; check later episode rules

"don't forget the little bar ... random encounter, application submitted ... like the box on top of the characters". Leave clean space for them; draw them after rendering.

### EXP-04-K-009: Signs read YALE
- source: conversation "Brick-toy sitcom pipeline (local Claude Code session 8b2be8ac)", 2026-12-21 to 2026-12-23
- topic: environment design
- stage: environment_design
- scope: project_specific:brick-toy sitcom
- authority: user_approved
- behavior: desired
- confidence: high
- evidence: U09. (U = message in originals/user-source/user_messages_verbatim.md)
- limitations: status on 2026-12-23: yes for this series

Navy pennant with white YALE and the shield-and-book crest, as in the user's video. "IVY HALL" was rejected.

### EXP-04-K-010: Match everything, not only the figures
- source: conversation "Brick-toy sitcom pipeline (local Claude Code session 8b2be8ac)", 2026-12-21 to 2026-12-23
- topic: cross stage
- stage: cross_stage
- scope: project_specific:brick-toy sitcom
- authority: user_approved
- behavior: desired
- confidence: high
- evidence: U32, U33; L7683. That small changes were not visible to the user was relayed by the other chat. (U = message in originals/user-source/user_messages_verbatim.md)
- limitations: status on 2026-12-23: yes as a quality reference

The background, characters and voices should be as close as possible to the user's Higgsfield video. Small character fixes were not visible to the user while the room and light were wrong. The change must be obvious at thumbnail size.
"I want to look as close as possible as the higgsfield video i have createdin the past. REPLICAte it as much as you cna from the backgroudn character voices literally everything."

### EXP-04-K-011: Work economically with agents
- source: conversation "Brick-toy sitcom pipeline (local Claude Code session 8b2be8ac)", 2026-12-21 to 2026-12-23
- topic: infrastructure
- stage: infrastructure
- scope: global
- authority: user_approved
- behavior: desired
- confidence: high
- evidence: U15, U17, U27, U34. (U = message in originals/user-source/user_messages_verbatim.md)

The user accepts swarms "if you need" (U17, U27) but wants to reduce usage and hit the 5-hour limit several times. Few agents, short rounds, notes saved after each round so work can resume.
"put it into a file that i can put this all into a new chat to reduce usafge for my agents" (U34).

### EXP-04-K-012: The script will be revisited
- source: conversation "Brick-toy sitcom pipeline (local Claude Code session 8b2be8ac)", 2026-12-21 to 2026-12-23
- topic: script
- stage: script
- scope: project_specific:brick-toy sitcom
- authority: user_approved
- behavior: desired
- confidence: high
- evidence: U14. (U = message in originals/user-source/user_messages_verbatim.md)
- superseded_by: later chats: the user writes the scripts (outside this conversation)
- limitations: status on 2026-12-23: overtaken by later scripts

"we're gonna reevaluate the script eventually". Later chats: the user writes the scripts.

### EXP-04-K-020: What makes a figure look like the original
- source: conversation "Brick-toy sitcom pipeline (local Claude Code session 8b2be8ac)", 2026-12-21 to 2026-12-23
- topic: character design
- stage: character_design
- scope: reusable_creative
- authority: implemented_verified
- behavior: observed
- confidence: high
- evidence: `look4_BRIEF2.md`, fix list 1 to 10; review files.
- limitations: verified as a diagnosis; no design passed 8

In order of visibility: (1) hair is one continuous matte sculpted mass with broad shallow waves, never separate ropes, a flat cap or foam; (2) hands are small rounded mitts that rest on or grip something; (3) sleeves are straight square blocks with a soft elbow; (4) heads turn as far as the original, sometimes near profile; (5) faces have flat, thin brows and soft highlights; (6) head corners are rounded.

### EXP-04-K-021: Room and light that match the originals
- source: conversation "Brick-toy sitcom pipeline (local Claude Code session 8b2be8ac)", 2026-12-21 to 2026-12-23
- topic: environment design
- stage: environment_design
- scope: project_specific:brick-toy sitcom
- authority: implemented_verified
- behavior: observed
- confidence: high
- evidence: `look4_BRIEF.md`; L7795.
- limitations: status on 2026-12-23: yes as reference

Tan plaster above dark-wood wainscot, low cream tiled ceiling, red-brown wood column with the pennant, glowing pleated orange-red lanterns with gold caps and fringe, landscape pictures and scrolls, padded curved red booths, light-tan table tops, black-and-cream floor, open white-tiled kitchen with lit menu boards. Near-neutral light and peach skin. This replaced the dark-brown wooden room.

### EXP-04-K-022: Lighting faults and causes
- source: conversation "Brick-toy sitcom pipeline (local Claude Code session 8b2be8ac)", 2026-12-21 to 2026-12-23
- topic: environment design
- stage: environment_design
- scope: reusable_creative
- authority: implemented_verified
- behavior: observed
- confidence: high
- evidence: L7827, L4578, EP2/EP3 NOTES.md.

Orange light turns peach skin brown. A key light too close to the set burns out anyone near it. Cool classroom sets need a camera-side fill, or Leo's face goes dark tan. Bright emissive screens speckle at low samples: use 48. Measure average colour against the original and stop once within about 5%.

### EXP-04-K-023: Hair notes per character
- source: conversation "Brick-toy sitcom pipeline (local Claude Code session 8b2be8ac)", 2026-12-21 to 2026-12-23
- topic: character design
- stage: character_design
- scope: project_specific:brick-toy sitcom
- authority: implemented_unverified
- behavior: observed
- confidence: medium
- evidence: `originals/look-designs/hair_black/NOTES.md`, `hair_grey/NOTES.md`.
- limitations: status on 2026-12-23: superseded by later character rounds

Leo: 5 fused lobes, fringe above the brows, square stepped back. Mom: side-swept from a parting, low round side bun. Mei: smooth cap, few fringe points, two short curved tails with yellow ties. Grandpa: side-parted swept-back neutral white. Nai Nai: silver S-waves with rounded curl ends to the jaw, forehead open. Measurements in head units are in the hair notes.

### EXP-04-K-024: Grandpa must not be shown from behind
- source: conversation "Brick-toy sitcom pipeline (local Claude Code session 8b2be8ac)", 2026-12-21 to 2026-12-23
- topic: character design
- stage: character_design
- scope: shared_infrastructure
- authority: implemented_verified
- behavior: observed
- confidence: high
- evidence: hair_grey/NOTES.md, known flaw 1.
- limitations: status on 2026-12-23: for hair_grey only

The mesh has an open wedge at the crown, a hanging spike and a loose sliver. A repair idea is written down but untested.

### EXP-04-K-025: Two hair modules take their size arguments in different orders
- source: conversation "Brick-toy sitcom pipeline (local Claude Code session 8b2be8ac)", 2026-12-21 to 2026-12-23
- topic: character design
- stage: character_design
- scope: shared_infrastructure
- authority: implemented_verified
- behavior: observed
- confidence: high
- evidence: D/NOTES.md; `look-designs/D/skill/scripts/newhair.py`.
- limitations: status on 2026-12-23: for D and E

hair_grey: `build(cid,(hw,hd,hh),hp)`. hair_black: `build(cid,(hw,hh,hd),hp)`. Both files are named hair.py: load with importlib under two names and register each in `sys.modules` before exec, or a "built-in class" TypeError follows. `newhair.py` handles this.

### EXP-04-K-026: Staging rules learned per episode
- source: conversation "Brick-toy sitcom pipeline (local Claude Code session 8b2be8ac)", 2026-12-21 to 2026-12-23
- topic: storyboard
- stage: storyboard
- scope: reusable_creative
- authority: implemented_verified
- behavior: observed
- confidence: high
- evidence: LESSONS sections in `originals/compilation/EP*/NOTES.md` (complete lists there).
- limitations: status on 2026-12-23: engine-specific, ideas general

- Close and medium shots; nobody between the lens and the hero; no arms or props reaching toward the lens (they become big blurred blocks).
- Space seated figures about 2.5 to 2.7 units apart; cheer rows 3.4.
- Automatic head turning can hide faces: set `look` to 0 or a small value and turn the body instead.
- For a crowd, aim the camera at the hero and pull the others in.
- Text inserts need a deeper focus (about f/2) and dim screens (emission about 0.16).
- Hide lanterns, booths and scrolls that cross important dressing.

### EXP-04-K-027: A good still can hide a bad clip
- source: conversation "Brick-toy sitcom pipeline (local Claude Code session 8b2be8ac)", 2026-12-21 to 2026-12-23
- topic: quality review
- stage: quality_review
- scope: reusable_creative
- authority: implemented_verified
- behavior: observed
- confidence: high
- evidence: L5230.

Nai Nai's walk-in still passed at 8, but the clip scored 4: the camera chased her behind a booth and snapped. Fix: `"frame_end": true` in `cam`. Grade at least 6 frames across each clip and check for flicker and jumps.

### EXP-04-K-028: Arm poses that hold up
- source: conversation "Brick-toy sitcom pipeline (local Claude Code session 8b2be8ac)", 2026-12-21 to 2026-12-23
- topic: animation
- stage: animation
- scope: shared_infrastructure
- authority: implemented_verified
- behavior: observed
- confidence: high
- evidence: L4127; look-and-qa.md.
- limitations: status on 2026-12-23: old engine

Cheer = arms forward and up in a V (pitch about -165, splay about 22), attached at the shoulder. Never swing sideways past 90 degrees. Plate stacks use `carry` (about -48).

### EXP-04-K-029: Motion facts measured from the original
- source: conversation "Brick-toy sitcom pipeline (local Claude Code session 8b2be8ac)", 2026-12-21 to 2026-12-23
- topic: animation
- stage: animation
- scope: reusable_creative
- authority: implemented_verified
- behavior: observed
- confidence: high
- evidence: `originals/look-designs/M/NOTES.md`.
- limitations: measured on one 5 s segment

Camera locked (0.0 px drift). Blink = 5 frames. Hand from table to raised in 4 to 5 frames, no motion blur, then a hold. Mouth shape changes every 2 to 4 frames, about 1 frame ahead of the sound. A toothy smile between phrases.

### EXP-04-K-030: The motion test
- source: conversation "Brick-toy sitcom pipeline (local Claude Code session 8b2be8ac)", 2026-12-21 to 2026-12-23
- topic: animation
- stage: animation
- scope: project_specific:brick-toy sitcom
- authority: experimental
- behavior: observed
- confidence: high
- evidence: M/NOTES.md; `previews/motion_test_side_by_side.mp4`.
- limitations: status on 2026-12-23: superseded by later move work

5 s tea scene with original audio: smooth, mouths within 1 to 2 frames of the original, about 2.2 s per 960x540 frame. Flaws: the moustache hides Grandpa's smile; Leo rests his hands on the pot instead of gripping it; the added slow push-in is not in the original. Never checked by ear and never commented on by the user here.

### EXP-04-K-031: Expressions come from timing.json
- source: conversation "Brick-toy sitcom pipeline (local Claude Code session 8b2be8ac)", 2026-12-21 to 2026-12-23
- topic: animation
- stage: animation
- scope: shared_infrastructure
- authority: implemented_verified
- behavior: observed
- confidence: high
- evidence: L5758; EP4hq NOTES.md.
- limitations: status on 2026-12-23: old engine

director.py reads `expr` and `after` from timing.json, not from the episode file. Without them Leo smiled through "...Oh no." Always carry them over. OUT paths must be absolute.

### EXP-04-K-040: Render speed settings
- source: conversation "Brick-toy sitcom pipeline (local Claude Code session 8b2be8ac)", 2026-12-21 to 2026-12-23
- topic: infrastructure
- stage: infrastructure
- scope: shared_infrastructure
- authority: implemented_verified
- behavior: observed
- confidence: high
- evidence: `originals/tools/render-speed/bench.py`, `previews/render_speed_cmp.jpg`, L9218.
- limitations: status on 2026-12-23: yes; later chats went further

RTX 3070, Blender 5.3.1 Cycles/OptiX, 1920x1080, persistent data, moving tea scene, frames 54/56/58:

| Setting | s/frame | Difference from best (of 255) | Verdict |
|---|---|---|---|
| 24 samples, denoise on CPU | 10.0 | reference | old |
| 24 samples, OIDN on GPU | 2.97 | 0.07 | use |
| 12 samples, threshold .05, OIDN on GPU | 1.74 | 0.60 | looked the same in stills; flicker in motion not tested here |
| 8 samples, OptiX denoiser | 1.22 | not kept | rejected: speckles |
| 1440 wide, 16 samples | 1.34 | not kept | possible |
| 1280 wide, 16 samples | 1.13 | not kept | previews only: softer |

Switch: `sc.cycles.denoising_use_gpu = True`. Present in D, E and M; checked on 2026-12-23: still absent from `engine_v3`.

### EXP-04-K-041: One GPU, one render at a time
- source: conversation "Brick-toy sitcom pipeline (local Claude Code session 8b2be8ac)", 2026-12-21 to 2026-12-23
- topic: infrastructure
- stage: infrastructure
- scope: shared_infrastructure
- authority: implemented_verified
- behavior: observed
- confidence: high
- evidence: L5361, L6159.
- limitations: status on 2026-12-23: principle yes, script changed

Two renders on one card share it, so extra agents or chats do not speed up rendering. Put every GPU job through a lock (`gpu.sh`: one job, 7-minute cap). The exported `gpu.sh` includes later edits by another chat; `gpu_old.sh` is an earlier version.

### EXP-04-K-042: Freeze shared character files during a render
- source: conversation "Brick-toy sitcom pipeline (local Claude Code session 8b2be8ac)", 2026-12-21 to 2026-12-23
- topic: infrastructure
- stage: infrastructure
- scope: shared_infrastructure
- authority: implemented_verified
- behavior: observed
- confidence: high
- evidence: L6272, L7547.

Each shot loads the engine when it starts, so an edit halfway through changes the look between shots. Render from a locked copy; collect fixes and apply them between batches.

### EXP-04-K-043: Resumable rendering
- source: conversation "Brick-toy sitcom pipeline (local Claude Code session 8b2be8ac)", 2026-12-21 to 2026-12-23
- topic: infrastructure
- stage: infrastructure
- scope: shared_infrastructure
- authority: implemented_verified
- behavior: observed
- confidence: high
- evidence: `originals/tools/final-render/queue.sh`, `look-designs/M/skill/scripts/clip.py`.

One process per shot, a `.done` marker after success, skip finished shots. For speed: save one .blend per shot, render in GPU slices with persistent data, redo only the shots that fail.

### EXP-04-K-044: Windows setup that works
- source: conversation "Brick-toy sitcom pipeline (local Claude Code session 8b2be8ac)", 2026-12-21 to 2026-12-23
- topic: infrastructure
- stage: infrastructure
- scope: shared_infrastructure
- authority: implemented_verified
- behavior: observed
- confidence: high
- evidence: L1775 to L1942.
- limitations: status on 2026-12-23: yes on this PC

bpy needs Python 3.13 (3.12 was refused). Environment: `C:/Users/justi/.cache/brick-sitcom/venv`. sox is not installed, so voice effects fall back to ffmpeg. Episode files are read as UTF-8. ffmpeg's subtitle filter needs a plain filename, so run it from the output folder. GPU is opt-in through `BRICK_GPU=1`; other switches: `BRICK_RES`, `BRICK_SAMPLES`, `BRICK_MAX_FRAMES`.

### EXP-04-K-045: Check that files are fresh before grading
- source: conversation "Brick-toy sitcom pipeline (local Claude Code session 8b2be8ac)", 2026-12-21 to 2026-12-23
- topic: quality review
- stage: quality_review
- scope: shared_infrastructure
- authority: implemented_verified
- behavior: observed
- confidence: high
- evidence: L8275; `R/swarm/look4/check2`.

A D/E board once showed old Design A frames as E. Check file times, re-render, then freeze the frames being graded in their own folder.

### EXP-04-K-046: Working files sit in a temporary folder
- source: conversation "Brick-toy sitcom pipeline (local Claude Code session 8b2be8ac)", 2026-12-21 to 2026-12-23
- topic: infrastructure
- stage: infrastructure
- scope: shared_infrastructure
- authority: implemented_verified
- behavior: observed
- confidence: high
- evidence: L8702, L8785.
- limitations: status on 2026-12-23: partly moved to D by later chats

Much of the engine lives under `R`, which a cleanup can erase. `pack.py` rebuilds the backups in `project_backup/` and tests each archive. It writes to the C: project path, which is now a separate folder (EXP-04-C-001).

### EXP-04-K-047: Coordinating several chats
- source: conversation "Brick-toy sitcom pipeline (local Claude Code session 8b2be8ac)", 2026-12-21 to 2026-12-23
- topic: infrastructure
- stage: infrastructure
- scope: shared_infrastructure
- authority: implemented_verified
- behavior: observed
- confidence: high
- evidence: U22, U31; L6272, L6331. (U = message in originals/user-source/user_messages_verbatim.md)

Agree one owner for the render queue, one for grading. Messages from another chat are information, not user approval. Two chats once set up the same redo job; only one may own each queue.

### EXP-04-K-048: Higgsfield access limits
- source: conversation "Brick-toy sitcom pipeline (local Claude Code session 8b2be8ac)", 2026-12-21 to 2026-12-23
- topic: generation
- stage: generation
- scope: shared_infrastructure
- authority: implemented_verified
- behavior: observed
- confidence: high
- evidence: L136, L644, L1487.
- limitations: status on 2026-12-23: as of 2026-12-21

The connected Higgsfield tool is read-only: it lists generations and balance but cannot generate. The history held no prompt text, so original prompts and dialogue could not be recovered from it. Models used by the user: 6 Seedance 2.5 clips, 1 Kling 4.5 clip, 2 Nano Banana images.

### EXP-04-K-049: Seedance and Kling limits used by the planner
- source: conversation "Brick-toy sitcom pipeline (local Claude Code session 8b2be8ac)", 2026-12-21 to 2026-12-23
- topic: generation
- stage: generation
- scope: shared_infrastructure
- authority: implemented_unverified
- behavior: observed
- confidence: medium
- evidence: SKILL.md, character-creation.md, L1601.
- limitations: status on 2026-12-23: check before use

Seedance: up to 30 reference images and 10 audio references. Kling: planner keeps to 7 images. Generations are capped near 28 to 30 s, so episodes are split at shot boundaries.

### EXP-04-K-060: Why video models drift, and the remedy
- source: conversation "Brick-toy sitcom pipeline (local Claude Code session 8b2be8ac)", 2026-12-21 to 2026-12-23
- topic: character design
- stage: character_design
- scope: reusable_creative
- authority: implemented_unverified
- behavior: observed
- confidence: medium
- evidence: L644; `2manjustin/brick-sitcom-rebuild@0587ccbb:swarm/D/skill/references/character-creation.md`.

One line of text per character plus a group photo let models invent details: Mr. Wu's suit became a cape, hair changed between shots, back views were undefined. Remedy: a DNA file per character, reference sheets approved in order, then every generation gets the identity lock, a "never" list and the approved images. Write each "never" item from a real failure.

### EXP-04-K-061: DNA corrections made from footage
- source: conversation "Brick-toy sitcom pipeline (local Claude Code session 8b2be8ac)", 2026-12-21 to 2026-12-23
- topic: character design
- stage: character_design
- scope: project_specific:brick-toy sitcom
- authority: implemented_verified
- behavior: observed
- confidence: high
- evidence: L949, L1441.

Leo's sneakers are blue canvas with white toe, laces and sole. Mei has spiky side-swept bangs, not straight blunt ones. Bao-Bot has a plain chest hatch and no chest lights. Mr. Wu wears a normal suit jacket, never a cape.

### EXP-04-K-062: Gaps in the reference sheets
- source: conversation "Brick-toy sitcom pipeline (local Claude Code session 8b2be8ac)", 2026-12-21 to 2026-12-23
- topic: character design
- stage: character_design
- scope: project_specific:brick-toy sitcom
- authority: unresolved
- behavior: observed
- confidence: high
- evidence: L1441; SOURCES.txt per character.

No happy Chef face and no full-body Chef in video; only round eyes for Bao-Bot; Nai Nai's close-ups are small and soft; Leo's back view is motion-blurred. Nobody has the lineup or test-clip stage, because those need new generations.

### EXP-04-K-063: Voice samples cut from the videos
- source: conversation "Brick-toy sitcom pipeline (local Claude Code session 8b2be8ac)", 2026-12-21 to 2026-12-23
- topic: voice
- stage: voice
- scope: project_specific:brick-toy sitcom
- authority: implemented_unverified, superseded
- behavior: observed
- confidence: medium
- evidence: U05, U06, L1613, L1661. Later locked voices belong to another chat. (U = message in originals/user-source/user_messages_verbatim.md)
- superseded_by: locked voices made in another chat (Leo 04, Mom strong_4, Grandpa strong_2)
- limitations: status on 2026-12-23: superseded as production voices

Seven of eight characters have a clip (not Bao-Bot). The speaker was matched by who is talking on screen, not by listening. Leo: the user rejected the second half ("sound way too differnet"), so only 142457, 26.9 to 30.0 s, remains. Mixing Seedance and Kling audio gave two different voices.

### EXP-04-K-070: Viral research database specification
- source: conversation "Brick-toy sitcom pipeline (local Claude Code session 8b2be8ac)", 2026-12-21 to 2026-12-23
- topic: research
- stage: research
- scope: shared_infrastructure
- authority: proposed
- behavior: desired
- confidence: high
- evidence: U01; exact text in `originals/user-source/viral_research_master_prompt.md`. (U = message in originals/user-source/user_messages_verbatim.md)
- limitations: status on 2026-12-23: later research exists elsewhere

A full brief for a research database: hook families instead of single hooks, views not likes, comparison with weak videos of the same idea, creator-adjusted performance, a scoring model, AI-readable export, no invented figures. Added ideas: feed back the user's own analytics, test five openings per story, keep a `SCRIPT_FAILURES.md`, keep research independent of any one AI platform.

### EXP-04-K-071: Target production chain
- source: conversation "Brick-toy sitcom pipeline (local Claude Code session 8b2be8ac)", 2026-12-21 to 2026-12-23
- topic: cross stage
- stage: cross_stage
- scope: shared_infrastructure
- authority: proposed
- behavior: desired
- confidence: high
- evidence: U01, final section. (U = message in originals/user-source/user_messages_verbatim.md)
- limitations: status on 2026-12-23: concept

Research, ideation, script, critique loop, storyboard, animation, edit and sound, publishing, analytics, back to research. This chat covered only storyboard to edit.

### EXP-04-K-072: Compilation structure used as the test piece
- source: conversation "Brick-toy sitcom pipeline (local Claude Code session 8b2be8ac)", 2026-12-21 to 2026-12-23
- topic: editing
- stage: editing
- scope: project_specific:brick-toy sitcom
- authority: implemented_verified
- behavior: observed
- confidence: high
- evidence: `originals/compilation/segments.json` and manifests.
- limitations: status on 2026-12-23: reference only

306.29 s, 1920x1080, 24 fps, 52 segments: 6 navy title cards, 16 Higgsfield segments, 30 older Blender segments. Five episodes: opening shift, the SAT, the essay boss, the interview, decision day. Spoken lines and boxes with times are in the manifests.

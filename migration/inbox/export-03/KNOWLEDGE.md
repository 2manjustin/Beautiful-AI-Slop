# Knowledge: EXP-03

"Line N" is the zero-based line in the session transcript.

### EXP-03-K-001: Obvious improvement, not small tweaks
- source: conversation "Continue brick sitcom renders", 2026-12-21 to 2026-12-23
- topic: visible improvement
- stage: quality_review
- scope: global
- authority: user_approved
- behavior: desired
- confidence: high
- evidence: user wrote "retry it it doesnt look that different" (line 597)

"retry it it doesnt look that different" (line 597, 2026-12-21). A revision must differ visibly from the last version at thumbnail size. The board they rejected listed many real fixes; none were visible to them.
Evidence image: `originals/qa/images/lk2_board_1613_REJECTED_as_seen_by_user.jpg`.

### EXP-03-K-002: Stills before any full render
- source: conversation "Continue brick sitcom renders", 2026-12-21 to 2026-12-23
- topic: approval before renders
- stage: quality_review
- scope: global
- authority: user_approved
- behavior: desired
- confidence: medium
- evidence: opening brief (transcript line 5, written by an earlier Claude session, not typed by the user); project memory samples-before-renders; no direct user quote in this conversation
- limitations: project memory later lets Claude approve clips itself at 8+ for Episodes 1 and 2

"Send the user stills to approve BEFORE any full render of them; the user asked to approve samples before full renders."

### EXP-03-K-003: Grade 1-10, redo under 8, off-model caps at 7
- source: conversation "Continue brick sitcom renders", 2026-12-21 to 2026-12-23
- topic: grading rule
- stage: quality_review
- scope: global
- authority: user_approved
- behavior: desired
- confidence: medium
- evidence: opening brief (transcript line 5, written by an earlier Claude session, not typed by the user); project memory frame-qa-loop; no direct user quote in this conversation
- related_files: originals/qa/QA.md

Grade every finished clip on 6 frames spread across the shot against the character reference sheets. "Any off-model detail (hair, face, outfit, glasses, proportions) caps a frame at 7." Rubric: `originals/qa/QA.md`.

### EXP-03-K-004: Say what was found before anything long
- source: conversation "Continue brick sitcom renders", 2026-12-21 to 2026-12-23
- topic: reporting
- stage: cross_stage
- scope: global
- authority: unresolved
- behavior: desired
- confidence: low
- evidence: opening brief (transcript line 5, written by an earlier Claude session, not typed by the user)

"Tell the user what you found (render status, what's next) before starting anything long."

### EXP-03-K-005: No paid credits, passwords, unasked downloads or outside deletes
- source: conversation "Continue brick sitcom renders", 2026-12-21 to 2026-12-23
- topic: spending, passwords, downloads, deletes
- stage: cross_stage
- scope: global
- authority: user_approved
- behavior: desired
- confidence: medium
- evidence: section 'Rules (from the user)' of originals/briefs/HANDOFF_render_split.md; no direct user quote in this conversation

"Never spend Higgsfield credits; never enter passwords; no downloads without asking the user." "Don't delete anything outside your own output folders."

### EXP-03-K-006: Sessions should cooperate
- source: conversation "Continue brick sitcom renders", 2026-12-21 to 2026-12-23
- topic: several sessions
- stage: infrastructure
- scope: global
- authority: user_approved
- behavior: desired
- confidence: high
- evidence: user wrote "work together with the other AI chat in the AI slop for claude foler please" (line 760) and a similar request (line 141)

The user asked twice for the chats in this project folder to work together. Method: EXP-03-W-003.

### EXP-03-K-007: Claude pushes branches, the user merges
- source: conversation "Continue brick sitcom renders", 2026-12-21 to 2026-12-23
- topic: git responsibilities
- stage: infrastructure
- scope: global
- authority: user_approved
- behavior: desired
- confidence: high
- evidence: user wrote "push eveyrthing yourself let me jsut merge etc" and "for fuiture refrence i need to merge, bgut for this just push everythihng and optimize to how you want" (2026-12-23)

For this export the user left pushing and layout to Claude. For future work they said that they need to do the merging themselves. Freedom over layout was given for this task only.

### EXP-03-K-010: One continuous style, HUD boxes kept, original audio kept
- source: conversation "Continue brick sitcom renders", 2026-12-21 to 2026-12-23
- topic: style, HUD, audio
- stage: cross_stage
- scope: project_specific:brick-sitcom
- authority: user_approved
- behavior: desired
- confidence: medium
- evidence: opening brief (transcript line 5, written by an earlier Claude session, not typed by the user); project memory one-continuous-look and brick-sitcom-look

Status: the remake is no longer the main goal (EXP-03-C-002). Do not turn the HUD rule into a rule for all videos.

### EXP-03-K-011: Replicate the Higgsfield original in everything
- source: conversation "Continue brick sitcom renders", 2026-12-21 to 2026-12-23
- topic: match the original video
- stage: cross_stage
- scope: project_specific:brick-sitcom
- authority: user_approved
- behavior: desired
- confidence: medium
- evidence: user quoted by another Claude session: "REPLICAte it as much as you cna from the backgroudn character voices literally everything"; originals/briefs/BRIEF.md

"I want to look as close as possible as the higgsfield video i have created in the past. REPLICAte it as much as you cna from the backgroudn character voices literally everything". Background and light count as much as the figures.

### EXP-03-K-012: Design B's people, design C's dumplings
- source: conversation "Continue brick sitcom renders", 2026-12-21 to 2026-12-23
- topic: chosen design
- stage: character_design
- scope: project_specific:brick-sitcom
- authority: user_approved
- behavior: desired
- confidence: medium
- evidence: user quoted by another Claude session: B "captures the faces the best"; "C's dumplings do look better"; project memory design-b-people

B is the best overall and "captures the faces the best"; "C's dumplings do look better". They asked for two closer designs, D and E, double-checked. Later sources say E became the base with D's jacket blue and hair white (project handoff; not decided in this conversation).

### EXP-03-K-013: Cast traits measured or read from the original frames
- source: conversation "Continue brick sitcom renders", 2026-12-21 to 2026-12-23
- topic: cast traits
- stage: character_design
- scope: project_specific:brick-sitcom
- authority: implemented_verified
- behavior: observed
- confidence: high
- evidence: read from full-HD frames of the user's video; originals/design_c/images/hair_ref.jpg

- Leo (TEEN): matte black lobed top, straight fringe above the brows that wraps onto the temples, squared sides stepping lower toward the back, blue jacket with gold/white/gold cuff.
- Grandpa (GRANDPA): white side-parted hair combed back, short sideburn, bushy moustache, tweed, red bow tie. In F1 almost in profile with nearly closed eyes.
- Nai Nai (GRANDMA): one mass of silver waves with an open arched forehead, thin round wire glasses, green cable-knit cardigan.
- Mom (MOM): smooth side sweep from a parting, tucked back into a low round bun, white short sleeves, crimson apron.
- Mei (GIRL): cap with a few broad fringe points, two short chunky tails with yellow ties, yellow knit.
- All: big rounded heads, one thick smooth arm bending softly, compact rounded hands resting on the table or truly gripping.
Close-ups of the originals: `originals/design_c/images/hair_ref.jpg`.

### EXP-03-K-014: Restaurant, as rebuilt
- source: conversation "Continue brick sitcom renders", 2026-12-21 to 2026-12-23
- topic: restaurant set
- stage: environment_design
- scope: project_specific:brick-sitcom
- authority: implemented_verified
- behavior: observed
- confidence: high
- evidence: rendered stills in originals/design_c/images/
- related_files: originals/design_c/scripts/room.py
- limitations: stills only; laid out for three camera angles

Tan plaster above dark-wood wainscot, low cream tiled ceiling, red-brown wood column with navy YALE pennant (crest, white edge strip, ties), glowing pleated lanterns with gold caps and fringe, curved red booths, light rounded tables, black-and-cream check floor, open kitchen with white tile, red awning and lit burger menu boards. Code: `originals/design_c/scripts/room.py`.

### EXP-03-K-015: Colour samples (sRGB averages)
- source: conversation "Continue brick sitcom renders", 2026-12-21 to 2026-12-23
- topic: colour targets
- stage: quality_review
- scope: project_specific:brick-sitcom
- authority: implemented_verified
- behavior: observed
- confidence: medium
- evidence: pixel averages measured on the original frames

Original F1: Grandpa's lit skin (251,191,147); wall (144,87,45); booth (140,51,31); table (164,104,58). F2: Nai Nai's skin in shade (207,147,103). Frame means for F1/F2/F3: (123,83,63), (116,83,64), (131,87,61).

Also measured: F1 hair (205,190,172), F1 jacket (48,90,159), F2 wall (146,71,29), F2 ceiling (134,87,54).

### EXP-03-K-020: Light the cast separately from the room
- source: conversation "Continue brick sitcom renders", 2026-12-21 to 2026-12-23
- topic: cast light
- stage: generation
- scope: shared_infrastructure
- authority: implemented_verified
- behavior: observed
- confidence: high
- evidence: before/after stills; originals/design_c/frames.py and patches/director.patch
- dependencies: Blender Cycles light linking
- limitations: not tested in motion

A soft SUN (angle 50 degrees) parented to the camera, with Cycles light linking (`light_linking.receiver_collection`) limited to the cast. Skin goes neutral while the room keeps its warm light.

- Design C (`frames.py`): colour 1,.93,.90, energy 1.2.
- Old room (`patches/director.patch`): colour 1,.93,.92, energy .42.

Suspected cause of the orange-brown skin: key colour 1,.83,.64, orange lanterns and an orange world.

### EXP-03-K-021: A close area key burns out nearby faces
- source: conversation "Continue brick sitcom renders", 2026-12-21 to 2026-12-23
- topic: blown-out faces
- stage: generation
- scope: shared_infrastructure
- authority: implemented_verified
- behavior: observed
- confidence: high
- evidence: one-light-off renders with pixel readings of Ep 3 shot 8

Ep 3 shot 8, Grandpa's forehead: 255,255,219 with all lights; 165,121,84 with the key off; unchanged with rim or kitchen light off. Use a sun or a farther, larger key. Method: turn lights off one at a time (`LIGHTS_OFF=key` in `patches/director.patch`) and read pixels before changing materials.

### EXP-03-K-022: Swept-lock hair
- source: conversation "Continue brick sitcom renders", 2026-12-21 to 2026-12-23
- topic: hair modelling
- stage: character_design
- scope: shared_infrastructure
- authority: implemented_verified
- behavior: observed
- confidence: high
- evidence: stills in originals/design_c/images/chars.jpg; production figure_b.py line 158 names hair_locks.lock as its origin
- related_files: originals/design_c/scripts/hair_locks.py
- limitations: not tested in motion by this session

`hair_locks.lock()` makes a tapered, grooved tube along a Catmull-Rom path. Put base volumes and locks in ONE mesh, then voxel remesh (.016) and light smoothing. Dark holes came from missing hair between the fringe and the first top wave; an added lock and larger front base volumes closed them for Nai Nai and Mom. A small gap remained in Mei's parting.
Limit: still reads as separate locks. The originals are one mass with broad shallow waves.

### EXP-03-K-023: Printed faces need cleaning before modelled hair is added
- source: conversation "Continue brick sitcom renders", 2026-12-21 to 2026-12-23
- topic: printed faces
- stage: character_design
- scope: project_specific:brick-sitcom
- authority: implemented_verified
- behavior: observed
- confidence: high
- evidence: originals/design_c/images/chars.jpg

The sheet projection carries painted hair and broken glasses onto the head. Clear those pixels, use one flat skin tone on the head (#F3BC94), then model brows and wire glasses. Still broken in C: scraps of the printed rims and brown marks on Nai Nai's face (F2).

### EXP-03-K-024: Arm posing by search
- source: conversation "Continue brick sitcom renders", 2026-12-21 to 2026-12-23
- topic: arm posing
- stage: animation
- scope: shared_infrastructure
- authority: implemented_verified
- behavior: observed
- confidence: high
- evidence: used for every pose in F1-F3
- related_files: originals/design_c/frames.py
- limitations: stills only; forearms can splay

`frames.py: reach()` searches three shoulder angles and one elbow angle to put the wrist on a world point, preferring low elbows and a chosen hand direction. It hits its targets, but forearms can splay.

### EXP-03-K-025: Pleated dumpling
- source: conversation "Continue brick sitcom renders", 2026-12-21 to 2026-12-23
- topic: dumpling prop
- stage: environment_design
- scope: project_specific:brick-sitcom
- authority: user_approved, implemented_verified
- behavior: observed
- confidence: medium
- evidence: user quoted by another Claude session: "C's dumplings do look better"; still F2
- related_files: originals/design_c/scripts/room.py

`room.py: bao()` and `bao_plate()`. The button on top was judged wrong; production `props_a.py` keeps C's body with "a small twisted pleat peak".

### EXP-03-K-026: Speed figures (RTX 3070, Blender bpy 5.3.1, OptiX)
- source: conversation "Continue brick sitcom renders", 2026-12-21 to 2026-12-23
- topic: render speed
- stage: infrastructure
- scope: shared_infrastructure
- authority: implemented_verified
- behavior: observed
- confidence: high
- evidence: timed renders on the user's PC
- dependencies: NVIDIA RTX 3070, bpy 5.3.1, OptiX
- limitations: valid only for the scenes and settings named

Design C: three 480x270/16 spp frames in about 10 s including a 3 s build; 960x540 about 4 s at 24 spp and 5 s at 48 spp; F1 at 1920x1080/24 spp 11.7 s including post. Old engine: 9-20 s per 1080p frame. The project later measured about 3 s per frame with GPU denoising (project handoff; not measured here).

Ranges measured for design C: 960x540 at 48 spp 4.9 to 5.9 s per frame; scene build 3.0 to 5.1 s.

### EXP-03-K-027: One GPU: a second render only slows both
- source: conversation "Continue brick sitcom renders", 2026-12-21 to 2026-12-23
- topic: one GPU
- stage: infrastructure
- scope: shared_infrastructure
- authority: implemented_unverified
- behavior: observed
- confidence: medium
- evidence: single-job lock used for all design renders, originals/ops/gpu_old.sh; split dropped, EXP-03-D-002
- limitations: the slowdown was expected, not measured in isolation; the later lock script lets small tests run beside a render

Use one shared lock for all GPU jobs (`originals/ops/gpu_old.sh` is the simple version). Splitting a render between two sessions on one PC was dropped for this reason.

### EXP-03-K-030: Builders grade too high; outsiders are stricter
- source: conversation "Continue brick sitcom renders", 2026-12-21 to 2026-12-23
- topic: grading bias
- stage: quality_review
- scope: reusable_creative
- authority: implemented_verified
- behavior: observed
- confidence: high
- evidence: three comparisons in this conversation; user rejection at line 597

1. 16:13 board: I gave 8/8/8/7.5/7; the user rejected it. I withdrew the 8s.
2. ABC board: I called A the best base; the user chose B for its faces.
3. D/E: my interim frame scores were 7/7/7.5 and 6.5/7.5/7. Later rounds of the same designs got 6/6/6 (D) and 6/6/7 (E) from another reviewer.
Rule: compare with the original clip, not the previous version or a list of defects. Weight faces first.
Later preference, from project memory and not from this conversation: for Episodes 1-2 the user let Claude approve clips itself at 8+ using `story_research/WOULD_JUSTIN_WANT_IT.md`.

### EXP-03-K-031: Check that you are grading the right file
- source: conversation "Continue brick sitcom renders", 2026-12-21 to 2026-12-23
- topic: grading the wrong file
- stage: quality_review
- scope: reusable_creative
- authority: implemented_verified
- behavior: observed
- confidence: high
- evidence: identical file hashes of E's and A's F3 picture

I scored an E frame that was byte-identical to design A's old frame, because I copied the folder mid-render, and had to correct the score to the user. Before grading: wait until writes finish, compare file hashes with older versions, and never seed a new design folder with old outputs.

### EXP-03-K-032: Test a cause before naming it
- source: conversation "Continue brick sitcom renders", 2026-12-21 to 2026-12-23
- topic: debugging
- stage: infrastructure
- scope: reusable_creative
- authority: implemented_verified
- behavior: observed
- confidence: high
- evidence: single-change test renders

Two causes I assumed were wrong: the kitchen light for the blow-out (it was the key), and inside-out normals for the hair holes (hair was missing). In both cases a single-change test showed it.

### EXP-03-K-033: Usage limits kill agents silently
- source: conversation "Continue brick sitcom renders", 2026-12-21 to 2026-12-23
- topic: usage limits
- stage: infrastructure
- scope: shared_infrastructure
- authority: implemented_verified
- behavior: observed
- confidence: high
- evidence: stalled background agents on 2026-12-21

Signs: no new files, idle GPU. Write notes after every round so work can resume.

### EXP-03-K-034: Where information gets lost
- source: conversation "Continue brick sitcom renders", 2026-12-21 to 2026-12-23
- topic: information loss between stages
- stage: infrastructure
- scope: shared_infrastructure
- authority: implemented_verified
- behavior: observed
- confidence: medium
- evidence: seen while grading and coordinating

- Scripts hold absolute paths to a temporary folder on drive C.
- Expressions were once missing from `timing.json`, which gave Ep 5 shot 5 a neutral face (found and fixed by the other session).
- Scores sit in separate files with no common format: `final/qa/grades.json`, `final_B/qa/grades_B.json`, `review.json`.
- User decisions given in one chat reach another chat only as relayed quotes. A shared decision log is proposed, not built.

### EXP-03-K-035: Independent grades for designs A to E, by character
- source: conversation "Continue brick sitcom renders", 2026-12-21 to 2026-12-23
- topic: grades by character
- stage: quality_review
- scope: project_specific:brick-sitcom
- authority: implemented_verified
- behavior: observed
- confidence: high
- evidence: messages to the other session, lines 1434, 1516 and 1562
- limitations: graded by eye; the grader built design C; D and E were interim versions, later reviews scored lower

| Design | F1 | F2 | F3 | Grandpa F1/F2 | Leo F1/F2 | Nai Nai F2/F3 | Mom | Mei |
|---|---|---|---|---|---|---|---|---|
| A | 7 | 7 | 7 | | | | | |
| B | 6.5 | 6.5 | 7 | 7.5 (best) | | 7 | | 7 |
| C | 6 | 6 | 6 | | | | | |
| D interim | 7 | 7 | 7.5 | 6 / 6.5 | 7 / 7.5 | 6 / 7 | 7.5 | 7.5 |
| E interim | 6.5 | 7.5 | 7 | 6.5 / 6.5 | 6.5 / 7 | 7.5 / 7 | 6.5 | 7 |

Best parts of A to C: A for room, light, lanterns, pennant, bao and arm shape; B for faces and arm poses; C for Leo's top hair with A's sides; A for Mom's hair and bun. The user then chose B, and C's dumplings (EXP-03-D-007).

Repeated faults: hair as a helmet, icing drips or separate ropes; hands too big or floating; elbows raised; sleeves puffing at the shoulder; Grandpa's eyes open where the original has them nearly closed; scalloped hairlines on Mom and Mei.

### EXP-03-K-036: Hair styles that failed in the 17:33 round
- source: conversation "Continue brick sitcom renders", 2026-12-21 to 2026-12-23
- topic: rejected hair round
- stage: character_design
- scope: project_specific:brick-sitcom
- authority: rejected
- behavior: not_applicable
- confidence: high
- evidence: message at line 688
- reason: judged worse than the version before it by this session; the user had not seen it

Grandpa read as a powdered wig (stacked rolls and side curls), Nai Nai as a judge's wig (ringlets to the jaw, boxy forehead notch). Hands were stubby blocks, and the cable knit was lost.

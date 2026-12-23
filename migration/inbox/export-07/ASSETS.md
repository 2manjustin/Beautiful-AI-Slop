# Assets: EXP-07

"L123" is the line number in the session transcript. Script paths starting with `leos-quest/` mean `migration/inbox/local-environment/originals/older/leos-quest/`.

### EXP-07-A-001: First 3D Leo
- source: conversation "Open Skydive video creation", 2026-12-21
- topic: character file
- stage: character_design
- scope: project_specific:leos-quest
- authority: implemented_verified, superseded
- behavior: observed
- confidence: high
- evidence: leos-quest/leo_preview.png; file opened for this export
- superseded_by: approved design B people, see EXP-03 and EXP-04
- related_files: EXP-07-F-005, EXP-07-F-007

Block figure in a blue jacket with gold cuffs, dark tufted hair, about 3 units tall, feet at zero, facing -Y. Plain materials, no texture files.

| Control | Use |
|---|---|
| `Leo` | move or turn the whole figure |
| `head` | Z turns, X nods |
| `armR_target`, `armL_target` | move to pose an arm |
| `m_smile`, `m_det`, `m_neu`, `m_shock` | mouths: smile, smirk, neutral, shock |
| `eye-1`/`eye1`, `eyeS-1`/`eyeS1` | normal and shocked eyes |
| `brow-1`, `brow1` | turn on Y for mood |
| `sweat`, `tape_roll` | extras, hidden by default |

Possible use today: background figure or stand-in for blocking a scene. Do not use him as Leo.

### EXP-07-A-002: Two saves of the character file
- source: conversation "Open Skydive video creation", 2026-12-21
- topic: file versions
- stage: character_design
- scope: project_specific:leos-quest
- authority: implemented_verified
- behavior: observed
- confidence: high
- evidence: object list, positions, visibility, parents, materials and collections compared for this export
- related_files: EXP-07-F-005, EXP-07-F-014
- limitations: mesh shapes were compared by vertex count, not point by point

`leo_character.blend` was saved again at 00:47 local time on 21 December, after the user asked to open it. The earlier save remains as `leo_character.blend1`. The compared data is the same; only the current frame number differs. The stored copy of the newer file is therefore enough.

### EXP-07-A-003: Generated set pictures
- source: conversation "Open Skydive video creation", 2026-12-21
- topic: textures
- stage: environment_design
- scope: project_specific:leos-quest
- authority: implemented_verified
- behavior: observed
- confidence: high
- evidence: L350 to L359; visible in the finished clip
- related_files: EXP-07-F-002, EXP-07-F-010 to EXP-07-F-012

`assets.py` draws the poster, night city and wall picture in code. The night city with random lit windows, used as a glowing picture behind windows, is a cheap background that could be reused.

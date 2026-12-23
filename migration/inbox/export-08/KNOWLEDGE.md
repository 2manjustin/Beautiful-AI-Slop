# Knowledge: EXP-08

"Line N" is the line in the session transcript.

### EXP-08-K-001: Fourteen camera moves with exact timing
- source: conversation "Higgsfield clone for video generation", 2026-12-20
- topic: camera moves
- stage: animation
- scope: reusable_creative
- authority: implemented_unverified
- behavior: observed
- confidence: high
- evidence: code read in kinora-local/index.html; two moves were seen in a test storyboard (line 165)
- related_files: EXP-08-F-002
- limitations: never used in an episode; the user gave no opinion on the moves; most moves were not looked at in motion

Values from the code (`MOVES`, `motionAt`). `t` runs 0 to 1 over the shot. `ease` is cubic ease-in-out. Zoom is the image scale; shifts are fractions of the frame.

| Move | What it does |
|---|---|
| Dolly in | zoom 1.00 to 1.35, eased |
| Dolly out | zoom 1.38 to 1.00, eased |
| Crash zoom | holds at 1.02 for the first 30% of the shot, snaps to 2.02 within the next 22%, then holds |
| Dolly zoom | zoom 1.00 to 1.45, far layers scale more than near ones |
| Orbit | sideways 10% each way, slight skew, zoom about 1.10 to 1.15 |
| Pan left / right | 10% to -10% or the reverse, eased |
| Tilt up / down | the same, vertical |
| Whip pan | holds 40%, swings within 20%, with motion blur only during the swing |
| Handheld | slow drift of about 1% plus tiny rotation, zoom creeping 1.04 to 1.09 |
| Barrel roll | rotation -0.22 to 0.22 rad, zoom 1.25 to 1.40 |
| Float | slow sine drift of 2 to 3% |
| Earthquake | fast shake up to 3%, strongest mid-shot |

Useful idea for Blender shots: crash zoom and whip pan work as hold, fast move, hold, not as one even move. These numbers describe 2D image scaling, so in Blender treat them as starting points for lens or camera distance.

### EXP-08-K-002: Depth from flat layers
- source: conversation "Higgsfield clone for video generation", 2026-12-20
- topic: parallax
- stage: animation
- scope: reusable_creative
- authority: implemented_unverified
- behavior: observed
- confidence: high
- evidence: functions buildScene and drawShot in kinora-local/index.html
- related_files: EXP-08-F-002
- limitations: drawn scenes are stylised and do not meet the current quality floor

Each drawn scene has two to four flat layers with a depth from 0.2 (sky) to 1 (foreground). Shifts are multiplied by the depth, and zoom is applied at 35% plus 65% of the depth, so near things move more than far things. For a dolly zoom the rule is reversed. A single photo has one layer and therefore no depth.

Possible use: cheap moving backdrops, title cards or an animatic made from stills cut into layers.

### EXP-08-K-003: Check a model's storyboard before using it
- source: conversation "Higgsfield clone for video generation", 2026-12-20
- topic: validating model output
- stage: storyboard
- scope: shared_infrastructure
- authority: implemented_verified
- behavior: observed
- confidence: high
- evidence: browser test with a mocked reply, line 456
- related_files: EXP-08-F-002
- dependencies: EXP-08-P-001
- limitations: the prompt asks for 2 to 6 s but the check allows up to 8 s

The reply of a text model is not trusted. The code takes the text between the first `{` and the last `}`, parses it, keeps at most six shots, replaces unknown names with safe defaults, limits length to 2 to 8 seconds and cuts captions at 70 characters. If the model fails or is busy, a keyword planner makes the storyboard instead and the user is told.

Tested with a made-up reply: chatter around the JSON was ignored, an invented camera move became Dolly in, and a 12 s shot became 8 s. The same checks suit any tool that turns model output into a settings file for a shot.

### EXP-08-K-004: Browser recording runs in real time
- source: conversation "Higgsfield clone for video generation", 2026-12-20
- topic: browser video export
- stage: editing
- scope: shared_infrastructure
- authority: implemented_verified
- behavior: observed
- confidence: high
- evidence: test render: 11.05 s, 1280x720 MP4 with real picture content (lines 178, 185, 211, 218)
- related_files: EXP-08-F-001
- limitations: no sound track; only 16:9 was rendered; smoothness was not measured

Kinora records the canvas with MediaRecorder at 30 fps and 10 Mbit/s. A video takes as long to render as to play, and the tab must stay visible. The render clock was first limited to 0.1 s per frame, which made a render crawl (15% after 10.5 s) in the test pane; allowing 1 s per step while recording fixed the total time. A slow computer then drops frames instead of taking longer.

Lesson: this is fine for a quick preview, not for a final. Finals should be rendered frame by frame, as the Blender pipeline does.

### EXP-08-K-005: Claude pages cannot call outside services
- source: conversation "Higgsfield clone for video generation", 2026-12-20
- topic: artifact limits
- stage: infrastructure
- scope: shared_infrastructure
- authority: implemented_unverified
- behavior: observed
- confidence: medium
- evidence: assistant statements at lines 280 and 382; publish warning about downloads at line 234; both capabilities declared at line 257
- limitations: the outside-call limit was stated, not tested here; platform rules may change

A page hosted as a Claude artifact cannot reach a service such as OpenRouter, and a key placed in a page can be read by anyone who opens it. Tools that need an outside service must run as a local file or program. Saving a file from such a page needs the downloads capability, and asking Claude from it needs the sample capability.

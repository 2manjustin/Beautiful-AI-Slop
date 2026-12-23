# Quality loop (user requirement — applies to every agent, every frame)

Grade EVERY still/frame you produce on a 1-10 scale against the user's HQ target.
A frame must score >= 8 to pass. Anything below 8: redo THAT frame, re-grade, repeat until it passes
(max 5 attempts per frame; if still < 8 after 5, keep the best and explain exactly what blocks it in NOTES.md).

Look at BOTH targets side by side with your render every time you grade (open the images, don't guess):
1. HQ video frames: ref2/sample.mp4 at HQ segments i=1..9, 34..39, 48 (extract with ffmpeg).
2. Character reference sheets made for this project (per character, use the ones on screen):
   C:/Users/justi/AppData/Local/Claude-Data/claude_pzs8sxrjxfjjc/scratch-workspaces/ae5e90d0-538a-4774-956d-5da1fb3501d9/0cc625bb-209f-46ea-9e90-a3b67dae5a42/scratch-2026-12-21-1e2aaa/src_extract/brick-sitcom-studio/characters/<ID>/refs/hero.png, expressions.png, actions.png, details.png
   (also C:/Users/justi/AppData/Local/Claude-Data/claude_pzs8sxrjxfjjc/scratch-workspaces/ae5e90d0-538a-4774-956d-5da1fb3501d9/0cc625bb-209f-46ea-9e90-a3b67dae5a42/scratch-2026-12-21-1e2aaa/src_extract/brick-sitcom-studio/assets/sheet_A.png, sheet_B.png lineups).

Rubric (write the scores per frame into swarm/<EPn>/qa.json: {seg, attempt, scores{...}, total, fixes}):
- likeness (0-3): each character matches its reference sheet — face print, hair shape/colour, outfit colours/prints, glasses, proportions.
- set & lighting (0-2): same room/props as the original segment; warm lantern light, dark wood, red booths like the HQ clips; no blown/black areas.
- framing (0-2): close/medium composition and shallow depth of field like the HQ clips; characters not cut off; faces readable.
- polish (0-2): no artefacts (floating parts, intersections, missing textures, noise, stretched decals, T-poses).
- story match (0-1): same action/beat as the original segment.
Total = sum (10). Be strict: grade as the user would, comparing to the Higgsfield clips.

Learn from mistakes: keep a running "LESSONS" list at the top of NOTES.md (what made a frame fail and the fix),
and apply each lesson to all later frames before rendering them.

## UPDATE (user, 2026-12-21) — read this
- The user LOVES the current style (C figures + B hair, dark-wood lantern room) and the EP4 stills. Keep it.
- BIGGEST PRIORITY: character likeness. Each character must look as close as possible to their reference sheet and the
  Higgsfield clips. Grade likeness strictly. Any visible off-model detail (hair shape/colour, face print, outfit print,
  glasses, proportions) caps the frame at 7.
- Keep the game-HUD indicator boxes (RANDOM ENCOUNTER, APPLICATION SUBMITTED, COMBO, TIME REMAINING, quest progress bars)
  in every scene where the original had one. Leave clean space in the frame for them; they are composited later by
  swarm/splice/overlay.py. Make the board previews show them: run overlay.hud(...) onto the compare image so the user sees
  the full look. Record exact text/colour/position/time in manifest.json.
- Engine changes now live (shared, don't edit): "cheer" is now a forward-up V that stays attached at the shoulders;
  new act "carry" (arms angled down/forward, for plate stacks); shoulder joint caps on all figures. Re-render any still
  that used cheer or hold-with-plates.

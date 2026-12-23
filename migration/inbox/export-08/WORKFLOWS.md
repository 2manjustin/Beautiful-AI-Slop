# Workflows: EXP-08

"Line N" is the line in the session transcript.

### EXP-08-W-001: Idea or photos to a quick moving storyboard
- source: conversation "Higgsfield clone for video generation", 2026-12-20
- topic: animatic
- stage: storyboard
- scope: reusable_creative
- authority: proposed
- behavior: not_applicable
- confidence: medium
- evidence: photo upload, planning and one 16:9 render were tested at lines 165 to 218; use as an animatic for the present show is a suggestion of this export
- related_files: EXP-08-F-002
- dependencies: Chrome or Edge
- limitations: 9:16 output and use with Blender stills were not tested

- Purpose: see pacing, framing and captions of an idea within minutes, before any Blender work.
- Inputs: a few sentences, or still pictures (for example approved Blender stills).
- Steps:
  1. Open `kinora-local/index.html` in Chrome or Edge.
  2. Choose 9:16. Add stills, or write the idea.
  3. Click Quick plan. It is free, needs no key and works by keywords.
  4. Correct the move, caption and length (2 to 8 s) of each shot, and the order.
  5. Render video, keep the tab visible, and download the file.
- Output: a silent MP4 or WebM at 720x1280.
- Limits: 30 fps, not the show's 24; no voices or sound; shots from photos are lost on reload; captions sit about 7% above the bottom edge, where app buttons cover them.
- Do not use it for a final. The script and its timing come from the user.

### EXP-08-W-002: Test a paid service without spending
- source: conversation "Higgsfield clone for video generation", 2026-12-20
- topic: mock testing
- stage: quality_review
- scope: shared_infrastructure
- authority: implemented_verified
- behavior: observed
- confidence: high
- evidence: test results at lines 363 and 456

1. Replace the page's request function with a fake one that returns the expected answer.
2. Use a placeholder key.
3. Check the good case, a failure halfway through, a refused key (401) and a busy service (429).
4. Confirm that finished work is kept when a later request fails.
5. Say plainly that the real service was not tested.

Here the fake service failed on the third image: two images were kept and the remaining shots became drawn scenes.

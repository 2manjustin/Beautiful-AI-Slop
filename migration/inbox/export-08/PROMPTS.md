# Prompts: EXP-08

"Line N" is the line in the session transcript.

### EXP-08-P-001: Storyboard planner
- source: conversation "Higgsfield clone for video generation", 2026-12-20
- topic: storyboard planning
- stage: storyboard
- scope: reusable_creative
- authority: implemented_unverified
- behavior: observed
- confidence: high
- evidence: copied from planPrompt in kinora-local/index.html
- related_files: EXP-08-F-002
- dependencies: EXP-08-K-003
- limitations: only fake replies were tested; quality of real storyboards is unknown

Use: idea in, checked list of shots out. Models: `openrouter/free` in the local version; the artifact version asked Claude with the same text, without the final `"prompt"` field. Exact template from the code:

````text
You are a film director turning an idea into a short video storyboard.
Idea: """${idea}"""
${n?`The user supplied exactly ${n} photos, in order${imgs.length&&useImgs?' (attached)':''}. Plan exactly ${n} shots, one per photo, in the same order. For photos, choose the camera move, caption and duration that best suit the idea and the photo; scene, palette and particles still need valid values.`:'Plan 3 to 6 shots that tell the idea as a tiny story with a beginning, build and payoff.'}
Camera moves (id: effect): ${MOVES.map(m=>`${m.id}: ${m.d}`).join('; ')}.
Scenes: ${SCENES.join(', ')}. Palettes: ${Object.keys(PAL).join(', ')}. Particles: ${PARTS.join(', ')}.
Vary the moves; use dramatic ones (crash, vertigo, whip, quake) sparingly for peaks.
Captions: punchy on-screen text, at most 7 words, or "" for none.
Reply with only JSON: {"shots":[{"caption":string,"scene":string,"palette":string,"particles":string,"move":string,"duration":integer 2-6,"prompt":"one vivid sentence describing what the shot shows"}]}
````

Values filled in: moves `dollyIn, dollyOut, crash, vertigo, orbit, panL, panR, tiltUp, tiltDown, whip, handheld, roll, float, quake`; scenes `sky, mountains, city, ocean, space, forest, desert, abstract`; palettes `golden, night, dawn, storm, frost, jungle, ember`; particles `none, snow, rain, embers, fireflies, stars, dust`.

Reusable parts: a closed list of allowed values, "beginning, build and payoff", strong moves only at peaks, and JSON only. For the present show, replace scenes and palettes with the kit's sets, and start from the user's script instead of an idea.

### EXP-08-P-002: AI film still
- source: conversation "Higgsfield clone for video generation", 2026-12-20
- topic: image generation
- stage: generation
- scope: project_specific:kinora
- authority: superseded
- behavior: observed
- confidence: high
- evidence: copied from aiImage and plan in kinora-local/index.html
- related_files: EXP-08-F-002
- limitations: costs credits; never run against the real service; nothing keeps characters the same between pictures
- superseded_by: EXP-02-K-005, free tools only

Model: `google/gemini-2.5-flash-image` through OpenRouter, with the aspect ratio also set in the request. Exact template:

````text
Create one cinematic film still with ${st.fmt} framing and no text or letters in the image. ${prompt}
````

For a storyboard the second part is the shot's sentence followed by `. The whole video is about: ` and the idea, which keeps the shots on one subject.

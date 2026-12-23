# Look and light

Tested in production unless marked. How our series looks exactly: `projects/corner-booth-to-yale/look/README.md`.

## Order of work
1. Change what a stranger sees first: room and light, then figures, then details. The user could not see small tweaks (approved, EXP-03-K-001). A new version must differ at thumbnail size.
2. Compare side by side with the original frame, not only with your last version.
3. After each round list what a stranger would notice first, and fix that (EXP-04-P-025).
4. Stop colour matching when averages are within about 5% (EXP-04-K-022).

## What makes a figure look right (EXP-04-K-020, most visible first)
1. Hair is **one** sculpted mass with broad, shallow waves. No separate ropes, no flat cap, no foam.
2. Hands are small rounded mitts that rest on or grip something.
3. Sleeves are straight square blocks with a soft elbow.
4. Heads turn as far as in the original, sometimes nearly to profile.
5. Faces are flat prints with thin brows and small highlights.
6. Head corners are rounded.

Technical notes
- Put base shape and locks of hair in one mesh, then remesh and smooth lightly (voxel 0.016; EXP-03-K-022).
- Clean painted hair and glasses out of a printed face before you add modelled ones (EXP-03-K-023).
- The two hair modules take head sizes in a different order: grey = width, depth, height; black = width, height, depth. Load them under two names (EXP-04-K-025).
- Make one lineup with true heights before you build single figures.

## Light
- **One approved light set-up, nothing strong added.** Extra lamps burnt the faces and caused the user's quality complaint (EXP-02-K-037).
- Nothing on skin, paper or table above about 245 of 255.
- To find a burnt spot, switch off one light at a time and read the pixels.
- Orange light turns peach skin brown. Keep the key light nearly neutral and let lamps and walls be warm (EXP-04-K-022).
- A key light close to the set burns whoever stands near it.
- Light the cast separately from the room with light linking, using a soft source.
- White hair must not catch the lights meant for dark hair.
- Cool rooms need a fill from the camera side, or faces go dark tan.
- Bright screens speckle at low samples. Dim them and use 48 samples.
- Morning: keep strong window shadows. Night: darker room, but faces stay readable.
- Colour settings of the approved look: view transform "Khronos PBR Neutral", exposure 0, gamma 1.

## Picture
- Lens about 42 to 50 mm, near eye height, soft background, something in the foreground.
- Turn the body 10 to 30 degrees and the head another way. Give the hands a job. Use real props.
- Important signs are never covered or cropped by accident.

## Beauty pass (EXP-02-W-009, used for Episodes 2 and 3)
1. One still per shot. 2. Before and after side by side. 3. The user looks. 4. Lock the settings in one file (`studio/render/look/look.json`). 5. Check a moving test for flicker. Change nothing per shot afterwards.

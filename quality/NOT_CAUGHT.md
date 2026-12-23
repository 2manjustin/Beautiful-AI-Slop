# What no program catches yet

Look at these yourself, or ask a reviewer. Go through the list for every shot.

## People
- [ ] Does each person look like their reference?
- [ ] Is the pose clear? (Mom "leaning over" stood upright. Hands "on hips" were not.)
- [ ] Do the eyes look at the right thing, not past it or into the camera?
- [ ] Does the face fit the words? (A grin while pleading, a smile while saying "No".)
- [ ] Is the acting big enough to see on a phone?
- [ ] Does someone stand frozen while others act?
- [ ] Is a moving face suddenly pale or washed out?
- [ ] Do hands or cuffs of anyone except Leo cut into something? The cuff size is known for Leo only.

## Things
- [ ] Does every prop rest, hang or lie in a hand? Nothing may float.
- [ ] Does a hand-over really happen?
- [ ] Do things go through each other: steam through a cup, a bag through a door post, a lid through a hand? `contacts.py` in blender-kit can do this, but someone must set it up for each shot.
- [ ] Does a prop look like something else? (Blue bands on a cup at the mouth looked like a frown.)
- [ ] Are signs, papers and screens spelled right and readable? The film check reads captions and panels only.

## Picture
- [ ] Is anyone stacked on another person's head, or hidden behind an arm?
- [ ] Is hair, a pigtail or the pennant tip cut at the edge?
- [ ] Does the camera chase someone so that they seem to stand still?
- [ ] Do panels cover a face, tape or the YALE sign? `film_check.py` finds faces only, and only with a face track.
- [ ] Does the colour of the light say what it should? (Blue light did not read as police.)

## Story and sound
- [ ] Is every beat of the script in the film?
- [ ] Does a caption or picture give the joke away before it is spoken?
- [ ] Does the joke have its pause?
- [ ] Do the lips feel right?
- [ ] Does a voice sound forced, robotic or pitched up?
- [ ] Is the swear word covered for a listener? The program can only measure a beep.
- [ ] Is it really the newest version of the picture, sound and captions?
- [ ] Is the phone copy complete? Play it to the end.

## Checks worth building next
1. The cuff size of every figure, read from the model, so `cuff_check.py` works for all.
2. A contact check that finds hands and props by itself.
3. A gaze check: does the line from the eyes meet the thing they should look at?
4. A film check that also compares the phone copy with the full film, frame by frame.

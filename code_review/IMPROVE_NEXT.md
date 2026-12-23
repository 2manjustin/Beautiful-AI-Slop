# The 10 changes that help the next episodes most

In this order. Numbers in brackets are from `FINDINGS.md`. Points 1 to 4 are repairs and should come before the next night of rendering.

1. **Close the holes in the final check** (2, 3, 6). Only a shot with a passed, matching check may enter a film. Reason: small work, and `h3a` in Episode 4 is in this state now.
2. **Make the farm survive errors** (4, 7). A worker that fails starts again, and a frozen render is stopped. Reason: one such crash already stopped a worker in Episode 3.
3. **Use the quality floor on every final** (1). Reason: it is your own minimum, and today no program checks it on new episodes. Test it on approved shots first, so that it does not refuse good ones.
4. **Move everything off the temporary folder on C** (5, 12). One settings file with all folders. Reason: one clean-up could stop the whole production.
5. **Make finals work for any episode number** (10). Reason: small work, and Episode 5 cannot start without it.
6. **Build scenes from the settings file** (11, 13). For each shot: place, people, pose, prop, camera and light by name, using the existing kits. Hand-written code only for special moments. Reason: this should save the most time of all, because each shot now has its own long script. It is also the largest job; try it on two simple talking shots first.
7. **Make a library of proven moves and cameras.** Collect what worked in Episodes 2 to 4: walk, slam, point, lean out, scoop, close-up push, whip turn. Each with a name, a small sample film and its limits. Reason: movement has more room to grow than the figures or the light, and tested moves can be used again.
8. **Look at the moving low-size film before finals.** Test each shot for bodies going into furniture, flicker and hidden faces. Reason: Episode 3 needed 7 repair parts for 5 shots after release. Each repair costs render time.
9. **Check voices and captions by program** (8, 9). Compare spoken and written words, and handle two people talking at once. Reason: this show has shouting and interruptions, exactly where captions break now.
10. **Clean up and add tests** (15-24). One version of each file, lines under about 150 characters, one command that runs all tests in a few minutes without rendering. Reason: less searching and fewer new errors in every later chat. Do it file by file when a file is changed anyway.

## About speed
Measured in Episode 3, waiting included: PC 13.2 s and MacBook 15.2 s per frame. Together that is about 7 s per frame when both work, or roughly 2 hours for a 1,000-frame episode. So a clean final render is not the slowest part. Repairs, crashed workers and hand-written scenes are the better place to save time. How long the hand work takes was not measured.

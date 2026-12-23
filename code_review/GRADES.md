# Grades

10 = nothing important left to do. 5 = works, but only with an expert watching. "Seen" = still pictures were looked at. "Code only" = the result was not seen or heard.

| Part | Grade | Based on | Why |
|---|---|---|---|
| Figures | 8 | Seen (stills) | Leo, Mom, Grandpa and the baby are clear, consistent and close to the benchmark. The notes list small overlaps that remain, such as hands against sleeves. |
| Sets | 8 | Seen (stills) | The warm restaurant fits the benchmark, and the night street is good. Clip 8 still has bodies going into benches and tables (`E4/places/NOTES.md`, round 3 limits). |
| Movement | 6 | Code only | Good building blocks exist, but the real shots are moved by long hand-written scripts. The cast and places notes say many Episode 4 moves were only tested as stills. |
| Camera | 7 | Seen (stills) and code | Framing for tall video is clear. Camera places are typed numbers per shot, so little carries over to a new scene. |
| Light and grade | 8 | Seen (stills) | Warm, rich and even from shot to shot in 7 finished frames. Skin limits are written down, but no program checks them on the finals. |
| Rendering | 6 | Code, logs and a simulation | It kept good frames and shared work between two computers. But one worker crashed for good in Episode 3, and one Episode 4 shot has no final check (findings 2, 3, 4). |
| Sound | 7 | Code only, not heard | Episodes 2 and 3 measured -14.1 and -13.9 LUFS, no clipping, no clicks. A wrongly spoken line is not caught (finding 9). |
| Captions | 6 | Code and a test | Safe zones are checked. Two people talking over each other makes captions vanish (finding 8). |
| Automatic checks | 5 | Tests | Many useful checks, but the most important one (your quality floor) is not used for new episodes, and some pass when they should not (findings 1, 2). |
| Ease of making a new episode | 3 | Tests | The settings file for sound and captions is good. Scenes are still written by hand, finals accept only Episodes 3 and 4, and the one-command studio does not start (findings 5, 6, 7). |
| Readability | 3 | Measured | In `scripts`, 1,563 of 9,166 lines are over 200 characters long, and 95 are over 500. Notes and error messages are good, the code itself is very hard to follow. |
| Safety against data loss | 6 | Code and a simulation | Files are written safely, scenes are frozen, old work is moved and not deleted. But key files and the job locks live in a temporary folder on drive C (finding 5). |

**Plain average: 6.1.** The pictures are ahead of the program that makes them. The look is worth keeping; the way of working around it needs repair.

## What is good and should stay
- Finished frames are kept, so a stopped render goes on where it was.
- Damaged or half-written frames are found and made again.
- A released scene is locked with a fingerprint, so a changed scene cannot slip into a final.
- Shots are moved to `old`, not deleted.
- The check of loudness, silent moments, safe zones and frame count is strict and clear.

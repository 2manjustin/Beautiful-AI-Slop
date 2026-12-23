Continue the brick-figure sitcom project (family's Yale application episodes) in C:\Users\justi\OneDrive\Desktop\AI slop for claude, using the brick-sitcom-studio skill. Start by reading HANDOFF_render_split.md in that folder and the memory directory C:\Users\justi\.claude\projects\C--Users-justi-OneDrive-Desktop-AI-slop-for-claude\memory.

Where things stand:
- Full motion render (1920x1080, 24 fps, resumable) was running Ep 2 on the GPU. Check whether it is still running; if it stopped, resume it. Ep 3 is assigned to a second Claude (Claude B), so leave it out of this queue unless told otherwise.
- Ep 4 and Ep 5 shots passed (8+), except two queued redos: Ep 4 shot 2 (Nai Nai walk-in; camera now holds the frame) and Ep 5 shot 5 ("...Oh no."; expressions now merged into the timing file). Render those redos.
- Grade every finished clip 1-10 on 6 frames across the shot, using the character reference sheets; redo anything under 8. Any off-model detail (hair, face, outfit, glasses, proportions) caps a frame at 7. Look guide: references/look-and-qa.md in the skill.
- Keep the HUD boxes (Random Encounter, Application Submitted, Combo, Time Remaining, boss bars) on every shot, and keep one continuous style across all footage.
- The 16 Higgsfield segments (Ep 1 segs 1-9, Ep 4 segs 34-39, Ep 5 seg 48, about 103 s) are being rebuilt in the render style. Send the user stills to approve BEFORE any full render of them; the user asked to approve samples before full renders.
- Known small issues are listed in the handoff (Grandpa's hair under warm light, sweat drops on Leo in Ep 5, Mom's arm/tray in Ep 3, etc.).
- Pending user decisions: whether Claude B runs on this PC or another; whether "That's my boy!" stays with Mom.

Tell the user what you found (render status, what's next) before starting anything long.
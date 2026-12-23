# Chat "Open-skydive repo clone" (20 to 21 December 2026)

This cloud chat made the **first version** of the brick sitcom skill. Its look, voices and episodes are history. Exports 02 to 04 replace them. The chat's `dual.py` is already kept: `migration/inbox/export-03/originals/brick-sitcom-studio/scripts/dual.py` (not compared line by line).

Reading: **truncated.** Read back to 20 December, about 22:16 UTC. The part before that was not read, but the chat's own summary lists all 10 user messages.

| Id | Fact | Authority | Status now |
|---|---|---|---|
| CHAT-SKYDIVE-01 | The user asked for videos "without the higgsfield please" and "Create a skill that you aren't reliant on higgsfield". | user_approved | Fits today's rule: free, local tools |
| CHAT-SKYDIVE-02 | The user wanted the storyline planned before making episodes. | user_approved | Still useful |
| CHAT-SKYDIVE-03 | First figures: "not up to the quality I want please make it better". Then: match the cast sheets the user made. | user_approved | Replaced by the later look decisions |
| CHAT-SKYDIVE-04 | Season "Main Quest": 6 episodes of about 39 to 47 s, 960x540, 12 frames per second, with stock voices. | superseded | History only |
| CHAT-SKYDIVE-05 | The user asked to combine two ways, to get two different outputs and "then choose it ultimately". Result: `dual.py` (A = Blender, B = prompts for Higgsfield) and a compare page. Tested only with stand-in clips. | implemented_unverified | B needs paid credits. Do not run it without the user's word |
| CHAT-SKYDIVE-06 | Open Skydive is a voice and screen assistant. It does not make videos. | implemented_verified | Not needed for production |

## Lessons that may still help (CHAT-SKYDIVE-07, implemented_verified in that old setup only)

- **Colours:** Blender as a Python package can list only "NONE" as a view transform and silently use Filmic. Set "Khronos PBR Neutral" in a try/except and check the result.
- **Vanishing mouths:** two mouth names can share one object. Hide by object, not by name.
- **Night scenes:** an average brightness near 10 of 255 was too dark. 24 to 38 worked there; day scenes were near 89.
- **Hair:** separate pieces looked like earmuffs. Join the hair into one mass.
- **Proportions:** shorter legs and bigger heads were closer to the toy look.
- **Captions:** move the hook text when an on-screen box uses the same corner.
- **Cloud machines are temporary.** Save results outside them.

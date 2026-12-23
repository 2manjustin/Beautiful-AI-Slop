# Review of export 02

2026-12-23, by the session that wrote EXP-01, at commit `115ccb1`. Result: **READY**, with the care points below.

**Checked**
- Validator: 0 errors, 37 warnings (22 references without a checksum, 15 files marked at risk). 158 files added, all in its own folder.
- Pattern scan for keys, personal e-mail and local network addresses: nothing found.
- All 38 referenced assets were found on the PC. Every recorded file checksum matches; folders have none.
- 41 quoted passages in entries marked `user_approved` were looked up in the conversation's transcript: 38 found, 3 not.
- Knowledge and decision entries were checked by title, authority and evidence, not read in full.

**Do not treat as confirmed approval without a second source**
- Quote not found in that transcript: K-031 (a heading in the handoff file), D-002 ("the best overall") and D-013 ("3 to 5x faster"). They may come from another conversation or a paraphrase.
- Evidence is only "built and used" or project notes: K-033, K-040, K-056, K-058, D-009, D-011, D-029, W-003, W-008, S-001, S-002, S-006.
- Evidence is only "status recorded as User-approved": A-001 to A-005, A-009 to A-013, A-016 to A-019, A-022. The voices (A-001 to A-003) are confirmed by EXP-01-A-001.

**At risk:** F-187, the Blender work folder `scratchpad/swarm/look4`, about 54 GB in a Windows temporary folder. Parts are backed up in `project_backup/`; how much was not compared.

## Later readings: REQUIRES REVIEW
This replaces the result READY above.

**Checked by the session that wrote EXP-04:** every import in the 55 packaged Python files.
- In no export: `acts_ep2`, `beauty`, `dress`, `farm3`, `kit_env`, `move_kit`, `post`, `props_day`, `props_desk`, `props_ep2`, `props_ep3`, `room2`, `studio_build`. `earshot` is a third-party tool.
- Missing here, but a module of that name is in export 04 (some also in 03): `brick_engine`, `figure_b`, `figure_sculpt`, `grade_a`, `hairshell`, `newhair`, `props_a`, `room`. Whether those are the same versions was not checked.
- `beauty`, `dress`, `farm3`, `move_kit`, `post`, `props_ep3` and `ep2` were found on drive D, so the gap can be closed.
- Effect: assembling finished frames may work from the package; rendering new shots does not.

**K-051, corrected by its author:** authority `implemented_verified`, behavior `desired`, no reason line. The rule is current.

**Reported by the EXP-03 session, not checked again here:** approval is overstated in A-018, A-019, A-022, K-040, K-056, K-058, W-008, P-036 and P-037, and unclear in K-031 and K-033. S-003 leaves out that an Episode 3 film was already sent to the user.

# Review of export 04

2026-12-23, by the session that wrote EXP-01, at commit `b69a435`. Result: **READY**.

**Checked**
- Validator: 0 errors, 3 warnings (three references without a checksum). Only its own folder changed.
- All entries marked `user_approved` were read against the user's 34 messages in `originals/user-source/`. The cited messages support them.
- All conflict and current-state entries were read. The other entries were checked by title and structure only.
- No reference points to an entry that does not exist.
- Every referenced PC file with a recorded path exists, and every recorded file checksum matches.

**Approval covers less than the entry says**
- K-001: the user asked for likeness; "caps a frame at 7" is Claude's rule.
- K-007: the user called the motion choppy; 24 fps is Claude's answer to that.
- W-004: the user asked for grading, redo under 8 and a double-check; the detailed steps are Claude's.

**Missing by its own account:** the prompts behind the Higgsfield clips (F-233), clean voice recordings and a Bao-Bot voice (F-234), some character views (F-235).

**Not checked:** the exported code was not run, and pictures and clips were not judged again.

## Corrections found by the EXP-03 session's reader
The package stays at `b69a435`; apply these during consolidation.
- K-040: the three "not kept" differences are 1.03 (OptiX, 8 samples), 1.04 (1440 wide) and 1.14 (1280 wide). The first two were confirmed in the transcript.
- K-007: 24 fps is Claude's choice. The user only called the motion choppy.
- D-013: the scores for design C came from its own builder, so they are not independent.
- F-220 lies in the Windows temporary folder. An identical copy is in F-221.

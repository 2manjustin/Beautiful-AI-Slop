# Chat "Claude remote-control" (on the user's Mac, 22 December 2026, 01:52 to 02:00 UTC)

Reading: **complete.** It was the hand-over for a render test on the Mac (M4 Pro). **The test did not run in this chat**, because the test folder was not on the Mac yet. Export 02 later reports results: Mac and PC frames differ by 0.15 of 255, about 2.5 s per frame on the Mac.

| Id | Fact | Authority |
|---|---|---|
| CHAT-MAC-01 | The Mac needs exactly the same Blender version as the PC (5.3.1, Apple chip build). It was installed. | implemented_verified (seen in chat) |
| CHAT-MAC-02 | Test steps: put `mac_render_test` on the desktop, run `run_mac_test.sh` (13 frames), copy `results_mac` back, compare with the PC frames. | proposed |
| CHAT-MAC-03 | Rule for sharing work: if the frames match, give each computer **whole shots**. If not, use the Mac only for previews. | proposed |
| CHAT-MAC-04 | Keep the Mac plugged in and awake while it renders. | proposed |
| CHAT-MAC-05 | PC times then: 1.6 s per frame (new method, 16 samples), 2.9 s (old method, 24 samples), plus about 14 s once per shot for the background. Old settings, not today's final quality. | superseded |

`mac_render_test` is on the PC in `D:/AI slop for claude`. It is not in this repo.

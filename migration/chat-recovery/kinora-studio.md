# Chat "Higgsfield clone for video generation": Kinora studio (20 December 2026)

A small web page that turns pictures and ideas into simple moving videos in the browser.
**Not used by the current production** and not a replacement for the Blender work.

Reading: **complete**, 23:00 to 23:32 UTC.

| Id | Fact | Authority | Status now |
|---|---|---|---|
| CHAT-KINORA-01 | The user asked: "Build a clone of Higgsfield . Turn my images and ideas into videos". | user_approved | Side project |
| CHAT-KINORA-02 | The user asked to join it with an online AI service using their own key ("combine kinora with this now please"), then: "delete that api key". | user_approved | The key was not saved in the page |
| CHAT-KINORA-03 | Making AI pictures through that service costs money. | verified | Against today's free-only rule. Leave it off |
| CHAT-KINORA-04 | The AI parts were tested only with fake replies, never with the real service. | experimental | Do not call them working |

> **Security, for the user:** a secret key was pasted into this chat three times. Deleting it from the page does not cancel it. If not done yet, **cancel the key at the service that issued it.** It is not copied anywhere here.

## What was built

- Version 1: one web page, also a private page on claude.ai called "Kinora studio".
- Version 2: a page on the PC that adds the AI parts.
- 14 camera moves over a still picture, colour looks, film grain, captions, and wide, vertical or square shape. It saves an MP4. An 11-second test video worked.

## Lessons (CHAT-KINORA-05, verified in that chat only)

- It moves flat or drawn pictures. It does not make new realistic video.
- The browser records in real time. The tab must stay visible, or the video breaks.
- Pages on claude.ai cannot call outside services. That is why version 2 runs on the PC.
- Possible use: a quick moving storyboard from still pictures. This is only a suggestion.

## Only on the PC

The chat's scratch folder, `scratch-2026-12-20-b4b7f1\`: `kinora\index.html` and `kinora-local\index.html`. Not saved in this repo because production does not use them. Version 1 also lives on the private claude.ai page.

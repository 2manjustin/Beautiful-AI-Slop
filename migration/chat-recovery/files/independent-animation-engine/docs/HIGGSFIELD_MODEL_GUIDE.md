# Higgsfield model-selection guide (optional, paid path)

**The engine does not need Higgsfield.** This guide is for the owner when they *choose* to spend credits, for example on a hero shot.

- Every model below consumes paid credits.
- Some modes need specific plans. For example, Seedance 2.0 `std` mode needs a Plus plan or higher.
- Nothing here is a free or permanent solution.
- The connector in this session is **read-only**. It cannot generate.

Parameters below were taken from the live `models_list` catalogue on 2026-12-20 (pages 1–2 of at least 3). Treat them as a snapshot and re-check with `models_get` before use.

## The rule that prevents drift

Give every video model inputs **rendered by this engine**, never earlier AI outputs:

- `reference-sheets/<ID>/*_turnaround.png` and `*_expressions.png` as `image_references`;
- an engine frame as `start_image` / `end_image`.

The 3-D render is canon. The AI pass is a "restyle or embellish" layer on top. When a generated result drifts from the model, the result is discarded. The canon never changes to match it.

## Which model for which job

| Need | Model | Why | Key limits |
|---|---|---|---|
| Animate an approved engine keyframe, keeping identity | **seedance_2_5** (`omni_reference`, `start_image` = engine frame, refs = engine sheets) | Most of the owner's clips used it. It has up to 30 image refs plus video and audio refs. | 4–30 s. 480p draft up to 1080p/4k. |
| Same, cheaper or faster | seedance_2_5_flash / seedance_2_6_flash | Same modes | Flash 2.5: 480p/720p. Flash 2.6: 720p/1080p. |
| **Keep our exact motion and blocking, restyle the look** | **seedance_2_5 `video_edit`** with the engine preview mp4, or **hf_mult_motion_control (Genjutsu)**: our render as the motion reference plus up to 49 images | The engine's deterministic performance drives the AI. Timing and staging stay ours. | Billed by input duration |
| Extend a shot forward or backward | seedance_2_5 / 2_6_flash `video_extension` | Continuation | `extension_mode` is required |
| Exact first and last frame (match cuts) | kling_4_5_preview (start/end) or flux_3_video (start/end plus intermediate frames) | Frame-locked endpoints | Kling: refs cannot be combined with start/end. 3–45 s. |
| Lip-sync on an existing shot | sync_so lipsync | Uses our own recorded voice-over | — |
| Multi-shot cinematic sequences | cinematic_studio_video_v2 / cinematic_studio_3_0 / Cinema Studio 4.0 | Camera, genre and lighting controls | Studio 3.0: 4–15 s |
| Upscale a final engine render | topaz_video, bytedance_video_upscale | Raises resolution without regenerating content | Leaves identity untouched |

## Prompt pattern (when generating)

```
[engine frame as start_image] + refs: CHAR_0X_turnaround.png, CHAR_0X_expressions.png, restaurant still
"Keep every character exactly as in the reference images: blocky rigid toy-like figures, decal faces,
 same outfit colours. No extra people. No logos or text. Camera: <from scene JSON shot spec>."
```

Then QC the result like any other clip:

- **Reject** any frame with an extra character, a changed outfit colour, a logo or garbled text. These are the failure modes catalogued in `references/motion-analysis/REPORT.md`.
- **Never** add an accepted AI clip to `references/` as an identity source.

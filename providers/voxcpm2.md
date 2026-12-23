# VoxCPM2

**Status: experimental, the proposed fallback for directed acting.** Free, local, Apache-2.0, 4.96 GB. No take of it is approved. (EXP-01-K-016)

- Why it is interesting: it follows directions such as "(tired, flat, deadpan)". Qwen3-TTS cloning cannot.
- Needs about 8 GB of graphics memory, too much for the PC's card. It ran on the user's MacBook (24 GB).
- Reported setup, not checked here: `voxcpm 2.0.3`, torch 2.8.0, torchaudio 2.8.0, torchcodec 0.7.0. No seed setting: call `torch.manual_seed` first. 3 to 13 s of work per second of speech while also rendering.
- Samples: `samples/voice_test2_macbook/` in the PC's project folder, not reviewed.
- No tool for it in `studio/voice/`.

Use it only with a sample for the user first, for lines where the locked voice stays too cheerful.

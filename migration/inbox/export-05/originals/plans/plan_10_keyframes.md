# Keyframe stage plan (Corner Booth short)

## Findings so far (read-only)
- Project: scripts/common.py (ROOT, REFERENCE, CLIPS, FFMPEG), scripts/gpu_lock.py (file lock `gpu.lock`, ctx `gpu_lock(owner)`), scripts/generate_clips.py (`resolve_init`: `kf_<name>` -> assets/keyframes/kf_<name>.png; clip id -> ffmpeg `-sseof -0.15` last frame).
- config/ has episodes.json + part1-4.json; keyframes.json and STORY_READY not present yet. assets/keyframes/ is empty.
- Reference look: blocky low-poly toy-like character (square head, black sculpted hair, blue jacket w/ gold cuff trim, white shirt), red lanterns, red vinyl booths, dark wood pillar, navy pennant that reads "YALE" (readable text -> the edit model will tend to preserve it; guard must say the banner is plain with no lettering, and OCR check flags Latin words).
- GPU: RTX 3070 8 GB, ~0.7 GB used by desktop. D:\CornerBoothAI is empty (263 GB free). HF cache on C has only faster-whisper.

## Model choice
Primary: **Qwen/Qwen-Image-Edit-2511** (Apache-2.0), diffusers `QwenImageEditPlusPipeline`.
- Transformer: GGUF Q4_K_M (~12-13 GB) from `unsloth/Qwen-Image-Edit-2511-GGUF` (city96-tooling GGUF; QuantStack has no 2511 repo) loaded with `QwenImageTransformer2DModel.from_single_file(..., quantization_config=GGUFQuantizationConfig(compute_dtype=torch.bfloat16), config="Qwen/Qwen-Image-Edit-2511", subfolder="transformer")`.
  Fallback if 2511 GGUF misbehaves: `Qwen/Qwen-Image-Edit-2509` + `QuantStack/Qwen-Image-Edit-2509-GGUF`.
- Lightning: `lightx2v/Qwen-Image-Edit-2511-Lightning` 4-step bf16 LoRA (8-step variant if 4-step loses identity), `load_lora_weights` on top of the GGUF transformer, true_cfg_scale=1.0, scheduler per Lightning card (FlowMatch, shift=3).
- Text encoder Qwen2.5-VL-7B: bnb 4-bit NF4 (~5.5 GB) so RAM stays < 32 GB.
- Memory: transformer > 8 GB even at Q4 -> `enable_group_offload` (block_level, num_blocks_per_group=1-2, use_stream=True) or `enable_model_cpu_offload` for TE/VAE; VAE tiling. Measure; if too slow, try Q3_K_M.
- Alternative (only if diffusers path fails/too slow): nunchaku-tech official SVDQuant INT4 Qwen-Image-Edit-2509 Lightning (Windows wheel from nunchaku-tech GitHub).
- Not choosing FLUX.1 Kontext dev (non-commercial license).
- Generation res: 1024x576 (multiple of 16), Lanczos up to 1280x720; also measure native 1280x720.

## Install (own venv, no ComfyUI changes)
- `py312 -m venv D:\CornerBoothAI\venv-img`; pip: torch/torchvision cu128 (PyTorch index), diffusers (latest PyPI; git main only if QwenImageEditPlus 2511 support requires), transformers, accelerate, peft, gguf, bitsandbytes, safetensors, sentencepiece, pillow, open_clip-free scoring via transformers (DINOv2 `facebook/dinov2-base` + CLIP `openai/clip-vit-large-patch14`), `rapidocr_onnxruntime` for text check.
- `HF_HOME=D:\CornerBoothAI\hf-cache` set inside the script (env default) so downloads land on D.

## scripts/make_keyframes.py (new file only)
- Args: `--config config/keyframes.json`, `--only name...`, `--force`, `--candidates N` (default 1), `--out` dir override (for tests), `--steps`, `--res 1024x576|1280x720`, `--seed`, `--test-json` (ad-hoc list for test runs).
- Source resolution: ref_face|ref_frame|ref_wide -> assets/reference; `kf_<x>` -> assets/keyframes (generate dependencies first: topological order within run); clip id -> ffmpeg last frame of assets/clips/<id>.mp4 cached in assets/clips/keyframes/<id>_last.png (same as generate_clips).
- Prompt = GUARD + instruction. GUARD: "Keep the exact same character: same blocky low-poly 3D animated toy-like style, same square head and face shape, same black sculpted hairstyle, same blue jacket with gold cuff trim over a white shirt, same skin tone; same Chinese restaurant with red paper lanterns, red vinyl booths, dark wood pillars, warm red lantern lighting. Any wall banner is plain navy with no lettering. No text, no letters, no watermark, no logo." Negative (only if cfg>1) text/watermark/deformed hands.
- Per image: `with gpu_lock("keyframes")` around each candidate batch for one keyframe; pipeline loaded lazily, kept while running; if another owner is waiting (lock file reappears / we observe contention between keyframes) -> del pipe, gc, torch.cuda.empty_cache before releasing. Simple approach: release lock between keyframes; check for waiters by a short "yield" window (release, sleep 15 s, if lock taken by other -> offload pipe to CPU/free VRAM before waiting).
- Candidates: seeds base+i, save `{name}__cand{i}.png`; score = 0.6*DINOv2 cos(sim to character crops from ref_frame/ref_face/ref_wide, max over refs, computed on best-matching region via whole-image + center crops) + 0.4*CLIP image cos to source image - text penalty (rapidocr: Latin words >=3 chars with conf >0.6 -> -0.2 each). Winner copied to `{name}.png`; scores written to assets/keyframes/_scores.json.
- Output 1280x720 PNG (Lanczos).

## Refinements after exploring (execution already started before plan mode re-engaged)
- Done: D:\CornerBoothAI\venv-img created; torch cu128 pip install was running in background (task b3mip29c5) when plan mode re-engaged. Test source frames extracted to scratchpad\kf_test\src_p1_c2a_last.png / src_p1_c2b_last.png (clips are 832x480).
- Verified HF files: unsloth/Qwen-Image-Edit-2511-GGUF Q4_K_M = 12.2 GB (Q3_K_M 9.5 GB, Q2_K 7.4 GB); lightx2v/Qwen-Image-Edit-2511-Lightning has 4-step and 8-step bf16 LoRAs (810 MB each); Qwen/Qwen-Image-Edit-2511 text_encoder bf16 = 15.8 GB, VAE 242 MB. Download with allow_patterns (skip the 38 GB bf16 transformer) into HF_HOME=D:\CornerBoothAI\hf-cache.
- Memory strategy (RAM 32 GB is the binding constraint, not only VRAM): two-phase "waves".
  1. Encode phase: load Qwen2.5-VL text encoder in bnb NF4 on GPU (~5.5 GB) under gpu_lock, call `pipe.encode_prompt(prompt, image=[cond_img])` for every keyframe whose source exists (Qwen-Edit embeds depend on the source image), keep prompt_embeds + mask on CPU, then delete TE + empty_cache.
  2. Generate phase: GGUF Q4_K_M transformer with diffusers `apply_group_offloading` (block_level, 1 block/group, use_stream, low_cpu_mem_usage) so weights live in CPU RAM and stream to GPU; VAE on GPU with tiling. Pass prompt_embeds; text_encoder=None.
  `kf_<x>` sources produced in the same run get the next wave (topological).
- VRAM at rest between keyframes is only VAE + cache -> `torch.cuda.empty_cache()` before releasing; release gpu_lock after each keyframe (all its candidates) and sleep ~11 s (> other agents' 10 s poll) before re-acquiring so video/voice jobs can interleave.
- Scoring (CPU, no GPU contention): identity = max DINOv2-base cosine between multi-scale sliding windows of the candidate and hand-boxed character crops from ref_frame/ref_wide/ref_face/p1_c2b last frame; style = CLIP-L global cosine to reference frames; adherence = CLIP text-image cosine to the instruction; text penalty from rapidocr_onnxruntime (Latin word >=2 letters, conf>0.5 -> -0.15 each; CJK decor -> small penalty). Score = 0.45 id + 0.2 style + 0.35 adherence - penalty; written to assets/keyframes/_scores.json.
- Note for report: source frames contain a readable "YALE" pennant; guard asks for a plain navy banner with no lettering and OCR penalizes it, per "no readable text" rule. Flag to the user that this removes the word from keyframes (Yale stays in VO/captions/HUD per README).
- Must read diffusers' QwenImageEditPlusPipeline source after install to mirror its condition-image preprocessing (CONDITION_IMAGE_SIZE 384^2 for VL, VAE_IMAGE_SIZE 1024^2) when pre-encoding prompts.

## Tests (step 3)
Out: C:\Users\justi\AppData\Local\Temp\claude\s\164568186216\scratchpad\kf_test\ ; (a) ref_wide tray, (b) ref_face counter, (c) p1_c2b last frame notebooks/noodles. View each; iterate steps 4 vs 8, res, guard wording, LoRA on/off; record s/image.

## Full run (step 4)
Poll config/STORY_READY every 60 s up to 30 min; run `--candidates 2`; view each winner; regenerate (--force --only, new seed / tweaked guard via CLI) any with identity/style break, readable text, garbled foreground hands.

## Report
Model + license + settings, s/image, test verdict, list of keyframes, failures.

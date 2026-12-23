"""Download Wan 2.2 I2V model files into ComfyUI/models with hf_xet (parallel chunks)."""
import os
import shutil
import sys
import time
from pathlib import Path

os.environ.setdefault("HF_XET_HIGH_PERFORMANCE", "1")
from huggingface_hub import hf_hub_download  # noqa: E402

M = Path(r"D:\CornerBoothAI\ComfyUI\models")
STAGE = Path(r"D:\CornerBoothAI\hf_stage")
FILES = [
    ("Comfy-Org/Wan_2.2_ComfyUI_Repackaged", "split_files/vae/wan_2.1_vae.safetensors", "vae"),
    ("Kijai/WanVideo_comfy", "LoRAs/Wan22_Lightx2v/Wan_2_2_I2V_A14B_HIGH_lightx2v_4step_lora_260412_rank_64_fp16.safetensors", "loras"),
    ("Kijai/WanVideo_comfy", "LoRAs/Wan22_Lightx2v/Wan_2_2_I2V_A14B_LOW_lightx2v_4step_lora_260412_rank_64_fp16.safetensors", "loras"),
    ("Kijai/WanVideo_comfy", "Lightx2v/lightx2v_I2V_14B_480p_cfg_step_distill_rank128_bf16.safetensors", "loras"),
    ("Comfy-Org/Wan_2.2_ComfyUI_Repackaged", "split_files/text_encoders/umt5_xxl_fp8_e4m3fn_scaled.safetensors", "text_encoders"),
    ("QuantStack/Wan2.2-I2V-A14B-GGUF", "HighNoise/Wan2.2-I2V-A14B-HighNoise-Q5_K_M.gguf", "diffusion_models"),
    ("QuantStack/Wan2.2-I2V-A14B-GGUF", "LowNoise/Wan2.2-I2V-A14B-LowNoise-Q5_K_M.gguf", "diffusion_models"),
]
only = sys.argv[1:]
for repo, path, sub in FILES:
    name = Path(path).name
    if only and not any(o in name for o in only):
        continue
    dst = M / sub / name
    if dst.exists():
        print("have", dst, flush=True)
        continue
    t = time.time()
    p = hf_hub_download(repo, path, local_dir=STAGE / repo.replace("/", "__"))
    dst.parent.mkdir(parents=True, exist_ok=True)
    shutil.move(p, dst)
    sz = dst.stat().st_size
    print(f"done {dst} {sz/1e9:.2f} GB in {time.time()-t:.0f}s ({sz/1e6/(time.time()-t+1e-9):.1f} MB/s)", flush=True)
print("ALL DONE", flush=True)

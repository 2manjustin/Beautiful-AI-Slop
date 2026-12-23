import os
from huggingface_hub import snapshot_download, hf_hub_download

M = r"D:\CornerBoothAI\models"
os.makedirs(M, exist_ok=True)
# small stuff first
p = snapshot_download("Qwen/Qwen-Image-Edit-2511", local_dir=os.path.join(M, "Qwen-Image-Edit-2511"),
                      allow_patterns=["*.json", "*.txt", "*.jinja", "vae/*", "README.md"])
print("configs+vae ok", flush=True)
for f in ["Qwen-Image-Edit-2511-Lightning-4steps-V1.0-bf16.safetensors",
          "Qwen-Image-Edit-2511-Lightning-8steps-V1.0-bf16.safetensors"]:
    hf_hub_download("lightx2v/Qwen-Image-Edit-2511-Lightning", f, local_dir=os.path.join(M, "lightning"))
    print("lora ok", f, flush=True)
hf_hub_download("unsloth/Qwen-Image-Edit-2511-GGUF", "qwen-image-edit-2511-Q4_K_M.gguf",
                local_dir=os.path.join(M, "gguf"))
print("gguf ok", flush=True)
snapshot_download("Qwen/Qwen-Image-Edit-2511", local_dir=os.path.join(M, "Qwen-Image-Edit-2511"),
                  allow_patterns=["text_encoder/*", "tokenizer/*", "processor/*"])
print("text encoder ok", flush=True)
for r in ["facebook/dinov2-base", "openai/clip-vit-large-patch14"]:
    snapshot_download(r, local_dir=os.path.join(M, r.split("/")[1]),
                      allow_patterns=["*.json", "*.txt", "*.safetensors"])
    print("ok", r, flush=True)
print("ALL DONE")

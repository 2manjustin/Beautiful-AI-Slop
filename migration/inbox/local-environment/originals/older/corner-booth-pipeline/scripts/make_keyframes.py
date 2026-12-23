"""Generate new start keyframes (for image-to-video) by instruction-editing reference frames.

Model: Qwen-Image-Edit-2511 (Apache-2.0) via diffusers QwenImageEditPlusPipeline
  * transformer: GGUF Q4_K_M (unsloth/Qwen-Image-Edit-2511-GGUF), streamed CPU->GPU with
    diffusers group offloading (fits the 8 GB RTX 3070)
  * Lightning distill LoRA (lightx2v/Qwen-Image-Edit-2511-Lightning), 4 or 8 steps, CFG 1
  * text encoder Qwen2.5-VL-7B in bitsandbytes NF4, run in a separate pass ("encode"
    then "generate") so system RAM never holds both big models at once.

Must run in the image venv:
  D:\\CornerBoothAI\\venv-img\\Scripts\\python.exe scripts/make_keyframes.py [--only kf_a kf_b]
      [--force] [--candidates 2] [--steps 4] [--res 1024x576]

config/keyframes.json: {"keyframes":[{"name","source","instruction","used_by"}]}
  source = ref_face|ref_frame|ref_wide | kf_<other> | <clip id> (last frame of assets/clips/<id>.mp4)
Output: assets/keyframes/{name}.png (1280x720); with --candidates N also {name}__cand{i}.png,
the best (consistency score) is copied to {name}.png; scores in assets/keyframes/_scores.json.
"""
from __future__ import annotations

import argparse
import gc
import json
import math
import os
import re
import shutil
import subprocess
import sys
import time
from pathlib import Path

os.environ.setdefault("HF_HOME", r"D:\CornerBoothAI\hf-cache")
os.environ.setdefault("PYTORCH_CUDA_ALLOC_CONF", "expandable_segments:True")

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from common import CLIPS, CONFIG, FFMPEG, REFERENCE, ROOT  # noqa: E402
from gpu_lock import LOCK, gpu_lock  # noqa: E402

KF_DIR = ROOT / "assets" / "keyframes"
MODELS = Path(os.environ.get("KF_MODELS", r"D:\CornerBoothAI\models"))
BASE = MODELS / "Qwen-Image-Edit-2511"
GGUF = MODELS / "gguf" / os.environ.get("KF_GGUF", "qwen-image-edit-2511-Q4_K_M.gguf")
LORA_DIR = MODELS / "lightning"
OUT_W, OUT_H = 1280, 720
OWNER = "keyframes"

GUARD_CHAR = (
    "Keep the exact same young man from the input image: same blocky low-poly 3D animated "
    "character with a square head, same face shape and simple painted facial features, same "
    "black sculpted hairstyle, same blue jacket with gold trim over a white shirt, same skin "
    "tone and proportions. ")
GUARD_STYLE = (
    "Keep the same stylized low-poly 3D animated film style and materials, the same Chinese "
    "restaurant with red paper lanterns, red vinyl booths and dark wood, the same warm red "
    "lantern lighting. No new text, no captions, no subtitles, no watermark, no logo. ")
NO_CHAR = re.compile(r"not in this frame|no people|no main character|is not in", re.I)

NEGATIVE = ("text, captions, subtitles, watermark, logo, photorealistic, realistic human, "
            "deformed hands, extra fingers, blurry, low quality")

# Hand-boxed character crops (x0, y0, x1, y1) in 1280x720 coordinates, for identity scoring.
CHAR_CROPS = {
    "ref_frame.png": [(340, 140, 720, 560), (350, 140, 620, 420)],
    "ref_wide.png": [(270, 150, 660, 600), (280, 150, 570, 430)],
    "ref_face.png": [(180, 160, 520, 560)],
}
CLIP_CROPS = {"p1_c2b": [(130, 105, 650, 720)], "p1_c2a": [(130, 105, 650, 720)]}  # scaled to 1280x720


def log(*a):
    print(time.strftime("[%H:%M:%S]"), *a, flush=True)


# ------------------------------------------------------------------ sources
def last_frame(video: Path, out_png: Path) -> Path:
    out_png.parent.mkdir(parents=True, exist_ok=True)
    if not out_png.exists() or out_png.stat().st_mtime < video.stat().st_mtime:
        subprocess.run([FFMPEG, "-v", "error", "-y", "-sseof", "-0.15", "-i", str(video),
                        "-frames:v", "1", "-update", "1", str(out_png)], check=True)
    return out_png


def resolve_source(src: str, out_dir: Path) -> Path | None:
    if src.startswith("ref_"):
        p = REFERENCE / f"{src}.png"
        return p if p.exists() else None
    if src.startswith("kf_"):
        for d in (out_dir, KF_DIR):
            p = d / f"{src}.png"
            if p.exists():
                return p
        return None
    vid = CLIPS / f"{src}.mp4"
    if vid.exists():
        return last_frame(vid, CLIPS / "keyframes" / f"{src}_last.png")
    p = ROOT / src
    return p if p.exists() else None


def part_of(kf: dict) -> int:
    parts = [int(m.group(1)) for u in kf.get("used_by", []) if (m := re.match(r"p(\d+)_", u))]
    return min(parts) if parts else 99


def has_character(kf: dict) -> bool:
    return not NO_CHAR.search(kf["instruction"])


def build_prompt(kf: dict) -> str:
    guard = (GUARD_CHAR if has_character(kf) else "") + GUARD_STYLE
    return guard + "Edit: " + kf["instruction"].strip()


# ------------------------------------------------------------------ model
class Editor:
    def __init__(self, steps: int, lora: bool = True):
        import torch
        self.torch = torch
        self.steps = steps
        self.lora = lora
        self.pipe = None  # generation pipeline (no text encoder)

    # ---- pass 1: text/image conditioning with the VL encoder in NF4 on the GPU
    def encode(self, items: list[tuple[str, Image, str]]) -> dict:
        import torch
        from diffusers import QwenImageEditPlusPipeline
        from diffusers.pipelines.qwenimage import pipeline_qwenimage_edit_plus as m
        from transformers import BitsAndBytesConfig, Qwen2_5_VLForConditionalGeneration
        t0 = time.time()
        te = Qwen2_5_VLForConditionalGeneration.from_pretrained(
            BASE, subfolder="text_encoder", torch_dtype=torch.bfloat16,
            quantization_config=BitsAndBytesConfig(load_in_4bit=True, bnb_4bit_quant_type="nf4",
                                                   bnb_4bit_compute_dtype=torch.bfloat16),
            device_map={"": 0})
        enc = QwenImageEditPlusPipeline.from_pretrained(BASE, transformer=None, vae=None,
                                                        text_encoder=te, torch_dtype=torch.bfloat16)
        out = {}
        with torch.inference_mode():
            for key, img, prompt in items:
                w, h = img.size
                cw, ch = m.calculate_dimensions(m.CONDITION_IMAGE_SIZE, w / h)[:2]
                cond = enc.image_processor.resize(img, ch, cw)
                pe, pm = enc.encode_prompt(prompt=[prompt], image=[cond], device=torch.device("cuda"),
                                           num_images_per_prompt=1)
                out[key] = (pe.to("cpu"), None if pm is None else pm.to("cpu"))
        del enc, te
        gc.collect()
        torch.cuda.empty_cache()
        log(f"encoded {len(items)} prompt(s) in {time.time() - t0:.0f}s")
        return out

    # ---- pass 2: GGUF transformer streamed to GPU
    def load(self):
        if self.pipe is not None:
            return
        import torch
        from diffusers import (FlowMatchEulerDiscreteScheduler, GGUFQuantizationConfig,
                               QwenImageEditPlusPipeline, QwenImageTransformer2DModel)
        t0 = time.time()
        tr = QwenImageTransformer2DModel.from_single_file(
            str(GGUF), quantization_config=GGUFQuantizationConfig(compute_dtype=torch.bfloat16),
            torch_dtype=torch.bfloat16, config=str(BASE), subfolder="transformer")
        sched = None
        if self.lora:
            sched = FlowMatchEulerDiscreteScheduler.from_config({
                "base_image_seq_len": 256, "base_shift": math.log(3), "invert_sigmas": False,
                "max_image_seq_len": 8192, "max_shift": math.log(3), "num_train_timesteps": 1000,
                "shift": 1.0, "shift_terminal": None, "stochastic_sampling": False,
                "time_shift_type": "exponential", "use_beta_sigmas": False,
                "use_dynamic_shifting": True, "use_exponential_sigmas": False,
                "use_karras_sigmas": False})
        kw = {"scheduler": sched} if sched else {}
        pipe = QwenImageEditPlusPipeline.from_pretrained(BASE, transformer=tr, text_encoder=None,
                                                         torch_dtype=torch.bfloat16, **kw)
        if self.lora:
            name = f"Qwen-Image-Edit-2511-Lightning-{self.steps}steps-V1.0-bf16.safetensors"
            pipe.load_lora_weights(str(LORA_DIR), weight_name=name, adapter_name="lightning")
        pipe.transformer.enable_group_offload(
            onload_device=torch.device("cuda"), offload_device=torch.device("cpu"),
            offload_type="block_level", num_blocks_per_group=1, use_stream=True,
            low_cpu_mem_usage=True)
        pipe.vae.to("cuda")
        pipe.vae.enable_tiling()
        pipe.set_progress_bar_config(disable=True)
        self.pipe = pipe
        log(f"generator loaded in {time.time() - t0:.0f}s")

    def generate(self, img, emb, seed: int, gen_w: int, gen_h: int, cfg: float):
        import torch
        self.load()
        pe, pm = emb
        kw = {}
        if cfg > 1.0:
            raise SystemExit("true CFG needs negative embeddings; use --cfg 1 with Lightning")
        with torch.inference_mode():
            res = self.pipe(image=[img], prompt_embeds=pe.to("cuda"),
                            prompt_embeds_mask=None if pm is None else pm.to("cuda"),
                            true_cfg_scale=1.0, num_inference_steps=self.steps,
                            height=gen_h, width=gen_w, num_images_per_prompt=1,
                            generator=torch.Generator("cpu").manual_seed(seed), **kw)
        return res.images[0]

    def free_vram(self):
        gc.collect()
        self.torch.cuda.empty_cache()


# ------------------------------------------------------------------ scoring
class Scorer:
    """identity (DINOv2 windows vs character crops) + style (CLIP image) + prompt adherence
    (CLIP text) - readable-text penalty (RapidOCR; text on the navy banner is allowed)."""

    def __init__(self):
        import torch
        from transformers import AutoImageProcessor, AutoModel, CLIPModel, CLIPProcessor
        self.torch = torch
        self.dproc = AutoImageProcessor.from_pretrained(MODELS / "dinov2-base")
        self.dino = AutoModel.from_pretrained(MODELS / "dinov2-base").eval()
        self.cproc = CLIPProcessor.from_pretrained(MODELS / "clip-vit-large-patch14")
        self.clip = CLIPModel.from_pretrained(MODELS / "clip-vit-large-patch14").eval()
        try:
            from rapidocr_onnxruntime import RapidOCR
            self.ocr = RapidOCR()
        except Exception as e:  # noqa: BLE001
            log(f"! OCR unavailable ({e}); text check disabled")
            self.ocr = None
        from PIL import Image
        crops, frames = [], []
        for fname, boxes in CHAR_CROPS.items():
            im = Image.open(REFERENCE / fname).convert("RGB").resize((OUT_W, OUT_H))
            frames.append(im)
            crops += [im.crop(b) for b in boxes]
        for cid, boxes in CLIP_CROPS.items():
            vid = CLIPS / f"{cid}.mp4"
            if vid.exists():
                im = Image.open(last_frame(vid, CLIPS / "keyframes" / f"{cid}_last.png")).convert("RGB")
                im = im.resize((OUT_W, OUT_H))
                frames.append(im)
                crops += [im.crop(b) for b in boxes]
        self.ref_crops = self._dino(crops)
        self.ref_style = self._clip_img(frames).mean(0, keepdim=True)
        self.ref_style = self.ref_style / self.ref_style.norm(dim=-1, keepdim=True)

    def _dino(self, ims):
        with self.torch.inference_mode():
            x = self.dproc(images=ims, return_tensors="pt")
            f = self.dino(**x).pooler_output
        return f / f.norm(dim=-1, keepdim=True)

    def _clip_img(self, ims):
        with self.torch.inference_mode():
            f = self.clip.get_image_features(**self.cproc(images=ims, return_tensors="pt"))
        return f / f.norm(dim=-1, keepdim=True)

    def _clip_txt(self, text):
        with self.torch.inference_mode():
            t = self.cproc(text=[text], return_tensors="pt", padding=True, truncation=True, max_length=77)
            f = self.clip.get_text_features(**t)
        return f / f.norm(dim=-1, keepdim=True)

    def windows(self, im):
        out = []
        for s in (260, 380, 520, 680):
            st = s // 2
            for y in range(0, OUT_H - s + 1, st):
                for x in range(0, OUT_W - s + 1, st):
                    out.append(im.crop((x, y, x + s, y + s)))
        return out

    def text_hits(self, im) -> list[str]:
        if self.ocr is None:
            return []
        import numpy as np
        arr = np.asarray(im)
        res, _ = self.ocr(arr)
        hits = []
        for box, txt, conf in res or []:
            if float(conf) < 0.5 or not re.search(r"[A-Za-z0-9].*[A-Za-z0-9]", txt):
                continue  # ignore CJK decor and single glyphs
            if re.search(r"Y\s*A\s*L\s*E|UNIV|ALE|YAL", txt, re.I):
                continue  # existing navy banner lettering is allowed (continuity)
            xs = [p[0] for p in box]
            ys = [p[1] for p in box]
            patch = arr[int(min(ys)):int(max(ys)) + 1, int(min(xs)):int(max(xs)) + 1].reshape(-1, 3)
            if patch.size:
                r, g, b = patch.mean(0)
                if b > r + 15 and b > g and r < 120:  # text sitting on the navy banner
                    continue
            hits.append(txt)
        return hits

    def score(self, im, kf: dict) -> dict:
        im = im.convert("RGB").resize((OUT_W, OUT_H))
        ident = float((self._dino(self.windows(im)) @ self.ref_crops.T).max())
        ci = self._clip_img([im])
        style = float(ci @ self.ref_style.T)
        adh = float(ci @ self._clip_txt(kf["instruction"]).T)
        hits = self.text_hits(im)
        w_id = 0.45 if has_character(kf) else 0.0
        total = w_id * ident + 0.25 * style + 1.2 * adh - 0.15 * len(hits)
        return {"identity": round(ident, 4), "style": round(style, 4), "adherence": round(adh, 4),
                "text": hits, "score": round(total, 4)}


# ------------------------------------------------------------------ main
def lock_waiter_present() -> bool:
    try:
        return json.loads(LOCK.read_text()).get("owner") != OWNER
    except Exception:  # noqa: BLE001
        return False


def main() -> None:
    from PIL import Image
    ap = argparse.ArgumentParser()
    ap.add_argument("--config", default=str(CONFIG / "keyframes.json"))
    ap.add_argument("--out", default=str(KF_DIR))
    ap.add_argument("--only", nargs="*", default=[])
    ap.add_argument("--force", action="store_true")
    ap.add_argument("--candidates", type=int, default=1)
    ap.add_argument("--steps", type=int, default=4, choices=[4, 8])
    ap.add_argument("--res", default="1024x576", help="generation size (WxH, multiples of 16)")
    ap.add_argument("--seed", type=int, default=1234)
    ap.add_argument("--cfg", type=float, default=1.0)
    ap.add_argument("--yield-seconds", type=float, default=11.0,
                    help="pause between keyframes so other GPU jobs waiting on the lock can start")
    ap.add_argument("--no-score", action="store_true")
    a = ap.parse_args()

    out_dir = Path(a.out)
    out_dir.mkdir(parents=True, exist_ok=True)
    gen_w, gen_h = (int(v) for v in a.res.lower().split("x"))
    kfs = json.loads(Path(a.config).read_text(encoding="utf-8"))["keyframes"]
    todo = [k for k in kfs if (not a.only or k["name"] in a.only)
            and (a.force or not (out_dir / f"{k['name']}.png").exists())]
    todo.sort(key=part_of)  # Part 1 first
    if not todo:
        log("nothing to do")
        return
    log(f"{len(todo)} keyframe(s): {[k['name'] for k in todo]}")

    scores_path = out_dir / "_scores.json"
    scores = json.loads(scores_path.read_text()) if scores_path.exists() else {}
    scorer = None if (a.no_score or a.candidates < 2) else Scorer()
    editor = Editor(a.steps)
    timings, failed = [], []
    pending = list(todo)
    while pending:
        wave = [(k, resolve_source(k["source"], out_dir)) for k in pending]
        ready = [(k, s) for k, s in wave if s is not None]
        if not ready:
            for k in pending:
                log(f"! {k['name']}: source {k['source']} unavailable")
                failed.append(k["name"])
            break
        pending = [k for k, s in wave if s is None]
        imgs = {k["name"]: Image.open(s).convert("RGB") for k, s in ready}
        with gpu_lock(OWNER):
            embs = editor.encode([(k["name"], imgs[k["name"]], build_prompt(k)) for k, _ in ready])
        for i, (kf, src) in enumerate(ready):
            name = kf["name"]
            log(f"> {name} from {src.name}: {kf['instruction'][:90]}...")
            cands = []
            try:
                with gpu_lock(OWNER):
                    for c in range(a.candidates):
                        t0 = time.time()
                        im = editor.generate(imgs[name], embs[name], a.seed + 1000 * c, gen_w, gen_h, a.cfg)
                        dt = time.time() - t0
                        timings.append(dt)
                        im = im.resize((OUT_W, OUT_H), Image.LANCZOS)
                        p = out_dir / (f"{name}__cand{c}.png" if a.candidates > 1 else f"{name}.png")
                        im.save(p)
                        cands.append(p)
                        log(f"  {p.name} in {dt:.0f}s")
                    editor.free_vram()
            except Exception as e:  # noqa: BLE001
                log(f"! {name} failed: {type(e).__name__}: {e}")
                failed.append(name)
                editor.free_vram()
                continue
            if a.candidates > 1:
                res = {}
                for p in cands:
                    res[p.name] = scorer.score(Image.open(p), kf) if scorer else {"score": 0}
                    log(f"  {p.name}: {res[p.name]}")
                best = max(cands, key=lambda p: res[p.name]["score"])
                shutil.copyfile(best, out_dir / f"{name}.png")
                scores[name] = {"winner": best.name, "candidates": res, "source": src.name,
                                "steps": a.steps, "res": a.res}
                scores_path.write_text(json.dumps(scores, indent=2))
                log(f"  winner {best.name} -> {name}.png")
            if i < len(ready) - 1 or pending:
                time.sleep(a.yield_seconds)  # let a waiting video/voice job take the lock
    if timings:
        log(f"avg {sum(timings) / len(timings):.1f}s/image over {len(timings)} image(s) at {a.res}")
    if failed:
        log(f"FAILED: {failed}")
        sys.exit(1)


if __name__ == "__main__":
    main()

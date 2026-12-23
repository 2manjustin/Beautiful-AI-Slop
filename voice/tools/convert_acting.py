"""Shouting, step 1: turn an angry recording into a character's voice, same timing (Chatterbox voice conversion, on the processor, offline).
The result is only an ACTING CLIP for make_line.py --act, not the final voice.

  python convert_acting.py my_angry_line.wav leo acting_leo.wav        writes acting_leo_s1.wav and acting_leo_s2.wav

Runs in Chatterbox's own Python. CHATTERBOX_MODEL = folder with s3gen.safetensors."""
import os, sys
if len(sys.argv) != 4: raise SystemExit(__doc__)
from common import KIT, voice
src, who, out = sys.argv[1:]; M = os.environ.get("CHATTERBOX_MODEL", str(KIT / "models" / "chatterbox"))
if not os.path.exists(src): raise SystemExit("recording not found: " + src)
if not os.path.exists(M + "/s3gen.safetensors"): raise SystemExit(f"Chatterbox model missing in {M} (see MODELS.md)")
os.environ["HF_HUB_OFFLINE"] = "1"
import soundfile as sf, torch; from chatterbox.vc import ChatterboxVC
torch.set_num_threads(4); v = ChatterboxVC.from_local(M, "cpu"); v.set_target_voice(voice(who)[0])
for s in (1, 2):
    f = f"{os.path.splitext(out)[0]}_s{s}.wav"
    if os.path.exists(f): print("already there:", f); continue
    torch.manual_seed(s); w = v.generate(src)[0].numpy(); sf.write(f, w, v.sr); print(f, round(len(w) / v.sr, 2), "s", flush=True)

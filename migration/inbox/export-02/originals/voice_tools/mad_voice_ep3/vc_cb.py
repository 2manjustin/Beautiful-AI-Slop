"""real voice conversion with the already installed Chatterbox (s3gen, processor, offline): vc_cb.py TARGET.wav OUTDIR SRC.wav..  -> same words and timing, other voice"""
import os, sys, time; os.environ["HF_HUB_OFFLINE"] = "1"; import torch, soundfile as sf; from pathlib import Path; from safetensors.torch import load_file; torch.set_num_threads(4)
from chatterbox.vc import ChatterboxVC; T = time.time()
v = ChatterboxVC.from_local(os.path.expanduser("~/.cache/brick-sitcom/chatterbox/model"), "cpu"); v.set_target_voice(sys.argv[1]); print("loaded", round(time.time() - T), flush=True); os.makedirs(sys.argv[2], exist_ok=True)
for f in sys.argv[3:]:
    for sd in (1, 2): torch.manual_seed(sd); w = v.generate(f)[0].numpy(); o = f"{sys.argv[2]}/{Path(f).stem}_s{sd}.wav"; sf.write(o, w, v.sr); print("OUT", o, round(len(w) / v.sr, 2), round(time.time() - T), flush=True)
print("RESULT")

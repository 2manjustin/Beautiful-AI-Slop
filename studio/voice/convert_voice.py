"""Turn a recorded or designed performance into a character's voice, same words and timing (Chatterbox voice conversion).
Runs on the processor, in the Chatterbox Python (a different one from the Voice Studio Python).

  python studio/voice/convert_voice.py --source ACTED.wav --target VOICE.wav --out OUT.wav [--seed 0] [--dry-run]

Good for: passing on an accent or a performance to an approved voice.
Not good for: final lines of long or fast speech (words were slurred and the user rejected such lines).
CHATTERBOX_MODEL = folder of the model. Recordings of a real person stay outside this repository.
"""
import argparse, time
from pathlib import Path
import voicelib as V


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--source", required=True); p.add_argument("--target", required=True); p.add_argument("--out", required=True); p.add_argument("--seed", type=int, default=0); p.add_argument("--dry-run", action="store_true")
    a = p.parse_args()
    for f in (a.source, a.target):
        if not Path(f).exists(): V.stop(f"no file {f}")
    if Path(a.out).exists(): V.stop(f"{a.out} exists already")
    print(f"{a.source} -> voice of {a.target} -> {a.out}, seed {a.seed}")
    if a.dry_run: return
    model = V.setting("CHATTERBOX_MODEL") or V.stop("CHATTERBOX_MODEL is not set (folder of the Chatterbox model)")
    import torch, soundfile as sf
    torch.set_num_threads(4)
    from chatterbox.vc import ChatterboxVC
    m = ChatterboxVC.from_local(model, "cpu"); torch.manual_seed(a.seed); t = time.time()
    w = m.generate(a.source, target_voice_path=a.target); sf.write(a.out, w.squeeze().cpu().numpy(), m.sr)
    print(f"{w.shape[-1] / m.sr:.2f} s made in {time.time() - t:.0f} s")


if __name__ == "__main__": main()

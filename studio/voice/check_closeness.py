"""How close is the speaker of a take to the locked voice? Needs the Chatterbox Python (voice encoder), processor only.

  python studio/voice/check_closeness.py HOME.wav TAKE.wav...

Use it for converted takes; make_lines.py already writes its own score ("like" in takes.json).
It misses pitch: a take about 70 Hz too deep still scored about .99. Always run check_pitch.py too.
"""
import os, sys
import voicelib as V


def main():
    if sys.argv[1:] in (["-h"], ["--help"]): return print(__doc__)
    if len(sys.argv) < 3 or sys.argv[1].startswith("-"): sys.exit(__doc__)
    model = V.setting("CHATTERBOX_MODEL") or V.stop("CHATTERBOX_MODEL is not set (folder of the Chatterbox model)")
    import torch, librosa, numpy as np
    from safetensors.torch import load_file
    from chatterbox.models.voice_encoder import VoiceEncoder
    torch.set_num_threads(2); v = VoiceEncoder(); v.load_state_dict(load_file(os.path.join(model, "ve.safetensors"))); v.eval()

    def print_of(f):
        y = librosa.load(f, sr=16000)[0]; x = v.embeds_from_wavs([y], sample_rate=16000).mean(0); return x / np.linalg.norm(x)
    h = print_of(sys.argv[1])
    for f in sys.argv[2:]: print(f"{float(h @ print_of(f)):.2f}  {f}", flush=True)


if __name__ == "__main__": main()

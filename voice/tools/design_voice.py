"""Invent a NEW voice from a description (for a new character). The user picks by ear; the winner becomes a locked voice.

  python design_voice.py --name cop --describe "Male, 50s, tired New York policeman, gravelly, dry." --text "Kid, sit down. We need to talk." --out ../out/design

To lock the winner: make voices/<name>/voice.wav from it (unchanged) and voices/<name>/voice.json with its exact words in "text"."""
import argparse, pathlib
from common import DESIGN, load
a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
a.add_argument("--name", required=True); a.add_argument("--describe", required=True); a.add_argument("--text", required=True); a.add_argument("--out", required=True)
a.add_argument("--takes", type=int, default=4); a.add_argument("--seed", type=int, default=0); a.add_argument("--dry-run", action="store_true"); o = a.parse_args(); out = pathlib.Path(o.out)
print(f"{o.takes} tries, seeds from {o.seed}\nvoice: {o.describe}\nsays: {o.text}")
if o.dry_run: raise SystemExit(0)
import soundfile as sf, torch
m = load(DESIGN); out.mkdir(parents=True, exist_ok=True)
for k in range(o.takes):
    f = out / f"{o.name}_s{o.seed + k}.wav"
    if f.exists(): print("already there:", f.name); continue
    torch.manual_seed(o.seed + k); w, sr = m.generate_voice_design(text=o.text, language="English", instruct=o.describe, max_new_tokens=300); sf.write(str(f), w[0], sr); print(f.name, round(len(w[0]) / sr, 1), "s", flush=True)

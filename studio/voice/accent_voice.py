"""Give an approved voice a (stronger) accent without losing the voice. Two routes; offer the user both.

  python studio/voice/accent_voice.py --project SLUG --spec SPEC.json [--route S|T] [--dry-run]

Route S: the voice first speaks a sentence in the accent's own language (seed 0); that clip then reads the English line
         with language = the accent's language (seed 5).
Route T: a strongly accented performance is designed from a description (seeds 20, 21, 22), then convert_voice.py turns it
         into the character.
SPEC.json: see studio/voice/examples/accent.example.json. Files go to voices/work/accent/<name>/.
"""
import argparse, time
from pathlib import Path
import voicelib as V


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--project", required=True); p.add_argument("--spec", required=True); p.add_argument("--route", choices="ST"); p.add_argument("--dry-run", action="store_true")
    a = p.parse_args(); P = V.Project(a.project); S = V.read_json(a.spec); c = S["character"]
    base, base_text = S.get("base_clip"), S.get("base_text")
    if not base: base, base_text, _ = P.voice(c)
    elif not Path(base).is_absolute(): base = V.REPO / base
    base = Path(base); lang = S.get("accent_language", "Chinese"); routes = a.route or "ST"
    if "T" in routes: print(f"T: {c}_actT0..2, seeds 20-22, English: {S['text']}\n   acted as: {S['accent_description']}")
    if "S" in routes: print(f"S: {c}_zhref, seed 0, {lang}: {S['native_sentence']}\n   then {c}_S0, seed 5, language={lang}: {S['text']}")
    print(f"base voice: {V.shown(base)}" + ("" if base.exists() else "   MISSING on this machine"))
    if a.dry_run: return
    if "S" in routes and not base.exists(): V.stop(f"base clip missing: {base}")
    out = P.work("accent", c); V.share_the_card()

    def save(n, w, sr, t):
        import soundfile as sf
        sf.write((out / f"{n}.wav").as_posix(), w, sr); print(f"{n}: {len(w) / sr:.1f} s in {time.time() - t:.0f} s", flush=True)
    if "T" in routes:
        m = V.load_engine(V.DESIGN_MODEL); import torch
        for k in (0, 1, 2):
            torch.manual_seed(20 + k); t = time.time()
            w, sr = m.generate_voice_design(text=S["text"], language="English", instruct=S["accent_description"], max_new_tokens=300); save(f"{c}_actT{k}", w[0], sr, t)
        del m; V.free_engine()
        print("next, in the Chatterbox Python:\n" + "\n".join(f"  convert_voice.py --source {V.shown(out)}/{c}_actT{k}.wav --target {V.shown(base)} --out {V.shown(out)}/{c}_T{k}.wav" for k in range(3)))
    if "S" in routes:
        m = V.load_engine(V.CLONE_MODEL); import torch
        q = m.create_voice_clone_prompt(ref_audio=base.as_posix(), ref_text=base_text, x_vector_only_mode=False)
        torch.manual_seed(0); t = time.time(); w, sr = m.generate_voice_clone(text=S["native_sentence"], language=lang, voice_clone_prompt=q, max_new_tokens=300); save(f"{c}_zhref", w[0], sr, t)
        q = m.create_voice_clone_prompt(ref_audio=(out / f"{c}_zhref.wav").as_posix(), ref_text=S["native_sentence"], x_vector_only_mode=False)
        torch.manual_seed(5); t = time.time(); w, sr = m.generate_voice_clone(text=S["text"], language=lang, voice_clone_prompt=q, max_new_tokens=300); save(f"{c}_S0", w[0], sr, t)


if __name__ == "__main__": main()

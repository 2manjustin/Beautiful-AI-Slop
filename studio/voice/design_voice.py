"""Make numbered candidate voices from written descriptions. The user picks one by ear, then lock_voice.py keeps it.

  python studio/voice/design_voice.py --project SLUG --spec SPEC.json [--dry-run]

SPEC.json (see studio/voice/examples/design.example.json):
  {"character": "name", "text": "the audition words", "language": "English", "descriptions": ["Male, 17, ...", "..."]}
Take k uses description k and seed k. "takes_each": 3 with ONE description gives seeds 0, 1, 2.
Files: projects/SLUG/voices/work/design/<name>/<name>_design_<k>.wav, k counts from 0.
"""
import argparse, time
import voicelib as V


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--project", required=True); p.add_argument("--spec", required=True); p.add_argument("--only", type=int, action="append", help="only this number"); p.add_argument("--dry-run", action="store_true")
    a = p.parse_args(); P = V.Project(a.project); S = V.read_json(a.spec); D = S["descriptions"]; c = S["character"]; lang = S.get("language", "English")
    if S.get("takes_each", 1) > 1 and len(D) > 1: V.stop("takes_each works with one description only")
    jobs = [(k, D[k] if len(D) > 1 else D[0]) for k in range(len(D) if len(D) > 1 else S.get("takes_each", 1))]
    jobs = [j for j in jobs if not a.only or j[0] in a.only]
    print(f"{c}: {len(jobs)} candidates, all say: {S['text']}")
    for k, d in jobs: print(f"  {c}_design_{k}  seed {k}  {lang}  {d}")
    if a.dry_run: return
    out = P.work("design", c); V.share_the_card(); m = V.load_engine(V.DESIGN_MODEL); import torch, soundfile as sf
    for k, d in jobs:
        torch.manual_seed(k); t = time.time()
        w, sr = m.generate_voice_design(text=S["text"], language=lang, instruct=d, max_new_tokens=S.get("max_new_tokens", 900))
        sf.write((out / f"{c}_design_{k}.wav").as_posix(), w[0], sr); print(f"{c}_design_{k}: {len(w[0]) / sr:.1f} s of audio in {time.time() - t:.0f} s", flush=True)
    V.write_json(out / "design.json", S)


if __name__ == "__main__": main()

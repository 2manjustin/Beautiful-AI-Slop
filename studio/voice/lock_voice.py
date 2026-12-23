"""Keep the voice the user picked: byte-exact copy, exact transcript, checksum, entry in cast.json.

  python studio/voice/lock_voice.py --project SLUG --name NAME --take FILE.wav --text "EXACT WORDS IN THE CLIP" \\
         --language English --user-words "number 4 is perfect" [--sample "file the user heard"] [--replace] [--dry-run]

Cloning needs the clip AND its exact words. A locked voice is never changed. --replace moves the old one to
voices/unused/ and is only for when the user picked another voice.
"""
import argparse, time
from pathlib import Path
import voicelib as V


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    for n in ("project", "name", "take", "text", "language", "user-words"): p.add_argument("--" + n, required=True)
    p.add_argument("--sample"); p.add_argument("--replace", action="store_true"); p.add_argument("--dry-run", action="store_true"); a = p.parse_args()
    if not a.user_words.strip(): V.stop("only the user picks a voice; give their own words")
    P = V.Project(a.project); src = Path(a.take); d = P.voices / a.name
    if not src.exists(): V.stop(f"no file {src}")
    import check_pitch
    hz = check_pitch.measure(src)[0] or V.stop("no voice found in this clip")
    if d.exists() and not a.replace: V.stop(f"'{a.name}' is locked already. --replace only if the user picked another voice")
    print(f"{a.name}: {src} -> {V.shown(d)}, middle pitch {hz:.0f} Hz")
    if a.dry_run: return
    if d.exists():
        old = P.voices / "unused" / f"{a.name}_{time.strftime('%Y%m%d_%H%M%S')}"; old.parent.mkdir(exist_ok=True); d.rename(old); print("old voice kept in", V.shown(old))
    V.copy_exact(src, d / "voice.wav")
    V.write_json(d / "voice.json", dict(name=a.name, sample=a.sample or src.name, status=f"approved {time.strftime('%Y-%m-%d')}: \"{a.user_words.strip()}\"", text=a.text))
    P.cast["voices"][a.name] = dict(state="locked", language=a.language, locked_pitch_hz=round(hz), user_words=a.user_words.strip(), sample=a.sample or src.name); P.cast.get("no_voice_yet", {}).pop(a.name, None)
    V.write_json(P.voices / "cast.json", P.cast); P.write_sums(); print("locked. Write down how it was made in voices/recipes/.")


if __name__ == "__main__": main()

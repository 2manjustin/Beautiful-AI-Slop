"""One file for the user's ear: the lines in script order, choices called A, B, C, all equally loud.

  python studio/voice/listening_file.py --project SLUG --episode ep04 --pick 1_name=t3,t5 --pick 2_name=t1
  python studio/voice/listening_file.py --project SLUG --episode ep04 --approved      the approved takes only
  python studio/voice/listening_file.py --files a.wav b.wav --out samples.wav         any clips, called 1, 2, 3

Writes a .wav, an .mp3 when ffmpeg exists, and a .txt that says what plays when.
Only the volume is changed, one fixed amount per clip, so loudness does not decide the choice. The takes stay untouched.
"""
import argparse, shutil, subprocess
from pathlib import Path
import voicelib as V


def loud(y, sr):
    """level of the speech itself in dB (quiet parts left out)"""
    import numpy as np
    h = sr // 50; e = np.array([np.mean(y[i:i + h] ** 2) for i in range(0, max(1, len(y) - h), h)]); return 10 * np.log10(np.mean(e[e >= e.max() * .01]) + 1e-12)


def build(items, out, gap=.8, target=-20.):
    """items: [(label, text, file)]"""
    import numpy as np
    C = [V.read_wav(f) for _, _, f in items]; rates = {sr for _, sr in C}
    if len(rates) != 1: V.stop(f"the clips have different sample rates {rates}; make separate files")
    sr = rates.pop(); L = [loud(y, sr) for y, _ in C]
    target = min([target] + [-1 - 20 * np.log10(abs(y).max()) + l for (y, _), l in zip(C, L)])      # every clip reaches it without clipping
    buf, notes, t = [], [], 0.
    for (label, text, f), (y, _), l in zip(items, C, L):
        notes.append(f"{int(t // 60)}:{t % 60:04.1f}  {label}  {Path(f).parent.name + '/' if Path(f).name == 'voice.wav' else ''}{Path(f).name}  | {text}"); buf += [y * 10 ** ((target - l) / 20), np.zeros(int(gap * sr))]; t += (len(y) + int(gap * sr)) / sr
    out = Path(out); out.parent.mkdir(parents=True, exist_ok=True); V.write_wav(out, np.concatenate(buf[:-1]), sr)
    if any("[BLEEP]" in x for _, x, _ in items): notes.append("NOTE: swear words are NOT bleeped in this file. The bleep is added in the mix.")
    out.with_suffix(".txt").write_text("\n".join(notes) + "\n", encoding="utf-8")
    if shutil.which("ffmpeg"): subprocess.run(["ffmpeg", "-v", "error", "-nostdin", "-y", "-i", str(out), "-b:a", "192k", str(out.with_suffix(".mp3"))], check=True)
    print("\n".join(notes)); print("->", V.shown(out))


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--project"); p.add_argument("--episode"); p.add_argument("--pick", action="append", default=[], metavar="LINE=t1,t2"); p.add_argument("--approved", action="store_true"); p.add_argument("--files", nargs="+"); p.add_argument("--out")
    a = p.parse_args()
    if a.files: return build([(str(i + 1), "", f) for i, f in enumerate(a.files)], a.out or V.stop("--out is needed"))
    if not (a.project and a.episode): V.stop("give --project and --episode, or --files")
    P = V.Project(a.project); d = P.work_dir(a.episode); items = []; pick = dict(x.split("=", 1) for x in a.pick)
    ok = P.voices / "takes" / a.episode; A = V.read_json(ok / "approved.json")["lines"] if a.approved else {}; ids = [l["id"] for l in P.lines(a.episode)]
    if set(pick) - set(ids): V.stop(f"unknown line: {' '.join(set(pick) - set(ids))}. Lines: {' '.join(ids)}")
    for l in P.lines(a.episode):
        F = [ok / A[l["id"]]["file"]] if l["id"] in A else [d / f"{l['id']}_{t}.wav" for t in pick.get(l["id"], "").split(",") if t]
        for k, f in enumerate(F):
            if not f.exists(): V.stop(f"no take {V.shown(f)}")
            items.append((l["id"] + (f" {chr(65 + k)}" if len(F) > 1 else ""), l["text"], f))
    if not items: V.stop("nothing chosen: use --pick LINE=t3,t5 (choose by ear and by the checks) or --approved")
    build(items, a.out or P.work(a.episode, "listen") / f"{a.episode}_voices.wav")


if __name__ == "__main__": main()

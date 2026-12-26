"""Which words does a speech recogniser hear in each take? Finds missing or wrong words and broken takes.

  python studio/voice/check_words.py --project SLUG --episode ep04 [--part 0 --parts 4]
  python studio/voice/check_words.py FILE... [--text "the script words"]

Needs openai-whisper (model "base", on the processor; it lives in the normal system Python, not in the Voice Studio one).
It cannot judge acting or a robotic sound, and it writes Mandarin inside English wrongly. Never rank takes by this number.
"""
import argparse, difflib, re
from pathlib import Path
import voicelib as V

ONES = "zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen".split()
TENS = "x x twenty thirty forty fifty sixty seventy eighty ninety".split()


def number(n):
    if n < 20: return [ONES[n]]
    if n < 100: return [TENS[n // 10]] + ([ONES[n % 10]] if n % 10 else [])
    if n < 1000: return [ONES[n // 100], "hundred"] + (number(n % 100) if n % 100 else [])
    return list(str(n)) if n > 999999 else number(n // 1000) + ["thousand"] + (number(n % 1000) if n % 1000 else [])


def words(s):
    """plain words, digits written out, so "10 minutes" equals "ten minutes" """
    out = []
    for w in re.findall(r"[a-z0-9']+", s.lower().replace("’", "'").replace("-", " ").replace("—", " ")):
        out += number(int(w)) if w.isdigit() else [w]
    return out


def compare(script, heard):
    """share of matching words (0-100) and the script words that were not heard"""
    a, g = words(script), words(heard); M = difflib.SequenceMatcher(None, a, g, autojunk=False).get_matching_blocks()
    hit = {i for b in M for i in range(b.a, b.a + b.size)}
    return round(100 * sum(b.size for b in M) / max(len(a), len(g), 1)), [w for i, w in enumerate(a) if i not in hit]


def verdict(script, heard, seconds, y):
    """is a take usable at all? True, False, or None when a machine cannot tell (Mandarin). It says nothing about the acting"""
    if re.search(r"[\u4e00-\u9fff]", script): return None
    r, miss = compare(script, heard)
    return bool(r >= 85 and len(miss) <= 1 and seconds >= .3 and (abs(y) > .999).sum() < 20)


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("files", nargs="*"); p.add_argument("--text"); p.add_argument("--project"); p.add_argument("--episode")
    p.add_argument("--part", type=int, default=0); p.add_argument("--parts", type=int, default=1, help="share the work between several started copies"); p.add_argument("--dry-run", action="store_true")
    p.add_argument("--new", action="store_true", help="only takes that were not checked yet")
    a = p.parse_args(); J = [(Path(f), a.text) for f in a.files]
    if a.project and a.episode:
        P = V.Project(a.project); d = P.work_dir(a.episode)
        J += [(f, l["say"]) for l in P.lines(a.episode) for f in sorted(d.glob(l["id"] + "_*.wav"))]
    T = P.work_dir(a.episode) / "takes.json" if a.project and a.episode else None; have = V.read_json(T) if T and T.exists() else {}
    if a.new: J = [(f, t) for f, t in J if f.stem in have and "ok" not in have[f.stem]]
    J = J[a.part::a.parts]
    if a.dry_run: [print(f.name, "|", t or "") for f, t in J]; return
    if not J: return print("nothing new to check") if a.new else V.stop("no takes found")
    if T and a.parts > 1: T = None      # several copies at once: nobody writes the list
    import torch, whisper
    torch.set_num_threads(2); kw = dict(download_root=V.setting("WHISPER_CACHE")) if V.setting("WHISPER_CACHE") else {}
    m = whisper.load_model("base", device="cpu", **kw)
    for f, t in J:
        y = whisper.load_audio(str(f)); s, e = V.speech_span(y, 16000); h = m.transcribe(y, fp16=False, language="en")["text"].strip()
        r, miss = compare(t, h) if t else (None, [])
        note = "" if r is None else f"words {r:3}%" + (f"  not heard: {' '.join(miss)}" if miss else "") + ("  MANDARIN: ask a speaker" if re.search(r"[\u4e00-\u9fff]", t) else "")
        print(f"{f.stem:22} {e - s:5.2f} s  {note}  | {h}", flush=True)
        if T and t and f.stem in have: have[f.stem].update(ok=verdict(t, h, e - s, y), heard=h); V.write_json(T, have)


if __name__ == "__main__": main()

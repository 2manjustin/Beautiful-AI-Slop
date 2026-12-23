"""word_budget.py: does the talking fit in the episode?

  python word_budget.py script.md              count the spoken words, estimate the talking time
  python word_budget.py script.md --length 42  the same, compared with a planned length in seconds
  python word_budget.py captions.srt           measure a finished episode from its caption file

In a script, a spoken line is anything written as  NAME: "words"  or  NAME (how): "words"
(also in a table; bold stars and "VO" are fine). Headings, SFX, HUD and Music are skipped.
A line of more than 3 words that appears twice in the file is counted once.
It only counts. It never changes the script, and it does not judge whether a line is funny.
"""
import re, sys

RATE = 2.85          # words per second while someone talks: Episodes 1-3, from their captions
SKIP = ("SFX", "HUD", "MUSIC", "SOUND", "NOTE", "EPISODE")
LINE = re.compile(r"""([A-Z][A-Za-z]*(?:\ [0-9A-Z]\w*)*)      # name, "LEO VO", "Customer 1"
                      \**\s*(?:\*?\([^)]*\)\*?)?\s*:\**\s*    # (how it is said):
                      ["“]([^"“”]+)["”]""", re.X)

def words(t):
    t = re.sub(r"(\w*)\s*—?\s*\[BLEEP\]\s*—?\s*(\w*)", r"\1\2", t).replace("*", "")
    return len([w for w in re.split(r"[\s—…/]+", t) if re.search(r"\w", w)])

def srt(text):
    sec = lambda s: sum(float(x) * k for x, k in zip(s.replace(",", ".").split(":"), (3600, 60, 1)))
    cues = re.findall(r"(\d\S+) --> (\d\S+)\s*\n(.+?)(?=\n\s*\n|\s*\Z)", text, re.S)
    n = sum(words(c[2]) for c in cues); talk = sum(sec(b) - sec(a) for a, b, _ in cues)
    print(f"{n} words, {talk:.1f} s of talking, {n / talk:.2f} words per second; last caption ends at {sec(cues[-1][1]):.1f} s")

def script(text, length):
    text = re.sub(r"(?m)^#.*$", "", text)          # headings are not spoken
    got = [(a.strip(), b.strip()) for a, b in LINE.findall(text) if not a.upper().startswith(SKIP)]
    if not got: sys.exit('No spoken lines found. Write them as  LEO: "words"')
    total, seen = 0, set()
    for who, line in got:
        if len(line.split()) > 3 and line in seen: print(f"   - skipped, same line again: {who}: {line}"); continue
        seen.add(line); n = words(line); total += n; print(f"{n:4d} words  about {n / RATE:4.1f} s  {who}: {line}")
    talk = total / RATE
    print(f"\n{total} words, about {talk:.1f} s of talking")
    if length:
        left = length - talk
        print(f"Episode {length:g} s: {left:.1f} s left without talking" if left >= 0 else f"TOO LONG: the talking alone is {-left:.1f} s longer than the {length:g} s episode")

if __name__ == "__main__":
    a = sys.argv[1:]
    if not a or a[0] in ("-h", "--help"): sys.exit(__doc__)
    L = float(a[a.index("--length") + 1]) if "--length" in a else None
    t = open(a[0], encoding="utf-8-sig").read()
    srt(t) if a[0].lower().endswith(".srt") else script(t, L)

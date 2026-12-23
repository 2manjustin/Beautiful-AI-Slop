"""Find BROKEN takes (missing words, wrong pitch, cut start). It does not know what sounds good: choose by ear.

  python check_takes.py ../out/ep05            all takes noted in takes.json
  python check_takes.py ../out/ep05 1_leo      only takes whose name starts with 1_leo"""
import difflib, json, pathlib, re, sys
import numpy as np, speech
from common import PITCH
from pitch import track
if len(sys.argv) < 2 or sys.argv[1] in ("-h", "--help"): raise SystemExit(__doc__)
d = pathlib.Path(sys.argv[1]); T = json.loads((d / "takes.json").read_text(encoding="utf8")); T = {k: v for k, v in T.items() if k.startswith(tuple(sys.argv[2:]) or "")}
NUM = set("zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen twenty thirty forty fifty sixty seventy eighty ninety hundred thousand".split())
simple = lambda s: [w for w in re.findall(r"[a-z']+", s.lower().replace("-", " ").replace("’", "'")) if w not in NUM]      # numbers and Mandarin are left out (the speech checker writes them its own way): listen to those yourself
for n, i in sorted(T.items()):
    x = speech.rd(str(d / (n + ".wav"))); who = i.get("voice") or next((w for w in PITCH if n.startswith(w) or f"_{w}" in n), None); on = np.where(np.abs(x) > .02 * np.abs(x).max())[0]; h = track(speech.rs(x, 24000).astype(float), 24000); hz = float(np.median(h)) if len(h) else 0.
    y = speech.rs(x, 16000); heard = speech.model().transcribe(y / np.abs(y).max() * .7, language="en", fp16=False, temperature=0)["text"].strip(); a, b = simple(i["text"]), simple(heard)
    same = sum(q.size for q in difflib.SequenceMatcher(None, a, b, autojunk=False).get_matching_blocks()) / max(len(a), len(b), 1); w = []
    if same < .85: w.append("WORDS")
    if who in PITCH and not .85 * PITCH[who] < hz < 1.17 * PITCH[who]: w.append("PITCH")
    if on[0] < .003 * speech.SR: w.append("START CUT?")
    if np.abs(x).max() > .985: w.append("CLIPPED")
    print(f"{n:24} {(on[-1] - on[0]) / speech.SR:5.2f} s  words {same:4.0%}  pitch {hz:3.0f} Hz  level {speech.level(x):5.1f} dB  closeness {i.get('like', '-')}  {'LOOK: ' + ', '.join(w) if w else 'ok'}  | {heard.encode('ascii', 'replace').decode()}", flush=True)

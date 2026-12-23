"""listen.py OUT.json GLOB [GLOB ...]: how mad does a take sound? Earshot's two local models (CLAP: sound against words, AudioSet tagger: shout / yell / speech).
mad = mean similarity to the angry descriptions minus the calm ones (CLAP, higher = angrier). Offline, processor only."""
import sys, os, glob, json, time
T = os.environ.get("EARSHOT_DIR") or sys.exit("Set EARSHOT_DIR to the folder that holds Earshot's hf and earshot_home folders (see MODELS.md)")
os.environ.update(HF_HOME=T + "/hf", EARSHOT_HOME=T + "/earshot_home", EARSHOT_THREADS="3", EARSHOT_PRECISION="fp32")
if "--online" in sys.argv: sys.argv.remove("--online")
else: os.environ.update(HF_HUB_OFFLINE="1", TRANSFORMERS_OFFLINE="1")
import numpy as np
from earshot.models import clap, ast
MAD = ["a furious teenage boy yelling in an argument", "an angry young man shouting", "a person screaming in rage", "loud angry shouting"]
CALM = ["a teenage boy calmly reading aloud", "a young man talking in a normal voice", "a relaxed narrator speaking", "quiet calm speech"]
FAKE = ["a cartoon character voice", "a squeaky high-pitched voice", "a robotic text to speech voice"]
t0 = time.time(); out, pats = sys.argv[1], sys.argv[2:]
F = [f.replace("\\", "/") for p in pats for f in sorted(glob.glob(p))]
C = clap.get(); A = ast.get()
n = lambda x: np.asarray(x, float) / np.linalg.norm(np.asarray(x, float), axis=-1, keepdims=True)
tx = n(C.embed_text(MAD + CALM + FAKE)); R = {}
for f in F:
    s = (n(np.atleast_2d(C.embed_file(f))) @ tx.T).mean(0); a, b, c = s[:4].mean(), s[4:8].mean(), s[8:].mean()
    p = A.probs_file(f); g = lambda l: float(A.prob_of(p, l))
    R[f] = dict(mad=round(float(a - b) * 100, 1), fake=round(float(c - b) * 100, 1), shout=round(g("Shout"), 3), yell=round(g("Yell"), 3), scream=round(g("Screaming"), 3), speech=round(g("Speech"), 3))
json.dump(R, open(out, "w"), indent=1)
for f, r in sorted(R.items(), key=lambda k: (os.path.basename(k[0])[0], -k[1]["mad"])): print("/".join(f.split("/")[-2:]).ljust(44), r)
print("RESULT", len(R), "files", round(time.time() - t0), "s")

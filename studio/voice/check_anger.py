"""How angry does a take sound to two local listening models? A help for sorting shouted takes, never a verdict.

  python studio/voice/check_anger.py OUT.json FILE-OR-PATTERN...

mad  = closer to the angry descriptions than to the calm ones (higher = angrier)
fake = closer to "cartoon / squeaky / robotic" than to calm speech (higher = worse)
Needs the package earshot with its CLAP and AudioSet models. EARSHOT_DIR = folder that holds hf/ and earshot_home/.
Set EARSHOT_WHO to describe the speaker, for example "teenage boy" (default "person").
"""
import glob, json, os, sys
import voicelib as V


def main():
    if sys.argv[1:] in (["-h"], ["--help"]): return print(__doc__)
    if len(sys.argv) < 3: sys.exit(__doc__)
    T = V.setting("EARSHOT_DIR") or V.stop("EARSHOT_DIR is not set"); who = os.environ.get("EARSHOT_WHO", "person")
    os.environ.update(HF_HOME=T + "/hf", EARSHOT_HOME=T + "/earshot_home", EARSHOT_THREADS="3", EARSHOT_PRECISION="fp32", HF_HUB_OFFLINE="1", TRANSFORMERS_OFFLINE="1")
    import numpy as np
    from earshot.models import clap, ast
    MAD = [f"a furious {who} yelling in an argument", f"an angry {who} shouting", "a person screaming in rage", "loud angry shouting"]
    CALM = [f"a {who} calmly reading aloud", f"a {who} talking in a normal voice", "a relaxed narrator speaking", "quiet calm speech"]
    FAKE = ["a cartoon character voice", "a squeaky high-pitched voice", "a robotic text to speech voice"]
    C, A = clap.get(), ast.get(); n = lambda x: np.asarray(x, float) / np.linalg.norm(np.asarray(x, float), axis=-1, keepdims=True); tx = n(C.embed_text(MAD + CALM + FAKE)); R = {}
    for f in [f for p in sys.argv[2:] for f in sorted(glob.glob(p))]:
        s = (n(np.atleast_2d(C.embed_file(f))) @ tx.T).mean(0); a, b, c = s[:4].mean(), s[4:8].mean(), s[8:].mean(); p = A.probs_file(f); g = lambda l: round(float(A.prob_of(p, l)), 3)
        R[f] = dict(mad=round(float(a - b) * 100, 1), fake=round(float(c - b) * 100, 1), shout=g("Shout"), yell=g("Yell"), scream=g("Screaming"), speech=g("Speech"))
    json.dump(R, open(sys.argv[1], "w"), indent=1)
    for f, r in sorted(R.items(), key=lambda k: -k[1]["mad"]): print(os.path.basename(f).ljust(34), r)


if __name__ == "__main__": main()

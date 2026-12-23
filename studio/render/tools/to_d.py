"""to_d.py folder...   Moves folders of the render work (relative to swarm/) to D and leaves a junction in their place.
copy -> MD5 of every file on both sides -> rename the original (fails if anything holds it) -> junction -> check through it -> only then delete the renamed original."""
import sys, os, subprocess, hashlib, time
from concurrent.futures import ThreadPoolExecutor
SRC = r"C:\Users\<user>\AppData\Local\Temp\claude\s\005653541762\scratchpad\swarm"; DST = r"D:\AI slop for claude\render_work\swarm"
LONG = "\\\\?\\"
def say(*a): print(time.strftime("%H:%M:%S"), *a, flush=True)
def listing(root):
    out = {}; links = []
    for d, ds, fs in os.walk(LONG + root):
        for x in ds:
            p = os.path.join(d, x)
            if os.path.islink(p) or os.path.isjunction(p): links.append(p)
        for f in fs:
            p = os.path.join(d, f); s = os.stat(p); out[p[len(LONG + root) + 1:]] = (s.st_size, int(s.st_mtime))
    return out, links
def md5(p):
    h = hashlib.md5()
    with open(p, "rb") as f:
        while b := f.read(1 << 20): h.update(b)
    return h.hexdigest()
def hashes(root, names):
    with ThreadPoolExecutor(6) as ex: return dict(zip(names, ex.map(lambda n: md5(os.path.join(LONG + root, n)), names)))
def move(rel):
    rel = rel.replace("/", "\\"); s, d = os.path.join(SRC, rel), os.path.join(DST, rel); old = s + "__moved_old"
    if os.path.isjunction(s): return say(rel, "is already a link, skipped")
    if os.path.exists(old): return say(rel, "SKIPPED: leftover", old)
    a, links = listing(s)
    if links: return say(rel, "SKIPPED: contains links", links[:3])
    r = subprocess.run(["robocopy", s, d, "/E", "/COPY:DAT", "/DCOPY:DAT", "/MT:8", "/R:1", "/W:1", "/NFL", "/NDL", "/NP", "/NJH"], capture_output=True, text=True, errors="replace")
    if r.returncode >= 8: return say(rel, "SKIPPED: copy error", r.stdout[-400:])
    names = sorted(a); b, _ = listing(d)
    if set(names) - set(b): return say(rel, "SKIPPED: files missing on D", len(set(names) - set(b)))
    x, y = hashes(s, names), hashes(d, names); bad = [n for n in names if x[n] != y[n]]
    if bad: return say(rel, "SKIPPED: different content", bad[:3])
    if listing(s)[0] != a: return say(rel, "SKIPPED: changed while copying, run again later")
    try: os.rename(s, old)
    except OSError as e: return say(rel, "SKIPPED: in use,", e)
    q = subprocess.run(["cmd", "/c", "mklink", "/J", s, d], capture_output=True, text=True, errors="replace")
    if not (os.path.isjunction(s) and len(listing(d)[0]) >= len(names) and os.path.exists(os.path.join(s, names[0]))):
        if os.path.isjunction(s): os.rmdir(s)
        os.rename(old, s); return say(rel, "SKIPPED: link failed, original put back", q.stderr)
    c = listing(old)[0]
    if c != a: return say(rel, "linked, but the original changed at the last moment; kept as", old)
    assert not os.path.isjunction(old) and old.endswith("__moved_old")
    subprocess.run(["cmd", "/c", "rmdir", "/S", "/Q", old], capture_output=True)
    say(rel, "MOVED", len(names), "files,", round(sum(v[0] for v in a.values()) / 1e9, 2), "GB; original left on C:", os.path.exists(old))
if __name__ == "__main__":
    for rel in sys.argv[1:]:
        try: move(rel)
        except Exception as e: say(rel, "ERROR", repr(e))
    say("END")

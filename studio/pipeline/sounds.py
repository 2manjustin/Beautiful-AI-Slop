"""sounds.py: one list of every sound a series can use, its own files and those of the kit.

  python studio/pipeline/sounds.py SERIES            writes projects/SERIES/sounds/library.json new
  python studio/pipeline/sounds.py SERIES --find WORD..   names, length and use of matching sounds
  python studio/pipeline/sounds.py SERIES --check    list and files agree? (code 1 when not)
The name is the ID in an episode's settings file. A name never changes its sound: a new version gets a new name (door_slam_2), so finished episodes can always be built again."""
import glob, hashlib, json, os, sys
sys.dont_write_bytecode = True; H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H + "/lib")
import machine, manifest as M


def folder(series): return f"{machine.get('projects_root')}/{series}/sounds"


def files(series):
    import sound_kit as K
    out = {}
    for f in sorted(glob.glob(folder(series) + "/*.wav")):
        x = K.load(f); out[os.path.basename(f)[:-4]] = dict(seconds=round(len(x) / K.SR, 2), sha256=hashlib.sha256(open(f, "rb").read()).hexdigest())
    return out


def used(series):
    """sound name -> episodes that use it"""
    U = {}
    for f in sorted(glob.glob(f"{machine.get('projects_root')}/{series}/episodes/*/config.json")):
        try: d = M.J(f)
        except ValueError: continue
        for s in d.get("sfx", []):
            q = U.setdefault(s.get("sound"), []); e = os.path.basename(os.path.dirname(f)); e in q or q.append(e)
    return U


def index(series):
    p = folder(series) + "/library.json"; old = M.J(p)["sounds"] if os.path.exists(p) else {}; new = files(series); U = used(series); changed = [k for k, v in new.items() if k in old and old[k].get("sha256") not in (None, v["sha256"])]
    if changed: sys.exit(f"STOP: these names now hold another sound: {' '.join(changed)}. Give the new version a new name and put the old file back")
    out = {}
    for k in sorted({*new, *(q for q in M.J(M.ROOT + "/templates/sfx.json") if q != "_")}): out[k] = dict(new.get(k) or dict(made_by_kit=True), about=old.get(k, {}).get("about", ""), used_in=sorted({*U.get(k, []), *old.get(k, {}).get("used_in", [])}))
    M.dump(p, dict(_="Written by studio/pipeline/sounds.py. Only 'about' is written by hand.", sounds=out)); print(f"LIBRARY {p}: {len(new)} own sounds, {len(out) - len(new)} of the kit"); return out


def check(series):
    p = folder(series) + "/library.json"
    if not os.path.exists(p): return ["there is no library.json"]
    old = {k: v for k, v in M.J(p)["sounds"].items() if v.get("sha256")}; new = files(series)
    return [f"{k}: the file is gone" for k in old if k not in new] + [f"{k}: not in the list yet" for k in new if k not in old] + [f"{k}: the file changed" for k in old if k in new and new[k]["sha256"] != old[k]["sha256"]]


def main(a):
    if not a or a[0].startswith("-"): sys.exit(__doc__)
    if "--check" in a: B = check(a[0]); print("\n".join(B) or "LIBRARY OK"); return 1 if B else 0
    if "--find" in a:
        for k, v in M.J(folder(a[0]) + "/library.json")["sounds"].items():
            if all(w.lower() in f"{k} {v.get('about', '')}".lower() for w in a[a.index("--find") + 1:]): print(f"{k:22} {v.get('seconds', 'kit'):>5}  {' '.join(v.get('used_in', []))}  {v.get('about', '')}")
        return 0
    index(a[0]); return 0


if __name__ == "__main__": sys.exit(main(sys.argv[1:]))

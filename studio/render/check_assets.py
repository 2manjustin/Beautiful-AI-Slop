"""Checks that the pictures and the render code in this repository are still the originals.

    python studio/render/check_assets.py              all lists
    python studio/render/check_assets.py LIST.json    one list

A list is `studio/render/SOURCES.json` (code) or `projects/<slug>/look/ASSETS.json` (pictures). For every entry it checks:
the file exists, size and sha256 are right, and it is byte for byte the same as its original in `migration/inbox/` (when that is there).
It also reports files in the listed folders that no list mentions. Standard Python only; it changes nothing. Exit code 1 = a problem."""
import glob, hashlib, json, os, sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def sha(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def check(list_path):
    with open(list_path, encoding="utf-8") as f:
        data = json.load(f)
    bad, compared, no_original, seen = [], 0, 0, set()
    for a in data["files"]:
        p = os.path.join(ROOT, a["path"])
        if a["path"] in seen:
            bad.append(f"listed twice: {a['path']}")
        seen.add(a["path"])
        if not os.path.isfile(p):
            bad.append(f"missing: {a['path']}")
            continue
        s = sha(p)
        if os.path.getsize(p) != a["size_bytes"] or s != a["sha256"]:
            bad.append(f"changed: {a['path']}")
        o = os.path.join(ROOT, a["original"])
        if not os.path.isfile(o):
            no_original += 1
        elif sha(o) != s:
            bad.append(f"not the same as its original: {a['path']}  <-  {a['original']}")
        else:
            compared += 1
    skip = set(data.get("own_files", []))
    for folder in data["folders"]:
        for base, dirs, names in os.walk(os.path.join(ROOT, folder)):
            dirs[:] = [d for d in dirs if d != "__pycache__"]
            for n in names:
                rel = os.path.relpath(os.path.join(base, n), ROOT).replace("\\", "/")
                if rel not in seen and rel not in skip:
                    bad.append(f"not in the list: {rel}")
    name = os.path.relpath(list_path, ROOT).replace("\\", "/")
    print(f"{name}: {len(data['files'])} files, {compared} equal to their originals, {no_original} without an original here, {len(bad)} problems")
    for b in bad:
        print("  " + b)
    return not bad


if __name__ == "__main__":
    lists = sys.argv[1:] or [os.path.join(ROOT, "studio", "render", "SOURCES.json")] + sorted(glob.glob(os.path.join(ROOT, "projects", "*", "look", "ASSETS.json")))
    results = [check(os.path.abspath(p)) for p in lists]
    sys.exit(0 if all(results) else 1)

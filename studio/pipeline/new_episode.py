"""new_episode.py SERIES/EP [--title "TITLE"]   makes projects/SERIES/episodes/EP with a blank settings file (config.json) that explains every field.
Other blank files (script, plan ...) are copied from the first folder in projects/_template/episodes, when they are not there yet. Never overwrites anything."""
import glob, json, os, re, shutil, sys
sys.dont_write_bytecode = True; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)) + "/lib")
import machine


def main(ref, title=None):
    q = [x for x in machine.slash(ref).split("/") if x not in ("projects", "episodes", "")]
    if len(q) != 2 or not all(re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_-]*", x) for x in q): machine.stop("write series/episode with letters, digits and - only, for example my-series/ep05")
    root = machine.get("projects_root"); series, ep = q; to = f"{root}/{series}/episodes/{ep}"
    if not os.path.isdir(f"{root}/{series}"): machine.stop(f"there is no series {root}/{series}. Make it first by copying {root}/_template")
    if os.path.exists(to + "/config.json"): machine.stop(f"{to}/config.json already exists, nothing was changed")
    t = open(machine.PIPE + "/templates/episode_config.json", encoding="utf-8").read(); n = re.search(r"\d+", ep)
    if n: t = t.replace('"TODO number"', str(int(n[0])))
    if title: t = t.replace('"TODO title"', json.dumps(title, ensure_ascii=False))
    json.loads(t); os.makedirs(to, exist_ok=True)
    for d in sorted(glob.glob(f"{root}/_template/episodes/*/"))[:1]:
        for f in sorted(os.listdir(d)):
            if f == "config.json" or os.path.exists(f"{to}/{f}"): continue
            (shutil.copytree if os.path.isdir(d + f) else shutil.copy)(d + f, f"{to}/{f}"); print(f"  copied {f}")
            if f == "README.md":      # the blank page says "Episode 1: <title>"
                s = open(f"{to}/{f}", encoding="utf-8").read(); s = re.sub(r"Episode \d+", f"Episode {int(n[0])}", s, count=1) if n else s
                with open(f"{to}/{f}", "w", encoding="utf-8") as h: h.write(s.replace("<title>", title) if title else s)
    with open(to + "/config.json", "x", encoding="utf-8") as f: f.write(t)
    print(f"made {to}/config.json\nnow: put in the script's lines and the shots, then run  check_config.py {series}/{ep}\nalso add the episode to {root}/{series}/STATE.json")


if __name__ == "__main__":
    a = sys.argv[1:]; title = None
    if "--title" in a: k = a.index("--title"); title = a[k + 1] if len(a) > k + 1 else sys.exit(__doc__); del a[k:k + 2]
    if len(a) != 1 or a[0].startswith("-"): sys.exit(__doc__)
    main(a[0], title)

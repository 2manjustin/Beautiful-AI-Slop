"""Says which Blender helper modules the render code needs and which of them this computer has.

    python studio/render/check_modules.py [more folders ...]

Give the folder that holds the full kits (on the user's PC) as an extra folder. It only reads files; Blender is not needed.
It checks two things: every imported module is found, and every name used from it exists there. It cannot say that a render looks right.
Exit code 1 = something is missing."""
import ast, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
OUTSIDE = {"bpy", "bpy_extras", "bmesh", "mathutils", "numpy", "PIL", "zstandard"}
FOLDERS = ["kits", "look", "tools", "covers", "review", "base_older"]


def tree(path):
    with open(path, encoding="utf-8") as f:
        return ast.parse(f.read(), path)


def names(t):
    out = set()
    for n in ast.walk(t):
        if isinstance(n, (ast.FunctionDef, ast.ClassDef)):
            out.add(n.name)
        elif isinstance(n, ast.Name) and isinstance(n.ctx, ast.Store):
            out.add(n.id)
        elif isinstance(n, (ast.Import, ast.ImportFrom)):
            out |= {(a.asname or a.name).split(".")[0] for a in n.names}
    return out


def main(extra):
    have, where = {}, {}
    for folder in extra + [os.path.join(HERE, f) for f in FOLDERS]:      # an extra folder wins over base_older
        for base, dirs, files in os.walk(folder):
            dirs[:] = [d for d in dirs if d != "__pycache__"]
            for f in files:
                if f.endswith(".py") and f[:-3] not in where:
                    where[f[:-3]] = os.path.join(base, f)
    missing, absent = {}, {}
    for folder in FOLDERS[:-1]:
        for f in sorted(os.listdir(os.path.join(HERE, folder))):
            if not f.endswith(".py"):
                continue
            t, alias, user = tree(os.path.join(HERE, folder, f)), {}, f"{folder}/{f}"
            used = set()
            for n in ast.walk(t):
                if isinstance(n, ast.Import):
                    for a in n.names:
                        alias[a.asname or a.name] = a.name.split(".")[0]
                elif isinstance(n, ast.ImportFrom) and n.module:
                    m = n.module.split(".")[0]
                    alias[m] = m
                    used |= {(m, a.name) for a in n.names if a.name != "*"}
            for n in ast.walk(t):
                if isinstance(n, ast.Attribute) and isinstance(n.value, ast.Name) and n.value.id in alias:
                    used.add((alias[n.value.id], n.attr))
            for m in set(alias.values()):
                if m not in where and m not in OUTSIDE and m not in sys.stdlib_module_names:
                    missing.setdefault(m, set()).add(user)
            for m, a in used:
                if m in where and m not in sys.stdlib_module_names and not a.startswith("__"):
                    have.setdefault(m, names(tree(where[m])))
                    if a not in have[m]:
                        absent.setdefault(f"{m}.{a}", set()).add(user)
    for title, d in (("Modules not found", missing), ("Found, but this version lacks", absent)):
        print(f"{title}: {len(d)}")
        for k in sorted(d):
            print(f"  {k}   needed by {', '.join(sorted(d[k]))}")
    return not missing and not absent


if __name__ == "__main__":
    sys.exit(0 if main([os.path.abspath(p) for p in sys.argv[1:]]) else 1)

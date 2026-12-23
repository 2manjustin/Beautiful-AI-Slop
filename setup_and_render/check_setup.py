"""check_setup.py - is this computer ready to render from this repository? Works on Windows and Mac. Never renders, changes nothing.

    python check_setup.py            normal check
    python check_setup.py --exact    also compares the content of every kit file (slower)
Run it with the Python that has bpy installed (see SETUP.md). Ends with code 0 when everything needed is there, otherwise 1.
OK = fine.  MISSING = has to be repaired.  NOTE = works without it, or only some jobs need it.
"""
import hashlib, importlib.metadata as md, os, platform, re, shutil, subprocess, sys

sys.dont_write_bytecode = True
H = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(H); KIT = os.path.join(ROOT, "blender-kit", "E4", "shots", "kit"); LIST = os.path.join(H, "kit_files.txt")
MAC = platform.system() == "Darwin"; bad = []


def ok(what, more=""): print(f"OK       {what:<26}{more}")
def note(what, more=""): print(f"NOTE     {what:<26}{more}")
def miss(what, more=""): bad.append(what); print(f"MISSING  {what:<26}{more}")


def run(cmd, t=60):
    try: p = subprocess.run(cmd, capture_output=True, text=True, errors="replace", timeout=t); return p.returncode, p.stdout + p.stderr
    except (OSError, subprocess.TimeoutExpired) as e: return 1, repr(e)


def python():
    v = platform.python_version(); (ok if sys.version_info[:2] == (3, 13) else miss)("Python 3.13", f"this is {v} at {sys.executable}")
    if sys.prefix == sys.base_prefix: note("own environment (venv)", "you are using the system Python; SETUP.md step 3 makes a separate one")


def packages():
    need = True
    for line in open(os.path.join(H, "requirements.txt"), encoding="utf-8"):
        if line.startswith("# ---"): need = "RENDER" in line
        m = re.match(r"([\w.-]+)==([\w.]+)", line)
        if not m: continue
        name, want = m.groups()
        try: have = md.version(name)
        except md.PackageNotFoundError: (miss if need else note)(name, f"not installed, tested version is {want}"); continue
        if have == want: ok(name, have)
        elif name == "bpy": miss(name, f"{have} is installed, the scenes were made with {want}")
        else: note(name, f"{have} is installed, tested version is {want}")


def programs():
    for n, need in (("ffmpeg", True), ("ffprobe", True), ("bash", False), ("ssh", False)):
        p = shutil.which(n)
        if not p: (miss if need else note)(n, "not found in PATH" + ("" if need else "; only needed for the queue scripts or a second computer")); continue
        if need: k, t = run([p, "-version"]); (miss(n, f"found but does not start: {p}") if k else ok(n, f"{t.split()[2] if len(t.split()) > 2 else ''} at {p}"))
        else: ok(n, p)


def card():
    if MAC:
        k, t = run(["sysctl", "-n", "machdep.cpu.brand_string"]); chip = t.strip()
        (ok if not k and "Apple" in chip else miss)("graphics (Apple chip)", chip or "could not be read")
    else:
        k, t = run(["nvidia-smi", "--query-gpu=name,driver_version,memory.total,memory.free", "--format=csv,noheader"])
        if k: miss("NVIDIA card", "nvidia-smi does not answer; install the NVIDIA driver")
        for l in ([] if k else t.strip().splitlines()):
            ok("NVIDIA card", l); m = re.findall(r"(\d+) MiB", l)
            if len(m) == 2 and int(m[0]) < 8000: note("graphics memory", "the project was only tested with 8 GB")
    # ask Blender itself in a second program, so that a crash there cannot stop this check
    code = ("import bpy; p=bpy.context.preferences.addons['cycles'].preferences; p.compute_device_type='%s'; p.get_devices(); "
            "print('CARD', bpy.app.version_string, [d.name for d in p.devices if d.type=='%s'])" % (("METAL",) * 2 if MAC else ("OPTIX",) * 2))
    try: md.version("bpy")
    except md.PackageNotFoundError: return
    k, t = run([sys.executable, "-c", code], 120); m = re.search(r"CARD (\S+) (\[.*\])", t)
    if not m: miss("Blender starts", t.strip().splitlines()[-1][:150] if t.strip() else "no answer")
    elif m[2] == "[]": miss("Blender sees the card", f"Blender {m[1]} starts, but finds no {'Metal' if MAC else 'OptiX'} card")
    else: ok("Blender sees the card", f"Blender {m[1]}, {m[2]}")


def kit():
    if not os.path.isdir(KIT): return miss("figure and set kit", KIT)
    if not os.path.isfile(LIST): return miss("kit_files.txt", "the list to compare with is gone")
    gone, other, n = [], [], 0
    for l in open(LIST, encoding="utf-8"):
        if l.startswith("#") or not l.strip(): continue
        sha, size, rel = l.rstrip("\n").split(" ", 2); p = os.path.join(KIT, *rel.split("/")); n += 1
        if not os.path.isfile(p): gone.append(rel); continue
        if os.path.getsize(p) != int(size) or "--exact" in sys.argv and hashlib.sha256(open(p, "rb").read()).hexdigest()[:16] != sha: other.append(rel)
    if gone: miss("kit files", f"{len(gone)} of {n} are gone, first: {', '.join(gone[:4])}")
    else: ok("kit files", f"all {n} are there")
    if other: note("changed kit files", f"{len(other)} differ from the saved list, first: {', '.join(other[:4])}")
    elif not gone: ok("kit content", "every file has the saved " + ("content" if "--exact" in sys.argv else "size (use --exact to compare content)"))
    if not os.path.isfile(os.path.join(KIT, "studio_farm", "portable.py")): note("kit/studio_farm", "only the old studio.py needs it (SETUP.md, 'Only for the old programs')")
    if not any(os.path.isfile(os.path.join(KIT, *d, "ep1_clips.py")) for d in ((), ("skill", "scripts"))): note("kit/ep1_clips.py", "only the old studio_build.py uses it (SETUP.md, 'Only for the old programs')")


def scenes():
    d = os.path.join(ROOT, "blender-kit", "scenes"); F = [os.path.join(a, f) for a, _, c in os.walk(d) for f in c if f.endswith(".blend")]
    small = [f for f in F if os.path.getsize(f) < 1000]
    if not F: miss("scenes", d)
    elif small: miss("scenes", f"{len(small)} are far too small to be scenes; download the repository again")
    else: ok("scenes", f"{len(F)} .blend files (their pictures: render_one_frame.py SCENE --check)")


def rest():
    free = shutil.disk_usage(ROOT).free / 2**30; (ok if free >= 12 else note)("free disk space", f"{free:.0f} GB" + ("" if free >= 12 else "; the queue scripts wait below 12 GB"))
    f = "/System/Library/Fonts/Supplemental/Arial Bold.ttf" if MAC else os.path.join(os.environ.get("WINDIR", "C:/Windows"), "Fonts", "arialbd.ttf")
    (ok if os.path.isfile(f) else note)("Arial Bold font", f)
    if MAC:
        have = {n for d in ("/Library/Fonts", os.path.expanduser("~/Library/Fonts")) for _, _, c in os.walk(d) for n in c}; gone = [n for n in ("cambria.ttc", "cambriab.ttf", "arialbd.ttf", "georgiab.ttf") if n not in have]
        (miss if gone else ok)("fonts for the kit", "run  python setup_and_render/mac_fonts.py" if gone else "")


print(f"Checking {platform.system()} {platform.release()} {platform.machine()}, repository {ROOT}\n")
for step in (python, packages, programs, card, kit, scenes, rest):
    try: step()
    except Exception as e: miss(step.__name__, f"the check itself failed: {e!r}")
print("\n" + ("READY: everything needed is there." if not bad else f"NOT READY: {len(bad)} missing: {', '.join(bad)}")); sys.exit(1 if bad else 0)

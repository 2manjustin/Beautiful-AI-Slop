"""find_paths.py - searches the code of this repository for fixed paths of the old computer and writes the list into PATHS.md.
    python find_paths.py            writes PATHS.md again
    python find_paths.py --show     only prints how many there are
Changes no code. Looks at .py .sh .ps1 .bat .cmd .json .js .toml .yaml .patch files."""
import collections, os, re, sys
H = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(H)
EXT = (".py", ".sh", ".ps1", ".bat", ".cmd", ".json", ".js", ".toml", ".cfg", ".ini", ".yaml", ".yml", ".patch"); OWN = {"setup_and_render/" + x for x in ("find_paths.py", "check_setup.py", "render_one_frame.py", "mac_fonts.py")}
PAT = re.compile(r"""\b(?:[CD]):[\\/]+(?:AI slop for claude|Program Files)?[^"'`<>|*?\n;,)\s]*(?:(?<=OneDrive/Desktop/AI) slop for claude[^"'`<>|*?\n;,)\s]*)?"""
                 r"""|(?<![\w.}\])~*$:/-])/(?:c|d)/(?:AI slop for claude)?[^"'`<>|*?\n;,)\s]*|(?<![\w.}\])~*$:/-])/(?:Users|Applications|home|opt|tmp|Library|mnt|System)/[^"'`<>|*?\n;,)\s]*|~/[\w.][\w./-]*|\$HOME/[^\s"'`;)}]*""")
# first rule that fits: (pattern, short key, what it is, what to change it to)
RULES = [
    (r"brick-sitcom/venv|Python31\d/python", "VENV", "The Python with Blender inside, on the old PC", "The Python of your own venv (SETUP.md step 3). In Python code: `sys.executable`"),
    (r"brick-sitcom/(models|chatterbox)|\.cache/whisper", "MODELS", "Folder of voice or listening models. Not in this repository", "Where you keep the models. Kokoro: set the environment variable `BRICK_MODELS`. Not needed for pictures"),
    (r"my_episode|D:/brick/", "EXAMPLE", "Only an example in the instructions", "Your own folder"),
    (r"scratchpad/swarm|/tmp/claude", "TEMP", "Old work folder in the temporary folder of drive C. Windows may delete it; a new computer does not have it", "Your own work folder. For kit files: `blender-kit/E4/shots/kit`; for `gpu.sh`/`cpu.sh`: `setup_and_render/queue`; for `studio_farm`: `setup_and_render/studio_farm`"),
    (r"Fonts/|/Fonts", "FONT", "A Windows or Mac system font", "On Windows leave it. On a Mac first run `setup_and_render/mac_fonts.py`; it solves this for most files. Otherwise: `/System/Library/Fonts/Supplemental/` (`Arial Bold.ttf`, `Georgia Bold.ttf`, `Times New Roman Bold.ttf`, `Comic Sans MS Bold.ttf`). Microsoft YaHei and Segoe UI are not on a Mac: choose another font and look at the result"),
    (r"look4/(E\d_v\d|E\d)/finals|look4/E\d_v\d/s\d", "FRAMES", "Finished pictures of an old episode. Not in this repository on purpose", "The `finals/SHOT/graded` folder of your own new episode"),
    (r"VoiceStudio|/voices?/|mad_mix|\.wav", "VOICE", "A voice file of an old episode. Not in this repository on purpose", "The voice files of your own new episode"),
    (r"quality_benchmark", "BENCH", "The minimum-quality picture", "`blender-kit/quality_benchmark` in this repository"),
    (r"look4|AI slop for claude/render_work", "WORK", "Work folder of an old episode on drive D", "Your own work folder. The matching code is in `blender-kit/scripts/beauty`, `render_farm3` or `shot_examples`"),
    (r"AI slop for claude", "PROJECT", "The old project folder", "The folder of this repository, or your own project folder"),
    (r"OpenSSH|Git/bin/bash|Git/usr", "PROGRAM", "A program at its normal Windows place", "Leave it if the program is there, otherwise its place on your computer"),
    (r"Applications/Blender", "MACBLENDER", "The Blender app at its normal Mac place", "Leave it (version 5.3.1)"),
    (r"\.ssh/", "SSHKEY", "The normal place of a login key. Only a text, no key is in the repository", "Leave it"),
    (r"^[CD]:[\\/]+$|^/d/?$", "DRIVE", "Only the drive, used to measure free space", "The drive you work on"),
    (r".", "OTHER", "Something else", "Look at the line and choose your own folder"),
]


def scan():
    rows = []
    for d, ds, fs in os.walk(ROOT):
        ds[:] = sorted(x for x in ds if x not in (".git", "__pycache__", "migration", "projects"))   # these two are history and notes, not programs
        for f in sorted(fs):
            p = os.path.join(d, f); rel = os.path.relpath(p, ROOT).replace("\\", "/")
            if not f.lower().endswith(EXT) or rel in OWN or os.path.getsize(p) > 5e6: continue
            for i, l in enumerate(open(p, encoding="utf-8", errors="replace"), 1):
                for m in PAT.finditer(l):
                    t = re.sub(r"[\\/]+", "/", m.group(0)).rstrip(".:"); rows.append((rel, i, t, next(k for q, k, *_ in RULES if re.search(q, t))))
    return rows


def main():
    R = scan(); n = collections.Counter(r[3] for r in R); files = collections.Counter(r[0] for r in R); tops = collections.Counter(r[0].split("/")[0] for r in R)
    print(len(R), "places in", len(files), "files", dict(n), dict(tops))
    if "--show" in sys.argv: return
    o = ["# Fixed paths in the code", "", f"Much of the code was written on one PC and names its folders directly. This list shows every place: {len(R)} places in {len(files)} files.",
         "Folders searched: " + ", ".join(f"`{x}`" for x in sorted(os.listdir(ROOT)) if os.path.isdir(os.path.join(ROOT, x)) and x not in (".git", "migration", "projects")) + ". Made by `python find_paths.py`; run it again after changes.", "",
         "## How to use this list", "", "1. You do not have to repair everything. Repair the file you want to run.", "2. Find the file below. The key in the last column tells you what to put there.", "3. Write paths with `/`, also on Windows. Put quotes around paths with spaces.",
         "4. Files under `shot_examples` are examples to read. They will not run on another computer without more work: they also expect neighbour folders of the old episodes.", "", "## What each key means", "", "| Key | Places | Points to | Change it to |", "|---|---|---|---|"]
    o += [f"| {k} | {n[k]} | {a} | {b} |" for _, k, a, b in RULES if n[k]]
    o += ["", "## Which files matter first", "", "| File | Places |", "|---|---|"] + [f"| `{f}` | {c} |" for f, c in files.most_common() if "shot_examples" not in f]
    o += ["", "## Every place", "", "| File | Line | Path in the code | Key |", "|---|---|---|---|"]
    o += [f"| `{f}` | {i} | `{t.replace('|', '/')[:150]}` | {k} |" for f, i, t, k in R]
    open(os.path.join(H, "PATHS.md"), "w", encoding="utf-8", newline="\n").write("\n".join(o) + "\n")


if __name__ == "__main__": main()

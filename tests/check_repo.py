"""One check for the whole repository. No network, no GPU, no paid tools; only Python 3.10+ (git and bash are used when present).
Run: python3 tests/check_repo.py [--root FOLDER]     exit 0 = no failures. WARN lines do not fail."""
import ast, csv, glob, hashlib, json, os, re, shutil, subprocess, sys, warnings
warnings.simplefilter("ignore")
ROOT = os.path.abspath(sys.argv[sys.argv.index("--root") + 1] if "--root" in sys.argv else os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
SKIP_DIRS = {".git", "build", "__pycache__", "node_modules", ".venv", "venv"}
ARCHIVE = ("migration/inbox/",)                       # read-only sources: stored exactly as they came
COPIES = ("projects/", "studio/render/")              # may hold byte-exact copies whose old paths point to the PC
VENDOR = (".claude/skills/last30days/",)             # program by someone else, kept as published: example links, addresses and names in it are not ours
TEXT = (".md", ".json", ".csv", ".py", ".sh", ".txt", ".srt", ".toml", ".yml", ".yaml", ".html")
SECRETS = {"private key": r"-----BEGIN [A-Z ]*PRIVATE KEY", "GitHub token": r"gh[pousr]_[A-Za-z0-9]{30,}|github_pat_\w{30,}",
           "cloud key": r"AKIA[0-9A-Z]{16}|AIza[0-9A-Za-z_-]{35}", "API key": r"\bsk-(?:ant-|proj-)?[A-Za-z0-9_-]{24,}|\bhf_[A-Za-z0-9]{30,}|xox[baprs]-[0-9A-Za-z-]{10,}",
           "password in code": r"(?i)(?:password|passwd|secret|api[_-]?key|auth[_-]?token)[\"']?\s*[:=]\s*[\"'][A-Za-z0-9+/_\-]{12,}[\"']", "login in a link": r"https?://[^/\s:@]+:[^/\s@]+@"}
PERSONAL = {"email address": r"[A-Za-z0-9._%+-]+@(?:gmail|outlook|hotmail|yahoo|icloud|proton)\.[a-z.]+", "private IP": r"\b(?:192\.168|10\.\d{1,3})\.\d{1,3}\.\d{1,3}\b"}
fails, warns, counts = [], [], {}
fail = lambda what, msg: fails.append((what, msg))
warn = lambda what, msg: warns.append((what, msg))


def files():
    for d, sub, names in os.walk(ROOT):
        sub[:] = [s for s in sub if s not in SKIP_DIRS and os.path.relpath(os.path.join(d, s), ROOT).replace("\\", "/") != "pipeline/work"]   # pipeline/work: files of running renders
        for n in names: yield os.path.relpath(os.path.join(d, n), ROOT).replace("\\", "/")


ALL = sorted(files()); LIVE = [f for f in ALL if not f.startswith(ARCHIVE)]
read = lambda f: open(os.path.join(ROOT, f), encoding="utf-8-sig", errors="replace").read()


def syntax():
    bash = shutil.which("bash")
    for f in LIVE:
        try:
            if f.endswith(".py"): ast.parse(read(f))
            elif f.endswith(".json"): json.loads(read(f))
            elif f.endswith(".jsonl"): [json.loads(x) for x in read(f).splitlines() if x.strip()]
            elif f.endswith(".csv"):
                rows = list(csv.reader(read(f).splitlines(True)))
                if rows and any(len(r) != len(rows[0]) for r in rows if r): fail("syntax", f"{f}: rows of different length")
            elif f.endswith(".sh") and bash:
                p = subprocess.run([bash, "-n"], input=read(f).replace("\r", ""), text=True, capture_output=True)
                if p.returncode: fail("syntax", f"{f}: {p.stderr.strip()[:120]}")
        except Exception as e: fail("syntax", f"{f}: {str(e)[:140]}")


def references():
    tops = {f.split("/")[0] for f in ALL} | {".claude"}; n = 0
    for f in (x for x in LIVE if x.endswith(".md") and "/chat-recovery/files/" not in x and "/originals/" not in x and not x.startswith(VENDOR)):
        text = re.sub(r"(?s)```.*?```", "", read(f))
        for m in re.finditer(r"\]\(([^)\s]+)\)", text):
            t = m[1].split("#")[0]
            if not t or re.match(r"[a-z]+:", t): continue
            n += 1
            if not os.path.exists(os.path.normpath(os.path.join(ROOT, os.path.dirname(f), t))): fail("broken link", f"{f} -> {t}")
        if f.startswith("migration/"): continue           # history: names branches and files on the PC as they were
        for m in re.finditer(r"`([^`\n]+)`", text):
            t = m[1].strip().rstrip("/")
            if t.split("/")[0] not in tops or "/" not in t or re.search(r"[<>*{}\s$|…]|NN|\.\.\.", t): continue
            t = re.sub(r":\d+$", "", t.split("#")[0]); n += 1
            if not os.path.exists(os.path.join(ROOT, t)) and not re.search(r"machine\.local\.json|/build(/|$)|takes(/|$)", t): fail("path does not exist", f"{f} -> {t}")
    counts["references checked"] = n


def skills():
    names = {}; found = [f for f in LIVE if re.fullmatch(r"\.claude/skills/[^/]+/SKILL\.md", f)]; counts["skills"] = len(found)
    if not found: fail("skills", "no skills found in .claude/skills")
    for f in LIVE:
        if f.endswith("SKILL.md") and f not in found: fail("skills", f"{f}: a SKILL.md outside .claude/skills")
    for f in found:
        t = read(f); m = re.match(r"---\n(.*?)\n---\n", t, re.S)
        if not m: fail("skills", f"{f}: no frontmatter"); continue
        g = lambda k: (re.search(rf"(?m)^{k}:\s*(.+)$", m[1]) or [0, ""])[1].strip().strip("\"'"); name, desc = g("name"), g("description")
        if name != f.split("/")[2]: fail("skills", f"{f}: name '{name}' is not the folder name")
        if not 40 <= len(desc) <= 1024: fail("skills", f"{f}: description has {len(desc)} characters")
        if name in names: fail("skills", f"{name}: defined twice")
        names[name] = 1
        if t.count("\n") > 120: warn("context", f"{f}: {t.count(chr(10))} lines")


def context():
    p = os.path.join(ROOT, "CLAUDE.md")
    if not os.path.exists(p): return fail("context", "CLAUDE.md is missing")
    t = read("CLAUDE.md"); counts["CLAUDE.md characters"] = len(t)
    if len(t) > 7000: fail("context", f"CLAUDE.md is {len(t)} characters, limit 7000")
    if re.search(r"(?m)^\s*@\S+", t): fail("context", "CLAUDE.md imports files automatically")
    for f in ALL:
        b = os.path.basename(f)
        if f.startswith("migration/") and (b in ("CLAUDE.md", "CLAUDE.local.md", "AGENTS.md", ".mcp.json") or "/.claude/" in f): fail("archive becomes active", f)


def privacy():
    for f in ALL:
        if not f.endswith(TEXT): continue
        t = read(f)
        for k, r in SECRETS.items():
            if re.search(r, t) and not (k == "password in code" and f.startswith(VENDOR)): fail("possible secret", f"{f}: {k}")
        for k, r in PERSONAL.items():
            if re.search(r, t) and not f.startswith(VENDOR): fail("personal data", f"{f}: {k}")
        if not f.startswith(ARCHIVE + COPIES) and re.search(r"Users[/\\]+(?!<|\$|%|you|YOU|\.)[A-Za-z]+[/\\]", t): warn("Windows user name in a path", f)


def big_and_same():
    size = 0; seen = {}
    for f in ALL:
        n = os.path.getsize(os.path.join(ROOT, f)); size += n
        if n > 50 * 2**20: fail("file size", f"{f}: {n / 2**20:.0f} MB")
        elif n > 10 * 2**20: warn("file size", f"{f}: {n / 2**20:.0f} MB")
    for f in LIVE:
        p = os.path.join(ROOT, f); n = os.path.getsize(p)
        if n < 400 or f.startswith("projects/_template") or "/parts/" in f: continue
        if f.startswith("blender-kit/") and f.endswith(".png"): continue      # talking faces repeat the same picture on purpose
        h = hashlib.sha256(open(p, "rb").read()).hexdigest()
        if h in seen: warn("same file twice", f"{f} = {seen[h]}")
        seen.setdefault(h, f)
    for f in ALL:
        if re.search(r"^projects/[^/]+/episodes/.*/\d{4}\.png$", f) and tracked(f): fail("rendered frames in git", f); break
    counts["files"] = len(ALL); counts["MB"] = round(size / 2**20)


def tracked(f):
    return not shutil.which("git") or subprocess.run(["git", "-C", ROOT, "check-ignore", "-q", f]).returncode != 0


def inbox():
    want = os.path.join(ROOT, "migration/ledger/INBOX_TREES.json")
    if not shutil.which("git") or not os.path.exists(want): return warn("inbox", "not compared with its recorded git trees")
    for name, tree in json.load(open(want)).items():
        p = subprocess.run(["git", "-C", ROOT, "rev-parse", f"HEAD:migration/inbox/{name}"], capture_output=True, text=True)
        if p.returncode: warn("inbox", f"{name}: no git history here, not compared")
        elif p.stdout.strip() != tree: fail("inbox", f"{name} differs from the exported original")
    p = subprocess.run(["git", "-C", ROOT, "status", "--porcelain", "migration/inbox"], capture_output=True, text=True)
    if p.stdout.strip(): fail("inbox", "uncommitted changes in migration/inbox")


def sub(name, *cmd):
    if not os.path.exists(os.path.join(ROOT, cmd[0])): return fail(name, f"{cmd[0]} is missing")
    p = subprocess.run([sys.executable, *cmd], cwd=ROOT, capture_output=True, text=True)
    if p.returncode: fail(name, (p.stdout + p.stderr).strip()[-700:])


def main():
    for step in (syntax, references, skills, context, privacy, big_and_same, inbox): step()
    sub("ledger", "migration/ledger/build_ledger.py", "--check")
    sub("assets", "studio/render/check_assets.py")
    sub("production state", "projects/check_state.py")
    for k, m in warns: print(f"WARN  {k}: {m}")
    for k, m in fails: print(f"FAIL  {k}: {m}")
    print("; ".join(f"{k} {v}" for k, v in counts.items())); print(f"REPOSITORY CHECK: {'FAIL' if fails else 'OK'}, {len(fails)} failures, {len(warns)} warnings"); sys.exit(bool(fails))


if __name__ == "__main__": main()

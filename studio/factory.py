"""factory.py: several episodes at once. Everything that can run side by side does; the graphics card takes one job at a time, the episode with the earliest date first.

  factory.py new SERIES/EP --work FOLDER [--due 2026-12-30]   writes the step list projects/SERIES/episodes/EP/factory.json (edit it freely)
  factory.py status [SERIES/EP ..]                            what is done, what runs next, what waits for whom
  factory.py run SERIES/EP SERIES/EP .. [--place pc|cloud]    works until nothing more can be done here. Start it again at any time, finished steps are skipped
  factory.py ok SERIES/EP STEP --words "the user's own words" records what the user said (only what the user really wrote)
  factory.py grade SERIES/EP STEP 8.5 --by "who"              records an outside grade; under 8 does not open the gate
Without names, status and run take every episode that has a factory.json and is not finished.

It never posts, spends or approves anything. One episode that fails does not stop the others. A file FACTORY/HOLD (FACTORY = setting factory_root) lets running steps end and starts no new ones.

A step in factory.json: {"id", "run": [command ..], "after": [step ids], "lane": "cpu" | "card", "place": "pc" | "cloud" | "any", "in": [files it needs, a change makes it out of date], "also": [the same, but they may be missing], "out": [files it must leave],
"each": "list.txt" (one run per line: {first} = its first word, {id} = that word up to ":", "{rest..}" = the other words), "minutes": most time it may take, "env": {..}} or a gate {"id", "gate": "user" | "grade", "after", "in", "ask": "question"}.
A step is done when it ended well with the same command and the same "in" files and its "out" files are there. A step of the other place counts as done here as soon as its "out" files have arrived."""
import argparse, glob, hashlib, json, os, re, shutil, signal, subprocess, sys, time
H = os.path.dirname(os.path.abspath(__file__)).replace("\\", "/"); sys.dont_write_bytecode = True; sys.path[:0] = [H + "/pipeline/lib"]
import machine
LANES = {"card": 1, "cpu": 2}; FREE_GB = 12; PASS = 8.0


def root(): return machine.get("factory_root") or H + "/pipeline/build/factory"


def save(p, d):
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p + ".part", "w", encoding="utf-8") as f: f.write(json.dumps(d, indent=1, ensure_ascii=False))
    os.replace(p + ".part", p)


def read(p, other=None):
    if not os.path.exists(p): return {} if other is None else other
    with open(p, encoding="utf-8-sig") as f:
        try: return json.load(f)
        except ValueError as e: machine.stop(f"{p} is not valid JSON: {e}")


def fingerprint(files):
    """contents of small files, size and time of big ones"""
    h = hashlib.sha256()
    for f in sorted(files):
        s = os.stat(f); h.update(os.path.basename(f).encode())
        if s.st_size > 8000000: h.update(f"{s.st_size} {s.st_mtime_ns}".encode())
        else:
            with open(f, "rb") as q: h.update(q.read())
    return h.hexdigest()[:20]


class Episode:
    def __init__(self, ref, place):
        self.project, series, self.name, self.config = machine.locate(ref); self.ref = f"{series}/{self.name}"; self.series, self.place = series, place; self.folder = os.path.dirname(self.config); self.file = self.folder + "/factory.json"
        if not os.path.exists(self.file): machine.stop(f"{self.ref} has no factory.json. Make one with: factory.py new {self.ref} --work FOLDER")
        self.d = read(self.file); self.due = self.d.get("due") or "9999"; self.gates = self.folder + "/factory_ok.json"; self.state = f"{root()}/{series}_{self.name}.{place}.json"; self.done = read(self.state); self.ok = read(self.gates)
        self.fill = dict(ref=self.ref, series=series, ep=self.name, config=self.config, episode=self.folder, project=self.project, studio=H, py=machine.slash(sys.executable), build=f"{machine.get('build_root')}/{series}/{self.name}", **{k: v for k, v in self.d.get("vars", {}).items()})
        for _ in range(3): self.fill = {k: self.put(v) for k, v in self.fill.items()}
        self.steps = []; ids = set()
        for s in self.d.get("steps", []):
            if not re.fullmatch(r"\w+", str(s.get("id"))) or s["id"] in ids: machine.stop(f"{self.file}: every step needs its own id of letters, digits and _ ({s.get('id')})")
            if bool(s.get("run")) == bool(s.get("gate")) or s.get("gate") not in (None, "user", "grade"): machine.stop(f"{self.file}: step {s['id']} needs either 'run' or 'gate' (user, grade)")
            if s.get("lane", "cpu") not in LANES or s.get("place", "any") not in ("pc", "cloud", "any"): machine.stop(f"{self.file}: step {s['id']} has an unknown lane or place")
            lost = [a for a in s.get("after", []) if a not in ids]
            if lost: machine.stop(f"{self.file}: step {s['id']} comes after {lost[0]}, which is not a step above it")
            ids.add(s["id"]); self.steps.append(s)

    def put(self, t, **more):
        return re.sub(r"\{(\w+)\}", lambda m: str({**self.fill, **more}.get(m[1], m[0])), t) if isinstance(t, str) else t

    def jobs(self, s):
        """[(key, {first, rest, id})]: one, or one per line of the list"""
        if not s.get("each"): return [(s["id"], {})]
        f = self.put(s["each"])
        if not os.path.exists(f): return None
        with open(f, encoding="utf-8") as q: L = [x.strip() for x in q if x.strip() and not x.startswith("#")]
        return [(f"{s['id']}:{re.split('[: ]', x)[0]}", dict(first=x.split()[0], rest=x.split()[1:], id=re.split("[: ]", x)[0])) for x in L] or None

    def command(self, s, v):
        c = []
        for a in s["run"]: c += v["rest"] if a == "{rest..}" else [self.put(a, **v)]
        lost = [x for x in c if re.search(r"\{\w+\}", x)]
        if lost: machine.stop(f"{self.file}: step {s['id']} uses {lost[0]}, which is not in 'vars'")
        return c

    def files(self, s, key, v):
        """-> (files found, patterns without a file)"""
        out, lost = [], []
        for p in s.get(key, []): p = self.put(p, **v); g = [machine.slash(x) for x in glob.glob(p, recursive=True)] if "*" in p else [p] * os.path.exists(p); out += g; lost += [p] * (not g)
        return out, lost

    def stamp(self, s, v): return hashlib.sha256(json.dumps([self.command(s, v) if s.get("run") else s["id"], fingerprint(self.files(s, "in", v)[0] + self.files(s, "also", v)[0])]).encode()).hexdigest()[:20]

    def here(self, s): return s.get("place", "any") in ("any", self.place)

    def job_done(self, s, k, v):
        if self.files(s, "out", v)[1]: return False
        if not self.here(s): return bool(s.get("out"))
        r = self.done.get(k, {}); return r.get("end") == 0 and r.get("stamp") == self.stamp(s, v)

    def look(self, s):
        """done | open | user | grade | place | list"""
        if s.get("gate"):
            r = self.ok.get(s["id"], {}); good = r.get("stamp") == self.stamp(s, {}) and (r.get("score", 0) >= PASS if s["gate"] == "grade" else bool(r.get("words"))); return "done" if good else s["gate"]
        J = self.jobs(s)
        if J is None: return "list"
        if all(self.job_done(s, k, v) for k, v in J): return "done"
        return "open" if self.here(s) else "place"

    def view(self):
        """{step id: state}, 'before' = an earlier step is not done"""
        out = {}
        for s in self.steps: out[s["id"]] = "done" if s.get("run") and not self.here(s) and self.look(s) == "done" else "before" if any(out[a] != "done" for a in s.get("after", [])) else self.look(s)
        return out

    def finished(self): return all(x == "done" for x in self.view().values())

    def ready(self):
        V = self.view(); return [(n, s, k, v) for n, s in enumerate(self.steps) if V[s["id"]] == "open" for k, v in self.jobs(s) if not self.job_done(s, k, v)]


def alive(pid):
    if os.name == "nt": return str(pid) in subprocess.run(["tasklist", "/FI", f"PID eq {pid}", "/NH"], capture_output=True, text=True).stdout
    try: os.kill(pid, 0)
    except OSError: return False
    try:
        with open(f"/proc/{pid}/stat") as f: return f.read().rsplit(")", 1)[1].split()[0] != "Z"      # ended, only its number is still listed
    except OSError: return True


def kill(p):
    """only the program we started, with its children"""
    if os.name == "nt": subprocess.run(["taskkill", "/PID", str(p.pid), "/T", "/F"], capture_output=True)
    else:
        try: os.killpg(p.pid, signal.SIGKILL)
        except ProcessLookupError: pass
    p.wait()


def tail(f, n=6):
    try:
        with open(f, encoding="utf-8", errors="replace") as q: return [x.rstrip()[:300] for x in q.readlines() if x.strip()][-n:]
    except OSError: return []


def start(E, s, k, v):
    c = E.command(s, v); log = f"{root()}/logs/{E.series}_{E.name}/{k.replace(':', '_')}.log"; os.makedirs(os.path.dirname(log), exist_ok=True); lost = E.files(s, "in", v)[1]
    if lost: return None, log, f"this file is missing: {lost[0]}"
    env = {**os.environ, "PYTHONUTF8": "1", "PYTHONDONTWRITEBYTECODE": "1", **{a: E.put(b, **v) for a, b in s.get("env", {}).items()}}
    with open(log, "w", encoding="utf-8") as f:
        f.write("RUN " + " ".join(c) + "\n"); f.flush()
        try: return subprocess.Popen(c, stdin=subprocess.DEVNULL, stdout=f, stderr=subprocess.STDOUT, env=env, cwd=E.put(s.get("cwd", E.folder), **v), start_new_session=os.name != "nt"), log, None
        except OSError as e: return None, log, str(e)


def run(Es, tick=.5):
    """-> 0 everything finished, 1 something failed, 2 waits for a person or the other place"""
    lanes = {**LANES, **({"cpu": int(machine.get("factory_cpu"))} if machine.get("factory_cpu") else {})}; lock = root() + "/lock.json"; old = read(lock)
    if old and old.get("pid") != os.getpid() and alive(old["pid"]): machine.stop(f"a factory is already running here since {old['at']} (program {old['pid']})")
    left = [n for n, i in old.get("live", {}).items() if alive(i)]
    if left: machine.stop(f"the last run was cut off, but these programs still work: {', '.join(left)}. Let them end, then start again (or delete {lock} if that is wrong)")
    begun = time.strftime("%Y-%m-%d %H:%M"); note = lambda: save(lock, dict(pid=os.getpid(), at=begun, live={f"{q[1].name} {q[3]}": q[0].pid for q in live.values()})); live = {}; note(); failed = {}; say = lambda *t: print(time.strftime("%H:%M:%S"), *t, flush=True); held = False
    try:
        for p in {E.project for E in Es}: machine.pause_warning(p)
        while True:
            for key, (p, E, s, k, v, stamp, log, t0) in list(live.items()):
                late = time.time() - t0 > 60 * s.get("minutes", 60)
                if p.poll() is None and not late: continue
                if p.poll() is None: kill(p)
                del live[key]; note(); code = "too long" if late and p.returncode else p.returncode; lost = E.files(s, "out", v)[1]
                if code == 0 and lost: code = f"left no {lost[0]}"
                E.done[k] = dict(end=code, stamp=stamp, seconds=round(time.time() - t0), at=time.strftime("%Y-%m-%d %H:%M"), log=log); save(E.state, E.done); say(f"{E.name:6} {k}:", "done" if code == 0 else f"FAILED ({code})", f"{time.time() - t0:.0f} s")
                if code != 0: failed[key] = [str(code), *tail(log)]
            held = os.path.exists(root() + "/HOLD"); few = shutil.disk_usage(root()).free < FREE_GB * 2 ** 30
            if not held and not few:
                todo = sorted(((E.due, i, n, E, s, k, v) for i, E in enumerate(Es) for n, s, k, v in E.ready() if (E.ref, k) not in live and (E.ref, k) not in failed), key=lambda q: q[:3])
                for _, _, _, E, s, k, v in todo:
                    lane = s.get("lane", "cpu")
                    if sum(q[2].get("lane", "cpu") == lane for q in live.values()) >= lanes[lane]: continue
                    stamp = E.stamp(s, v); p, log, bad = start(E, s, k, v)
                    if bad: failed[E.ref, k] = [bad]; say(f"{E.name:6} {k}: FAILED,", bad)
                    else: live[E.ref, k] = (p, E, s, k, v, stamp, log, time.time()); note(); say(f"{E.name:6} {k}: started ({lane})")
            if not live:
                if few and not held: say(f"STOP: less than {FREE_GB} GB free on the disk"); return 1
                if held or not any((E.ref, k) not in failed for E in Es for _, _, k, _ in E.ready()): break
            time.sleep(tick)
    except BaseException:
        for q in live.values(): kill(q[0])
        raise
    finally:
        if os.path.exists(lock): os.remove(lock)
    print(); status(Es)
    for (ref, k), t in failed.items(): print(f"\nFAILED {ref} {k}: " + "\n   ".join(t))
    if held: print("\nHOLD: no new step was started. Delete", root() + "/HOLD", "and start again")
    return 1 if failed else 0 if all(E.finished() for E in Es) else 2


def status(Es):
    WORD = dict(open="can run now", user="WAITS FOR THE USER", grade="WAITS FOR AN OUTSIDE GRADE", place="waits for the other computer", list="its list is not there yet")
    for E in sorted(Es, key=lambda e: e.due):
        V = E.view(); n = sum(x == "done" for x in V.values()); print(f"{E.ref}  {n} of {len(V)} steps done" + (f", due {E.due}" if E.due != "9999" else "") + ("  FINISHED" if n == len(V) else ""))
        for s in E.steps:
            x = V[s["id"]]
            if x in ("done", "before"): continue
            J = E.jobs(s) if s.get("run") else None; part = f" ({sum(E.job_done(s, k, v) for k, v in J)} of {len(J)})" if J and len(J) > 1 else ""; r = E.done.get(s["id"], {}); print(f"   {s['id']}: {WORD[x]}{part}" + (f". {E.put(s['ask'])}" if s.get("ask") else "") + (f". Last time it failed: {r['end']}, {r['log']}" if x == "open" and r.get("end") else ""))


def answer(E, step, **r):
    s = next((s for s in E.steps if s["id"] == step and s.get("gate")), None) or machine.stop(f"{E.ref} has no gate '{step}'"); want = "words" if s["gate"] == "user" else "score"
    if want not in r: machine.stop(f"gate '{step}' needs " + ("the user's own words: factory.py ok" if want == "words" else "an outside grade: factory.py grade"))
    V = E.view()
    if V[step] == "before": machine.stop(f"'{step}' cannot be answered yet, earlier steps are not done")
    if E.files(s, "in", {})[1]: machine.stop(f"what is to be judged is missing: {E.files(s, 'in', {})[1][0]}")
    E.ok[step] = dict(r, stamp=E.stamp(s, {}), at=time.strftime("%Y-%m-%d %H:%M")); save(E.gates, E.ok); print(f"{E.ref} {step}: " + ("open" if E.look(s) == "done" else f"stays closed, {PASS:g} or more is needed"))


def preset(ref, work, due):
    """the steps of a Leo episode with the tools of this repository. Episode-own programs (shot list, colour) are named in 'vars'"""
    _, _, _, config = machine.locate(ref); f = os.path.dirname(config) + "/factory.json"
    if os.path.exists(f): machine.stop(f"{f} exists already")
    d = json.load(open(H + "/pipeline/templates/factory.json", encoding="utf-8")); d["due"] = due; d["vars"]["work"] = machine.slash(work); save(f, d); print("WROTE", f, "\nCheck 'vars' in it, then: factory.py status", ref)


def main(a=None):
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); q = p.add_subparsers(dest="do", required=True)
    n = q.add_parser("new"); n.add_argument("ref"); n.add_argument("--work", required=True); n.add_argument("--due")
    for c in ("status", "run"): x = q.add_parser(c); x.add_argument("ref", nargs="*"); x.add_argument("--place", choices=("pc", "cloud"), default="pc" if os.name == "nt" else "cloud")
    o = q.add_parser("ok"); o.add_argument("ref"); o.add_argument("step"); o.add_argument("--words", required=True)
    g = q.add_parser("grade"); g.add_argument("ref"); g.add_argument("step"); g.add_argument("score", type=float); g.add_argument("--by", required=True)
    a = p.parse_args(a); place = "pc" if os.name == "nt" else "cloud"
    if a.do == "new": return preset(a.ref, a.work, a.due)
    if a.do == "ok": return answer(Episode(a.ref, place), a.step, words=a.words)
    if a.do == "grade": return answer(Episode(a.ref, place), a.step, score=a.score, by=a.by)
    R = a.ref or [f.replace("\\", "/").split("/")[-4] + "/" + f.replace("\\", "/").split("/")[-2] for f in sorted(glob.glob(f"{machine.get('projects_root')}/*/episodes/*/factory.json"))]; Es = [Episode(r, a.place) for r in R]; Es = Es if a.ref else [E for E in Es if not E.finished()]
    if not Es: print("no open episode has a factory.json"); return 0
    os.makedirs(root(), exist_ok=True); return status(Es) if a.do == "status" else run(Es)


if __name__ == "__main__": sys.exit(main())

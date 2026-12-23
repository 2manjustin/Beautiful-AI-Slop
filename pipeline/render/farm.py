"""farm.py : the render service. Any episode number. EP = 5 or ep05.

  farm.py EP release SHOT SCENE_FOLDER "who looked at it, when"    freeze a reviewed scene for the final
  farm.py EP serve go            render everything that is released, wait for the rest, end when every shot is finished
  farm.py EP run SHOT,SHOT go    only these shots
  farm.py EP status              one line per shot: is it really final, and if not, why
  farm.py EP finish SHOT         colour, video and check again
  farm.py EP repair SHOT SCENE_FOLDER RANGES "note" [SHIFT]    new frames for a part of a shot, for example 10-20,31
  farm.py EP aside SHOT          move a shot to finals/old (nothing is deleted)
  farm.py EP first SHOT 12,40    render only these frames at first;  farm.py EP rest SHOT = the others too
  farm.py EP link Mac            first look at a second computer

The last word "go" is your yes to use the graphics card. While it runs: a file finals/STOP ends it after the running batches,
finals/SHOT/HOLD keeps one shot back, finals/order.json = ["s3", "s1"] sets the order, finals/who.json = {"s3": "PC"} the computer."""
import re, shutil, subprocess, sys, threading, time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import farm_settings as settings
import paths, store
import bound_process as process
import computers, finals
from finals import Stop, name

ME = Path(__file__).resolve()


def ranges(text):
    """"10-12,31" -> [10, 11, 12, 31]"""
    out = []
    for q in text.split(","):
        m = re.fullmatch(r"(\d+)(?:-(\d+))?", q.strip())
        if not m:
            raise Stop(f"frames must look like 10-20,31 (got {text})")
        out += range(int(m[1]), int(m[2] or m[1]) + 1)
    return sorted(set(out))


class Shot:
    """a released shot (or a repair part of one) in the running service"""

    def __init__(self, key, rel, open_, by):
        self.key, self.rel, self.open, self.by = key, rel, open_, by
        self.code = finals.scene_code(rel)
        self.flying, self.side = {}, {}                  # frame -> computer; computer -> front or back
        self.fails, self.failed = 0, None


class Service:
    def __init__(self, n, only=None):
        self.n, self.dir = n, paths.finals(n)
        self.dir.mkdir(parents=True, exist_ok=True)
        self.want = settings.episode(n)
        self.order = [c for c in self.want if not only or c in only]
        self.S, self.state = {}, {}                      # state: shot -> (scene code, "final" / "look" / "failed", text)
        self.lk, self.finish_lock, self.match_lock = threading.RLock(), threading.Lock(), threading.Lock()
        self.finishing, self.threads, self.out, self.away, self.joins, self.quit = set(), {}, {}, {}, {}, False
        self.said, self.t0, self.idle = set(), time.time(), time.time()

    # -- small helpers
    def say(self, *x):
        print(time.strftime("%H:%M:%S"), *x, flush=True)

    def once(self, *x):
        if x not in self.said:
            self.said.add(x)
            self.say(*x)

    def stopped(self):
        return self.quit or (self.dir / "STOP").exists()

    def user_file(self, file, default):
        """order.json, who.json, skip.json ... are edited by hand: an unreadable one keeps its last good content."""
        x = store.load(file, default, last_good=True)
        if type(x) is not type(default):
            self.once("NOTE", file.name, "has the wrong form and is ignored")
            return default
        return x

    def parts(self):
        return self.user_file(self.dir / "parts.json", {})

    def skip(self, key):
        return set(self.user_file(self.dir / key / "skip.json", []))

    # -- what there is to do
    def scan(self):
        parts = self.parts()
        listed = self.order + [k for k, p in parts.items() if p["shot"] in self.order and not p.get("joined")]
        for key in [k for k in self.S if k not in listed and not self.S[k].flying]:
            del self.S[key]
        for key in listed:
            try:
                self.scan_one(key)
            except Exception as e:                       # one bad entry must not stop the others
                self.once("NOTE", key, "cannot be used now:", repr(e))

    def scan_one(self, key):
        d, x = self.dir / key, self.S.get(key)
        rel = store.load(d / "release.json")
        if x and x.flying:
            return
        if not rel:
            self.S.pop(key, None)
            return
        if x and x.code == finals.scene_code(rel):
            return
        if key in self.want and rel["frames"] != self.want[key]["frames"]:
            return self.once("STOP", key, f"was released with {rel['frames']} frames, the episode wants {self.want[key]['frames']}")
        if not (d / "pack" / f"{rel['code']}.blend").is_file() or finals.pack_code(d / "pack") != rel["pack"]:
            return self.once("STOP", key, "the frozen scene was changed or is not the released one")
        raw = d / "final_raw"
        if raw.is_dir() and any(raw.glob("*.png")) and store.load(d / "raw_code.json") != rel["code"]:
            return self.once("STOP", key, "holds frames of another build; first: aside")
        raw.mkdir(exist_ok=True)
        store.save(d / "raw_code.json", rel["code"])
        size, open_ = settings.farm()["size"], []
        for f in range(1, rel["frames"] + 1):
            p = raw / name(f)
            if finals.good(p, size):
                continue
            if p.exists():
                self.say(key, "frame", f, "is damaged and is made again; the old one is in", finals.to_old(self.n, p, f"{key}_damaged_{f:04d}").name)
            open_.append(f)
        self.S[key] = Shot(key, rel, open_, store.load(d / "by.json", {}, last_good=True))
        self.state.pop(key, None)

    def take(self, w, size):
        """Next batch for computer w: first a shot that is begun, in film order; the first computer from the front, the next from the back."""
        with self.lk:
            self.scan()
            who = self.user_file(self.dir / "who.json", {})
            order = self.user_file(self.dir / "order.json", []) + self.order + list(self.parts())

            def free(x):
                v = who.get(x.key)
                may = v is None or v == w or isinstance(v, list) and w in v
                if not may or x.failed or (self.dir / x.key / "HOLD").exists():
                    return []
                return [f for f in x.open if f not in self.skip(x.key)]
            todo = [(not (x.side or x.by), order.index(x.key), x.key) for x in self.S.values() if x.key in order and free(x)]
            if not todo:
                return None
            x = self.S[min(todo)[2]]
            q = free(x)
            if w not in x.side:
                x.side[w] = "back" if "front" in x.side.values() else "front"
                self.say(w, "takes shot", x.key, "from the", x.side[w] + ",", len(q), "of", x.rel["frames"], "frames open")
            B = q[:size] if x.side[w] == "front" else q[-size:]
            x.open = [f for f in x.open if f not in B]
            x.flying.update(dict.fromkeys(B, w))
            return x, B

    def give(self, w, x, B, blame=True, text=""):
        """Every frame of the batch comes back here: finished or open again. -> number of new frames"""
        d, size, missing = self.dir / x.key, settings.farm()["size"], []
        for f in B:
            p = d / "final_raw" / name(f)
            if not finals.good(p, size):
                missing.append(f)
                if p.exists():
                    try:
                        finals.to_old(self.n, p, f"{x.key}_damaged_{f:04d}")
                    except OSError as e:
                        self.say("NOTE", p.name, "could not be moved:", e)
        with self.lk:
            for f in B:
                x.flying.pop(f, None)
            x.open = sorted(set(x.open) | set(missing))
            x.by.update({str(f): w for f in B if f not in missing})
            made = len(B) - len(missing)
            store.save_soft(d / "by.json", x.by)
            x.fails = 0 if made else x.fails + bool(blame)
            if not made:
                x.side.pop(w, None)
            if x.fails >= settings.farm()["shot_tries"]:
                x.failed = f"{x.fails} batches in a row made no frame: {text}"
                self.say("WARNING", x.key, "is left out:", x.failed)
            self.say(x.key, w, f"{B[0]}-{B[-1]}", f"missing {missing}" if missing else "ok", "|", len(x.open) + len(x.flying), "to go", "|", text)
        return made

    # -- one computer
    def matched(self, w, x):
        """Every further computer must first make the same picture as the main one: one frame on both, compared after the grade.
        Valid for this look, grade, renderer and Blender version."""
        s = settings.farm()
        main = next(iter(settings.computers()))
        if w == main:
            return True
        key = f"{w}|{main}|{x.rel['look']}|{x.rel['grade_code'][:10]}|{settings.engine_code()}|{s['blender_version']}"
        file = paths.work("matched.json")
        with self.match_lock:
            old = store.load(file, {}, last_good=True)
            if key not in old:
                f, d, pics = max(1, x.rel["frames"] // 3), self.dir / x.key, []
                self.say(w, "is compared with", main, "for the look", x.rel["look"])
                for q in (main, w):
                    out = f"final_probe_{q}"
                    p = d / out / name(f)
                    if not finals.good(p):
                        if p.exists():
                            finals.to_old(self.n, p, f"{x.key}_probe_{q}")
                        text = computers.batch(q, settings.computers()[q], d, x.rel, [f], out, f"{self.n} {x.key} comparison", self.stopped)[1]
                        if not finals.good(p):
                            raise RuntimeError(f"the comparison picture of {q} was not made: {text}")
                    finals.grade_one((p, d / out / f"g_{name(f)}", f, x.rel["grade"]))
                    pics.append(d / out / f"g_{name(f)}")
                old[key] = dict(finals.compare(*pics), shot=x.key, frame=f, at=time.strftime("%Y-%m-%d %H:%M"))
                store.save(file, old)
                self.say("COMPARISON", w, "with", main, old[key])
        return old[key]["ok"]

    def loop(self, w):
        """One computer. An error gives the frames back and starts the loop again, a limited number of times."""
        bad = 0
        while not self.stopped() and not self.done():
            x = B = None
            blame, text, made = False, "", 0
            try:
                s = settings.farm()
                blame = w == next(iter(settings.computers()), w)     # only the main computer can prove that a shot is broken
                conf = settings.computers().get(w)
                if not conf:
                    return self.say(w, "was taken out of the settings")
                if shutil.disk_usage(self.dir).free < s["min_free_gb"] * 2 ** 30:
                    self.once("waiting:", w, "less than", s["min_free_gb"], "GB free on the disk of the work folder")
                    time.sleep(5)
                    continue
                job = self.take(w, conf.get("batch", 8))
                if not job:
                    time.sleep(1)
                    continue
                x, B = job
                t = time.time()
                try:
                    if not self.matched(w, x):
                        blame = False
                        self.out[w] = "its pictures differ from the main computer"
                        return self.say("STOP:", w, "makes other pictures than the main computer and does not render")
                    spf, text = computers.batch(w, conf, self.dir / x.key, x.rel, B, "final_raw", f"{self.n} {x.key} {B[0]}-{B[-1]}", self.stopped)
                except computers.Away as e:
                    blame, text = False, str(e)
                    self.away.setdefault(w, time.time())
                else:
                    self.away.pop(w, None)
                y, frames, x, B = x, B, None, None
                made = self.give(w, y, frames, blame, text)
                if made:
                    store.add_line(self.dir / "speed.jsonl", dict(shot=y.key, who=w, n=made, spf=spf, wall=round(time.time() - t, 1)))
            except Exception as e:
                text = repr(e)
                self.say(w, "ERROR", text)
            finally:
                if x:                                    # whatever happened: no frame is lost
                    try:
                        self.give(w, x, B, blame, text)
                    except Exception as e:
                        self.say(w, "ERROR while giving frames back:", repr(e))
                        with self.lk:
                            [x.flying.pop(f, None) for f in B]
                            x.open = sorted(set(x.open) | set(B))
            if made:
                bad = 0
                continue
            if self.stopped():
                return
            if w in self.away:
                self.once(w, "is away; its frames go to the others, it is asked again every few minutes")
                self.sleep(min(300, 30 * settings.farm()["retry_seconds"]))
                continue
            bad += 1
            if bad >= settings.farm()["computer_tries"]:
                self.out[w] = text
                return self.say("WARNING", w, f"stopped after {bad} failures in a row, last:", text)
            wait = min(120, settings.farm()["retry_seconds"] * 2 ** (bad - 1))
            self.say(w, f"failure {bad}, starts again in {wait:.0f} s")
            self.sleep(wait)

    def sleep(self, seconds):
        end = time.time() + seconds
        while time.time() < end and not self.stopped() and not self.done():
            time.sleep(.3)

    # -- the end of a shot
    def ended(self, key):
        x, st = self.S.get(key), self.state.get(key)
        return bool(x and (x.failed and not x.flying or st and st[0] == x.code))

    def done(self):
        """Only when EVERY shot of the list has ended. A repair part never counts as a shot."""
        with self.lk:
            open_parts = any(p["shot"] in self.order and not p.get("joined") and not (self.S.get(k) and self.S[k].failed)
                             for k, p in self.parts().items())
            return not open_parts and all(self.ended(c) for c in self.order)

    def closing(self):
        """Starts the last step of shots whose frames are all there, and joins finished repair parts."""
        with self.lk:
            for key, p in self.parts().items():
                x, y = self.S.get(key), self.S.get(p["shot"])
                if x and y and not p.get("joined") and not x.flying and not y.flying and p["shot"] not in self.finishing \
                        and not (set(x.open) - self.skip(key)):
                    try:
                        join(self.n, key)
                        self.S.pop(p["shot"])            # read again: its fingerprint is new
                        self.S.pop(key)
                        self.say("JOINED", key, "into", p["shot"])
                    except Exception as e:
                        self.once("WARNING", key, "cannot be joined:", str(e))
            waits = {p["shot"] for p in self.parts().values() if not p.get("joined")}
            for key, x in self.S.items():
                full = key in self.order and key not in waits and not x.open and not x.flying
                if full and not self.ended(key) and key not in self.finishing:
                    self.finishing.add(key)
                    threading.Thread(target=self.end_shot, args=(key, x.code), daemon=True).start()

    def end_shot(self, key, code):
        """Ended only when the check was really written; tried again a few times."""
        try:
            ok, why = finals.is_final(self.n, key)
            tries = settings.farm()["finish_tries"]
            for i in range(1, tries + 1):
                if ok or self.stopped():
                    break
                with self.finish_lock:                   # one at a time, so that the processor stays free
                    log = paths.work("logs", f"finish_{paths.episode_name(self.n)}_{key}.log")
                    limit = settings.farm()["finish_minutes"] * 60
                    r, late = process.run([sys.executable, "-X", "utf8", ME, self.n, "finish", key], log=log, limit=limit)
                ok, why = finals.is_final(self.n, key)
                k = store.load(self.dir / key / "check.json", None, last_good=True)
                if ok or k and k.get("scene") == code and not k.get("ok"):
                    break                                # checked: a person must look, another try gives the same
                raw, size = self.dir / key / "final_raw", settings.farm()["size"]
                if not all(finals.good(raw / name(f), size) for f in range(1, self.S[key].rel["frames"] + 1)):
                    with self.lk:
                        self.S.pop(key)                  # a frame was damaged meanwhile: read again, made again
                    return
                why = f"{late or f'code {r}'}, {why}; see {log}"
                self.say("WARNING", key, f"last step failed ({i} of {tries}):", why)
                self.sleep(settings.farm()["retry_seconds"])
            if self.stopped() and not ok:
                return
            k = store.load(self.dir / key / "check.json", {}, last_good=True)
            self.state[key] = (code, "final" if ok else "not final", why)
            self.say("FINAL" if ok else "NOT FINAL", key, "" if ok else why)
            for x in k.get("look_at", []) if ok else []:
                self.say("   look at", key + ":", x)
        except Exception as e:
            self.state[key] = (code, "not final", repr(e))
            self.say("WARNING", key, "last step ended with an error:", repr(e))
        finally:
            self.finishing.discard(key)

    # -- the service
    def run(self):
        """-> 0 when every shot is final, otherwise 1"""
        problem = 0
        while not self.stopped() and not self.done():
            try:
                for w in settings.computers():
                    t = self.threads.get(w)
                    if w not in self.out and (not t or not t.is_alive()):
                        self.joins[w] = self.joins.get(w, 0) + 1
                        if self.joins[w] > settings.farm()["computer_tries"]:
                            self.out[w] = "its worker ended too often"
                            self.say("WARNING", w, self.out[w])
                            continue
                        self.say(w, "joins")
                        self.threads[w] = threading.Thread(target=self.loop, args=(w,), daemon=True)
                        self.threads[w].start()
                with self.lk:
                    self.scan()
                    self.closing()
                    busy = self.finishing or any(x.flying for x in self.S.values())
                live = [w for w in settings.computers() if w not in self.out]
                at_work = [w for w in live if w not in self.away]
                if busy or at_work:
                    self.idle = time.time()
                if not live and not busy or not at_work and time.time() - self.idle > settings.farm()["away_minutes"] * 60:
                    self.say("WARNING: no computer is left:", self.out or "all are away")
                    break
                problem = 0
            except Exception as e:                       # a bad moment must not end the service; many in a row must
                problem += 1
                self.say("ERROR in the service:", repr(e))
                if problem >= 20:
                    self.say("WARNING: the service gives up after 20 errors in a row")
                    break
            time.sleep(.5)
        if self.stopped():
            self.say("STOP file seen; the running batches are finished first")
        self.quit = True
        for t in self.threads.values():
            t.join()
        while self.finishing:
            time.sleep(.3)
        left = {}
        for c in self.order:
            ok, why = finals.is_final(self.n, c)
            if not ok:
                left[c] = self.S[c].failed if self.S.get(c) and self.S[c].failed else why
        result = f"NOT FINAL: {len(left)} of {len(self.order)}" if left else "every shot is final"
        self.say(f"ENDED after {time.time() - self.t0:.0f} s |", result)
        for c, why in left.items():
            self.say("  ", c, "-", why)
        return 1 if left else 0


# ---------------------------------------------------------------- repair parts

def repair(n, shot, source, frames, note, shift=0):
    """New frames for a part of a shot, from another build. frames = frames of the shot; own frame + shift = frame of the shot"""
    main = store.load(paths.finals(n, shot) / "release.json")
    if not main:
        raise Stop(f"{shot} is not released yet")
    F = ranges(frames)
    if F[0] < 1 or F[-1] > main["frames"] or F[0] - shift < 1 or F[-1] - shift > main["frames"]:
        raise Stop("frames outside the shot")
    file = paths.finals(n) / "parts.json"
    parts = store.load(file, {})
    clash = [k for k, p in parts.items() if p["shot"] == shot and not p.get("joined") and set(p["frames"]) & set(F)]
    if clash:
        raise Stop(f"another open repair already covers some of these frames: {clash}")
    tmp = paths.finals(n) / f"new_part_{time.time_ns()}"
    try:
        rel = finals.release(n, shot, source, note, target=tmp)
        if (rel["look"], rel["grade_code"]) != (main["look"], main["grade_code"]):
            raise Stop("the repair has another look or grade than the shot")
        key = f"{shot}_{rel['code']}"
        if key in parts or paths.finals(n, key).exists():
            raise Stop(f"{key} exists already")
        own = {f - shift for f in F}
        store.save(tmp / "skip.json", [f for f in range(1, rel["frames"] + 1) if f not in own])
        store._replace(tmp, paths.finals(n, key), 10)
    finally:
        if tmp.exists():
            shutil.rmtree(tmp)
    parts[key] = dict(shot=shot, frames=F, shift=shift, note=note)
    store.save(file, parts)
    return key


def join(n, key):
    """Puts the repaired frames into the shot. The old frames and the old check go to finals/old."""
    file = paths.finals(n) / "parts.json"
    parts = store.load(file, {})
    p = parts[key]
    shot, d, g = p["shot"], paths.finals(n, key), paths.finals(n, p["shot"])
    bad = [f for f in p["frames"] if not finals.good(d / "final_raw" / name(f - p["shift"]))]
    if bad:
        raise Stop(f"missing frames: {bad}")
    rel, mine = store.load(g / "release.json"), store.load(d / "release.json")
    by, theirs = store.load(g / "by.json", {}), store.load(d / "by.json", {})
    if (g / "check.json").exists():
        finals.to_old(n, g / "check.json", f"{shot}_check")
    keep = paths.finals(n) / "old" / f"{shot}_replaced_by_{mine['code']}"
    keep.mkdir(parents=True, exist_ok=True)
    for f in p["frames"]:                                # can be repeated after a stop half way
        to, part = g / "final_raw" / name(f), g / "final_raw" / f"{f:04d}.joining"
        if to.exists() and not (keep / name(f)).exists():
            shutil.copy2(to, keep / name(f))
        shutil.copyfile(d / "final_raw" / name(f - p["shift"]), part)
        store._replace(part, to, 10)
        by[str(f)] = theirs.get(str(f - p["shift"]), "?")
        rel.setdefault("swapped", {})[str(f)] = mine["pack"]
    store.save(g / "by.json", by)
    store.save(g / "release.json", rel)
    p["joined"] = time.strftime("%Y-%m-%d %H:%M")
    store.save(file, parts)


# ---------------------------------------------------------------- commands

def status(n):
    rows = [x for x in store.lines(paths.finals(n) / "speed.jsonl") if x.get("spf") and x.get("n")]
    for w in sorted({x["who"] for x in rows}):
        q = [x for x in rows if x["who"] == w]
        print(f"{w}: {sum(x['spf'] * x['n'] for x in q) / sum(x['n'] for x in q):.1f} s per frame")
    good = 0
    want = settings.episode(n)
    for c, x in want.items():
        ok, why = finals.is_final(n, c, x["frames"])
        good += ok
        made = len(list((paths.finals(n, c) / "final_raw").glob("[0-9]*.png")))
        print(f"{c:6} {made:4} of {x['frames']:4} frames | {'FINAL' if ok else 'not final: ' + why}")
    print(f"{good} of {len(want)} shots are final")
    return 0 if good == len(want) else 1


def serve(n, only):
    lock = store.Lock(paths.finals(n) / "run.lock")
    if not lock.take("render service"):
        raise Stop(f"another service for this episode is running ({lock.holder()})")
    try:
        if only:
            unknown = [c for c in only if c not in settings.episode(n)]
            missing = [c for c in only if c not in unknown and not (paths.finals(n, c) / "release.json").exists()]
            if unknown or missing:
                raise Stop(f"unknown shots: {unknown}, not released: {missing}")
        if (paths.finals(n) / "STOP").exists():
            raise Stop(f"there is still a STOP file in {paths.finals(n)}; remove it first")
        return Service(n, only).run()
    finally:
        lock.free()


def first(n, shot, frames):
    d = paths.finals(n, shot)
    rel = store.load(d / "release.json")
    F = ranges(frames)
    if not rel or F[0] < 1 or F[-1] > rel["frames"]:
        raise Stop("not released, or a frame outside the shot")
    if (d / "skip.json").exists():
        raise Stop("some frames of this shot already wait")
    store.save(d / "skip.json", [f for f in range(1, rel["frames"] + 1) if f not in F])


def main(a):
    if len(a) < 2:
        sys.exit(__doc__)
    n, what, a = paths.episode_name(a[0]), a[1], a[2:]
    if what == "release" and len(a) == 3:
        r = finals.release(n, *a)
        print("RELEASED", a[0], r["code"], r["frames"], "frames |", r["note"])
    elif what in ("serve", "run") and len(a) == (what == "run") + 1:
        if a[-1] != "go":
            raise Stop("the last word must be: go")
        return serve(n, a[0].split(",") if what == "run" else None)
    elif what == "status" and not a:
        return status(n)
    elif what == "finish" and len(a) == 1:
        k = finals.finish(n, a[0])
        print("CHECK", a[0], "OK" if k["ok"] else k["problems"], "look at:", k["look_at"] or "nothing")
        return 0 if k["ok"] else 1
    elif what == "repair" and len(a) in (4, 5):
        print("REPAIR", repair(n, *a[:4], shift=int(a[4]) if len(a) == 5 else 0), "- the service renders and joins it")
    elif what == "aside" and len(a) == 1:
        lock = store.Lock(paths.finals(n) / "run.lock")
        if not lock.take("aside"):
            raise Stop("the service is running. Make finals/STOP, wait for its end, then again")
        try:
            print("moved to", finals.aside(n, a[0]))
        finally:
            lock.free()
    elif what == "first" and len(a) == 2:
        first(n, *a)
        print(a[0], "renders only", a[1], "until: rest", a[0])
    elif what == "rest" and len(a) == 1:
        (paths.finals(n, a[0]) / "skip.json").unlink(missing_ok=True)
        print(a[0], "renders all its frames")
    elif what == "link" and len(a) == 1:
        return 0 if computers.link(a[0]) else 1
    else:
        sys.exit(__doc__)
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main(sys.argv[1:]))
    except (Stop, ValueError, FileNotFoundError) as e:
        sys.exit(f"STOP: {e}")

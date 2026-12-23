"""card.py : one job at a time on the graphics card, for every program of the project.

    python card.py [--test] [--minutes 7] -- PROGRAM ...     waits for its turn, then runs PROGRAM
    python card.py --show                                    who has the card, who waits

--test = small test picture: goes before finals. So that finals are not pushed aside for ever, they get their turn
after two tests, or when the last batch of finals ended more than 3 minutes ago. A running job is never interrupted.
Locks and queue live in the work folder (WORK/locks). Other programs that use the card (voices too) must start through here."""
import contextlib, os, sys, threading, time
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent), str(Path(__file__).resolve().parent.parent)]
import paths, store
import bound_process as process

TESTS_BEFORE_FINAL, FINAL_AFTER, DEAD_TICKET = 2, 180, 60


def folder():
    return paths.work("locks")


def _tickets(name, kind):
    """Living tickets of one kind. A waiting program renews its ticket every second; old ones belong to dead programs."""
    out = []
    for p in folder().glob(f"{name}_{kind}_*.wait"):
        with contextlib.suppress(OSError):
            if time.time() - p.stat().st_mtime < DEAD_TICKET:
                out.append(p)
            else:
                p.unlink()
    return out


def _finals_turn(name):
    s = store.load(folder() / f"{name}_turn.json", {}, last_good=True)
    return s.get("tests", 0) >= TESTS_BEFORE_FINAL or time.time() - s.get("final_end", 0) > FINAL_AFTER


@contextlib.contextmanager
def turn(kind="final", note="", name="gpu", stop=None):
    """with turn("test"): ... = our turn on the card. Gives the lock, or None if stop() became true while waiting."""
    folder().mkdir(parents=True, exist_ok=True)
    ticket = folder() / f"{name}_{kind}_{os.getpid()}_{threading.get_ident()}.wait"
    lock, got = store.Lock(folder() / f"{name}.lock"), False
    try:
        while not (stop and stop()):
            with contextlib.suppress(OSError):
                ticket.write_text(note, encoding="utf-8")
            due = _finals_turn(name)
            wait = (_tickets(name, "test") and not due) if kind == "final" else (_tickets(name, "final") and due)
            if not wait and lock.take(note):
                got = True
                break
            time.sleep(.5)
        with contextlib.suppress(OSError):
            ticket.unlink()
        yield lock if got else None
    finally:
        with contextlib.suppress(OSError):
            ticket.unlink()
        if got:
            file = folder() / f"{name}_turn.json"
            s = store.load(file, {}, last_good=True)
            s = dict(s, tests=s.get("tests", 0) + 1) if kind == "test" else dict(tests=0, final_end=time.time())
            store.save_soft(file, s)
            lock.free()


def main(a):
    if a == ["--show"]:
        for p in sorted(folder().glob("*.lock")):
            k = store.Lock(p)
            free = k.take("looked")
            k.free()
            print(f"{p.stem:8} {'free' if free else 'in use by ' + k.holder()}")
        for p in sorted(folder().glob("*.wait")):
            print("waits:", p.stem, p.read_text(encoding="utf-8", errors="replace"))
        return 0
    if "--" not in a or a.index("--") == len(a) - 1:
        sys.exit(__doc__)
    mine, command = a[:a.index("--")], a[a.index("--") + 1:]
    minutes = float(mine[mine.index("--minutes") + 1]) if "--minutes" in mine else 7
    env = dict(os.environ, TMP=str(paths.temp()), TEMP=str(paths.temp()), TMPDIR=str(paths.temp()))
    with turn("test" if "--test" in mine else "final", " ".join(command)[:200]) as lock:
        code, why = process.run(command, limit=minutes * 60, lock=lock, env=env)
    if why:
        print(why, file=sys.stderr)
    return 75 if code is None else code


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

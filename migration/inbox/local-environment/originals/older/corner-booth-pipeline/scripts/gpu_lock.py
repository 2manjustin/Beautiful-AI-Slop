"""Cooperative lock so only one process uses the RTX 3070 (8 GB) at a time.

Python:
    from gpu_lock import gpu_lock
    with gpu_lock("voice-clone"):
        ...GPU work...

Shell (wrap any command):
    python scripts/gpu_lock.py --owner video -- <command> [args...]

The lock is the file <project>/gpu.lock, created atomically. A lock older than
STALE_SECONDS whose owner process is gone is broken automatically. Hold it per job
(one clip / one batch of TTS lines), not for an entire multi-hour session, so other
work can interleave.
"""
from __future__ import annotations

import contextlib
import json
import os
import subprocess
import sys
import time
from pathlib import Path

LOCK = Path(__file__).resolve().parent.parent / "gpu.lock"
STALE_SECONDS = 45 * 60


def _pid_alive(pid: int) -> bool:
    try:
        out = subprocess.run(["tasklist", "/FI", f"PID eq {pid}", "/NH"],
                             capture_output=True, text=True).stdout
        return str(pid) in out
    except Exception:
        return True


def _try_break_stale() -> None:
    try:
        info = json.loads(LOCK.read_text())
        age = time.time() - info.get("t", 0)
        if age > STALE_SECONDS or not _pid_alive(int(info.get("pid", 0))):
            LOCK.unlink(missing_ok=True)
    except (FileNotFoundError, ValueError):
        pass


@contextlib.contextmanager
def gpu_lock(owner: str, poll: float = 10.0, pid: int | None = None):
    waited = 0.0
    while True:
        try:
            fd = os.open(LOCK, os.O_CREAT | os.O_EXCL | os.O_WRONLY)
            with os.fdopen(fd, "w") as f:
                json.dump({"owner": owner, "pid": pid or os.getpid(), "t": time.time()}, f)
            break
        except FileExistsError:
            _try_break_stale()
            if waited % 120 < poll:
                try:
                    print(f"[gpu_lock] {owner} waiting for {LOCK.read_text()}", flush=True)
                except FileNotFoundError:
                    pass
            time.sleep(poll)
            waited += poll
    try:
        yield
    finally:
        LOCK.unlink(missing_ok=True)


if __name__ == "__main__":
    args = sys.argv[1:]
    owner = "cli"
    if args[:1] == ["--owner"]:
        owner, args = args[1], args[2:]
    if args[:1] == ["--"]:
        args = args[1:]
    with gpu_lock(owner):
        sys.exit(subprocess.call(args))

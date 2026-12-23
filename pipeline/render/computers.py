"""computers.py : one batch of frames on one computer. The service looks afterwards which frames are really there.
Local computer: engine/worker.py in its own process, on its turn on the graphics card.
Second computer (optional): the scene is copied there with scp, rendered through ssh, and the frames are fetched."""
import os, re, subprocess, sys, time, uuid
from pathlib import Path

import farm_settings as settings
import card, paths, store
import bound_process as process

SSH = ["-o", "BatchMode=yes", "-o", "ConnectTimeout=8", "-o", "ServerAliveInterval=10", "-o", "ServerAliveCountMax=3"]


class Away(Exception):
    """the second computer cannot be reached: no fault of the shot"""


def _words(log, start):
    """The lines of the renderer that say something, from byte `start` on."""
    with open(log, "rb") as f:
        f.seek(start)
        text = f.read().decode("utf-8", "replace")
    keep = [x.strip() for x in text.splitlines() if "FARM" in x or "Error" in x and "HIP" not in x]
    return keep, next((float(m[1]) for x in reversed(keep) if (m := re.search(r"([\d.]+)s per frame", x))), None)


def job_of(d, rel, frames, out, s):
    # always "moving" = every picture complete. Mixing in a fixed background would show at the change of computers.
    return dict(shot=str(d).replace("\\", "/"), name=rel["code"], out=out, frames=frames, res=s["size"], spp=s["samples"], camera="moving")


def batch(who, x, d, rel, frames, out, label, stop=None):
    """-> (seconds per frame or None, message). Raises Away."""
    s, tmp = settings.farm(), paths.temp("farm")
    logs = paths.work("logs")
    logs.mkdir(parents=True, exist_ok=True)
    log = logs / f"render_{who}.log"
    job = job_of(d, rel, frames, out, s)
    return (_ssh if x.get("kind") == "ssh" else _local)(who, x, d, job, label, log, tmp, s, stop)


def _local(who, x, d, job, label, log, tmp, s, stop):
    file = tmp / f"jobs_{uuid.uuid4().hex[:12]}.json"
    store.save(file, [job])
    folder = d / job["out"]
    env = dict(os.environ, TMP=str(tmp), TEMP=str(tmp), TMPDIR=str(tmp), PYTHONDONTWRITEBYTECODE="1")
    frozen = s["frozen_minutes"] * 60
    # a probe is one small picture and may go before finals
    kind = "test" if job["out"].startswith("final_probe") else "final"
    try:
        with card.turn(kind, label, x.get("lock", "gpu"), stop) as lock:
            if not lock:
                return None, "stopped before its turn"
            start = log.stat().st_size if log.exists() else 0
            python = os.path.expandvars(x.get("python") or sys.executable)
            code, why = process.run([python, "-X", "utf8", settings.engine(), file], log=log, lock=lock, env=env, frozen=frozen,
                                    progress=lambda: sum((folder / f"{f:04d}.png").exists() for f in job["frames"]))
    finally:
        file.unlink(missing_ok=True)
    said, spf = _words(log, start)
    return spf, why or (f"ended with code {code}: " if code else "") + " | ".join(said[-2:])


# ---------------------------------------------------------------- second computer

def _checked(x):
    if not re.fullmatch(r"[\w.-]+@[\w.-]+", x["address"]) or x["address"].startswith("-"):
        raise ValueError("the address in farm.local.json must look like user@computer")
    if not re.fullmatch(r"brick_render(/[\w-]+)+", x["dir"]):
        raise ValueError("dir in farm.local.json must start with brick_render/ and hold only letters, digits, - and _")
    if not re.fullmatch(r"[\w./-]+", x["blender"]):
        raise ValueError("the Blender path in farm.local.json must not hold spaces or special signs")
    return x


def _call(command, seconds, log=None):
    """One ssh or scp command -> its exit code; 1 when it took too long."""
    code, _ = process.run(command, limit=seconds, log=log)
    return 1 if code is None else code


def _ssh(who, x, d, job, label, log, tmp, s, stop):
    x = _checked(x)
    ssh, scp = paths.program("ssh"), paths.program("scp")
    to, code, mark = x["address"], job["name"], uuid.uuid4().hex[:12]
    there = f"{x['dir']}/shots/{code}"
    file = tmp / f"jobs_{mark}.json"                       # own name for each batch, so that nobody replaces it
    store.save(file, [dict(job, shot=f"shots/{code}")])
    engine = settings.engine().parent
    seconds = int(s["frozen_minutes"] * 60 + s["remote_seconds_per_frame"] * len(job["frames"]))
    try:
        with card.turn("final", label, x.get("lock", who), stop) as lock:
            if not lock:
                return None, "stopped before its turn"
            if _call([ssh, *SSH, to, f"mkdir -p {there}"], 30, log):
                raise Away(f"{who} cannot be reached")
            helpers = [engine / f for f in ("worker.py", "layers.py", "portable.py")]
            if _call([scp, "-q", *SSH, *helpers, file, f"{to}:{x['dir']}/"], 60, log):
                raise Away(f"copying the program to {who} failed")
            if _call([scp, "-q", "-r", *SSH, d / "pack", f"{to}:{there}/"], 900, log):
                raise Away(f"copying the scene to {who} failed")
            start = log.stat().st_size if log.exists() else 0
            # perl's alarm ends Blender on the Mac itself, also when this computer is switched off meanwhile
            run = (f"cd {x['dir']} && caffeinate -is perl -e 'alarm shift; exec @ARGV' {seconds} "
                   f"{x['blender']} -b --factory-startup -P worker.py -- jobs_{mark}.json 2>&1")
            code_, why = process.run([ssh, *SSH, to, run], log=log, limit=seconds + 60)
            said, spf = _words(log, start)
            got = _call([scp, "-q", "-r", *SSH, f"{to}:{there}/{job['out']}", f"{d}/"], 900, log)
            _call([ssh, *SSH, to, f"rm -f {x['dir']}/jobs_{mark}.json" + ("" if code_ or got or why else f" && rm -rf {there}")], 30, log)
        if code_ == 255:
            raise Away(f"the connection to {who} broke")
        return spf, why or ("fetching the frames failed" if got else f"ended with code {code_}: " if code_ else "") + " | ".join(said[-2:])
    finally:
        file.unlink(missing_ok=True)


def link(who):
    """First look at a second computer: chip, free space, Blender version. Changes nothing there."""
    s = settings.farm()
    if who not in s["computers"] or s["computers"][who].get("kind") != "ssh":
        raise ValueError(f"{who} is not in farm.local.json (copy farm.local.example.json)")
    x = _checked(s["computers"][who])
    ask = f"sysctl -n machdep.cpu.brand_string; sw_vers -productVersion; df -g ~ | tail -1; {x['blender']} --version | head -1"
    try:
        r = subprocess.run([paths.program("ssh"), *SSH, x["address"], ask], capture_output=True, text=True, timeout=60)
        said, code = r.stdout + r.stderr, r.returncode
    except subprocess.TimeoutExpired:
        said, code = "no answer within a minute", 1
    ok = code == 0 and re.search(rf"Blender {re.escape(s['blender_version'])}\b", said)
    print(said.strip(), f"\n{who}:", "OK" if ok else f"NOT READY, it needs Blender {s['blender_version']} and a login by SSH key")
    return bool(ok)

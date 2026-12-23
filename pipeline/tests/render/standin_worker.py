"""Stand-in for engine/worker.py: same job file, painted pictures instead of a render. STANDIN = a json file: shot folder name -> list of
[what, frame]; each happens once.  crash: ends at this frame | freeze: hangs | damage: writes half a file | always_crash: every time"""
import json, os, sys, time
from pathlib import Path
import numpy as np
from PIL import Image

plan_file = os.environ.get("STANDIN")
plan = json.loads(Path(plan_file).read_text()) if plan_file and os.path.exists(plan_file) else {}


def once(shot, what, f):
    if [what, f] not in plan.get(shot, []):
        return False
    try:
        os.close(os.open(f"{plan_file}.{shot}_{what}_{f}", os.O_CREAT | os.O_EXCL))
        return True
    except FileExistsError:
        return False


def picture(f):
    y, x = np.mgrid[0:1920, 0:1080].astype(np.float32)
    a = np.stack([110 + 60 * np.sin(x / 210 + f * .02), 85 + 45 * np.cos(y / 330), 60 + 25 * np.sin((x + y) / 400)], -1)
    return Image.fromarray(a.clip(0, 255).astype(np.uint8))


for j in json.load(open(sys.argv[1], encoding="utf-8")):
    d, shot = Path(j["shot"]), Path(j["shot"]).name
    assert (d / "pack" / f"{j['name']}.blend").is_file() and j["spp"] >= 48 and j["res"] == [1080, 1920]
    out = d / j["out"]
    out.mkdir(exist_ok=True)
    for f in j["frames"]:
        p = out / f"{f:04d}.png"
        if p.exists():
            continue
        if ["always_crash", 0] in plan.get(shot, []) or once(shot, "crash", f):
            print("FARM Error: stand-in crash", flush=True)
            os._exit(3)
        if once(shot, "freeze", f):
            time.sleep(600)
        time.sleep(float(os.environ.get("STANDIN_SLEEP", 0)))
        part = out / f"{f:04d}.{os.getpid()}.part"
        picture(f).save(part, "PNG", compress_level=1)
        if once(shot, "damage", f):
            part.write_bytes(part.read_bytes()[:4000])
        os.replace(part, p)
    print(f"FARM {j['name']} done {len(j['frames'])} frames, 0.10s per frame", flush=True)

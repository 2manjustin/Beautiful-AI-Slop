"""paths.py : the one place that knows where things are. Settings: paths.json, then paths.local.json (only this computer).

    import paths
    paths.root()          top folder of the repository
    paths.kit()           blender-kit
    paths.work()          work folder: VIDEO_WORK if set, otherwise "work" from the settings (made if missing)
    paths.episode_dir(5)  WORK/episodes/ep05   (also accepts "5", "ep05"; made only with make=True)
    paths.ffmpeg()        the ffmpeg program

Paths are pathlib.Path; ffmpeg() and the other programs are text. `python paths.py` prints everything."""
import json, os, re, shutil
from pathlib import Path

HERE = Path(__file__).resolve().parent


def settings():
    """paths.json, with the lines of paths.local.json on top."""
    out = {}
    for name in ("paths.json", "paths.local.json"):
        file = HERE / name
        if file.exists():
            out.update(json.loads(file.read_text(encoding="utf-8-sig")))
    return out


def root():
    return HERE.parent


def _from(base, value):
    p = Path(os.path.expandvars(os.path.expanduser(str(value))))
    return p if p.is_absolute() else base / p


def kit(*parts):
    return _from(root(), settings()["kit"]).joinpath(*parts)


def work(*parts):
    """The work folder. Everything that is made goes here: frames, locks, queue, logs, temporary files."""
    base = _from(root(), os.environ.get("VIDEO_WORK") or settings()["work"])
    base.mkdir(parents=True, exist_ok=True)
    return base.joinpath(*parts)


def episode_name(n):
    """5, "5", "05", "ep5" and "ep05" -> "ep05"; 12 -> "ep12"."""
    m = re.fullmatch(r"(?:ep)?0*(\d+)", str(n).strip().lower())
    if not m or int(m.group(1)) < 1:
        raise ValueError(f"not an episode number: {n!r} (write for example 5 or ep05)")
    return f"ep{int(m.group(1)):02d}"


def episode_dir(n, make=False):
    p = _from(work(), settings()["episodes"]) / episode_name(n)
    if make:
        p.mkdir(parents=True, exist_ok=True)
    return p


def episode_config(n):
    """The one settings file of an episode: shots, lines, sounds."""
    return episode_dir(n) / "episode.json"


def finals(n, shot=None):
    """Where finished shots live: finals/SHOT/graded/0001.png ... , motion.mp4, release.json, check.json"""
    p = episode_dir(n) / "finals"
    return p / shot if shot else p


def assets(*parts):
    """Own sounds, pictures and templates that are not in the repository."""
    return _from(work(), settings()["assets"]).joinpath(*parts)


def voices(*parts):
    """Approved voice files. Not in the repository."""
    return _from(work(), settings()["voices"]).joinpath(*parts)


def temp(name="tmp"):
    """A folder for temporary files inside the work folder (never the temporary folder of the system)."""
    p = work("tmp", name)
    p.mkdir(parents=True, exist_ok=True)
    return p


def program(name):
    """Full path of an outside program, or a clear error in plain words."""
    want = str(settings().get(name) or name)
    found = shutil.which(os.path.expandvars(os.path.expanduser(want)))
    if not found:
        raise FileNotFoundError(f"{name} was not found. Install it, or write its full path into pipeline/paths.local.json as \"{name}\".")
    return found


def ffmpeg():
    return program("ffmpeg")


def ffprobe():
    return program("ffprobe")


if __name__ == "__main__":
    for label, value in (("root", root()), ("kit", kit()), ("work", work()), ("episode 5", episode_dir(5)), ("its settings", episode_config(5)),
                         ("its finals", finals(5)), ("assets", assets()), ("voices", voices())):
        print(f"{label:13} {value}{'' if value.exists() else '   (not there yet)'}")
    for name in ("ffmpeg", "ffprobe"):
        try:
            print(f"{name:13} {program(name)}")
        except FileNotFoundError as e:
            print(f"{name:13} {e}")

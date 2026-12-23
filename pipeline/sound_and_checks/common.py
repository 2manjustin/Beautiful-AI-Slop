"""common.py : folders, helpers and the shared drawing and sound programs, for everything in this folder.

The effects, the mixer and the text drawing are NOT copied: they are used from sound_and_captions/scripts/lib, so there is one version."""
import functools, hashlib, json, os, sys, tempfile
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
for _p in (HERE, HERE.parent):
    if str(_p) not in sys.path:
        sys.path.insert(0, str(_p))
import paths

LIB = paths.root() / "sound_and_captions" / "scripts" / "lib"
if str(LIB) not in sys.path:
    sys.path.append(str(LIB))
TEMPLATES = HERE / "templates"


class Stop(Exception):
    """a clear reason in plain words"""


class NoVoice(Stop):
    """a time depends on a voice that is not there yet"""


def load(path):
    return json.loads(Path(path).read_text(encoding="utf-8-sig"))


def save(path, data):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    part = path.with_name(path.name + ".part")
    part.write_text(json.dumps(data, indent=1, ensure_ascii=False), encoding="utf-8")
    os.replace(part, path)


def template(name):
    return load(TEMPLATES / name)


def sha(*a):
    return hashlib.sha1(json.dumps(a, sort_keys=True, ensure_ascii=False, default=str).encode()).hexdigest()


def file_sha(path):
    return hashlib.sha1(Path(path).read_bytes()).hexdigest()


def assets(name):
    """Folder for own files, for example assets("sfx_own"). Made when it is missing, so nothing stops because of an empty folder."""
    p = paths.assets(name)
    p.mkdir(parents=True, exist_ok=True)
    return p


@functools.lru_cache(1)
def sound_kit():
    """mixer and effects; its store of finished sounds goes to the work folder, never to the temporary folder of the system"""
    tempfile.tempdir = str(paths.temp("sound"))
    folder = str(Path(paths.ffmpeg()).parent)
    if folder not in os.environ["PATH"].split(os.pathsep):
        os.environ["PATH"] = folder + os.pathsep + os.environ["PATH"]
    import sound_kit as K
    return K


@functools.lru_cache(1)
def drawing():
    """text and boxes on pictures"""
    import finish_kit as K
    return K


def main(run):
    """starts a program; a known fault is shown as one plain line"""
    try:
        sys.exit(run(sys.argv[1:]) or 0)
    except (Stop, FileNotFoundError, ValueError) as e:
        sys.exit(f"STOP: {e}")

"""store.py : small files that several programs read and write, and locks.
A file being saved by another program, half saved, or saved with an invisible mark (BOM) must never stop a worker."""
import json, os, sys, threading, time
from pathlib import Path

NONE = object()
_good = {}                      # last readable content of each file
_guard = threading.Lock()


def _replace(src, dst, wait):
    """os.replace, repeated while another program holds the file open (Windows)."""
    end = time.time() + wait
    while True:
        try:
            return os.replace(src, dst)
        except PermissionError:
            if time.time() > end:
                raise
            time.sleep(.1)


def save(path, data, wait=10):
    """Writes the whole file or nothing. Raises OSError if the file stays locked longer than `wait` seconds."""
    path = str(path)
    part = f"{path}.{os.getpid()}_{threading.get_ident()}.part"
    try:
        with open(part, "w", encoding="utf-8", newline="\n") as f:
            json.dump(data, f, indent=1, ensure_ascii=False)
            f.flush()
            os.fsync(f.fileno())
        _replace(part, path, wait)
    finally:
        if os.path.exists(part):
            os.remove(part)


def save_soft(path, data, wait=2):
    """For files that are only information: a failure is reported, never raised."""
    try:
        save(path, data, wait)
        return True
    except OSError as e:
        print(f"note: {os.path.basename(str(path))} could not be saved now ({e})", flush=True)
        return False


def add_line(path, data):
    """Adds one line to a log file (.jsonl). Never raises."""
    try:
        with open(path, "a", encoding="utf-8") as f:
            f.write(json.dumps(data, ensure_ascii=False) + "\n")
        return True
    except OSError as e:
        print(f"note: {os.path.basename(str(path))} could not be written now ({e})", flush=True)
        return False


def lines(path):
    """The readable lines of a .jsonl file."""
    out = []
    try:
        text = Path(path).read_text(encoding="utf-8")
    except OSError:
        return out
    for line in text.splitlines():
        try:
            out.append(json.loads(line))
        except ValueError:
            pass
    return out


def load(path, default=None, wait=1.5, last_good=False):
    """The content, or `default` if the file does not exist. Tries again while it is half saved or locked.
    Still unreadable: with last_good=True the last readable content (or default), otherwise ValueError."""
    path = str(path)
    end = time.time() + wait
    while True:
        try:
            with open(path, encoding="utf-8-sig") as f:
                data = json.load(f)
            with _guard:
                _good[path] = data
            return data
        except FileNotFoundError:
            return default
        except (ValueError, OSError) as e:
            if time.time() < end:
                time.sleep(.1)
                continue
            if not last_good:
                raise ValueError(f"{path} cannot be read: {e}") from e
            with _guard:
                return _good.get(path, default)


class Lock:
    """A lock of the operating system. It ends by itself when its program ends, also after a crash.
    So nobody has to guess whether an old lock is still valid."""
    AT = 1 << 20                # the locked place lies behind the text, so the text stays readable

    def __init__(self, path):
        self.path = Path(path)
        self.file = None

    def take(self, note=""):
        """True if the lock is ours now."""
        self.path.parent.mkdir(parents=True, exist_ok=True)
        f = open(self.path, "a+b")
        try:
            if sys.platform == "win32":
                import msvcrt
                f.seek(self.AT)
                msvcrt.locking(f.fileno(), msvcrt.LK_NBLCK, 1)
            else:
                import fcntl
                fcntl.flock(f.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
        except OSError:
            f.close()
            return False
        self.file = f
        f.truncate(0)
        f.write(f"{note} | program {os.getpid()} | {time.strftime('%Y-%m-%d %H:%M:%S')}\n".encode())
        f.flush()
        return True

    def holder(self):
        try:
            return self.path.read_text(encoding="utf-8", errors="replace").strip()
        except OSError:
            return "unknown"

    def free(self):
        if not self.file:
            return
        try:
            if sys.platform == "win32":
                import msvcrt
                self.file.seek(self.AT)
                msvcrt.locking(self.file.fileno(), msvcrt.LK_UNLCK, 1)
            else:
                import fcntl
                fcntl.flock(self.file.fileno(), fcntl.LOCK_UN)
        finally:
            self.file.close()
            self.file = None

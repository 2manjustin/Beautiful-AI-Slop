"""bound_process.py : starts a program that cannot outlive us and that can be stopped completely, with everything it started.
Reason: a render that keeps running after its service has crashed would share the graphics card with the next one."""
import os, signal, subprocess, sys, time


def _windows_job(p):
    """Puts a program that was started asleep into a job object, then wakes it.
    Windows ends everything in the job when our handle closes, so also when we crash."""
    import ctypes
    from ctypes import wintypes as w

    class Basic(ctypes.Structure):
        _fields_ = [("a", ctypes.c_int64), ("b", ctypes.c_int64), ("flags", w.DWORD), ("c", ctypes.c_size_t), ("d", ctypes.c_size_t),
                    ("e", w.DWORD), ("f", ctypes.c_size_t), ("g", w.DWORD), ("h", w.DWORD)]

    class Extended(ctypes.Structure):
        _fields_ = [("basic", Basic), ("io", ctypes.c_uint64 * 6), ("m", ctypes.c_size_t * 4)]

    k = ctypes.WinDLL("kernel32", use_last_error=True)
    k.CreateJobObjectW.restype = w.HANDLE
    k.CreateJobObjectW.argtypes = [w.LPVOID, w.LPCWSTR]
    k.SetInformationJobObject.argtypes = [w.HANDLE, ctypes.c_int, w.LPVOID, w.DWORD]
    k.AssignProcessToJobObject.argtypes = [w.HANDLE, w.HANDLE]
    k.TerminateJobObject.argtypes = [w.HANDLE, w.UINT]
    k.CloseHandle.argtypes = [w.HANDLE]
    nt = ctypes.WinDLL("ntdll")
    nt.NtResumeProcess.argtypes = [w.HANDLE]
    job = k.CreateJobObjectW(None, None)
    info = Extended()
    info.basic.flags = 0x2000                                   # end everything when the last handle closes
    h = int(p._handle)
    ok = job and k.SetInformationJobObject(job, 9, ctypes.byref(info), ctypes.sizeof(info)) and k.AssignProcessToJobObject(job, h)
    if not ok:
        p.kill()
        raise OSError(ctypes.get_last_error(), "could not bind the program to this one")
    nt.NtResumeProcess(h)
    return k, job


class Bound:
    """A running program. `lock`: a store.Lock that the program also holds on Mac and Linux, until it has really ended."""

    def __init__(self, command, log=None, lock=None, cwd=None, env=None):
        out = open(log, "ab") if log else None
        o = dict(cwd=cwd, env=env, stdin=subprocess.DEVNULL)
        if out:
            o.update(stdout=out, stderr=subprocess.STDOUT)
        self.job = None
        try:
            if sys.platform == "win32":
                self.p = subprocess.Popen([str(x) for x in command], creationflags=0x4, **o)     # started asleep
                self.job = _windows_job(self.p)
            else:
                fds = (lock.file.fileno(),) if lock and lock.file else ()
                self.p = subprocess.Popen([str(x) for x in command], start_new_session=True, pass_fds=fds, **o)
        finally:
            if out:
                out.close()

    def poll(self):
        return self.p.poll()

    def stop(self):
        """Ends the program and everything it started."""
        if self.job:
            self.job[0].TerminateJobObject(self.job[1], 1)
        elif self.p.poll() is None:
            try:
                os.killpg(self.p.pid, signal.SIGKILL)
            except ProcessLookupError:
                pass
        try:
            self.p.wait(30)
        except subprocess.TimeoutExpired:
            pass

    def close(self):
        self.stop()
        if self.job:
            self.job[0].CloseHandle(self.job[1])
            self.job = None


def run(command, limit=None, progress=None, frozen=None, stop=None, **o):
    """Runs a program to its end -> (code, None), or stops it -> (None, reason).
    limit: seconds in all. frozen: seconds without a change of progress(). stop: function, True = end now."""
    b = Bound(command, **o)
    try:
        start = seen = time.time()
        last = progress() if progress else None
        while True:
            code = b.poll()
            if code is not None:
                return code, None
            now = time.time()
            if progress:
                new = progress()
                if new != last:
                    last, seen = new, now
            if limit and now - start > limit:
                return None, f"stopped: not ready after {limit:.0f} s"
            if frozen and now - seen > frozen:
                return None, f"stopped: frozen, nothing new for {frozen:.0f} s"
            if stop and stop():
                return None, "stopped on request"
            time.sleep(.2)
    finally:
        b.close()

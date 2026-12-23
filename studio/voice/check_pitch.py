"""Middle pitch of voice clips. Finds takes that are far too deep or too high; the closeness score misses those.

  python studio/voice/check_pitch.py FILE...                                 pitch, change first to last third, seconds
  python studio/voice/check_pitch.py --project SLUG                          the locked voices against their known pitch
  python studio/voice/check_pitch.py --project SLUG --episode ep04           every take of an episode against its locked voice

It first tests itself on 120, 180 and 250 Hz tones. "LOOK" marks a take outside the range in cast.json; that range is a
working guess, so listen before throwing a take away. Needs numpy only.
"""
import argparse, os, sys
from pathlib import Path
import numpy as np
import voicelib as V


def track(y, sr):
    """pitch per 10 ms by normalised autocorrelation (unchanged from the original pitch.py)"""
    N = int(.045 * sr); lo, hi = int(sr / 420), int(sr / 75); out = []; top = np.sqrt(np.mean(y ** 2))
    for s in range(0, len(y) - N - hi, int(.01 * sr)):
        a = y[s:s + N]
        if np.sqrt(np.mean(a ** 2)) < .35 * top: continue
        c = np.correlate(y[s:s + N + hi], a, "valid"); e = np.convolve(y[s:s + N + hi] ** 2, np.ones(N), "valid")
        r = c / np.sqrt(e * e[0] + 1e-12); r[:lo] = -1; m = r[lo:].max()
        if m < .6: continue
        k = lo + np.argmax(r[lo:] >= .92 * m)          # first strong peak: avoids octave-down errors
        while k + 1 < len(r) and r[k + 1] > r[k]: k += 1
        out.append(sr / k)
    return np.array(out)


def self_test():
    ok = True
    for f in (120, 180, 250):
        t = np.arange(24000) / 24000; g = round(np.median(track(sum(np.sin(2 * np.pi * f * n * t) / n for n in range(1, 8)), 24000)))
        ok &= abs(g - f) <= 2
        if abs(g - f) > 2: print(f"test tone {f} read as {g}")
    return ok


def measure(path):
    y, sr = V.read_wav(path); h = track(y, sr); a, b = V.speech_span(y, sr); n = max(1, len(h) // 3)
    if not len(h): return None, 0., b - a
    return float(np.median(h)), float(np.median(h[-n:]) - np.median(h[:n])), b - a


def allowed(P, who):
    c = P.cast["voices"].get(who, {}); hz = c.get("locked_pitch_hz") or measure(P.voice(who)[0])[0]
    return c.get("pitch_ok_hz") or [round(hz * 2 ** (-4 / 12)), round(hz * 2 ** (4 / 12))]


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("files", nargs="*"); p.add_argument("--project"); p.add_argument("--episode"); a = p.parse_args()
    if not self_test(): V.stop("the pitch tracker fails its own tones; do not trust its numbers")
    print("test tones 120, 180, 250 Hz: right"); bad = 0

    def row(name, f, rng=None):
        nonlocal bad
        hz, ch, sec = measure(f); look = hz is None or (rng and not rng[0] <= hz <= rng[1]); bad += bool(look)
        print(f"{name:24} " + (f"{hz:4.0f} Hz  change {ch:+4.0f}" if hz else "no voice found ") + f"  {sec:.2f} s" + (f"  LOOK: outside {rng[0]}-{rng[1]} Hz" if look and rng else ""), flush=True)
    for f in a.files: row(Path(f).stem, f)
    if a.project:
        P = V.Project(a.project)
        if a.episode:
            d = P.work_dir(a.episode)
            for l in P.lines(a.episode):
                if not P.has_voice(l["character"]): continue
                for f in sorted(d.glob(l["id"] + "_*.wav")): row(f.stem, f, allowed(P, l["character"]))
        else:
            for c, v in P.cast["voices"].items():
                if P.has_voice(c): hz = v.get("locked_pitch_hz"); row("LOCKED " + c, P.voice(c)[0], [hz - 3, hz + 3] if hz else None)
    print(f"{bad} to look at" if bad else "nothing unusual")


if __name__ == "__main__": main()

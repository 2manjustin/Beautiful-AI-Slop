"""sound_check.py FILE [--frames 983] [--fps 24] : measures a mix or the sound of a finished film. It cannot hear: a person must listen as well.
FAULT  loudness outside -15.5 to -12.5 LUFS (goal -14) | true peak above -0.9 dB | clipped samples | sound and picture differ by more than .06 s (--frames)
look   sharp ticks (often wanted effects), silences over .3 s, left and right unequal
Limits and tick finder from originals/second_reviewer_check.py. Exit code 0 = OK, 1 = fault."""
import sys, re, argparse, subprocess
import numpy as np
SR = 48000
def pcm(f): return np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", f, "-vn", "-ac", "2", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True).stdout, np.float32).reshape(-1, 2)
def loud(f):
    t = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", f, "-vn", "-af", "ebur128=peak=true", "-f", "null", "-"], capture_output=True).stderr.decode("utf8", "ignore"); t = t[t.rfind("Summary:"):]; g = lambda k: float((re.findall(k + r":\s*(-?[\d.]+|-inf)", t) or ["nan"])[0]); return g("I"), g("LRA"), g("Peak")
def ticks(X):
    out = []
    for c in range(2):
        d = np.abs(np.diff(X[:, c].astype(np.float64), 3)); n = len(d) // 48 * 48
        if n < 48 * 41: continue
        m = d[:n].reshape(-1, 48).max(1); med = np.median(np.lib.stride_tricks.sliding_window_view(np.pad(m, 20, mode="edge"), 41), 1); out += [i / 1000 for i in np.flatnonzero(m > 12 * med + .004)]
    K = []
    for t in sorted(out): K and t - K[-1] < .06 or K.append(t)
    return K
def check(f, frames=None, fps=24):
    X = pcm(f)
    if not len(X): return ["no sound in this file"], [], ""
    I, R, P = loud(f); bad = []; note = []; x = X.mean(1); clip = int((np.abs(X) > .999).sum()); T = len(X) / SR
    if not -15.5 < I < -12.5: bad.append(f"loudness {I} LUFS (goal -14)")
    if P > -.9: bad.append(f"true peak {P} dB (limit -1)")
    if clip: bad.append(f"{clip} clipped samples")
    if frames and abs(T - frames / fps) > .06: bad.append(f"sound {T:.2f} s, picture {frames / fps:.2f} s")
    e = np.abs(x[:len(x) // 480 * 480]).reshape(-1, 480); q = np.sqrt((e ** 2).mean(1)) < 1e-3; s = []; i = 0
    while i < len(q):
        j = i
        while j < len(q) and q[j]: j += 1
        if j - i > 30: s.append((i / 100, j / 100))
        i = max(j, i + 1)
    s and note.append(f"silences over .3 s: {s}"); K = ticks(X); K and note.append(f"{len(K)} sharp ticks, first at {[round(float(t), 2) for t in K[:12]]} s: a wanted effect there?")
    b = 20 * np.log10((X[:, 0].std() + 1e-9) / (X[:, 1].std() + 1e-9)); abs(b) > 1.5 and note.append(f"left/right differ by {b:+.1f} dB"); return bad, note, f"{T:.2f} s, {I} LUFS, range {R}, true peak {P} dB"
if __name__ == "__main__":
    A = argparse.ArgumentParser(); A.add_argument("file"); A.add_argument("--frames", type=int); A.add_argument("--fps", type=float, default=24); a = A.parse_args(); bad, note, t = check(a.file, a.frames, a.fps)
    for b in bad: print("  FAULT ", b)
    for b in note: print("  look  ", b)
    print(f"SOUND {'FAIL' if bad else 'OK'}: {t} (measured, nobody listened)"); sys.exit(1 if bad else 0)

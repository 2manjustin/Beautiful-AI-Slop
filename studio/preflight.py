"""preflight.py SERIES/EP [--film WORK] [--audio]   finds the mistakes that would waste time at the graphics card, in seconds and without it.

Always checks: the settings file (check_config.py), every sound, every voice line (file there, word times inside the file and equal to the script, voice inside the film, no two people by accident on top of each other), panels and captions.
--film WORK   also the exported shots: every shot there, right number of pictures, light reference picture that belongs to the export, sleeves not coloured from a stretched arm, looks that are out of date
--audio       also the finished mix: as long as the picture
--mark FILE   writes FILE when there are no faults, removes it when there are
FAULT = do not start. NOTE = look once. Ends with code 1 when there are faults. The names of shots that are not filmed in Roblox Studio go after --not: --not b3b,end"""
import glob, hashlib, json, os, sys
H = os.path.dirname(os.path.abspath(__file__)); sys.dont_write_bytecode = True; sys.path[:0] = [H + "/pipeline", H + "/pipeline/lib", H + "/film"]
import machine, manifest as M, check_config


def seconds(wav):
    import sound_kit as K
    x = K.load(wav); return len(x) / K.SR


def voices(E):
    """-> faults, notes"""
    F, N = [], []; B = []
    for i in E.missing: l = E.lines[i]; (N if E.source(l) else F).append(f"voice {i}: " + ("a finished take is there, the next sound build measures its words" if E.source(l) else "there is no finished voice file"))
    for l in E.d["vo_lines"]:
        W = l["words"]
        if not W: continue
        if [M.plain(w[0]) for w in W] != [M.plain(x) for x in M.tokens(l["text"])]: F.append(f"voice {l['id']}: its measured words are not the words of the script"); continue
        n = seconds(l["wav"])
        if any(b <= a for _, a, b in W) or any(q[1] < p[1] - 1e-6 for p, q in zip(W, W[1:])): F.append(f"voice {l['id']}: its word times run backwards")
        if W[-1][2] - l["t"] > n + .1: F.append(f"voice {l['id']}: its word times end at {W[-1][2] - l['t']:.2f} s, but the file is only {n:.2f} s long")
        if l["end"] > E.length + .02: F.append(f"voice {l['id']}: ends at {l['end']:.2f} s, after the film ({E.length:.2f} s)")
        if l["start"] < -.001: F.append(f"voice {l['id']}: starts before the film")
        B.append((l["start"], l["end"], l["id"], l["character"]))
    for a, b in zip(sorted(B), sorted(B)[1:]):
        if a[1] > b[0] + .12: N.append(f"voices {a[2]} and {b[2]} overlap by {a[1] - b[0]:.2f} s. Is that meant?")
    return F, N


def screen(E):
    F, N = [], []
    if E.missing: return F, ["captions and panels tied to voices are checked when all voices are there"]
    try: C = E.captions(); P = E.hud(); G = E.graphics()
    except (SystemExit, AssertionError, KeyError) as e: return [f"captions or panels: {e}"], N
    for q in C:
        if q["t1"] - q["t0"] < .2: N.append(f"caption '{q['text']}' is only {q['t1'] - q['t0']:.2f} s long")
    for k, q in [("panel " + p["title"], p) for p in P] + [("graphic " + os.path.basename(g["file"]), g) for g in G] + [("caption " + c["text"], c) for c in C]:
        if q["t1"] <= q["t0"]: F.append(f"{k}: ends before it starts")
        elif q["t1"] > E.length + .3: N.append(f"{k}: goes on {q['t1'] - E.length:.2f} s after the film")
    F += [f"graphic {g['file']} is not there" for g in G if not os.path.exists(g["file"])]; return F, N


def film(E, W, leave=()):
    import state
    F, N = [], []; packed = {}
    if glob.glob(W + "/bundles/*.zip"): import pack; S = pack.Store(W); packed = S.shots; S.close()
    for c in E.shots:
        s = c["id"]; d = f"{W}/shots/{s}/"
        if s in leave: continue
        if not os.path.exists(d + "scene.json"): F.append(f"shot {s}: not exported (no {d}scene.json)"); continue
        try: J = state.load(d + "scene.json")
        except ValueError: F.append(f"shot {s}: scene.json is damaged"); continue
        sub = J.get("sub") or 1
        if J["frames"] != c["frames"] * sub: F.append(f"shot {s}: exported with {J['frames'] / sub:g} frames, the settings file wants {c['frames']}. Export it again")
        if len(J.get("vfov", [])) != J["frames"]: F.append(f"shot {s}: the camera has {len(J.get('vfov', []))} positions for {J['frames']} pictures")
        if not os.path.exists(d + "key.png"): F.append(f"shot {s}: the light reference picture key.png is missing")
        elif not J.get("key"): N.append(f"shot {s}: exported by an older tool, nobody can tell whether its light reference picture is up to date")
        elif J["key"] != hashlib.sha256(state.raw(d + "key.png")).hexdigest()[:16]: F.append(f"shot {s}: the light reference picture does not belong to this export. Export the shot again")
        elif J.get("key_kept"): N.append(f"shot {s}: exported with the light reference picture of an earlier export (KEEPKEY). Right only when lights and set did not change")
        for k, (r, f) in (J.get("stretched") or {}).items(): N.append(f"shot {s}: the colours of {k} come from a pose where it is {r} times larger than usual, dark patches are likely. Export again with REFAT={f}")
        if s not in packed: F.append(f"shot {s}: not packed yet. Run: python studio/film/pack.py add {W} {s}")
        elif os.path.exists(d + "look.json") and not state.look_ok(W, s): N.append(f"shot {s}: its lights were fitted for an older version and will be fitted again")
    return F, N


def audio(E):
    f = E.build + "/audio/mix.wav"
    if not os.path.exists(f): return [f"there is no finished sound {f}. Run build_audio.py first"], []
    n = seconds(f); return ([f"the sound is {n:.2f} s long, the picture {E.length:.2f} s"] if abs(n - E.length) > .5 / E.fps + .002 else []), []


def run(ref, work=None, leave=(), sound=False):
    """-> (faults, notes) without printing"""
    c = check_config.Check(ref); F, N = list(c.faults), list(c.notes)
    if F: return F, N      # with a broken settings file the rest would only repeat it
    E = M.Episode(ref); T = [voices(E), screen(E)] + ([film(E, work.rstrip("/\\"), leave)] if work else []) + ([audio(E)] if sound else [])
    for f, n in T: F += f; N += n
    return F, N


def main(a):
    val = lambda k: a[a.index(k) + 1] if k in a and a.index(k) + 1 < len(a) else None; ref = a[0] if a and not a[0].startswith("-") else sys.exit(__doc__)
    machine.activate(); F, N = run(ref, val("--film"), (val("--not") or "").split(","), "--audio" in a)
    m = val("--mark")
    if m and F and os.path.exists(m): os.remove(m)
    if m and not F: open(m, "w").write(f"{ref} {len(N)} notes\n")
    for t in F: print("  FAULT  " + t)
    for t in N: print("  NOTE   " + t)
    print(f"PREFLIGHT {ref}: " + (f"{len(F)} faults, do not start" if F else "OK, ready") + f", {len(N)} notes"); return 1 if F else 0


if __name__ == "__main__": sys.exit(main(sys.argv[1:]))

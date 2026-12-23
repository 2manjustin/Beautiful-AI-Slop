"""check.py EP    runs every check of an episode and writes one plain report. EP is a number, for example 5.

check.py EP                 -> check_report.txt and check_report.json in the folder of the episode
check.py EP --before-film   leaves out the checks of the finished film

PASS = measured and good. FAIL = measured and wrong. NOT CHECKED = could not be measured; it never counts as good.
Ends with 0 when all passed, 1 when something failed, 2 when nothing failed but something was not checked."""
import difflib, re, subprocess, sys, time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import build_audio, captions, common, quality_floor
from common import Stop, paths
from episode import Episode, plain, tokens
import numpy as np
from PIL import Image

PASS, FAIL, OPEN = "PASS", "FAIL", "NOT CHECKED"
SAME = .85          # so much of the heard text must be the text of the script
SMALL = "zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen".split()
TENS = "zero ten twenty thirty forty fifty sixty seventy eighty ninety".split()


# ------------------------------------------------------------------ story and settings
def story(E, add):
    D = E.d
    longest = D.get("max_seconds")
    if longest:
        add(PASS if E.length <= longest + 1e-6 else FAIL, "the film is not too long", f"{E.length:.2f} s, at most {longest:.1f}")
    else:
        add(OPEN, "the film is not too long", "max_seconds is missing in the settings")
    loop = D.get("open_loop")
    if not loop:
        add(OPEN, "the opening question", "open_loop is missing in the settings")
        return
    a, z = E.t(loop["opens"]), E.t(loop["answered"])
    add(PASS if a <= 3 else FAIL, "the question opens in the first 3 seconds", f"{a:.1f} s")
    add(PASS if z >= E.length * .4 else FAIL, "the answer does not come too early", f"at {z / E.length:.0%} of the film, at least 40%")


# ------------------------------------------------------------------ voices
def _number(n):
    if n < 20:
        return SMALL[n]
    if n < 100:
        return TENS[n // 10] + (" " + SMALL[n % 10] if n % 10 else "")
    if n < 1000:
        return SMALL[n // 100] + " hundred" + (" " + _number(n % 100) if n % 100 else "")
    if n < 1000000:
        return _number(n // 1000) + " thousand" + (" " + _number(n % 1000) if n % 1000 else "")
    return str(n)


def _letters(text):
    return plain(re.sub(r"\d+", lambda m: f" {_number(int(m[0]))} ", re.sub(r"(?<=\d),(?=\d)", "", text)))


def heard_line(line, timing):
    """compares what the listener heard with the script -> (status, words)"""
    text, heard = line.get("say") or line["text"], (timing or {}).get("heard") or ""
    if not timing:
        return OPEN, "no word times: this line has no voice yet"
    if not heard.strip():
        return OPEN, "nobody has listened to this recording (\"heard\" is empty). Use build_audio.py --use, or listen yourself"
    if re.search(r"[\u3040-\u9fff]", text) or "[BLEEP]" in text and not line.get("say"):
        return OPEN, "the program cannot compare Mandarin or a bleeped word. Listen yourself"
    like = difflib.SequenceMatcher(None, _letters(text), _letters(heard), autojunk=False).ratio()
    return (PASS if like >= SAME else FAIL), f"{like:.0%} the same" + ("" if like >= SAME else f". Heard: '{heard}'. Script: '{text}'")


def voices(E, add):
    if not E.lines:
        add(OPEN, "voices", "the settings file has no spoken lines")
        return
    add(FAIL if E.missing else PASS, "every line has a voice", "missing: " + " ".join(E.missing) if E.missing else f"{len(E.lines)} lines")
    for name, line in E.lines.items():
        rule = f"line {name}: the right words are spoken"
        v = line["timing"]
        if v and v.get("sound") and v["sound"] != common.file_sha(line["wav"]):
            add(FAIL, rule, "the sound file was changed after its words were measured. Use build_audio.py --use again")
        elif v and [plain(w[0]) for w in v["words"]] != [plain(w) for w in tokens(line["text"])]:
            add(FAIL, rule, "the word times belong to another text")
        else:
            add(rule=rule, **dict(zip(("status", "info"), heard_line(line, v))))


# ------------------------------------------------------------------ captions
def caption_rules(E, add):
    for status, rule, info in captions.rules(E):
        add(status, rule, "; ".join(info))


# ------------------------------------------------------------------ sound
def sound(E, add):
    known = build_audio.known_sounds()
    lost = sorted({s["sound"] for s in E.d.get("sfx", [])} - known)
    add(FAIL if lost else PASS, "every effect exists", "missing: " + " ".join(lost) if lost else "")
    mix, report = E.folder / "audio" / "mix.wav", E.folder / "audio" / "report.json"
    if not (mix.exists() and report.exists()):
        add(OPEN, "the sound mix", "there is no mix yet. Run build_audio.py first")
        return
    K, r = common.sound_kit(), common.load(report)
    add(PASS if r["key"] == build_audio.mix_key(E) else FAIL, "the mix belongs to these settings and voices",
        "" if r["key"] == build_audio.mix_key(E) else "something changed after the mix. Run build_audio.py again")
    want = E.d.get("loudness", {}).get("lufs", -14.)
    loud, peak = K.measure(str(mix))
    add(PASS if abs(loud - want) <= 1 else FAIL, "loudness of the mix", f"{loud:.1f} LUFS, wanted {want:.0f}, 1 more or less is fine")
    add(PASS if peak <= -1 + 1e-6 else FAIL, "the mix does not crackle", f"true peak {peak:.1f} dB, at most -1")
    long = len(K.load(str(mix))) / K.SR
    add(PASS if abs(long - E.length) < .03 else FAIL, "the sound is as long as the picture", f"{long:.2f} and {E.length:.2f} s")
    bad = [w for w in r["mute_windows"] if w["music_peak"] >= 1e-4]
    if r["mute_windows"]:
        add(FAIL if bad else PASS, "music is silent where asked", ", ".join(f"not at {w['t']:.2f} s" for w in bad))
    add(FAIL if r["clicks"] else PASS, "no clicks in the voices", f"{r['clicks']} found" if r["clicks"] else "")
    notes = [*r["warnings"], *(f"voice missing: {m}" for m in r["missing"])]
    add(FAIL if notes else PASS, "the mixer had no warnings", "; ".join(map(str, notes)))


# ------------------------------------------------------------------ pictures
def farm():
    """the render service, which knows if a shot is final and how it was graded"""
    where = str(paths.root() / "pipeline" / "render")
    if where not in sys.path:
        sys.path.append(where)
    import farm_settings, finals
    return farm_settings, finals


def graded(E, c):
    """does the finished picture come from the raw one, with the grade that was released?"""
    settings, _ = farm()
    d = paths.finals(E.name, c["id"])
    grade = common.load(d / "release.json")["grade"]
    names = [f"{f:04d}.png" for f in sorted({1, c["frames"] // 2 + 1, c["frames"]})]
    if not all((d / "final_raw" / n).exists() for n in names):
        return OPEN, "the raw pictures are not there, so the grade cannot be repeated"
    work, _code = settings.grader(grade)
    worst = 0
    for n in names:
        again = paths.temp("grade") / f"{E.name}_{c['id']}_{n}"
        work(d / "final_raw" / n, again, int(n[:4]))
        A, B = (np.asarray(Image.open(p).convert("RGB"), np.float32) for p in (again, d / "graded" / n))
        again.unlink()
        if A.shape != B.shape:
            return FAIL, f"picture {n}: the raw and the graded picture have different sizes"
        worst = max(worst, float(np.abs(A - B).mean()))
    return (PASS if worst < 1 else FAIL), f"grade {grade}, difference {worst:.2f} of 255 (limit 1), {len(names)} pictures repeated"


def pictures(E, add):
    try:
        quality_floor.benchmark()
        add(PASS, "the benchmark pictures are there and readable")
        ready = True
    except quality_floor.NoBenchmark as e:
        add(FAIL, "the benchmark pictures are there and readable", str(e))
        ready = False
    with ProcessPoolExecutor(3) as pool:
        for c in E.shots:
            name, folder = c["id"], E.pictures(c)
            files = [folder / f"{f:04d}.png" for f in range(1, c["frames"] + 1)]
            lost = [p.stem for p in files if not p.exists()]
            there = [p for p in files if p.exists()]
            if lost:
                add(FAIL, f"shot {name}: finished", f"{len(lost)} of {len(files)} pictures are missing in {folder}")
            elif folder != paths.finals(E.name, name) / "graded":
                add(OPEN, f"shot {name}: finished", "the pictures are in another folder, so the render service cannot confirm them")
            else:
                guard(add, f"shot {name}: finished", lambda: _final(E, c))
            if not there:
                add(OPEN, f"shot {name}: quality floor", "no pictures")
            elif not ready:
                add(FAIL, f"shot {name}: quality floor", "nothing to compare with, see the benchmark pictures")
            else:
                guard(add, f"shot {name}: quality floor", lambda: _floor(c, there, len(files), E.size, pool))
            if not lost:
                guard(add, f"shot {name}: colour grade", lambda: graded(E, c))


def _final(E, c):
    ok, why = farm()[1].is_final(E.name, c["id"], c["frames"])
    return (PASS if ok else FAIL), "" if ok else why


def _floor(c, there, wanted, size, pool):
    mood = c.get("mood", "evening")
    r = quality_floor.check(there, mood, pool=pool, size=size)
    if not r["ok"]:
        return FAIL, f"mood {mood}. " + "; ".join(quality_floor.words(r))
    if len(there) < wanted:
        return OPEN, f"only {len(there)} of {wanted} pictures could be measured; these were good"
    return PASS, f"mood {mood}, {len(there)} pictures"


# ------------------------------------------------------------------ the finished film
def film(E, add):
    file = E.folder / "film" / f"{E.name}.mp4"
    if not file.exists():
        add(OPEN, "the finished film", "it is not made yet. Run make_film.py --final")
        return
    q = subprocess.run([paths.ffprobe(), "-v", "error", "-count_frames", "-select_streams", "v", "-show_entries",
                        "stream=width,height,nb_read_frames", "-of", "csv=p=0", str(file)], capture_output=True, text=True).stdout.strip()
    want = f"{E.size[0]},{E.size[1]},{E.frames}"
    add(PASS if q == want else FAIL, "film: size and number of pictures", f"{q}, wanted {want}")
    sources = [E.path, E.folder / "audio" / "mix.wav", *(E.pictures(c) / f"{f:04d}.png" for c in E.shots for f in (1, c["frames"]))]
    newer = [p for p in sources if p.exists() and p.stat().st_mtime > file.stat().st_mtime]
    add(FAIL if newer else PASS, "film: newer than its pictures, sound and settings", f"changed later: {newer[0]}" if newer else "")
    e = subprocess.run([paths.ffmpeg(), "-v", "info", "-nostdin", "-i", str(file), "-vf", "blackdetect=d=0.04:pix_th=0.05", "-af",
                        "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True, encoding="utf-8", errors="replace")
    black = re.findall(r"black_start:([\d.]+)", e.stderr)
    add(FAIL if black else PASS, "film: no black pictures", "at " + ", ".join(f"{t} s" for t in black) if black else "")
    peak, loud = re.findall(r"Peak:\s+(-?[\d.]+)", e.stderr), re.findall(r"I:\s+(-?[\d.]+) LUFS", e.stderr)
    if e.returncode or not peak or not loud:
        add(OPEN, "film: sound", "there is no sound that could be measured")
        return
    target = E.d.get("loudness", {}).get("lufs", -14.)
    add(PASS if abs(float(loud[-1]) - target) <= 1 else FAIL, "film: loudness", f"{loud[-1]} LUFS, wanted {target:.0f}")
    add(PASS if float(peak[-1]) <= -.5 else FAIL, "film: does not crackle", f"true peak {peak[-1]} dB, at most -0.5")


# ------------------------------------------------------------------ running and writing
def guard(add, rule, job):
    """a check that breaks counts as NOT CHECKED"""
    try:
        add(rule=rule, **dict(zip(("status", "info"), job())))
    except (Exception, SystemExit) as e:
        add(OPEN, rule, f"the check could not run: {type(e).__name__}: {e}")


GROUPS = [("Story", story), ("Voices", voices), ("Captions and boxes", caption_rules), ("Sound", sound), ("Pictures", pictures), ("Film", film)]


def every(n, with_film=True):
    """-> [(group, status, rule, info)]"""
    out = []
    try:
        E = Episode(n)
    except (Exception, SystemExit) as e:
        return [("Settings", FAIL, "the settings file can be read", f"{type(e).__name__}: {e}")]
    for name, job in GROUPS:
        if job is film and not with_film:
            continue
        add = lambda status, rule, info="", name=name: out.append((name, status, rule, str(info)))
        before = len(out)
        try:
            job(E, add)
        except (Exception, SystemExit) as e:
            add(OPEN, f"{name}: the rest of this part", f"the check could not run: {type(e).__name__}: {e}")
        if len(out) == before:
            add(OPEN, name, "nothing was measured")
    return out


def verdict(R):
    return FAIL if any(r[1] == FAIL for r in R) else OPEN if not R or any(r[1] != PASS for r in R) else PASS


def report(n, film=True):
    R = every(n, film)
    result, count = verdict(R), {s: sum(r[1] == s for r in R) for s in (PASS, FAIL, OPEN)}
    title = f"{paths.episode_name(n)}: {result}. " + ", ".join(f"{v} {k}" for k, v in count.items())
    L = [title, time.strftime("%Y-%m-%d %H:%M") + ("" if film else ", before the film was made"), ""]
    for status, head in ((FAIL, "Must be repaired"), (OPEN, "Could not be measured: look or listen yourself"), (PASS, "Good")):
        rows = [r for r in R if r[1] == status]
        if rows:
            L += [f"{head}:", *(f"  {status:12} {g}: {rule}" + (f"\n               {info}" if info else "") for g, _, rule, info in rows), ""]
    L += ["No program can judge if a face looks right, a hand goes through a table, a joke is funny or a voice sounds natural.",
          "Watch the film once with sound and once without."]
    folder = paths.episode_dir(n, make=True)
    (folder / "check_report.txt").write_text("\n".join(L) + "\n", encoding="utf-8")
    common.save(folder / "check_report.json", dict(result=result, film=film, checks=[dict(zip(("part", "status", "rule", "info"), r)) for r in R]))
    print("\n".join(L))
    print("report:", folder / "check_report.txt")
    return {PASS: 0, FAIL: 1, OPEN: 2}[result]


def run(a):
    if len([x for x in a if not x.startswith("--")]) != 1:
        raise Stop("write for example: check.py 5")
    return report(next(x for x in a if not x.startswith("--")), "--before-film" not in a)


if __name__ == "__main__":
    common.main(run)

"""Make takes only until every line has enough usable ones. Same voices and same seeds as make_lines.py, fewer takes.

  python studio/voice/run_takes.py --project SLUG --episode ep04 [--enough 3] [--takes 8] [--line ID]

One round = one batch for every line that still needs it (graphics card), then the word check of the new takes (processor).
A line is finished when --enough takes have all the words, or when --takes takes exist. Changed words, voice or acting clip
make old takes invalid; unchanged lines are never made again. Mandarin always gets all takes, a machine cannot check it.
With the setting gpu_lock each round asks the shared card queue, which ends a job after 7 minutes; the next round goes on.
The user still chooses by ear. Needs whisper_python in studio/pipeline/machine.local.json (or this Python, when it has whisper).
"""
import argparse, subprocess, sys
from pathlib import Path
import voicelib as V, make_lines as M


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--project", required=True); p.add_argument("--episode", required=True); p.add_argument("--line", action="append")
    p.add_argument("--enough", type=int, default=3); p.add_argument("--takes", type=int, default=8); p.add_argument("--batch", type=int, default=2); p.add_argument("--seed", type=int, default=300)
    a = p.parse_args(); here = Path(__file__).parent; P = V.Project(a.project); L = M.plan(P, a.episode, a); out = P.work_dir(a.episode)
    base = ["--project", a.project, "--episode", a.episode]; own = [q for i in a.line or [] for q in ("--line", i)]
    sys.path.append(str(V.REPO / "studio/pipeline/lib")); import machine
    ears = machine.settings().get("whisper_python") or sys.executable
    run = lambda py, tool, *x: subprocess.run([py, "-X", "utf8", str(here / tool), *base, *map(str, x)]).returncode and V.stop(f"{tool} did not finish. Start this again; finished takes are kept")
    count = lambda: (V.read_json(out / "takes.json") if (out / "takes.json").exists() else {})
    done = lambda R: {l["id"]: sum(M.is_done(R, P, l, int(q.rsplit("_t", 1)[1])) for q in R if q.rsplit("_t", 1)[0] == l["id"]) for l in L}
    q = machine.settings().get("gpu_lock"); card = [machine.settings().get("bash") or "bash", q] if q else []
    make = lambda *x: subprocess.run([*card, sys.executable, "-X", "utf8", str(here / "make_lines.py"), *base, *map(str, x)]).returncode
    if count(): run(ears, "check_words.py", "--new")      # left over from an interrupted run
    for _ in range((a.takes + a.batch - 1) // a.batch * (3 if card else 1)):      # a round that the queue ended early is repeated
        n = done(count()); need = [l["id"] for l in L if M.passed(count(), P, l, out) < a.enough]
        if not need: break
        print(f"still needed: {' '.join(need)}", flush=True)
        bad = make("--until-pass", a.enough, "--takes", a.takes, "--batch", a.batch, "--seed", a.seed, *own)
        if bad and done(count()) == n: V.stop("make_lines.py made no take. Read its message above; finished takes are kept")
        run(ears, "check_words.py", "--new")
        if done(count()) == n: break
    R = count(); made = 0
    for l in L:
        k = done(R)[l["id"]]; made += k; ok = M.passed(R, P, l, out)
        print(f"{l['id']:10} {k} takes, {ok} usable" + ("" if ok >= a.enough else "   LISTEN FIRST: few usable takes" if ok else "   NO TAKE PASSED THE WORD CHECK"))
    print(f"{made} takes instead of {len(L) * a.takes}. Next: check_pitch.py, then listening_file.py for the user's ear.")


if __name__ == "__main__": main()

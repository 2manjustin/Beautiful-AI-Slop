"""run_film.py WORK test|full [SHOT..]   films a whole episode in Roblox Studio on the PC, several shots per Studio start.

  test   lights and every 4th frame at half size -> shots/ID/test. Look at these first (outside grade 8 or better), correct with fix.json
  full   every picture at 1080x1920, then the frames are joined -> joined/ID.zip
Start it again at any time: finished shots are skipped, a shot that was cut off goes on at its first missing picture, and a shot whose
data, light picture, look or corrections changed is made new. To stop between two turns create the file WORK/HOLD.
Each turn asks the shared card queue (setting gpu_lock) and stays under its limit. Only start when the PC is free and the user is not playing."""
import json, os, re, subprocess, sys, time
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(os.path.dirname(HERE), "pipeline/lib")]; sys.dont_write_bytecode = True
import machine, state, pack, join
TURN = 385; PAUSE = 45; MOST_MB = 160; SLOW = 90      # seconds of filming per turn (the queue ends a job after 420), pause for others, size of one place file, slow start of Studio


def pace(W):
    """measured seconds per picture and per shot start, or careful guesses"""
    try: L = [json.loads(x) for x in open(W + "/film_log.jsonl", encoding="utf-8")]
    except OSError: L = []
    mid = lambda q, other: sorted(q)[len(q) // 2] if q else other
    return mid([x["pictures"] / x["frames"] for x in L if x.get("mode") == "full" and x.get("finished") and x.get("pictures", 0) > 5], .8), mid([x["build"] + x["lights"] for x in L if x.get("lights", 0) > 15], 80), mid([x["open"] for x in L if "open" in x], 40)


def choose(W, todo, mode, S):
    """the shots of the next turn: as many as fit into its time and into one place file. The first one always goes, it can be continued"""
    per, start, opening = pace(W); t = opening; take = []; blobs = set()
    for s in todo:
        need = (12 if state.look_ok(W, s) else start) + (state.missing(W, s) * per if mode == "full" else state.load(f"{W}/shots/{s}/scene.json")["frames"] / 4 * .35); b = blobs | set(state.load(f"{W}/shots/{s}/refs.json").values())
        if take and (t + 60 > TURN or S.size(b) > MOST_MB * 1e6): break
        take.append(s); t += need; blobs = b
    return take


def turn(W, reel, mode, shots):
    """one turn at the card. Returns the end code of film.py"""
    q = machine.get("gpu_lock"); c = [sys.executable, "-X", "utf8", "-u", HERE + "/film.py", W, reel, mode, str(TURN), *shots]
    return subprocess.run([machine.get("bash") or "bash", q, *c] if q else c, stdin=subprocess.DEVNULL).returncode


def drop(reel):
    """the place file is only needed for its turn"""
    for _ in range(20):
        try: os.remove(reel); return
        except FileNotFoundError: return
        except OSError: time.sleep(1)      # Studio still lets go of it


def main(a):
    if len(a) < 2 or a[1] not in ("test", "full"): sys.exit(__doc__)
    W = machine.slash(os.path.abspath(a[0])); mode = a[1]; pack.unpack(W); S = pack.Store(W); order = a[2:] or list(S.shots); bad = [s for s in order if s not in S.shots]
    if bad: sys.exit(f"STOP: not in the bundles: {' '.join(bad)}")
    for s in order:      # exported again with a small change: keep the lights and every picture that would come out the same
        if state.keep_look(W, s): print("KEPT the lights of", s, flush=True)
        k = state.start_raw(W, s) if mode == "full" and state.look_ok(W, s) and os.path.isdir(f"{W}/shots/{s}/raw") else 0
        if k: print(f"KEPT {k} pictures of {s}, {state.missing(W, s)} to film", flush=True)
    t0 = time.time(); stuck = 0; n = 0; names = {}
    left = lambda: sum(state.missing(W, s) if mode == "full" else not state.done(W, s, mode) for s in order) + sum(not state.look_ok(W, s) for s in order)
    while True:
        todo = [s for s in order if not state.done(W, s, mode)]
        if not todo: break
        if os.path.exists(W + "/HOLD"): print("HOLD: stopped between two turns"); return 3
        todo.sort(key=lambda s: order.index(s) + 1000 * names.get(s, 0)); take = choose(W, todo, mode, S); before = left(); n += 1; reel = f"{W}/reels/{'_'.join(take)[:60]}_{n}.rbxlx"; pack.reel(W, take, reel)
        code = turn(W, reel, mode, take); drop(reel); now = left(); print(f"TURN {n}: end code {code}, {len(todo)} shots were open, still missing {now}", flush=True)
        if code not in (0, 4): f = next((s for s in take if not state.done(W, s, mode)), take[0]); names[f] = names.get(f, 0) + 1      # a shot that fails goes to the end of the line
        stuck = stuck + 1 if now >= before else 0
        if stuck >= 2: print(f"STOP: two turns in a row without a new picture (shots {' '.join(take)}). Read the messages above before starting again"); return 1
        try: last = [json.loads(x) for x in open(W + "/film_log.jsonl", encoding="utf-8")]; slow = [x["open"] for x in last if "open" in x][-1:]
        except OSError: slow = []
        if slow and slow[0] > SLOW: print(f"NOTE: Roblox Studio needed {slow[0]:.0f} s to start. Is something else running on the PC?", flush=True)
        t = time.time()
        if mode == "full": joining(W, [s for s in take if state.done(W, s, "full")])
        if any(not state.done(W, s, mode) for s in order): time.sleep(max(0, PAUSE - (time.time() - t)))
    if mode == "full": joining(W, order)
    S.close(); print(f"FILM-END {mode}: {len(order)} shots, {n} Studio starts, {(time.time() - t0) / 60:.1f} minutes", flush=True); return 0


def joining(W, shots):
    shots = [s for s in shots if not join.joined(W, s)]
    if not shots: return
    q = machine.get("cpu_queue"); c = [sys.executable, "-X", "utf8", HERE + "/join.py", W, *shots]
    if subprocess.run([machine.get("bash") or "bash", q, *c] if q else c, stdin=subprocess.DEVNULL).returncode: sys.exit("STOP: joining the frames failed")


if __name__ == "__main__": sys.exit(main(sys.argv[1:]))

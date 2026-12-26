"""Make the voice lines of an episode in the locked voices, and record which takes the user approved.

  python studio/voice/make_lines.py --project SLUG --episode ep04 --dry-run          show the plan, no model needed
  python studio/voice/make_lines.py --project SLUG --episode ep04                    8 takes of every line
  python studio/voice/make_lines.py --project SLUG --episode ep04 --line 6_name --takes 16
  python studio/voice/run_takes.py  --project SLUG --episode ep04                    the same, but stops at a line when enough takes pass the word check
  python studio/voice/make_lines.py --project SLUG --episode ep04 --status           what exists, what is approved
  python studio/voice/make_lines.py --project SLUG --episode ep04 --approve 6_name FILE --user-words "yes, B is good"

Reads  projects/SLUG/episodes/EP/config.json (vo_lines) and projects/SLUG/voices/<character>/.
Takes  projects/SLUG/voices/work/EP/<line>_t<n>.wav + takes.json   (not in git; raw 24 kHz, never processed)
Approved takes: byte-exact copy in projects/SLUG/voices/takes/EP/ + approved.json.
Run it in the Voice Studio Python (qwen-tts). It can be stopped and started again: finished batches are kept.
"""
import argparse, json, math, time
from pathlib import Path
import voicelib as V


def plan(P, ep, a):
    L = P.lines(ep); ids = [l["id"] for l in L]
    for i in a.line or []:
        if i not in ids: V.stop(f"no line '{i}' in {ep}. Lines: {' '.join(ids)}")
    return [l for l in L if not a.line or l["id"] in a.line]


def identity(P, l):
    """what a take depends on; if one of these changes, old takes are stale"""
    d = dict(text=l["spoken"], language=l["language"], voice=V.sha256(P.voice(l["character"])[0])[:12]); c = P.acting(l)
    if c: d["acting"] = V.hashlib.sha256((V.sha256(c[0]) + c[1]).encode()).hexdigest()[:12]
    return d


def is_done(R, P, l, n):
    r = R.get(f"{l['id']}_t{n}"); d = identity(P, l)
    return bool(r) and all(r.get(k) == v for k, v in d.items()) and ("acting" in d or "acting" not in r)


def passed(R, P, l, out):
    """how many takes of this line, with today's words and voice, exist and passed check_words.py"""
    ns = [int(k.rsplit("_t", 1)[1]) for k in R if k.rsplit("_t", 1)[0] == l["id"]]
    return sum(is_done(R, P, l, n) and R[f"{l['id']}_t{n}"].get("ok") is True and (out / f"{l['id']}_t{n}.wav").exists() for n in ns)


def paused(project):
    """says loudly when the series is paused in its STATE.json; it does not block"""
    try: p = json.loads((project / "STATE.json").read_text(encoding="utf-8-sig")).get("pause") or {}
    except (OSError, ValueError): return
    if p.get("paused"): print(f"WARNING: production of this series is PAUSED. Go on only if the user has said \"{p.get('resume_word', 'continue')}\".", flush=True)


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--project", required=True); p.add_argument("--episode", required=True); p.add_argument("--line", action="append")
    p.add_argument("--takes", type=int, default=8); p.add_argument("--batch", type=int, default=4, help="takes made together; a different batch size gives different takes")
    p.add_argument("--seed", type=int, default=300, help="batch b uses seed+b (300 = the last released lines)"); p.add_argument("--max-new-tokens", type=int, default=300, help="length limit, about 12 per second")
    p.add_argument("--until-pass", type=int, metavar="N", help="make only the next batch, and only for lines with fewer than N takes that passed check_words.py (used by run_takes.py)")
    p.add_argument("--skip-missing", action="store_true", help="leave out characters that have no locked voice")
    p.add_argument("--dry-run", action="store_true"); p.add_argument("--status", action="store_true")
    p.add_argument("--approve", nargs=2, metavar=("LINE", "FILE")); p.add_argument("--user-words", help="the user's own words of approval")
    a = p.parse_args()
    P = V.Project(a.project); ep = a.episode; keep = P.voices / "takes" / ep
    if a.approve: return approve(P, ep, keep, a)
    L = plan(P, ep, a); batches = math.ceil(a.takes / a.batch)
    out = P.work_dir(ep) if a.dry_run or a.status else P.work(ep)
    R = V.read_json(out / "takes.json") if (out / "takes.json").exists() else {}
    if a.status:
        D = V.read_json(keep / "approved.json") if (keep / "approved.json").exists() else {}
        A = {**{k: dict(v, file=v["file"] + " (file only on the user's PC)", status=v.get("status", "see approved.json")) for k, v in D.get("only_on_pc", {}).items()}, **D.get("lines", {})}
        for l in L:
            n = sum(k.startswith(l["id"] + "_t") for k in R); ok = A.get(l["id"])
            stale = ok and ok["spoken"] != l["spoken"]
            print(f"{l['id']:10} {l['character']:10} {'voice locked ' if P.has_voice(l['character']) else 'NO VOICE YET '} takes {n:2}  " + ("APPROVED TAKE HAS OTHER WORDS " if stale else "") + (f"{ok['status']}: {ok['file']}" if ok else "not approved") + f"  | {l['text']}")
        return
    paused(P.root)
    miss = sorted({l["character"] for l in L if not P.has_voice(l["character"])})
    if a.dry_run:
        print(f"{P.root.name} {ep}: {len(L)} lines, {batches * a.batch} takes each -> {V.shown(out)}")
        for l in L:
            pace = P.cast["voices"].get(l["character"], {}).get("pace"); s = V.estimate_seconds(l["say"], pace)
            print(f"\n{l['id']}  ({l['character']}, {l['language']}, {l['delivery'] or 'no delivery note'})")
            print(f"  says     {l['spoken']}")
            if l["say"] != l["text"]: print(f"  caption  {l['text']}" + ("   (the listening file is NOT bleeped)" if "[BLEEP]" in l["text"] else ""))
            print(f"  about {s:.1f} s, only an estimate")
            if s * 12.5 > a.max_new_tokens * .8: print(f"  WARNING: may be cut off at {a.max_new_tokens / 12.5:.0f} s; raise --max-new-tokens")
            if l["character"] in miss: print("  NO LOCKED VOICE: design one first (design_voice.py), the user picks it"); continue
            for b in range(batches): print(f"  seed {a.seed + b} batch {a.batch}: " + " ".join(f"{l['id']}_t{b * a.batch + k + 1}" + ("(have)" if is_done(R, P, l, b * a.batch + k + 1) else "") for k in range(a.batch)))
        if miss: print("\nWithout a voice:", ", ".join(miss))
        return
    if miss and not a.skip_missing: V.stop(f"no locked voice for: {', '.join(miss)}. Make one with design_voice.py, or use --skip-missing")
    L = [l for l in L if l["character"] not in miss]
    todo = [(l, b) for l in L for b in range(batches) if not all(is_done(R, P, l, b * a.batch + k + 1) and (out / f"{l['id']}_t{b * a.batch + k + 1}.wav").exists() for k in range(a.batch))]
    if a.until_pass:
        todo = [(l, b) for l, b in todo if passed(R, P, l, out) < a.until_pass]; first = {}
        for l, b in todo: first.setdefault(l["id"], b)
        todo = [(l, b) for l, b in todo if b == first[l["id"]]]
    if not todo: print("no more takes needed" if a.until_pass else "all takes exist already"); return
    V.share_the_card()
    old = out / "old" / time.strftime("%Y%m%d_%H%M%S")      # takes with other words are moved aside, never deleted
    for l, b in todo:
        for k in range(a.batch):
            f = out / f"{l['id']}_t{b * a.batch + k + 1}.wav"
            if f.exists(): old.mkdir(parents=True, exist_ok=True); f.replace(old / f.name); R.pop(f.stem, None)
    generate(P, L, todo, R, out, a)


def generate(P, L, todo, R, out, a):
    m = V.load_engine(V.CLONE_MODEL); import torch, soundfile as sf
    prompt = {}
    for c in dict.fromkeys(l["character"] for l in L):
        clip, text, _ = P.voice(c); prompt[c] = m.create_voice_clone_prompt(ref_audio=clip.as_posix(), ref_text=text, x_vector_only_mode=False)
    for l, b in todo:
        p = prompt[l["character"]]; home = p[0].ref_spk_embedding.float(); c = P.acting(l)
        if c:      # how it is acted comes from this clip, who speaks from the locked voice
            k = (str(c[0]), c[1], l["character"])
            if k not in prompt: prompt[k] = m.create_voice_clone_prompt(ref_audio=c[0].as_posix(), ref_text=c[1], x_vector_only_mode=False); prompt[k][0].ref_spk_embedding = p[0].ref_spk_embedding
            p = prompt[k]
        torch.manual_seed(a.seed + b); t = time.time()
        ws, sr = m.generate_voice_clone(text=[l["spoken"]] * a.batch, language=[l["language"]] * a.batch, voice_clone_prompt=p * a.batch, max_new_tokens=a.max_new_tokens)
        for k, w in enumerate(ws):
            n = f"{l['id']}_t{b * a.batch + k + 1}"; sf.write((out / f"{n}.wav").as_posix(), w, sr)
            R[n] = dict(sec=round(len(w) / sr, 2), like=V.closeness(m, home, w, sr), **identity(P, l), seed=a.seed + b, batch=a.batch, index=k)
            print(n, R[n]["sec"], "s, like", R[n]["like"], "CUT OFF?" if len(w) / sr > a.max_new_tokens / 12.5 * .97 else "", flush=True)
        V.write_json(out / "takes.json", R); print(f"  took {time.time() - t:.0f} s", flush=True)
    print("DONE. Next: check_words.py, check_pitch.py, then listening_file.py for the user's ear.")


def approve(P, ep, keep, a):
    if not (a.user_words or "").strip(): V.stop("--user-words is needed: only the user approves a take, in their own words")
    i, src = a.approve[0], Path(a.approve[1]); l = next((x for x in P.lines(ep) if x["id"] == i), None)
    if not l: V.stop(f"no line '{i}' in {ep}")
    if not src.exists(): src = P.work_dir(ep) / src.name if (P.work_dir(ep) / src.name).exists() else V.stop(f"no file {src}")
    y, sr = V.read_wav(src); s, e = V.speech_span(y, sr)
    made = V.read_json(src.parent / "takes.json").get(src.stem) if (src.parent / "takes.json").exists() else None
    if made and made.get("text") != l["spoken"]: V.stop(f"{src.name} was made with other words than the script has now:\n  take:   {made.get('text')}\n  script: {l['spoken']}")
    dst = keep / src.name; f = keep / "approved.json"
    if dst.exists() and V.sha256(dst) != V.sha256(src): dst = keep / f"{src.stem}_{V.sha256(src)[:8]}.wav"      # an older approved take with this name stays
    V.copy_exact(src, dst)
    A = V.read_json(f) if f.exists() else {"episode": ep, "lines": {}}
    if i in A["lines"]: A.setdefault("replaced", []).append(dict(line=i, **A["lines"][i]))
    A["lines"][i] = dict(file=dst.name, sha256=V.sha256(dst), character=l["character"], text=l["text"], spoken=l["spoken"], language=l["language"], speech_seconds=round(e - s, 2), status="user_approved", user_words=a.user_words.strip(), date=time.strftime("%Y-%m-%d"))
    if made: A["lines"][i]["made"] = {k: made[k] for k in ("seed", "batch", "index") if k in made}
    V.write_json(f, A); P.write_sums()
    print(f"approved: {i} = {V.shown(dst)}\nPut it in the episode:\n  python studio/pipeline/build_audio.py {P.root.name}/{ep} --use {i} {V.shown(dst)}")


if __name__ == "__main__": main()

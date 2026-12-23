"""Make a locked voice speak ONE line the way an acting recording does it (used for the approved shouting).

  python studio/voice/act_line.py --project SLUG --episode ep04 --line 4_name --say "TEXT IN CAPITALS!" \\
         --acting D:/private/angry.wav --acting-text "EXACT WORDS OF THE RECORDING" [--seed 5] [--shares 0,0,0] [--dry-run]

--shares  one take per number: share of the recording's own voice print. 0 = purely the locked voice (approved). An added B
          (0B) also gives the engine the locked clip itself.
Takes: voices/work/EP/<line>_acted_<n>s<seed>.wav. About 10 s of sound at most (--max-new-tokens 125).
The acting recording must stay OUTSIDE this repository; the tool refuses it otherwise.
"""
import argparse, copy, time
from pathlib import Path
import voicelib as V


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--project", required=True); p.add_argument("--episode", required=True); p.add_argument("--line", required=True); p.add_argument("--say", help="spoken text, capitals for shouting; default: the line as written")
    p.add_argument("--acting", required=True); p.add_argument("--acting-text", required=True); p.add_argument("--shares", default="0,0,0"); p.add_argument("--seed", type=int, default=5); p.add_argument("--max-new-tokens", type=int, default=125); p.add_argument("--dry-run", action="store_true")
    a = p.parse_args(); P = V.Project(a.project); l = next((x for x in P.lines(a.episode) if x["id"] == a.line), None) or V.stop(f"no line '{a.line}'")
    act = Path(a.acting).resolve()
    if act.is_relative_to(V.REPO) or act.is_relative_to(P.root): V.stop("the acting recording is inside the project. Recordings of a real person stay outside; move it out first")
    if not act.exists(): V.stop(f"no file {act}")
    clip, text, _ = P.voice(l["character"]); say = P.spoken(a.say or l["say"]); shares = [s.strip() for s in a.shares.split(",")]
    same = lambda t: "".join(c for c in t.lower() if c.isalnum())
    if same(say) != same(l["spoken"]): V.stop(f"--say changes the script's words:\n  script: {l['spoken']}\n  --say:  {say}")
    print(f"{l['id']} ({l['character']}, {l['language']}), seed {a.seed}, shares {shares}\n  says {say}")
    if a.dry_run: return
    out = P.work(a.episode); V.share_the_card(); m = V.load_engine(V.CLONE_MODEL); import torch, soundfile as sf
    home = m.create_voice_clone_prompt(ref_audio=clip.as_posix(), ref_text=text, x_vector_only_mode=False)[0]
    guide = m.create_voice_clone_prompt(ref_audio=act.as_posix(), ref_text=a.acting_text, x_vector_only_mode=False)[0]; J = []
    for s in shares:
        q = copy.copy(guide); x = float(s.strip("B")); q.ref_spk_embedding = (1 - x) * home.ref_spk_embedding + x * guide.ref_spk_embedding
        if s[-1] == "B": q.ref_code = torch.cat([home.ref_code, q.ref_code], 0); q.ref_text = text + " " + a.acting_text
        J.append(q)
    torch.manual_seed(a.seed); ws, sr = m.generate_voice_clone(text=[say] * len(J), language=[l["language"]] * len(J), voice_clone_prompt=J, max_new_tokens=a.max_new_tokens)
    f = out / "takes.json"; R = V.read_json(f) if f.exists() else {}
    for k, (s, w) in enumerate(zip(shares, ws)):
        n = f"{l['id']}_acted_{k + 1}s{a.seed}"; sf.write((out / f"{n}.wav").as_posix(), w, sr)
        R[n] = dict(sec=round(len(w) / sr, 2), text=l["spoken"], said=say, language=l["language"], voice=V.sha256(clip)[:12], share=s, seed=a.seed, batch=len(J), index=k); print(n, R[n]["sec"], "s", flush=True)
    V.write_json(f, R)


if __name__ == "__main__": main()

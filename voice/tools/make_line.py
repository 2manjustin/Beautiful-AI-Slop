"""Make several takes of one line in a locked voice.

  python make_line.py --voice leo --name 1_leo --text "Ten minutes. Eight words left." --out ../out/ep05
  python make_line.py --voice leo --name 4_leo_mad --text "PURE GENIUS!" --act acting.wav --act-text "PURE GENIUS!" --out ../out/ep05

--act  : an acting clip (angry, tired ...). Its mood and rhythm are used, the voice stays 100 % the locked one.
--dry-run : show what would be made, load nothing.
Takes are written raw: <name>_t1.wav ... and noted in takes.json."""
import argparse, json, pathlib, time
from common import BASE, LANGUAGE, load, spoken, voice
a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
a.add_argument("--voice", required=True); a.add_argument("--name", required=True); a.add_argument("--text", required=True); a.add_argument("--out", required=True)
a.add_argument("--takes", type=int, default=8); a.add_argument("--batch", type=int, default=4, help="takes at the same time; 1 needs the least memory"); a.add_argument("--seed", type=int, default=100)
a.add_argument("--language", help="default: English for leo, Chinese (= accent) for the others"); a.add_argument("--act"); a.add_argument("--act-text"); a.add_argument("--dry-run", action="store_true")
o = a.parse_args(); clip, words = voice(o.voice); lang = o.language or LANGUAGE.get(o.voice, "Chinese"); say = spoken(o.text); out = pathlib.Path(o.out)
if bool(o.act) != bool(o.act_text): a.error("--act and --act-text belong together: the exact words spoken in the acting clip")
if o.act and not pathlib.Path(o.act).exists(): a.error("acting clip not found: " + o.act)
print(f"voice {o.voice} | reading mode {lang} | {o.takes} takes, seeds from {o.seed} | acting clip {o.act or 'none'}\nsays: {say}")
have = [p.name for p in out.glob(f"{o.name}_t*.wav")]
if have: raise SystemExit(f"{len(have)} takes named {o.name} are already in {out}. Choose another --name; nothing is overwritten.")
if o.dry_run: raise SystemExit(0)

import soundfile as sf, torch, torch.nn.functional as F
m = load(BASE); out.mkdir(parents=True, exist_ok=True); note = out / "takes.json"; R = json.loads(note.read_text(encoding="utf8")) if note.exists() else {}
lock = m.create_voice_clone_prompt(ref_audio=clip, ref_text=words, x_vector_only_mode=False)[0]; p = lock
if o.act:
    p = m.create_voice_clone_prompt(ref_audio=o.act, ref_text=o.act_text, x_vector_only_mode=False)[0]
    p.ref_spk_embedding = lock.ref_spk_embedding                          # acting from the clip, voice print from the locked voice
home = lock.ref_spk_embedding.float(); k = 0; LIMIT = 300                   # 300 steps are about 24 seconds of speech
while k < o.takes:
    n = min(o.batch, o.takes - k); seed = o.seed + k; torch.manual_seed(seed); t = time.time()
    ws, sr = m.generate_voice_clone(text=[say] * n, language=[lang] * n, voice_clone_prompt=[p] * n, max_new_tokens=LIMIT)
    for i, w in enumerate(ws):
        k += 1; f = f"{o.name}_t{k}"; sf.write(str(out / (f + ".wav")), w, sr)
        e = m.create_voice_clone_prompt(ref_audio=(w, sr), x_vector_only_mode=True)[0].ref_spk_embedding.float()
        R[f] = dict(voice=o.voice, text=o.text, said=say, language=lang, act=o.act, seed=seed, place_in_batch=i, batch=n, sec=round(len(w) / sr, 2), like=round(F.cosine_similarity(home, e, dim=0).item(), 3))
        print(f, R[f]["sec"], "s, closeness", R[f]["like"], "- TOO LONG, probably broken" if len(w) / sr > 23 else "", flush=True)
    note.write_text(json.dumps(R, indent=1, ensure_ascii=False), encoding="utf8"); print(f"  {time.time() - t:.0f} s of work", flush=True)

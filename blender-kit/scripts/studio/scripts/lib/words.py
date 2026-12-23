"""words.py WAV JOB.json : word times on the processor (run by build_audio.py with the Python that has Whisper). JOB = {"words": [spoken words]} -> prints one JSON line"""
import json, re, sys, torch, whisper; from whisper.timing import find_alignment
torch.set_num_threads(3); plain = lambda t: re.sub(r"[^a-z0-9]+", "", t.lower()); W = json.load(open(sys.argv[2], encoding="utf-8"))["words"]; y = whisper.audio.load_audio(sys.argv[1]); m = whisper.load_model("base", device="cpu")
tk = whisper.tokenizer.get_tokenizer(True, language="en", task="transcribe"); al = [a for a in find_alignment(m, tk, tk.encode(" " + " ".join(W)), whisper.log_mel_spectrogram(whisper.pad_or_trim(y)), int(len(y) / 160)) if a.word.strip()]; out = []; k = 0
for w in W:
    s, a, e = al[k].word, al[k].start, al[k].end; k += 1
    while plain(s) != plain(w) and k < len(al): s += al[k].word; e = al[k].end; k += 1
    out.append([round(float(a), 3), round(float(e), 3)])
print("\n" + json.dumps(dict(times=out, heard=m.transcribe(y, language="en", fp16=False)["text"].strip()), ensure_ascii=False))

"""words.py OUT.json WAV.. : when every word of a recording is spoken (whisper base, on this computer only)"""
import sys, json, os, whisper
m = whisper.load_model("base", device="cpu"); R = {}
for w in sys.argv[2:]:
    r = m.transcribe(w, language="en", word_timestamps=True, fp16=False, temperature=0, condition_on_previous_text=False); W = [(q["word"].strip(), round(float(q["start"]), 2), round(float(q["end"]), 2)) for s in r["segments"] for q in s["words"]]; R[os.path.basename(w)[:-4]] = W; "studio" in w.replace(chr(92), "/") and "bleep" not in w and json.dump(W, open(w[:-4] + ".words.json", "w")); print(os.path.basename(w), " ".join(f"{a}@{b}-{c}" for a, b, c in W), flush=True)
json.dump(R, open(sys.argv[1], "w"), indent=1)

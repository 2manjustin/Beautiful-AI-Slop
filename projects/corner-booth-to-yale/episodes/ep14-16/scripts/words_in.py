"""words_in.py NN DIR: the w_*.json files of a voice delivery -> words of the takes for voices.py (DIR_words.json) and for the scenes (/tmp/eNN/wordsNN.json)"""
import glob, json, os, sys
n, d = sys.argv[1], sys.argv[2].rstrip("/"); D = {}
for f in sorted(glob.glob(d + "/w_*.json")): k = os.path.basename(f)[2:-5]; D[k] = json.load(open(f, encoding="utf8"))
json.dump(D, open(f"/tmp/w/words_{n}.json", "w", encoding="utf8")); p = f"/tmp/e{n}/words{n}.json"; J = json.load(open(p, encoding="utf8")); J.update({k[:4]: dict(words=v["words"]) for k, v in D.items()}); json.dump(J, open(p, "w", encoding="utf8")); print(len(D))

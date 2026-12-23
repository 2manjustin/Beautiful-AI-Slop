"""mandarin.py : mouth sounds for lines that mix English and Mandarin.  phonemes(text) -> list as phonevoice.phonemes, or None when the text holds Chinese characters nobody spelled (then the mouth follows the sound alone).
A word is Mandarin when it has a tone mark (kuài), a tone number (kuai4) or stands in {braces}: "Leo! {kuai dian}! Front counter".  Times always come from the recording: speech.py lays these sounds on it."""
import re, unicodedata
import lipsync as LS, phonevoice as PV
INI = {"zh": "tʃ", "ch": "tʃ", "sh": "ʃ", "b": "b", "p": "p", "m": "m", "f": "f", "d": "d", "t": "t", "n": "n", "l": "l", "g": "ɡ", "k": "k", "h": "h", "j": "ts", "q": "ts", "x": "s", "r": "ɹ", "z": "ts", "c": "ts", "s": "s"}
FIN = {"a": "a", "ai": "aɪ", "an": "an", "ang": "ɑŋ", "ao": "ɑʊ", "e": "ʌ", "ei": "eɪ", "en": "ən", "eng": "əŋ", "er": "ɑɹ", "i": "i", "ia": "ja", "ian": "jɛn", "iang": "jɑŋ", "iao": "jɑʊ", "ie": "jɛ", "in": "in", "ing": "iŋ", "iong": "jʊŋ", "iu": "joʊ", "o": "ɔ", "ong": "ʊŋ", "ou": "oʊ", "u": "u", "ua": "wa", "uai": "waɪ", "uan": "wan", "uang": "wɑŋ", "ui": "weɪ", "un": "wən", "uo": "wɔ", "v": "u", "ve": "uɛ", "van": "uɛn", "vn": "un"}
ZERO = {"yi": "i", "ya": "ia", "yan": "ian", "yang": "iang", "yao": "iao", "ye": "ie", "yin": "in", "ying": "ing", "yong": "iong", "you": "iu", "yo": "o", "yu": "v", "yue": "ve", "yuan": "van", "yun": "vn", "wu": "u", "wa": "ua", "wai": "uai", "wan": "uan", "wang": "uang", "wei": "ui", "wen": "un", "wo": "uo", "weng": "eng"}
def plain(w): w = unicodedata.normalize("NFD", w.lower()).replace("u\u0308", "v"); return "".join(c for c in w if c.isalpha() and ord(c) < 128)
SY = {}
for i in ["", *INI]:
    for f in FIN:
        g = f
        if i in ("j", "q", "x") and f[0] == "u": g = {"u": "v", "ue": "ve", "uan": "van", "un": "vn"}.get(f, f)
        if i in ("zh", "ch", "sh", "r", "z", "c", "s") and f == "i": SY[i + f] = INI[i] + "ɪ"; continue
        SY[i + f] = INI.get(i, "") + FIN[g]
for i in "jqx": SY[i + "ue"] = INI[i] + "uɛ"
SY.update({k: FIN[v] for k, v in ZERO.items()})
def syllables(w):
    """splits joined pinyin (kuaidian) -> list of sound strings, None if it is not pinyin"""
    if not w: return []
    for k in range(min(6, len(w)), 0, -1):
        if w[:k] in SY:
            r = syllables(w[k:])
            if r is not None: return [SY[w[:k]], *r]
    return None
MARK = re.compile("[\u0300\u0301\u0304\u030c]"); is_zh = lambda w: bool(MARK.search(unicodedata.normalize("NFD", w))) or bool(re.search(r"[a-zü][1-5]\W*$", w.lower()))
def phonemes(text):
    if re.search("[\u3400-\u9fff]", text): return None
    out = []; buf = []; brace = False
    def flush():
        if buf: q = PV.phonemes(" ".join(buf)); out.extend(q); buf.clear()
    for w in text.split():
        op = "{" in w; cl = "}" in w; brace = brace or op
        if brace or is_zh(w):
            flush(); s = syllables(plain(w))
            if s is None: return None
            for y in s: out.append(("_", .02, None)) if out and out[-1][0] != "_" else None; out.extend((c, LS.V[c][1] * (1.25 if LS.V[c][0] == "v" else 1), LS.V[c]) for c in y)
            if w.rstrip("}")[-1:] in ",.?!;:" or w[-1] in ",.?!;:": out.append(("_", .15, None))
        else: buf.append(w)
        if cl: brace = False
    flush()
    r = [("_", .05, None)] if not out or out[0][0] != "_" else []
    for p in out: r.append(p) if not (p[0] == "_" and r and r[-1][0] == "_") else None
    if r[-1][0] != "_": r.append(("_", .15, None))
    return r

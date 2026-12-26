"""manifest.py: reads projects/SERIES/episodes/EP/config.json and turns its times into film seconds. Every tool uses this one file, so moving a beat moves sound, HUD and captions with it.
Times: 12.5 (film seconds) | "s3" (start of shot) | "s3.end" | "s3.slam" (a beat) | "2_anna.start" | "2_anna.end" | "4_boss:thing" (start of a word) | "4_boss:thing.end"; each may be followed by +0.1 or -0.2"""
import glob, hashlib, json, os, re
import machine
ROOT = machine.PIPE
J = lambda p: json.load(open(p, encoding="utf-8-sig"))
def dump(p, d): os.makedirs(os.path.dirname(p), exist_ok=True); open(p + ".part", "w", encoding="utf-8").write(json.dumps(d, indent=1, ensure_ascii=False)); os.replace(p + ".part", p)
sha = lambda *a: hashlib.sha1(json.dumps(a, sort_keys=True, ensure_ascii=False, default=str).encode()).hexdigest()
plain = lambda t: re.sub(r"[^a-z0-9]+", "", t.lower())
def merged(name, project):
    """the pipeline's template with the series' own values on top (projects/SERIES/NAME.json); colours and hud are merged value by value"""
    d = J(f"{ROOT}/templates/{name}.json"); p = f"{project}/{name}.json"
    if project and os.path.exists(p):
        for k, v in J(p).items(): d[k] = {**d[k], **v} if isinstance(v, dict) and isinstance(d.get(k), dict) else v
    return d
def own_sounds(project):
    d = f"{project}/sounds"; return sorted(f for f in os.listdir(d) if f.endswith(".wav")) if os.path.isdir(d) else []
def pronunciations(project):
    p = f"{project}/voices/pronunciations.json"; return J(p) if os.path.exists(p) else {}
def spoken(text, words):
    m = {k: v for k, v in words.items() if not k.startswith("_")}
    for k in sorted(m, key=len, reverse=True): text = re.sub(r"(?<!\w)" + re.escape(k) + r"(?!\w)", m[k], text)
    return text
def voice_key(l, words): return f"{l['character']}_{l['id']}_" + sha(l["character"], spoken(l.get("say", l["text"]), words), l.get("voice_settings", {}), l.get("take", 1))[:12]
def tokens(text):
    """words as the captions count them; a dash inside a sentence splits, a bleeped word such as f—[BLEEP]—ing stays one word"""
    return [w.replace("\0", "—") for w in re.sub(r"—(?=\w)", "— ", re.sub(r"\S*\[BLEEP\][^\s.,?!]*", lambda m: m[0].replace("—", "\0"), text)).split()]
def caption_split(S, W, red, limit=42):
    """the strict caption rules (settings: captions.strict = true, or a list of lines): shown at least .7 s, never a sentence long before it is spoken (punchlines), no quotation split, colours never mixed, breaks at punctuation and even lengths. S words, W measured [word, from, to], red per word -> [(first, last)]"""
    n = len(S); q, inq = set(), False
    for i, w in enumerate(S):
        if not inq and re.match(r"['\"‘“]\w", w): inq = True
        if inq and re.search(r"\w[.,?!…]*['\"’”][.,?!…]*$", w): inq = False
        if inq: q.add(i)      # no break after this word
    best = [(0., None)] + [(1e9, None)] * n
    for e in range(1, n + 1):
        for a in range(e):
            t = " ".join(S[a:e]); d = (W[e][1] if e < n else W[-1][2] + .25) - W[a][1]
            if len(t) > limit and e - a > 1: continue
            c = 1. + ((len(t) - 26) / 16) ** 2 * .6 + (60 * (.7 - d) + 15 if d < .7 else 0) + (200 if len(set(red[a:e])) > 1 else 0) + (100 if e < n and e - 1 in q else 0) + (0 if S[e - 1][-1] in ".?!—,…'" else 1.5)
            for k in range(a + 1, e):
                if S[k - 1].rstrip("'’”\"")[-1:] in (".", "?", "!") and W[k][1] - W[a][1] > .6: c += 40      # a new sentence would be read before it is said
            if best[a][0] + c < best[e][0]: best[e] = (best[a][0] + c, a)
    o, e = [], n
    while e: a = best[e][1]; o.append((a, e - 1)); e = a
    return o[::-1]
def parts(n, k):
    """captions.parts: {line: [words in each caption]} = breaks set by hand (only with captions.strict)"""
    assert sum(n) == k, f"captions.parts: {n} does not add up to {k} words"; return [(sum(n[:i]), sum(n[:i + 1]) - 1) for i in range(len(n))]
class Episode:
    def __init__(s, ep, voices=True):
        s.project, s.series, s.name, s.path = machine.locate(ep); s.ref = ep; s.folder = os.path.dirname(s.path)
        if not os.path.exists(s.path): machine.stop(f"there is no settings file {s.path}. Make a new episode with: new_episode.py {s.series}/{s.name}")
        try: s.d = d = J(s.path)
        except ValueError as e: machine.stop(f"{s.path} is not valid JSON: {e}")
        s.cache = f"{machine.get('voice_cache')}/{s.series}"; s.media = f"{machine.get('media_root')}/{s.series}/{s.name}"; s.pron = pronunciations(s.project); s.fps = d["fps"]; s.build = f"{machine.get('build_root')}/{s.series}/{s.name}"; s.shots = d["shots"]; s.shot = {}; n = 0
        for c in s.shots: c["_build"] = s.build; c["pictures"] = dict(c.get("pictures", {})); c["pictures"]["final"] = s.find(c["pictures"].get("final")); c["pictures"]["tests"] = [s.find(g) for g in c["pictures"].get("tests", [])]; c["first"] = n; c["start"] = n / s.fps; c["length"] = c["frames"] / s.fps; s.shot[c["id"]] = c; n += c["frames"]
        s.frames = n; s.length = n / s.fps; s.lines = {l["id"]: l for l in d["vo_lines"]}; s.missing = []
        for l in d["vo_lines"]:
            l["key"] = voice_key(l, s.pron); l["wav"] = f"{s.cache}/{l['key']}.wav"; p = l["wav"][:-4] + ".json"
            if voices and os.path.exists(p) and os.path.exists(l["wav"]): v = J(p); l["t"] = s.t(l["at"]) - v["lead"]; l["words"] = [[w, l["t"] + a, l["t"] + b] for w, a, b in v["words"]]; l["start"] = s.t(l["at"]); l["end"] = l["t"] + v["end"]
            else: l["words"] = []; s.missing.append(l["id"])
    def find(s, p):
        """a path of the settings file on this computer. Full paths go through path_map; relative ones are looked for in the episode folder, the series folder, media_root/SERIES/EP and media_root/SERIES"""
        if not p: return p
        p = machine.mapped(p)
        if machine.FULL.match(p): return p
        B = [s.folder, s.project, s.media, os.path.dirname(s.media)]
        return next((f"{b}/{p}" for b in B if (glob.glob(f"{b}/{p}", recursive=True) if "*" in p else os.path.exists(f"{b}/{p}"))), f"{s.media}/{p}")
    def takes(s):
        """projects/SERIES/voices/takes/EP/approved.json (written by studio/voice): line id -> {"file", "status", "user_words", ...}. This is the take map: a settings file without import_from needs no change"""
        p = f"{s.project}/voices/takes/{s.name}/approved.json"; d = J(p) if os.path.exists(p) else {}; return {**d.get("only_on_pc", {}), **d.get("lines", {})}
    def source(s, l):
        """the finished file of a line, or None: import_from, else in projects/SERIES/voices/takes/EP/ the same file name, the name in "take", or the file that approved.json names for this line"""
        p = s.find(l.get("import_from")); d = f"{s.project}/voices/takes/{s.name}/"; m = s.takes().get(l["id"], {}).get("file"); return next((q for q in (p, p and d + os.path.basename(p), d + f"{l.get('take')}.wav", m and d + m) if q and os.path.exists(q)), None)
    def t(s, x):
        if isinstance(x, (int, float)): return float(x)
        m = re.fullmatch(r"(.+?)([+-]\d+(?:\.\d+)?|[+-]\.\d+)?", x.replace(" ", "")); a, plus = m[1], float(m[2] or 0)
        if re.fullmatch(r"\d+(\.\d+)?", a): return float(a) + plus
        if ":" in a:
            i, w = a.split(":", 1); end = w.endswith(".end"); w = w[:-4] if end else w; q = [z for z in s.lines[i]["words"] if plain(z[0]) == plain(w)]
            if not q: raise SystemExit(f"STOP: line {i} has no measured word '{w}' ({x})")
            return q[0][2 if end else 1] + plus
        i, _, b = a.partition(".")
        if i in s.lines:
            if b not in ("start", "end") or b not in s.lines[i]: raise SystemExit(f"STOP: the voice of line {i} is not there yet ({x})")
            return s.lines[i][b] + plus
        if i not in s.shot: raise SystemExit(f"STOP: no shot or line '{i}' in {s.path} ({x})")
        c = s.shot[i]
        if not b: return c["start"] + plus
        if b == "end": return c["start"] + c["length"] + plus
        if b not in c.get("beats", {}): raise SystemExit(f"STOP: shot {i} has no beat '{b}' ({x})")
        return c["start"] + c["beats"][b] + plus
    def captions(s):
        """short captions from the measured words: cut at sentence ends and dashes; never left hanging a moment before a cut"""
        st = merged("captions", s.project); out = []; mx = st["max_chars"]; cuts = [c["start"] for c in s.shots[1:]]
        for l in s.d["vo_lines"]:
            if not l["words"]: continue
            S = tokens(l["text"]); W = l["words"]; assert [plain(x) for x in S] == [plain(w[0]) for w in W], (l["id"], "measured words are not the words of the script")
            yell = plain(l["yell_from"]) if l.get("yell_from") else None; red = l.get("yell", False); G = []
            for k, (w, q) in enumerate(zip(S, W)):
                red = any(a <= k <= b for a, b in l["scream"]) if l.get("scream") else red or plain(w) == yell; e = next((n for n in range(k, len(S)) if S[n][-1] in ".?!—,…"), len(S) - 1); clause = " ".join(S[k:e + 1])      # a new clause that does not fit any more starts a new caption at the comma
                if G and G[-1]["w"][-1][-1] not in ".?!—" and red == G[-1]["red"] and len(" ".join(G[-1]["w"] + [w])) <= mx * 1.7 and not (G[-1]["w"][-1][-1] == "," and len(" ".join(G[-1]["w"]) + " " + clause) > mx * 1.3): G[-1]["w"].append(w); G[-1]["b"] = q[2]
                else: G.append(dict(a=q[1], b=q[2], w=[w], red=red))
            strict = s.d.get("captions", {}).get("strict"); strict = strict is True or l["id"] in (strict or [])
            if strict: R = [any(a <= k <= b for a, b in l["scream"]) if l.get("scream") else bool(l.get("yell")) or (yell is not None and k >= next((n for n, x in enumerate(S) if plain(x) == yell), len(S))) for k in range(len(S))]; G = [dict(a=W[a][1], b=W[b][2], w=S[a:b + 1], red=R[a]) for a, b in (parts(s.d["captions"]["parts"][l["id"]], len(S)) if l["id"] in s.d["captions"].get("parts", {}) else caption_split(S, W, R))]
            i = 0
            while not strict and i < len(G) and len(G) > 1:
                N = [x for x in (i - 1, i + 1) if 0 <= x < len(G) and G[x]["red"] == G[i]["red"] and len(" ".join(G[x]["w"] + G[i]["w"])) <= mx * 1.7]
                if G[i]["b"] - G[i]["a"] < .5 and N: m = min(N, key=lambda x: len(" ".join(G[x]["w"]))); u, v = sorted((i, m)); G[u] = dict(a=G[u]["a"], b=G[v]["b"], w=G[u]["w"] + G[v]["w"], red=G[u]["red"]); del G[v]; i = 0
                else: i += 1
            for n, g in enumerate(G):
                a = g["a"] - .04; b = G[n + 1]["a"] - .04 if n + 1 < len(G) else min(s.length, g["b"] + .25); near = [c for c in cuts if a < c < a + .3 and g["b"] > c + .3]; tail = [c for c in cuts if g["b"] <= c + .02 < b]; b = tail[0] if tail and g is G[-1] else b      # never hangs over into the next shot
                if near: a = near[0]; out and out[-1]["line"] == l["id"] and out[-1].update(t1=a)
                out.append(dict(line=l["id"], who=l["character"], t0=round(max(0, a), 3), t1=round(b, 3), text=" ".join(g["w"]).replace("— ", "—"), color=st["colors"].get("yell" if g["red"] else l["character"], st["colors"]["other"])))
        fx = s.d.get("captions", {}).get("fixed", [])      # "fixed": [{line, text, from, to, color?}]: caption texts the user wrote; they replace the automatic captions of that line
        if fx: ids = {f["line"] for f in fx}; out = sorted([q for q in out if q["line"] not in ids] + [dict(line=f["line"], who=s.lines[f["line"]]["character"], t0=round(s.t(f["from"]), 3), t1=round(s.t(f["to"]), 3), text=f["text"], color=st["colors"].get(f.get("color") or s.lines[f["line"]]["character"], st["colors"]["other"])) for f in fx], key=lambda q: q["t0"])
        over = {o["line"]: o for o in s.d.get("captions", {}).get("overrides", []) if "text" not in o}; part = [o for o in s.d.get("captions", {}).get("overrides", []) if "text" in o]      # "text": only captions of that line that are in this list of texts
        for q in out: q.update(size=st["size"], y=st["y"], w=st["w"]); q.update({k: v for k, v in over.get(q["line"], {}).items() if k in ("size", "y", "w", "x", "color", "plate")})
        for q in out: [q.update({k: v for k, v in o.items() if k in ("size", "y", "w", "x", "t0", "color", "plate")}) for o in part if o["line"] == q["line"] and q["text"] in o["text"]]
        for a, b in zip(out, out[1:]): a["t1"] = min(a["t1"], b["t0"])
        return out
    def graphics(s): return [dict(g, file=s.find(g["file"]), t0=s.t(g["from"]), t1=s.t(g["to"])) for g in s.d.get("graphics", [])]      # own pictures on top: {"file", "from", "to", "xy": [centre x, y], "w": width 0-1}
    def hud(s):
        d = merged("captions", s.project)["hud"]; return [dict(d, **{k: v for k, v in p.items() if k not in ("from", "to")}, t0=s.t(p["from"]), t1=s.t(p["to"])) for p in s.d.get("hud_states", [])]

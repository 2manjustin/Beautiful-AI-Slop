"""manifest.py: reads config/epXX.json and turns its times into film seconds. Every tool uses this one file, so moving a beat moves sound, HUD and captions with it.
Times: 12.5 (film seconds) | "s3" (start of shot) | "s3.end" | "s3.slam" (a beat) | "2_leo.start" | "2_leo.end" | "4_mom:thing" (start of a word) | "4_mom:thing.end" | "4_mom:thing#2" (second time the word is said); each may be followed by +0.1 or -0.2"""
import hashlib, json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import rules as R
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))).replace("\\", "/")
J = lambda p: json.load(open(p, encoding="utf-8"))
def dump(p, d): os.makedirs(os.path.dirname(p), exist_ok=True); open(p + ".part", "w", encoding="utf-8").write(json.dumps(d, indent=1, ensure_ascii=False)); os.replace(p + ".part", p)
sha = lambda *a: hashlib.sha1(json.dumps(a, sort_keys=True, ensure_ascii=False, default=str).encode()).hexdigest()
plain = lambda t: re.sub(r"[^a-z0-9]+", "", t.lower())
def spoken(text):
    m = {k: v for k, v in J(ROOT + "/pronunciations.json").items() if k != "_"}
    for k in sorted(m, key=len, reverse=True): text = re.sub(r"(?<!\w)" + re.escape(k) + r"(?!\w)", m[k], text, flags=re.I)
    return text
def voice_key(l): return f"{l['character']}_{l['id']}_" + sha(l["character"], spoken(l.get("say", l["text"])), l.get("voice_settings", {}), l.get("take", 1))[:12]
def tokens(text):
    """words as the captions count them; a dash inside a sentence splits, a bleeped word such as f—[BLEEP]—ing stays one word"""
    return [w.replace("\0", "—") for w in re.sub(r"—(?=\w)", "— ", re.sub(r"\S*\[BLEEP\][^\s.,?!]*", lambda m: m[0].replace("—", "\0"), text)).split()]
def split_text(t):
    w = t.split(); return [w[a:b + 1] for a, b in bursts(w, [False] * len(w))]
def bursts(S, red):
    """words -> [(first, last)]: 1 to 4 words, 2 or more unless a sentence is one word; breaks at sentence ends, dashes, commas and colour changes"""
    out = []; a = 0; stop = lambda i: i == len(S) - 1 or S[i].rstrip("'\"”’")[-1:] in ".?!—…:" or red[i] != red[i + 1]
    for i in range(len(S)):
        if not stop(i): continue
        q = a; C = []
        for k in range(a, i):      # commas split only when both sides keep two words
            if S[k][-1] == "," and k - q >= 1 and i - k >= 2: C.append((q, k)); q = k + 1
        for u, v in C + [(q, i)]:
            n = v - u + 1; k = max(-(-n // R.WORDS_MAX), round(n / 3.2)); k = max(1, min(k, n // 2)) if n > 1 else 1; k = max(k, -(-n // R.WORDS_MAX)); e = [round(n * j / k) for j in range(k + 1)]; out += [(u + x, u + y - 1) for x, y in zip(e, e[1:])]
        a = i + 1
    return out
class Episode:
    def __init__(s, ep, voices=True):
        s.path = f"{ROOT}/config/{ep}.json"; s.name = ep; s.d = d = J(s.path); s.fps = d["fps"]; s.build = f"{ROOT}/build/{ep}"; s.shots = d["shots"]; s.shot = {}; n = 0
        for c in s.shots: c["_build"] = ep; c["first"] = n; c["start"] = n / s.fps; c["length"] = c["frames"] / s.fps; s.shot[c["id"]] = c; n += c["frames"]
        s.frames = n; s.length = n / s.fps; s.lines = {l["id"]: l for l in d["vo_lines"]}; s.missing = []
        for l in d["vo_lines"]:
            l["key"] = voice_key(l); l["wav"] = f"{ROOT}/assets/voice_cache/{l['key']}.wav"; p = l["wav"][:-4] + ".json"
            if voices and os.path.exists(p) and os.path.exists(l["wav"]): v = J(p); l["t"] = s.t(l["at"]) - v["lead"]; l["words"] = [[w, l["t"] + a, l["t"] + b] for w, a, b in v["words"]]; l["start"] = s.t(l["at"]); l["end"] = l["t"] + v["end"]
            else: l["words"] = []; s.missing.append(l["id"])
    def t(s, x):
        if isinstance(x, (int, float)): return float(x)
        m = re.fullmatch(r"(.+?)([+-]\d+(?:\.\d+)?|[+-]\.\d+)?", x.replace(" ", "")); a, plus = m[1], float(m[2] or 0)
        if re.fullmatch(r"\d+(\.\d+)?", a): return float(a) + plus
        if ":" in a:
            i, w = a.split(":", 1); end = w.endswith(".end"); w, _, nth = (w[:-4] if end else w).partition("#"); q = [z for z in s.lines[i]["words"] if plain(z[0]) == plain(w)]
            if len(q) < int(nth or 1): raise SystemExit(f"STOP: line {i} has no measured word '{w}'" + (f" number {nth}" if nth else "") + f" ({x})")
            return q[int(nth or 1) - 1][2 if end else 1] + plus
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
        """bursts of at most 4 words in capitals, from the measured words. "fixed" (texts the user wrote) replaces the bursts of that line; a longer text is cut into bursts. Colours by speaker"""
        out = []; fx = s.d.get("captions", {}).get("fixed", []); ids = {f["line"] for f in fx}; br = s.d.get("captions", {}).get("breaks", {}); own = lambda i: br.get(i) and [(sum(br[i][:k]), sum(br[i][:k + 1]) - 1) for k in range(len(br[i]))]; near = lambda g: next((c["start"] for c in s.shots[1:] if g["b"] <= c["start"] + .02 < g["b"] + .25), None)
        for l in s.d["vo_lines"]:
            if not l["words"] or l["id"] in ids: continue
            S = tokens(l["text"]); W = l["words"]
            if [plain(x) for x in S] != [plain(w[0]) for w in W]: raise SystemExit(f"STOP: line {l['id']}: the measured words are not the words of the script")
            yell = plain(l["yell_from"]) if l.get("yell_from") else None; red = bool(l.get("yell")); RED = []
            for k, w in enumerate(S): red = any(a <= k <= b for a, b in l["scream"]) if l.get("scream") else red or plain(w) == yell; RED.append(red)
            G = [dict(a=W[i][1], b=W[j][2], w=S[i:j + 1], red=RED[i]) for i, j in own(l["id"]) or bursts(S, RED)]
            for n, g in enumerate(G): out.append(dict(line=l["id"], who=l["character"], t0=max(0, g["a"] - .04), t1=G[n + 1]["a"] - .04 if n + 1 < len(G) else near(g) or min(s.length, g["b"] + .25), text=" ".join(g["w"]).replace("— ", "—"), tone="yell" if g["red"] else R.side(l["character"])))
        for f in fx:
            who = s.lines[f["line"]]["character"]; a, b = s.t(f["from"]), min(s.length, s.t(f["to"])); P = [" ".join(p) for p in split_text(R.clean(f["text"]))]; n = sum(len(p) + 1 for p in P); u = a
            for p in P: v = u + (b - a) * (len(p) + 1) / n; out.append(dict(line=f["line"], who=who, t0=u, t1=v, text=p, tone="yell" if f.get("color") == "yell" else R.side(f.get("color") or who), **({"box": f["box"]} if "box" in f else {}))); u = v
        whole = lambda t: t if t.count('"') % 2 == 0 else t.replace('"', "")      # a quote cut into two bursts leaves single quote marks: gone
        out = sorted((dict(q, text=whole(R.clean(q["text"])), t0=round(q["t0"], 3), t1=round(q["t1"] - .001, 3), color=R.COLORS[q["tone"]]) for q in out), key=lambda q: q["t0"])
        for a, b in zip(out, out[1:]): a["t1"] = min(a["t1"], b["t0"])
        top = [(c["start"], c["start"] + c["length"]) for c in s.shots if c["id"] in s.d.get("captions", {}).get("top_shots", [])]      # shots with a sign in the picture: the words stand above the head
        for q in out:
            if any(x - .05 <= q["t0"] < y - .05 for x, y in top): q.setdefault("box", (80, 235, 1000, 435))
            for x, y in top:      # a word from the shot before never lies on the sign
                if q["t0"] < x - .05 and q["t1"] > x: q["t1"] = round(x - .001, 3)
        return [q for q in out if q["text"] and q["t1"] > q["t0"]]
    def graphics(s): return [dict(g, t0=s.t(g["from"]), t1=s.t(g["to"])) for g in s.d.get("graphics", [])]      # own pictures on top: {"file", "from", "to", "xy": [centre x, y], "w": width 0-1}
    def hud(s): return [dict({k: v for k, v in p.items() if k not in ("from", "to")}, t0=s.t(p["from"]), t1=min(s.length, s.t(p["to"]))) for p in s.d["hud_states"]]
    def twist(s): return s.t(s.d["twist"]) if s.d.get("twist") else None
    def windows(s):
        """music is at zero here: the first 2 s, 0.2 s before the last twist to the end, and the script's own windows -> [(from, to, why)]"""
        W = [(0., R.HOOK_MUTE, "first 2 seconds")] + ([(s.twist() - R.TWIST_MUTE, s.length, "last twist to the end")] if s.twist() is not None else [])
        for w in s.d.get("music_mute_windows", []):
            if "from" in w: W.append((s.t(w["from"]), min(s.length, s.t(w["to"])), w.get("why", "script")))
            else: W.append((max(0, s.t(w["before"]) - w.get("seconds", .2)), s.t(w["before"]), w.get("why", w["before"])))
        return W

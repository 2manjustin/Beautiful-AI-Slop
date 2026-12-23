import sys; f = "D:/AI slop for claude/studio/scripts/lib/manifest.py"; s = open(f, encoding="utf-8", newline="").read(); crlf = "\r\n" in s; s = s.replace("\r\n", "\n")
fn = '''def caption_split(S, W, red, limit=42):
    """the strict caption rules (settings: captions.strict = true, or a list of lines): shown at least .7 s, never a sentence long before it is spoken (punchlines), no quotation split, colours never mixed, breaks at punctuation and even lengths. S words, W measured [word, from, to], red per word -> [(first, last)]"""
    n = len(S); q, inq = set(), False
    for i, w in enumerate(S):
        if not inq and re.match(r"['\\"‘“]\\w", w): inq = True
        if inq and re.search(r"\\w[.,?!…]*['\\"’”][.,?!…]*$", w): inq = False
        if inq: q.add(i)      # no break after this word
    best = [(0., None)] + [(1e9, None)] * n
    for e in range(1, n + 1):
        for a in range(e):
            t = " ".join(S[a:e]); d = (W[e][1] if e < n else W[-1][2] + .25) - W[a][1]
            if len(t) > limit and e - a > 1: continue
            c = 1. + ((len(t) - 26) / 16) ** 2 * .6 + (60 * (.7 - d) + 15 if d < .7 else 0) + (200 if len(set(red[a:e])) > 1 else 0) + (100 if e < n and e - 1 in q else 0) + (0 if S[e - 1][-1] in ".?!—,…'" else 1.5)
            for k in range(a + 1, e):
                if S[k - 1].rstrip("'’”\\"")[-1:] in (".", "?", "!") and W[k][1] - W[a][1] > .6: c += 40      # a new sentence would be read before it is said
            if best[a][0] + c < best[e][0]: best[e] = (best[a][0] + c, a)
    o, e = [], n
    while e: a = best[e][1]; o.append((a, e - 1)); e = a
    return o[::-1]
class Episode:
'''
if "def caption_split" not in s:
    assert s.count("class Episode:\n") == 1; s = s.replace("class Episode:\n", fn); a = "            i = 0\n            while i < len(G) and len(G) > 1:"; assert s.count(a) == 1
    s = s.replace(a, '''            strict = s.d.get("captions", {}).get("strict"); strict = strict is True or l["id"] in (strict or [])
            if strict: R = [any(a <= k <= b for a, b in l["scream"]) if l.get("scream") else bool(l.get("yell")) or (yell is not None and k >= next((n for n, x in enumerate(S) if plain(x) == yell), len(S))) for k in range(len(S))]; G = [dict(a=W[a][1], b=W[b][2], w=S[a:b + 1], red=R[a]) for a, b in caption_split(S, W, R)]
            i = 0
            while not strict and i < len(G) and len(G) > 1:'''); open(f, "w", encoding="utf-8", newline="").write(s.replace("\n", "\r\n") if crlf else s)

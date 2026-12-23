"""captions.py : makes the captions of an episode, places them, draws them, and checks the rules.

captions.py EP [--on PICTURE.png] [--sheet OUT.jpg]    lists every caption, names each fault, and draws them all in one picture

Two people at once: both are shown, one above the other, each in his own colour. Each line keeps its row until it ends."""
import re, sys
from pathlib import Path

import common
from common import Stop
from episode import DASH, Episode, plain, tokens
from PIL import Image

SHORTEST = .7       # seconds a caption stays at least
AHEAD = .6          # a later sentence may be read at most this long before it is said
PUNCH_AHEAD = .3    # the same for a marked punchline
LATE = .3           # a caption may wait this long for the new picture
SENTENCE_END = (".", "?", "!")


# ------------------------------------------------------------------ cutting a line into captions
def _ends_sentence(word):
    return word.rstrip("'\u2019\u201d\"")[-1:] in SENTENCE_END


def _in_quotation(words):
    out, inside = set(), False
    for i, w in enumerate(words):
        if not inside and re.match(r"['\"\u2018\u201c]\w", w):
            inside = True
        if inside and re.search(r"\w[.,?!\u2026]*['\"\u2019\u201d][.,?!\u2026]*$", w):
            inside = False
        if inside:
            out.add(i)      # no break after this word
    return out


def split(S, W, red, punch=(), limit=42):
    """S words, W measured [word, from, to], red per word, punch = numbers of the words that must begin a caption -> [(first, last)]
    At least .7 s, no sentence long before it is spoken, no quotation split, colours never mixed, breaks at punctuation."""
    n, quoted = len(S), _in_quotation(S)
    best = [(0., None)] + [(1e9, None)] * n
    for e in range(1, n + 1):
        for a in range(e):
            text = " ".join(S[a:e])
            long = (W[e][1] if e < n else W[-1][2] + .25) - W[a][1]
            if len(text) > limit and e - a > 1:
                continue
            cost = 1 + ((len(text) - 26) / 16) ** 2 * .6
            cost += 60 * (SHORTEST - long) + 15 if long < SHORTEST else 0
            cost += 200 if len(set(red[a:e])) > 1 else 0
            cost += 100 if e < n and e - 1 in quoted else 0
            cost += 0 if S[e - 1][-1] in ".?!" + DASH + ",\u2026'" else 1.5
            cost += 300 * sum(a < k < e for k in punch)
            cost += 40 * sum(_ends_sentence(S[k - 1]) and W[k][1] - W[a][1] > AHEAD for k in range(a + 1, e))
            if best[a][0] + cost < best[e][0]:
                best[e] = (best[a][0] + cost, a)
    out, e = [], n
    while e:
        a = best[e][1]
        out.append((a, e - 1))
        e = a
    return out[::-1]


def find(S, phrase):
    """numbers of the words of S that say this phrase, also over several words"""
    want, letters, owner, out = plain(phrase), "", [], set()
    for i, w in enumerate(S):
        letters += plain(w)
        owner += [i] * len(plain(w))
    at = letters.find(want) if want else -1
    while at >= 0:
        out |= set(owner[at:at + len(want)])
        at = letters.find(want, at + 1)
    return sorted(out)


def _red(line, S):
    if line.get("scream"):
        return [any(a <= k <= b for a, b in line["scream"]) for k in range(len(S))]
    start = 0 if line.get("yell") else len(S)
    if line.get("yell_from"):
        start = min(start, next((k for k, w in enumerate(S) if plain(w) == plain(line["yell_from"])), len(S)))
    return [k >= start for k in range(len(S))]


def _of_line(E, line):
    """captions of one line, as if nobody else spoke"""
    S, W = tokens(line["text"]), line["words"]
    if [plain(w) for w in S] != [plain(w[0]) for w in W]:
        raise Stop(f"line {line['id']}: the word times belong to other words than the script")
    red, cuts, out = _red(line, S), [c["start"] for c in E.shots[1:]], []
    punch = find(S, line["punch"])[:1] if line.get("punch") else []
    groups = split(S, W, red, punch)
    for n, (i, j) in enumerate(groups):
        said0, said1, last = W[i][1], W[j][2], n + 1 == len(groups)
        t0 = max(0, said0 - .04)
        t0 = next((c for c in cuts if t0 < c < t0 + .3 and said1 > c + .3), t0)      # starts with the new picture
        t1 = said1 + .25 if last else W[groups[n + 1][0]][1] - .04
        if last:
            t1 = next((c for c in cuts if said1 <= c + .02 < t1), t1)               # does not hang over into the next shot ...
            t1 = min(E.length, max(t1, t0 + SHORTEST))                              # ... unless it would be too short to read
        if out:
            out[-1]["t1"] = t0
        text = " ".join(S[i:j + 1]).replace(DASH + " ", DASH)
        out.append(dict(line=line["id"], who=line["character"], t0=t0, t1=t1, text=text, first=i, last=j, red=red[i],
                        said0=said0, said1=said1, end=last))
    return out


# ------------------------------------------------------------------ two people at once
def together(a, b):
    return min(a["t1"], b["t1"]) - max(a["t0"], b["t0"]) > .001


def _rows(C):
    """each line gets the lowest row that is free for as long as the line is on screen"""
    span = {}
    for q in C:
        a, b = span.get(q["line"], (9e9, 0))
        span[q["line"]] = (min(a, q["t0"]), max(b, q["t1"]))
    row = {}
    for name in sorted(span, key=lambda k: span[k]):
        busy = {row[k] for k in row if min(span[k][1], span[name][1]) - max(span[k][0], span[name][0]) > .001}
        row[name] = next(r for r in range(len(span)) if r not in busy)
    return row


def make(E):
    """all captions of the episode, in time order: t0, t1, text, colour, size, place and row"""
    look = common.template("captions.json")
    C = [q for line in E.lines.values() if line["words"] for q in _of_line(E, line)]
    C.sort(key=lambda q: (q["t0"], q["line"]))
    for q in C:      # the short rest after the last word gives way to the next speaker; words that are being spoken never do
        if q["end"]:
            for z in C:
                if z["line"] != q["line"] and q["t0"] < z["t0"] < q["t1"] and z["said0"] >= q["said1"] - .1:
                    q["t1"] = min(q["t1"], max(z["t0"], q["t0"] + SHORTEST))
    for q in C:
        q["t0"], q["t1"] = round(q["t0"], 3), round(q["t1"], 3)
    row = _rows(C)
    pairs = {(a["line"], b["line"]) for a in C for b in C if a["line"] != b["line"] and together(a, b)}
    color = {}
    for name in sorted(row, key=lambda k: (row[k], k)):
        who = E.lines[name]["character"]
        color[name] = look["colors"].get(who, look["colors"]["other"])
        others = [z for y, z in pairs if y == name and z in color and E.lines[z]["character"] != who]
        if any(color[z] == color[name] for z in others):
            color[name] = look["second_colors"].get(who, look["second_colors"]["other"])
    own = {o["line"]: {k: v for k, v in o.items() if k in ("size", "y", "w", "x")} for o in (E.d.get("captions") or {}).get("overrides", [])}
    for q in C:
        two = any(y == q["line"] for y, z in pairs)
        alone = not any(z["line"] != q["line"] and together(q, z) for z in C)
        q.update(row=row[q["line"]], color=look["colors"]["yell"] if q["red"] and alone else color[q["line"]])
        q.update(size=look["size"], y=look["y"], w=look["w"])
        q.update(own.get(q["line"], {}))
        q["size"] *= look["two_size"] if two else 1
    for r in range(1, max(row.values(), default=0) + 1):      # an upper row stands on the highest caption below it
        for name in (k for k in row if row[k] == r):
            mine = [q for q in C if q["line"] == name]
            below = [box(z, *E.size)[1] for q in mine for z in C if z["row"] < r and together(q, z)]
            for q in mine:
                q["y"] = min([q["y"], *(b - look["two_gap"] for b in below)])
    return C


# ------------------------------------------------------------------ drawing
def layer(q, W, H):
    """caption picture and its place (left, top); the same for preview and final"""
    K = common.drawing()
    keep, h = K.SAFE["sub_width"], round(H * q["size"])
    K.SAFE["sub_width"] = q["w"]
    try:
        L, y0 = K.sub_layer.__wrapped__(q["text"], W, h, q["color"], None)
    finally:
        K.SAFE["sub_width"] = keep
    return L, round((q.get("x", .5) - .5) * W), round(H * q["y"]) + y0 - round(h * K.SAFE["sub_base"])


def box(q, W, H):
    """where the letters are: left, top, right, bottom from 0 to 1"""
    L, x, y = layer(q, W, H)
    b = L.getchannel("A").point(lambda v: 255 if v > 200 else 0).getbbox()
    return (x + b[0]) / W, (y + b[1]) / H, (x + b[2]) / W, (y + b[3]) / H


def panel_box(p, W, H):
    K = common.drawing()
    L, g = K.panel_at(p, p["t0"] + .3, W, H)
    x, y = K._spot(p, L, g, W, H)
    return (x + g) / W, (y + g) / H, (x + L.width - g) / W, (y + L.height - g) / H


def draw(im, t, C, hud=()):
    """picture + everything that is on screen at second t"""
    im = common.drawing().overlay(im, t, (), list(hud))
    for q in C:
        if q["t0"] <= t < q["t1"]:
            L, x, y = layer(q, *im.size)
            im.paste(L, (x, y), L)
    return im


# ------------------------------------------------------------------ the rules
def touch(a, b):
    return min(a[2], b[2]) - max(a[0], b[0]) > .002 and min(a[3], b[3]) - max(a[1], b[1]) > .002


def rules(E, C=None):
    """-> [(status, rule, [faults or remark])]. Status: PASS, FAIL or NOT CHECKED"""
    C = make(E) if C is None else C
    W, H = E.size
    hud = E.hud()
    zones = {k: v for k, v in common.template("safe_zones.json").items() if k != "_"}
    F = {k: [] for k in ("every spoken word is shown when it is said", f"every caption stays at least {SHORTEST} s",
                         "no sentence is shown long before it is said", "no punchline is shown early", "two at once: both readable",
                         "captions are in English letters", "captions are clear of the app's buttons", "boxes are clear of the app's buttons",
                         "captions and boxes do not touch")}
    word, short, sentence, punch, two, english, buttons, boxes, apart = F.values()
    boxed = {id(q): box(q, W, H) for q in C if q["text"]}
    loop = E.d.get("open_loop") or {}
    until = E.t(loop["hidden_until"]) if loop.get("hidden_until") is not None else E.length
    for name, line in E.lines.items():
        if not line["words"]:
            continue
        S, T = tokens(line["text"]), line["words"]
        mine = [q for q in C if q["line"] == name]
        shown = lambda k, w: any(q["first"] <= k <= q["last"] and q["t0"] < q["t1"] and q["t0"] < w[2] + LATE and q["t1"] > w[1] for q in mine)
        lost = [S[k] for k, w in enumerate(T) if not shown(k, w)]
        if lost:
            word.append(f"{name}: {' '.join(lost)}")
        secret = {k for h in loop.get("hidden", []) for k in find(S, h)}
        first = find(S, line["punch"]) if line.get("punch") else []
        if line.get("punch") and not first:
            punch.append(f"{name}: the punchline '{line['punch']}' is not in the text of the line")
        for q in mine:
            span = range(q["first"], q["last"] + 1)
            for k in span[1:]:
                if _ends_sentence(S[k - 1]) and T[k][1] - q["t0"] > AHEAD + .05:
                    sentence.append(f"'{S[k]}' appears {T[k][1] - q['t0']:.2f} s before it is said: {q['text']}")
            if first and first[0] in span and T[first[0]][1] - q["t0"] > PUNCH_AHEAD:
                punch.append(f"'{S[first[0]]}' appears {T[first[0]][1] - q['t0']:.2f} s before it is said: {q['text']}")
            if secret & set(span) and q["t0"] < until - .05:
                punch.append(f"'{q['text']}' at {q['t0']:.2f} s, allowed from {until:.2f} s")
    for q in C:
        if q["t1"] - q["t0"] < SHORTEST - .005:
            short.append(f"{q['t1'] - q['t0']:.2f} s: {q['text']}")
        if re.search(r"[^\x00-\u024f\u2010-\u2027]", q["text"]):
            english.append(q["text"])
        buttons += [f"{q['text']} <- {k}" for k, z in zones.items() if id(q) in boxed and touch(boxed[id(q)], z)]
    for i, a in enumerate(C):
        at_once = [b for b in C if b is not a and together(a, b)]
        if sum(b["t0"] <= a["t0"] < b["t1"] for b in at_once) > 1:
            two.append(f"more than two captions at {a['t0']:.2f} s: {a['text']}")
        for b in C[i + 1:]:
            if together(a, b) and id(a) in boxed and id(b) in boxed:
                if touch(boxed[id(a)], boxed[id(b)]):
                    two.append(f"they lie on each other: {a['text']} / {b['text']}")
                if a["who"] != b["who"] and a["color"] == b["color"]:
                    two.append(f"both have the same colour: {a['text']} / {b['text']}")
    for p in hud:
        lines = p.get("lines", [])
        words = " ".join([p.get("title", ""), *([lines] if isinstance(lines, str) else lines)])
        b = panel_box(p, W, H)
        boxes += [f"{words} <- {k}" for k, z in zones.items() if touch(b, z)]
        apart += [f"{words} / {q['text']}" for q in C if id(q) in boxed and together(p, q) and touch(b, boxed[id(q)])]
        if p["t0"] < until - .05 and any(plain(h) in plain(words) for h in loop.get("hidden", [])):
            punch.append(f"box '{words}' at {p['t0']:.2f} s, allowed from {until:.2f} s")
    out = []
    marked = loop.get("hidden") or any(l.get("punch") for l in E.lines.values())
    for rule, faults in F.items():
        needs_voice = "box" not in rule or faults is apart
        if faults:
            out.append(("FAIL", rule, faults))
        elif needs_voice and E.missing:
            out.append(("NOT CHECKED", rule, ["no voice, so no word times, for: " + " ".join(E.missing)]))
        elif needs_voice and not E.lines:
            out.append(("NOT CHECKED", rule, ["the settings file has no spoken lines"]))
        elif faults is punch and not marked:
            out.append(("NOT CHECKED", rule, ["no punchline is marked. Write \"punch\" in its line, or open_loop.hidden"]))
        else:
            info = f"{sum(together(a, b) for i, a in enumerate(C) for b in C[i + 1:])} times two captions at once" if faults is two else ""
            out.append(("PASS", rule, [info] if info else []))
    return out


def sheet(E, C, dst, on=None):
    """every caption at the moment when most is on screen, with the boxes of that moment"""
    W, H = E.size
    back = Image.open(on).convert("RGB").resize((W, H)) if on else Image.new("RGB", (W, H), (96, 78, 66))
    times = []
    for q in C:
        partner = [z for z in C if z is not q and together(q, z)]
        t = max(q["t0"], partner[0]["t0"]) + .02 if partner else (q["t0"] + q["t1"]) / 2
        if not any(abs(t - u) < .01 for u in times):
            times.append(t)
    tiles = [draw(back.copy(), t, C, E.hud()).resize((270, 480), Image.LANCZOS) for t in sorted(times)]
    if tiles:
        S = Image.new("RGB", (270 * min(6, len(tiles)), 480 * -(-len(tiles) // 6)), (20, 20, 20))
        for i, t in enumerate(tiles):
            S.paste(t, (i % 6 * 270, i // 6 * 480))
        Path(dst).parent.mkdir(parents=True, exist_ok=True)
        S.save(dst, quality=90)


def run(a):
    opt = lambda k: a[a.index(k) + 1] if k in a else None
    if not a or a[0].startswith("-"):
        raise Stop("write for example: captions.py 5 --sheet captions.jpg")
    E = Episode(a[0])
    C = make(E)
    for q in C:
        print(f"  {q['t0']:6.2f}-{q['t1']:6.2f}  {q['t1'] - q['t0']:4.2f} s  row {q['row'] + 1}  {q['who']:9} {q['text']}")
    R = rules(E, C)
    for status, rule, info in R:
        print(f"{status:12} {rule}" + "".join(f"\n               {i}" for i in info))
    if opt("--sheet"):
        sheet(E, C, opt("--sheet"), opt("--on"))
        print("pictures:", opt("--sheet"))
    return 1 if any(s == "FAIL" for s, *_ in R) else 2 if any(s != "PASS" for s, *_ in R) else 0


if __name__ == "__main__":
    common.main(run)

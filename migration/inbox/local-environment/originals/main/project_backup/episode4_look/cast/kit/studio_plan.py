"""studio_plan.py - story (json or plain text) -> checked story -> shots with exact timing -> list of what to make. No Blender needed here.
Nothing in here ever changes the words, the order or the ending of a script; it only warns."""
import copy, difflib, hashlib, json, math, os, re, subprocess
H = os.path.dirname(os.path.abspath(__file__))
BUILTIN = {"TEEN": "Leo", "MOM": "Mom", "GRANDMA": "Nai Nai", "GRANDPA": "Grandpa", "GIRL": "Mei"}
ALIAS = {"LEO": "TEEN", "NAI NAI": "GRANDMA", "NAINAI": "GRANDMA", "GRANNY": "GRANDMA", "MEI": "GIRL", "MR WHITFIELD": "GRANDPA", "MUM": "MOM"}
KINDS = ("wide", "two_shot", "over_shoulder", "medium", "close_up", "insert"); MOVES = ("none", "push", "pull", "pan", "whip", "zoom"); SIDES = ("auto", "left", "right")
FACES = "smile grin open frown flat smirk worried sad shock angry half blink lips grin_closed squint".split()
FACE_WORDS = dict(happy="smile", neutral="flat", surprised="shock", shocked="shock", scared="worried", nervous="worried", mad="angry", laughing="grin_closed", laugh="grin_closed", tired="half", serious="flat", proud="smirk", excited="grin", unsure="frown", closed="blink", asleep="blink", calm="smile", relieved="smile", embarrassed="worried", focused="focus", exhausted="tired", sleepy="tired", shouting="shout", frantic="worried", huge_grin="grin", dead_eyed="deadpan")
STRONG = {"shock", "sad", "worried", "angry"}; HANDS = {"take": "prop", "put": "prop", "give": "prop"}      # hand actions of move_kit
MOVING = ("move", "turn", "open", "close", "show", "hide", "drop", "squash", "shake", "spin", "set", "run")          # what a thing can do by itself
LINE_KEYS = "id time who text vo audio at gap expr to expr_after offscreen beat quiet dur words sfx opts file gain wait do prop until bleep_at mute".split()
SHOT_KEYS = "id clip sub_y kind on lines time move side dur still_at start actions sfx setup payoff read adds quiet background height lens view note accept main see hud expect".split()
HUD_KEYS = "title lines bar count color pos at for flash percent tilt size xy time".split()
SCENE_KEYS = "id room mood place cast lines shots actions props focus side card dur title pennant signs options accept".split()
STORY_KEYS = SCENE_KEYS + "scenes characters fps size subtitles title music end_card folder openings question wants voices voice_pitch length marks".split()
ACT_KEYS = "who what do line at for to prop on hand shot by axis text state via with amount expr xy rot".split(); CAST_KEYS = "at rot turn by expr pose outfit hidden".split(); START_KEYS = "at on expr pose look held_by hand hidden rot dx dy dz state".split()
PROP_KEYS = "what or on at held_by hand facing dx dy dz rot id size col hidden state scale xy".split()


class Problems(Exception): pass


def near(w, opts, show=24):
    opts = [str(o) for o in opts]; m = difflib.get_close_matches(str(w).lower(), [o.lower() for o in opts], 1, .55); g = next((o for o in opts if m and o.lower() == m[0]), None)
    return f' Did you mean "{g}"?' if g else f" You can use: {', '.join(opts[:show])}{' ...' if len(opts) > show else ''}." if opts else ""


def secs(v):
    """3, 3.5 or "0:03" -> seconds"""
    if isinstance(v, str) and re.fullmatch(r"\d+:\d\d(\.\d+)?", v): m, s = v.split(":"); return int(m) * 60 + float(s)
    if isinstance(v, bool) or not isinstance(v, (int, float)): raise ValueError
    return float(v)


def read_text(p):
    """plain script:  title: ...   # Scene name (night)   NAME (worried): words   VO: words   [pause 1.5]   [silence 2]   [sound: door shuts]"""
    st = {"title": os.path.splitext(os.path.basename(p))[0], "scenes": []}; sc = None; bad = []
    for n, l in enumerate(open(p, encoding="utf-8-sig").read().splitlines(), 1):
        l = l.strip()
        if not l: continue
        if l.lower().startswith("title:"): st["title"] = l[6:].strip(); continue
        m = re.match(r"#+\s*(.*?)\s*(?:\((\w+)\))?$", l)
        if m: sc = dict(title=m[1], lines=[], **({"mood": m[2].lower()} if m[2] else {})); st["scenes"].append(sc); continue
        if sc is None: sc = dict(lines=[]); st["scenes"].append(sc)
        m = re.match(r"\[\s*(pause|silence|sound)\s*:?\s*(.*?)\s*\]$", l, re.I)
        if m and m[1].lower() == "sound": sc["lines"].append({"sfx": m[2]}); continue
        if m and re.fullmatch(r"[\d.]*", m[2]): sc["lines"].append({"beat": float(m[2] or 1), **({"quiet": True} if m[1].lower() == "silence" else {})}); continue
        if not re.match(r"[^:]{1,40}:\s*\S", l): bad.append(f'line {n}: "{l[:50]}" is not a spoken line. Write it as  NAME: what they say'); continue
        sc["lines"].append(l)
    if bad: raise Problems(bad)
    return st


def load(path):
    if not os.path.exists(path): raise Problems([f"I can't find the story file {path}"])
    if path.lower().endswith((".txt", ".md")): return read_text(path)
    try: return json.load(open(path, encoding="utf-8-sig"))
    except json.JSONDecodeError as e: raise Problems([f"the file is not valid JSON at row {e.lineno}, column {e.colno}: {e.msg}. Most often a comma is missing at the end of the row above, or there is one too many before a closing bracket."])


def wav_len(p): return float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", p]).strip())


def guess_len(t):
    """seconds a person needs to say it"""
    w = re.findall(r"[\w']+", t); syl = sum(max(1, len(re.findall(r"[aeiouy]+", re.sub(r"e$", "", x.lower())))) for x in w); return round(max(.5, syl * .185 + .22 * len(re.findall(r"[,;:—]", t)) + .34 * max(0, len(re.findall(r"[.!?…]+", t)) - 1) + .22), 2)


# ------------------------------------------------------------------ checking
def check(story, base, kit):
    """returns (clean story, notes). Raises Problems with every mistake at once, in plain words. kit = kit_info (rooms, poses, gestures, props, cast, moods)"""
    bad, notes = [], []; S = copy.deepcopy(story) if isinstance(story, dict) else {}
    if not S: raise Problems(["the story file must hold one { ... } object with at least a list of lines or shots"])
    def keys(d, ok, where):
        for k in list(d):
            if k not in ok and not k.startswith("_"): bad.append(f'{where}: I don\'t know "{k}".{near(k, ok)}')
    def one_of(v, ok, where, what):
        if v is not None and v not in ok: bad.append(f'{where}: {what} "{v}" does not exist.{near(v, ok)}'); return False
        return True
    def num(d, k, where, lo=0, hi=600):
        if d.get(k) is None: d.pop(k, None); return
        try: v = secs(d[k]); assert lo <= v <= hi; d[k] = v
        except (ValueError, AssertionError): bad.append(f'{where}: "{k}" must be a number from {lo} to {hi}, but it is {d.pop(k)!r}')
    aslist = lambda v: [] if v is None else v if isinstance(v, list) else [v]
    keys(S, STORY_KEYS, "story"); num(S, "fps", "story", 8, 60); S["fps"] = int(S.get("fps", 24)); z = S.setdefault("size", [1080, 1920]); z = S["size"] = {"vertical": [1080, 1920], "9:16": [1080, 1920], "wide": [1920, 1080], "16:9": [1920, 1080], "square": [1080, 1080]}.get(z, z) if isinstance(z, str) else z
    if not (isinstance(z, list) and len(z) == 2 and all(isinstance(v, int) and v % 2 == 0 for v in z) and min(z) >= 1080): bad.append('story: "size" must be "vertical", "wide" or [width, height] in even numbers with at least 1080 on the short side (the approved quality)'); S["size"] = [1080, 1920]
    if "scenes" not in S: S["scenes"] = [{k: S.pop(k) for k in list(S) if k in SCENE_KEYS and k != "title"}]
    if not isinstance(S["scenes"], list) or not S["scenes"]: raise Problems(bad + ['story: "scenes" must be a list with at least one scene'])
    alt = S.get("marks") or {}; allm = {m for r in kit["rooms"].values() for m in [*r["marks"], *r["tables"]]}; swapped = {}
    def real(m):
        """a mark the kit has; story "marks" says what to use until it is there"""
        if isinstance(m, str) and m not in allm and m in alt: swapped[m] = alt[m]; return alt[m]
        return m
    chars = {}
    for k, v in (S.get("characters") or {}).items():
        v = {"base": v} if isinstance(v, str) else dict(v); b = v.get("base")
        if b: v["base"] = ALIAS.get(b.upper(), b.upper()); one_of(v["base"], kit["cast"], f"character {k}", "the base character")
        chars[k.upper()] = v
    S["characters"] = chars; known = list(dict.fromkeys([*chars, *kit["cast"], *[a for a, b in ALIAS.items() if b in kit["cast"]]]))
    def who(n, where, quiet=False):
        if not isinstance(n, str) or not n.strip(): bad.append(f"{where}: a character name is missing"); return None
        u = n.strip().upper(); u = u if u in chars or u in kit["cast"] else ALIAS.get(re.sub(r"[._]", " ", u).strip(), u)
        if u in chars or u in kit["cast"]: return u
        if not quiet: bad.append(f'{where}: there is no character called "{n}".{near(n, known)} New characters go under "characters".')
        return None
    def face(e, where):
        if e is None: return None
        e = str(e).lower().strip().replace(" ", "_"); e = FACE_WORDS.get(e, e)
        if e not in FACES and e not in kit.get("faces", []): bad.append(f'{where}: the expression "{e}" does not exist.{near(e, FACES + list(FACE_WORDS))}'); return None
        return e
    def sound(l, key, where):
        if not l.get(key): return
        p = l[key] if os.path.isabs(l[key]) else os.path.join(base, l[key])
        if os.path.exists(p): l[key] = os.path.abspath(p).replace("\\", "/")
        else: bad.append(f"{where}: the sound file {l[key]} is not there (looked in {base})")
    def scene(sc, W, cast0=None):
        if not isinstance(sc, dict): bad.append(f"{W}: must be an object {{ ... }}"); return None
        keys(sc, SCENE_KEYS, W); room = sc.setdefault("room", "restaurant"); sc["mood"] = str(sc.get("mood", "evening")).lower(); one_of(sc["mood"], kit["moods"], W, "the mood"); num(sc, "dur", W, .5, 60)
        if isinstance(sc.get("side", "auto"), str): one_of(sc.get("side", "auto"), SIDES, W, "the camera side")
        RI = kit["rooms"].get(room)
        if RI is None: notes.append(f'{W}: the room "{room}" is not in the kit yet ({", ".join(kit["rooms"])}). A plain stand-in room is used, good for timing and framing only.'); RI = kit["rooms"]["_plain"]; sc["_standin"] = True; free_marks = True
        else: free_marks = False
        MK = RI["marks"]; things = RI["things"]
        def mark(m, where, extra=()):
            if m is None or free_marks or isinstance(m, list) and len(m) in (2, 3) or isinstance(m, dict) and "pos" in m: return
            one_of(m, [*MK, *RI["tables"], *things, *extra], where, "the place")
        # things
        P = []
        for i, p in enumerate(aslist(sc.get("props")), 1):
            w = f"{W}, prop {i}"; p = {"what": p} if isinstance(p, str) else dict(p); num(p, "rot", w, -360, 360)
            for k in ("dx", "dy", "dz"): num(p, k, w, -30, 30)
            for k in ("on", "at"):
                if p.get(k): p[k] = real(p[k])
            if p.get("what") not in kit["props"] and p.get("or") in kit["props"]: notes.append(f'{w}: "{p["what"]}" is not in the prop library yet, "{p["or"]}" stands in for it'); p.setdefault("id", p["what"]); p["what"] = p["or"]
            p.pop("or", None)
            if p.get("what") not in kit["props"]:
                if p.get("size"): p["_box"] = True; notes.append(f'{w}: "{p.get("what")}" is not in the prop library yet, a plain block of the given size stands in for it')
                else: bad.append(f'{w}: the prop "{p.get("what")}" does not exist.{near(p.get("what"), kit["props"])} For something new, add "size": [width, depth, height] and a plain block stands in until it is made.')
            for k in ("held_by", "facing"):
                if p.get(k): p[k] = who(p[k], w)
            p.setdefault("id", f"{p.get('what')}{i}" if any(q["what"] == p.get("what") for q in P) else p.get("what")); P.append(p)
        pid = [p["id"] for p in P]; dup = {x for x in pid if pid.count(x) > 1}; [bad.append(f'{W}: two props are both called "{x}", give each its own "id"') for x in dup]
        for i, p in enumerate(P, 1): mark(p.get("on"), f"{W}, prop {i}", pid)
        # shots first: lines, sounds and actions written inside a shot move into the scene lists
        L = []; A = []; Q = []; ln = aslist(sc.get("lines")); sh = [{"kind": q} if isinstance(q, str) else dict(q) for q in aslist(sc.get("shots"))]; inside = any(not isinstance(k, int) for q in sh for k in aslist(q.get("lines")))
        if inside and ln: bad.append(f"{W}: write the lines either in the scene or inside the shots, not both"); ln = []
        def line(l, w):
            if isinstance(l, str):
                m = re.match(r"\s*([^:(]{1,40}?)\s*(?:\(([^)]*)\))?\s*:\s*(.+)$", l, re.S)
                if not m: bad.append(f'{w}: "{l[:40]}" has no speaker. Write "NAME: words" or "NAME (worried): words"'); return None
                l = dict(vo=m[3].strip()) if m[1].strip().upper() in ("VO", "VOICE-OVER", "VOICEOVER", "NARRATOR") else dict(who=m[1], text=m[3].strip(), **({"expr": m[2]} if m[2] else {}))
            if not isinstance(l, dict): bad.append(f"{w}: must be text or an object"); return None
            l = dict(l); keys(l, LINE_KEYS, w); num(l, "beat", w, .1, 60); num(l, "gap", w, 0, 20); num(l, "dur", w, .1, 60); num(l, "at", w, 0, 600); num(l, "wait", w, 0, 60)
            if l.get("time") is not None:
                try: l["time"] = secs(l["time"])
                except ValueError: bad.append(f'{w}: "time" must be a time in the film like "0:13.5", but it is {l.pop("time")!r}')
            if l.get("until") is not None:
                try: l["until"] = secs(l["until"])
                except ValueError: bad.append(f'{w}: "until" must be a time in the film like "0:58.7"'); l.pop("until")
            if l.get("sfx"): sound(l, "file", w); return l
            if "beat" in l and not l.get("text"): return l
            if l.get("vo"): l["text"] = l.pop("vo"); l["offscreen"] = True; l["who"] = who(l["who"], w, True) or str(l["who"]) if l.get("who") else "VO"
            else: l["who"] = who(l.get("who"), w)
            if not str(l.get("text") or "").strip(): bad.append(f'{w}: "text" is empty (for a silent moment use {{"beat": 1.0}})'); return None
            for k in ("expr", "expr_after"): l[k] = face(l.get(k), w)
            if l.get("to") and l["to"] not in pid: l["to"] = who(l["to"], w)
            sound(l, "audio", w); return l
        for i, l in enumerate(ln, 1): L.append(line(l, f"{W}, line {i}"))
        for i, q in enumerate(sh, 1):
            w = f"{W}, shot {q.get('id') or i}"; keys(q, SHOT_KEYS, w); one_of(q.get("kind"), KINDS, w, "the shot kind"); [one_of(v, ["none", *kit.get("moves", MOVES)], w, "the camera move") for v in str(q.get("move") or "none").replace(" ", "").split("+")]; num(q, "dur", w, .2, 60)
            if q.get("view") is not None and not (isinstance(q["view"], dict) and all(isinstance(q["view"].get(k), list) and len(q["view"][k]) == 3 for k in ("eye", "at"))): bad.append(f'{w}: "view" needs "eye": [x, y, z] (where the camera stands) and "at": [x, y, z] (where it looks); "lens" is optional')
            num(q, "still_at", w, 0, 60); num(q, "lens", w, 12, 200); num(q, "height", w, -5, 5)
            if isinstance(q.get("side", "auto"), str): one_of(q.get("side", "auto"), SIDES, w, "the camera side")
            if q.get("time") is not None:
                try: a, b = (secs(v) for v in q["time"]); assert b > a; q["time"] = [a, b]; q["dur"] = b - a
                except (ValueError, TypeError, AssertionError): bad.append(f'{w}: "time" must be [start, end] in seconds or "0:03" style, but it is {q.pop("time")!r}')
            q["hud"] = [dict(h) if isinstance(h, dict) else {"title": h} for h in aslist(q.get("hud"))]
            for h in q["hud"]: keys(h, HUD_KEYS, f"{w}, hud"); num(h, "at", f"{w}, hud"); num(h, "for", f"{w}, hud", .1, 60)
            if q.get("background"): q["background"] = real(q["background"])
            nums = []
            for j, l in enumerate(aslist(q.get("lines")), 1):
                if isinstance(l, int): nums.append(l); continue
                L.append(line(l, f"{w}, line {j}")); nums.append(len(L))
            for l in aslist(q.pop("sfx", None)):
                l = {"sfx": l} if isinstance(l, str) else dict(l); l.setdefault("at", 0); L.append(line(l, f"{w}, sound")); q.setdefault("_snd", []).append(len(L))
            q["lines"] = nums
            for a in aslist(q.pop("actions", None)): A.append(dict(a, shot=i) if isinstance(a, dict) else a)
            for k in [*nums, *q.get("_snd", [])]:      # film time -> time inside the shot
                l = L[k - 1] if 1 <= k <= len(L) else None
                if l and l.get("time") is not None:
                    if not q.get("time"): bad.append(f'{w}: a line or sound with "time" needs "time" on its shot too')
                    elif not q["time"][0] - 1e-6 <= l["time"] < q["time"][1]: bad.append(f"{w}: {l.get('sfx') or l.get('text')!r} is set at {l['time']:g} s, outside this shot ({q['time'][0]:g} to {q['time'][1]:g} s)")
                    else: l["at"] = round(l["time"] - q["time"][0], 3)
            q["start"] = {(k if k in pid or k in things else who(k, f"{w}, start") or k): dict(v) if isinstance(v, dict) else bad.append(f'{w}, start: "{k}" needs an object like {{"expr": "worried"}}') or {} for k, v in (q.get("start") or {}).items()}
            for k, v in q["start"].items():
                keys(v, START_KEYS, f"{w}, start {k}"); v.update({x: real(v[x]) for x in ("at", "on") if v.get(x)}); v["expr"] = face(v.get("expr"), f"{w}, start {k}"); one_of(v.get("pose"), kit["poses"], f"{w}, start {k}", "the pose"); mark(v.get("at") or v.get("on"), f"{w}, start {k}", pid)
                if v.get("look") and v["look"] not in pid and v["look"] not in things and v["look"] not in MK and v["look"] not in ("camera", "front"): v["look"] = who(v["look"], f"{w}, start {k}, look")
                if v.get("held_by"): v["held_by"] = who(v["held_by"], f"{w}, start {k}")
            for k in ("setup", "payoff", "read"): q[k] = [str(x) for x in aslist(q.get(k))]
            Q.append(q)
        spoken = [l for l in L if l and l.get("text") and not l.get("offscreen")]
        # cast
        c = sc.get("cast"); C = {}
        if c is None: c = cast0 if cast0 is not None else list(dict.fromkeys(l["who"] for l in spoken if l["who"]))
        for n, v in ({x: {} for x in c} if isinstance(c, list) else c).items():
            v = {"at": v} if isinstance(v, (str, list)) else dict(v or {}); n2 = who(n, f"{W}, cast"); keys(v, CAST_KEYS, f"{W}, cast {n}"); v.update(at=real(v["at"])) if v.get("at") else None; mark(v.get("at"), f"{W}, cast {n}"); one_of(v.get("pose"), kit["poses"], f"{W}, cast {n}", "the pose"); v["expr"] = face(v.get("expr"), f"{W}, cast {n}")
            if n2: C[n2] = v
        for l in spoken:
            if l["who"] and l["who"] not in C: C[l["who"]] = {"expr": None}; notes.append(f"{W}: {l['who']} speaks but was not in the cast list, so I added them")
        used = {}
        for n, v in C.items():
            if v.get("at"):
                k = str(v["at"])
                if k in used: bad.append(f'{W}, cast: {n} and {used[k]} are both at "{k}". Give one of them another place.')
                used[k] = n
        pl = sc.get("place"); grp = [m for m in RI["default_marks"] + MK if pl and (m == pl or m.startswith(str(pl) + "_"))]
        if pl and not grp and not free_marks: one_of(pl, sorted({"_".join(m.split("_")[:k]) for m in MK for k in (1, 2)}), W, "the place")
        free = [m for m in dict.fromkeys(grp + RI["default_marks"] + MK) if m not in used]
        for n, v in C.items():
            if not v.get("at"): v["at"] = free.pop(0) if free else bad.append(f"{W}: there are more characters than places") or MK[0]
        if not C and not P and not sc.get("card") and not Q: bad.append(f'{W}: nobody is in it and it has no shots. Add lines, a cast, or a "card" with text.')
        for i, p in enumerate(P, 1):
            if p.get("held_by") and p["held_by"] not in C: bad.append(f"{W}, prop {i}: {p['held_by']} is not in this scene")
        # actions
        for i, a in enumerate([*aslist(sc.get("actions")), *A], 1):
            w = f"{W}, action {i}" + (f" (shot {sh[a['shot'] - 1].get('id') or a['shot']})" if isinstance(a, dict) and a.get("shot") and a in A else "")
            if not isinstance(a, dict): bad.append(f"{w}: must be an object"); continue
            a = dict(a); keys(a, ACT_KEYS, w); a.update({x: real(a[x]) for x in ("to", "on") if isinstance(a.get(x), str)}); num(a, "at", w); num(a, "for", w, .02, 60); d = a.get("do")
            if not d: bad.append(f'{w}: "do" is missing'); continue
            if a.get("what"):
                if a["what"] not in pid and a["what"] not in things: bad.append(f'{w}: there is no thing called "{a["what"]}" here.{near(a["what"], pid + things)}') if not free_marks else None
                one_of(d, [*MOVING, *kit.get("prop_actions", [])], w, "for a thing the action")
            else:
                a["who"] = who(a.get("who"), w)
                if d in ("stick", "sip") and not a.get("prop"): bad.append(f'{w}: "{d}" needs "prop": which thing')
                for x in [z for n_, z in (a.get("with") or {}).items() if isinstance(z, str) and n_ not in ("hand", "at")]:
                    if x in C: continue
                    if x not in pid: bad.append(f'{w}: the prop "{x}" is not in this scene.{near(x, pid)}')
                if a["who"] and a["who"] not in C: bad.append(f"{w}: {a['who']} is not in this scene")
                one_of(d, [*kit["gestures"], *kit["poses"], "walk", *HANDS], w, "the action")
                if a.get("prop") and a["prop"] not in pid: bad.append(f'{w}: the prop "{a["prop"]}" is not in this scene.{near(a["prop"], pid)}')
                if d in HANDS and not a.get("prop"): bad.append(f'{w}: "{d}" needs "prop": which thing')
                if d == "give": a["to"] = who(a.get("to"), w)
                elif a.get("to") and d not in ("walk", "stick", "put") and a["to"] not in pid and a["to"] not in things and a["to"] not in ("camera", "front") and not isinstance(a["to"], (list, dict)): a["to"] = a["to"] if a["to"] in MK and not who(a["to"], w, True) and d != "give" else who(a["to"], w)
                if d == "walk" and not a.get("to"): bad.append(f'{w}: "to" is missing: where to walk')
            if d in ("walk", "move", "put", "stick"): mark(a.get("to") if d != "put" else a.get("on") or a.get("to"), w, pid)
            if a.get("line") is not None and not (isinstance(a["line"], int) and 1 <= a["line"] <= len(L)): bad.append(f"{w}: line {a['line']} does not exist, this scene has {len(L)}")
            if d == "face": a["expr"] = face(a.get("expr"), w) or bad.append(f'{w}: "face" needs "expr": which expression')
            a["_n"] = i; sc.setdefault("_acts", []).append(a)
        sc["actions"] = sc.pop("_acts", []); seen = {}; last = 0; end = None
        for i, q in enumerate(Q, 1):
            w = f"{W}, shot {q.get('id') or i}"; q["on"] = [x if x in pid or x in things or free_marks and not who(x, w, True) else who(x, w) for x in aslist(q.get("on"))]
            for x in q["on"]:
                if x and x not in C and x not in pid and x not in things and not free_marks: bad.append(f"{w}: {x} is not in this scene")
            if q.get("kind") == "insert" and not q["on"]: bad.append(f'{w}: an insert needs "on": which thing to show')
            if q.get("background"): mark(q["background"], w)
            n = q["lines"]
            for k in n:
                if not 1 <= k <= len(L): bad.append(f"{w}: line {k} does not exist, this scene has {len(L)}"); continue
                if k in seen: bad.append(f"{w}: line {k} is already shown in shot {seen[k]}")
                elif k <= last: bad.append(f"{w}: line {k} comes after line {last}, keep the lines in order")
                seen[k] = i; last = max(last, k)
            if not inside and n and n != list(range(n[0], n[0] + len(n))): bad.append(f"{w}: lines {n} must follow each other without gaps")
            if q.get("time"):
                if end is not None and abs(q["time"][0] - end) > .02: bad.append(f"{w}: starts at {q['time'][0]:g} s, but the shot before it ends at {end:g} s")
                end = q["time"][1]
        sc.update(lines=[l or {"beat": .1} for l in L], cast=C, props=P, shots=Q); return sc
    S["scenes"] = [q for q in (scene(sc, f"scene {i}") for i, sc in enumerate(S["scenes"], 1)) if q]
    O = []
    for i, o in enumerate(aslist(S.get("openings")), 1):
        w = f"opening {o.get('id') or i}" if isinstance(o, dict) else f"opening {i}"
        if not isinstance(o, dict) or not o.get("shots"): bad.append(f'{w}: needs an "id" and "shots" (the other first shots)'); continue
        keys(o, ("id", "shots", "replaces", "note"), w); first = S["scenes"][0]; o.setdefault("id", chr(65 + i)); n = o.setdefault("replaces", 1)
        if not isinstance(n, int) or not 1 <= n <= max(1, len(first["shots"])): bad.append(f'{w}: "replaces" is the number of first shots it takes the place of, 1 to {len(first["shots"])}'); continue
        raw = (story.get("scenes") or [story])[0]; q = scene({**{k: copy.deepcopy(v) for k, v in raw.items() if k in SCENE_KEYS and k not in ("shots", "lines", "actions", "title")}, "shots": o["shots"]}, w)
        if q: q["cast"] = copy.deepcopy(first["cast"]); O.append(dict(o, scene=q))
    S["openings"] = O; S["music"] = [{"file": m} if isinstance(m, str) else dict(m) for m in aslist(S.get("music"))]
    for i, m in enumerate(S["music"], 1): sound(m, "file", f"music {i}"); [num(m, k, f"music {i}") for k in ("t0", "t1")]
    if swapped: notes.append("places that are not in the kit yet: " + ", ".join(f"{a} (using {b})" for a, b in swapped.items()))
    if bad: raise Problems(list(dict.fromkeys(bad)))
    return S, list(dict.fromkeys(notes))


# ------------------------------------------------------------------ planning
def auto_shots(idx, L, C, first, last):
    """sensible coverage for a run of lines: open on everybody, then the speaker, alternating shoulder / medium, close on strong feelings"""
    out = []; grp = []; said = lambda i: L[i - 1].get("text")
    for i in idx:
        l = L[i - 1]
        if grp and (not said(i) or not any(said(k) for k in grp[-1]) or l.get("who") == next((L[k - 1]["who"] for k in reversed(grp[-1]) if said(k)), None) and sum(L[k - 1].get("dur", 0) for k in grp[-1]) + l.get("dur", 1) < 6.5): grp[-1].append(i)
        else: grp.append([i])
    prev = None
    for g, ii in enumerate(grp):
        ls = [L[i - 1] for i in ii]; sp = next((l for l in ls if l.get("text") and l["who"] in C), None); w = sp and sp["who"]; d = sum(l.get("dur", l.get("beat", 0)) or 0 for l in ls); q = dict(lines=ii, on=[w] if w else list(C))
        if first and g == 0 and len(C) > 1: k = "wide" if len(C) > 2 else "two_shot"; q["on"] = list(C)
        elif not w: k = "wide" if len(C) > 2 else "two_shot" if len(C) == 2 else "medium"
        elif len(C) == 1: k = "medium" if g % 2 == 0 else "close_up"
        elif any(l.get("expr") in STRONG for l in ls): k = "close_up"
        elif last and g == len(grp) - 1 and g >= 3: k = "two_shot"; q["on"] = [w] + [c for c in C if c != w][:1]
        else: k = "medium" if prev == "over_shoulder" else "over_shoulder"
        if k == "over_shoulder": q["on"] = [w, sp["to"] if sp.get("to") in C and sp["to"] != w else next(c for c in C if c != w)]
        q["kind"] = k; q["move"] = "push" if k == "close_up" or d > 5 else "none"; prev = k; out.append(q)
    return out


def sha(x): return hashlib.sha1(x if isinstance(x, bytes) else json.dumps(x, sort_keys=True).encode()).hexdigest()
def filehash(p): return sha(open(p, "rb").read())


def plan(S, takes=None):
    """checked story -> dict(shots, videos, notes). Every shot is complete in itself, so a change touches only the shots it concerns.
    videos = one entry per opening: the same body, other first shots"""
    fps, size = S["fps"], S["size"]; notes = []; takes = takes or {}
    def scene(si, sc, tag, state=None, things=None, limit=None):
        L, C = sc["lines"], sc["cast"]; out = []; st = state if state is not None else {n: {k: v for k, v in c.items() if v is not None} for n, c in C.items()}; pst = things if things is not None else {p["id"]: {k: v for k, v in p.items() if v is not None} for p in sc["props"]}; fix = {}
        for l in L:
            if l.get("text"): l["plan"] = l.get("dur") or guess_len(l["text"]); l["dur"] = l.get("voice_len") or l["plan"]
        Q = [dict(q) for q in sc["shots"]]; claimed = {k for q in Q for k in q["lines"] + q.get("_snd", [])}; rest = [i for i in range(1, len(L) + 1) if i not in claimed]; seq = []; cur = 1
        def flush(upto):
            r = [i for i in rest if cur <= i < upto]
            if r: seq.extend(auto_shots(r, L, C, not seq, upto > len(L)))
        for n, q in enumerate(Q, 1):
            q["_i"] = n
            if q["lines"]: flush(q["lines"][0]); cur = q["lines"][-1] + 1
            seq.append(q)
        flush(len(L) + 1)
        if not seq and (C or sc["props"]): seq = [dict(kind="wide" if len(C) > 2 else "two_shot" if len(C) == 2 else "medium", on=list(C) or [sc["props"][0]["id"]], lines=[], dur=sc.get("dur", 3))]
        axis = list(dict.fromkeys([l["who"] for l in L if l.get("text") and l.get("who") in C] + list(C)))[:2]; acts_left = list(sc["actions"])
        for k, q in enumerate(seq, 1):
            sid = q.get("id") or f"{tag}{k:02d}"; mine = [L[i - 1] for i in q["lines"]]; sp = [l["who"] for l in mine if l.get("text") and l.get("who") in C and not l.get("offscreen")]; q.setdefault("kind", "medium" if len(q.get("on") or C) == 1 else "two_shot" if len(q.get("on") or C) == 2 else "wide")
            for w, v in q.get("start", {}).items():      # how the shot begins; places, poses and holders stay from here on, faces and looks only for this shot
                d = st.setdefault(w, {}) if w in C else pst.setdefault(w, {"id": w, "_room": True}); v = {a: b for a, b in v.items() if b is not None}
                if w not in C and ({"on", "at"} & set(v)): [d.pop(x, None) for x in ("held_by", "on", "at", "dx", "dy", "dz")]
                if w not in C and "held_by" in v: [d.pop(x, None) for x in ("on", "at")]
                d.update({a: b for a, b in v.items() if a not in ("expr", "look")})
            only = {w: {a: v[a] for a in ("expr", "look") if v.get(a)} for w, v in q.get("start", {}).items()}; here = [n for n in C if not st[n].get("hidden")]
            on = q.get("on") or (here if q["kind"] in ("wide", "two_shot") and len(here) <= (9 if q["kind"] == "wide" else 2) else []) or list(dict.fromkeys(sp)) or here or list(pst)[:1]
            if q["kind"] == "over_shoulder" and len(on) == 1: on = on + [c for c in here if c != on[0]][:1]
            if q["kind"] == "over_shoulder" and len(on) < 2: q["kind"] = "medium"
            fixed = q.get("dur"); talk = any(l.get("text") for l in mine); t = 0 if fixed else (.45 if k == 1 else .12) if talk else 0; lines, snd, quiet, moved = [], [], [], []; n_ = 0
            for i in q["lines"] + q.get("_snd", []):
                l = L[i - 1]; at = l.get("at")
                if l.get("sfx"): snd.append(dict(sfx=l["sfx"], file=l.get("file"), opts=l.get("opts"), gain=l.get("gain", 1), t=round(t if at is None else at, 3))); t += l.get("wait", 0) if at is None else 0; continue
                if not l.get("text"): t = t if at is None else max(t, at); t += l["beat"]; quiet += [[round(t - l["beat"], 3), round(t, 3)]] if l.get("quiet") else []; continue
                t0 = max(t + (.10 if n_ else 0), at) if at is not None else t + l.get("gap", .22 if n_ else 0); n_ += 1; t = t0 + l["dur"]
                lines.append({**{a: b for a, b in l.items() if a in "who text expr expr_after to offscreen words plan".split() and b is not None}, "n": i, "no": l.get("no"), "t0": round(t0, 3), "t1": round(t, 3), "wav": l.get("wav"), **({"mute": l["mute"]} if l.get("mute") else {}), **({"until": l["until"]} if l.get("until") else {})})
            tail = (.65 if k == len(seq) else .13) if talk and not fixed else .10 if talk else 0
            free = lines and lines[-1].get("offscreen") and k < len(seq)      # a voice-over may run on over the next shot
            if fixed and lines and not free and lines[-1]["t1"] + .10 > fixed + 1e-6:      # a line that does not fit first uses the free time before it, then the beat gets longer; the voice is never sped up
                over = lines[-1]["t1"] + .10 - fixed; prev = 0.05
                for x in lines: room = x["t0"] - prev; d = min(over, max(0, room)); x["t0"] = round(x["t0"] - d, 3); x["t1"] = round(x["t1"] - d, 3); prev = x["t1"] + .08
                left = lines[-1]["t1"] + .10 - fixed
                if left > 1e-3 and lines[-1].get("offscreen"): left = 0
                elif left > 1e-3: notes.append(f"{sid}: the words need {lines[-1]['t1'] + .10:.2f} s but the beat has {fixed:.2f} s, so this beat becomes {left:.2f} s longer. Shorten the recording's pauses or give the beat more time."); fixed += left
                elif over > .05: notes.append(f"{sid}: the line starts {over:.2f} s earlier so that it fits its beat")
            dur = fixed or max(t + tail, 2.0 if not mine else .3); N = max(4, round(dur * fps)); acts = []; before = {n: dict(v, **only.get(n, {})) for n, v in st.items()}; pbefore = {n: dict(v) for n, v in pst.items()}
            if q.get("quiet"): quiet = [[0, round(N / fps, 3)]]
            for a in list(acts_left):
                if a.get("shot") is not None: hit = a["shot"] == q.get("_i") or a["shot"] == sid; t0 = a.get("at", 0)
                elif a.get("line") is not None: l = next((x for x in lines if x["n"] == a["line"]), None); hit = l is not None; t0 = hit and l["t0"] + a.get("at", 0)
                else: hit = k == 1; t0 = a.get("at", .2)
                if not hit: continue
                acts_left.remove(a); d = a["do"]; lng = a.get("for", {"walk": 2.4, "move": .6, "open": .4, "close": .3, "drop": .45, "squash": .35, "turn": .4}.get(d, 1.6)); acts.append({**{z: b for z, b in a.items() if z in ("who", "what", "do", "to", "prop", "on", "hand", "by", "axis", "text", "state", "via", "with", "amount", "expr", "xy", "rot") and b is not None}, "t0": round(t0, 3), "t1": round(max(t0 + .05, min(N / fps, t0 + lng)), 3), **({"timed": 1} if a.get("for") else {})})
                if t0 > N / fps: notes.append(f"{sid}: the action \"{d}\" starts at {t0:g} s, after the shot has ended")
            acts.sort(key=lambda a: a["t0"])
            for a in acts:      # what the next shot starts from
                d = a["do"]; p = pst.setdefault(a.get("prop") or a.get("what") or "", {"id": a.get("what"), "_room": True}) if a.get("prop") or a.get("what") else None
                if d == "walk": st[a["who"]]["at"] = a["to"]
                elif a.get("who") and d in S.get("_poses", []) and d not in S.get("_gest", []): st[a["who"]]["pose"] = d
                elif d in ("take", "give", "put", "stick"):
                    [p.pop(x, None) for x in ("on", "at", "dx", "dy", "dz", "held_by")]; p.update(held_by=a["who"] if d == "take" else a["to"]) if d not in ("put", "stick") else p.update(on=a.get("on") or a.get("to"))
                elif d in ("show", "hide"): p["hidden"] = d == "hide"
                elif d in ("open", "close", "squash"): p["state"] = {"open": "open", "close": "closed", "squash": "squashed"}[d]
                elif d == "set": p["state"] = a.get("state") or a.get("text")
                elif d in ("move", "drop") and a.get("to") is not None: [p.pop(x, None) for x in ("on", "at", "dx", "dy", "dz", "held_by")]; p["on"] = a["to"]
            pst.pop("", None); fst = next((l for l in lines if not l.get("offscreen")), None); ev = [a["t0"] + .6 * (a["t1"] - a["t0"]) for a in acts if a["do"] in ("take", "give", "put", "squash", "open", "close", "drop")]; still = q.get("still_at", ev[-1] if ev and not fst else (fst["t0"] + fst["t1"]) / 2 if fst else N / fps * .55)
            s = dict(id=sid, scene=si, room=sc["room"], standin=sc.get("_standin", False), mood=sc["mood"], focus=sc.get("focus"), options={**(sc.get("options") or {}), **{x: sc[x] for x in ("pennant", "signs") if sc.get(x)}}, size=size, fps=fps, frames=N, kind=q["kind"], subjects=on, side=q.get("side", sc.get("side", "auto")), move=q.get("move", "none"), lens=q.get("lens"), view=q.get("view"), sub_y=q.get("sub_y"), clip=q.get("clip"), background=q.get("background"), height=q.get("height"), axis=axis, hudpos=next((h.get("pos", "top") for h in q.get("hud", [])), None), read_=bool(q.get("read")),
                     cast=[dict(id=n, spec=S["characters"].get(n), **v) for n, v in before.items() if not v.get("hidden")], props=list(pbefore.values()), lines=lines, acts=acts, still=min(N, max(1, round(still * fps) + 1)))
            pic = {**{a: b for a, b in s.items() if a not in ("id", "scene", "still")}, "lines": [{**{a: b for a, b in l.items() if a not in ("n", "no", "plan", "mute", "until")}, "wav": l["wav"] and filehash(l["wav"])} for l in lines if not l.get("offscreen")], "take": takes.get(sid, 1)}
            s["key"] = sha(pic)[:10]; s.update(sfx=snd, quiet=quiet, accept=[*(sc.get("accept") or []), *(q.get("accept") or [])], **{x: q.get(x) or [] for x in ("setup", "payoff", "read")}, hud=q.get("hud") or [], adds=q.get("adds"), planned=q.get("dur"), note=q.get("note")); out.append(s)
        for a in acts_left: notes.append(f"scene {si}: the action \"{a['do']}\" belongs to a shot or line that is not there, so it is not used")
        return out
    def card(id_, text, d, si): return dict(id=id_, card=text, frames=round(d * fps), scene=si, lines=[], sfx=[], quiet=[], setup=[], payoff=[], read=[], key="card_" + sha([text, size])[:8])
    body = []
    for si, sc in enumerate(S["scenes"], 1):
        if sc.get("card"): body.append(card(f"s{si:02d}_card", sc["card"], sc.get("dur", 2.2), si))
        if sc["shots"] or sc["lines"] or not sc.get("card"): body += scene(si, sc, f"s{si:02d}_")
    if S.get("end_card"): body.append(card("end_card", S["end_card"], 2.4, 99))
    def timed(L):
        t = 0; out = []; talk = []
        for s in L: out.append((s["id"], round(t, 4))); talk += [dict(l, t0=round(t + l["t0"], 3), t1=round(t + l["t1"], 3), shot=s["id"]) for l in s["lines"]]; t += s["frames"] / fps
        end = {}; hush = []; q = 0
        for s in L: hush += [q + x for x, _ in s["quiet"]]; q += s["frames"] / fps
        for a, b in zip(talk, talk[1:] + [None]):
            stop = min([a.get("until") or 1e9, b["t0"] if b else t, *(q for q in hush if q > a["t0"])]); end[a["no"] or str(a["n"])] = round(stop - a["t0"] - .05, 2)
            if a["t1"] > stop + .02: notes.append(f"line \"{a['text'][:40]}\" runs {a['t1'] - stop:.1f} s past " + ("the time set for its end" if stop == a.get("until") else "a silent moment" if stop in hush else "the start of the next line" if b else "the end of the film") + (" (measured recording)" if a.get("wav") else " (estimate, the recording decides)"))
        return dict(order=out, length=round(t, 3), lines=talk, room=end)
    V = {"": timed(body)}; shots = list(body); nc = sum("card" in s for s in body[:1])
    for o in S["openings"]:
        alt = scene(1, o["scene"], f"{o['id']}_"); n = o["replaces"]; V[str(o["id"])] = timed(body[:nc] + alt + body[nc + n:]); shots += alt; a, b = sum(s["frames"] for s in alt) / fps, sum(s["frames"] for s in body[nc:nc + n]) / fps
        if abs(a - b) > .05: notes.append(f"opening {o['id']} lasts {a:.1f} s, the first version {b:.1f} s")
    ids = [s["id"] for s in shots]; dup = {i for i in ids if ids.count(i) > 1}
    if dup: raise Problems([f'two shots are both called "{d}"' for d in dup])
    return dict(shots=shots, videos=V, length=V[""]["length"], fps=fps, size=size, title=S.get("title", ""), notes=notes)


# ------------------------------------------------------------------ the story rules (STORY_RULES.md): prints and warns, never changes anything
def rules(S, P, video=""):
    """-> [(ok | look | WARN, text)]"""
    by = {s["id"]: s for s in P["shots"]}; O = [(by[i], t) for i, t in P["videos"][video]["order"]]; R = []; add = lambda k, t: R.append((k, t)); fps = P["fps"]; T = P["videos"][video]["length"]; pics = [(s, t) for s, t in O if "card" not in s]
    op = [(s, t) for s, t in O if t < 3 - 1e-6]; ppl = list(dict.fromkeys(x for s, _ in op for x in s.get("subjects", []) if any(c["id"] == x for c in s.get("cast", [])))); act = [a for s, t in op for a in s.get("acts", []) if t + a["t0"] < 3]; thing = list(dict.fromkeys([a.get("what") or a.get("prop") for a in act if a.get("what") or a.get("prop")] + [x for s, _ in op for x in s.get("subjects", []) if x not in ppl]))
    miss = [n for n, v in (("a person", ppl), ("an object", thing), ("a change (an action)", act)) if not v]; seen = f"people: {', '.join(ppl) or '-'} | objects: {', '.join(thing) or '-'} | changes: {', '.join(a['do'] for a in act) or '-'}"
    add("WARN" if miss else "look", f"1. First 3 seconds, muted, phone size: " + (f"nothing written shows {' or '.join(miss)}. " if miss else "can a stranger name one person, one object, one change? ") + seen)
    add("WARN" if any("card" in s for s, _ in op) else "ok", "   The film opens on a text card" if any("card" in s for s, _ in op) else "   It opens on a picture, not on a card")
    add("look" if S.get("question") else "WARN", f"2. Opening question: {S.get('question') or 'not written down (add question: ...)'}" + (f" | wants: {'; '.join(f'{k}: {v}' for k, v in S['wants'].items())}" if isinstance(S.get("wants"), dict) else ""))
    empty = [s["id"] for s, _ in pics if not (s["lines"] or s["acts"] or s["sfx"] or s.get("adds"))]; add("WARN" if empty else "ok", "3. Every beat adds a clue, a cost, a change between people or an action" + (f": nothing happens in {', '.join(empty)}" if empty else "")); rep = [b["id"] for (a, _), (b, _) in zip(pics, pics[1:]) if a["kind"] == b["kind"] and a["subjects"] == b["subjects"] and a["side"] == b["side"] and a["room"] == b["room"]]
    if rep: add("WARN", f"   Same framing twice in a row (looks like a jump): {', '.join(rep)}")
    up, pay = {}, {}
    for s, t in O:
        for x in s["setup"]: up.setdefault(x, (s["id"], t))
        for x in s["payoff"]: pay[x] = (s["id"], t)
    pairs = [x for x in pay if x in up and up[x][1] < pay[x][1]]; add("ok" if any(pay[x][1] > .6 * T for x in pairs) else "WARN", "4. The ending turns something shown early" + ("" if pay else ": no shot is marked as setup and payoff"))
    for x in pay: add("ok" if x in pairs else "WARN", f"   {x}: " + (f"set up in {up[x][0]} at {up[x][1]:.1f} s -> pays off in {pay[x][0]} at {pay[x][1]:.1f} s" if x in pairs else f"pays off in {pay[x][0]} but is never set up before that"))
    [add("WARN", f"   {x}: set up in {up[x][0]}, never paid off") for x in up if x not in pay]
    end = [(s, t) for s, t in O if t + s["frames"] / fps > .7 * T]; w = max((len(l["text"].split()) for s, _ in end for l in s["lines"]), default=0); ea = [a["do"] for s, _ in end for a in s.get("acts", [])]; add("WARN" if w > 14 or not ea else "ok", f"5. The change is an action, not a speech: longest line near the end {w} words, actions near the end: {', '.join(ea) or 'none'}")
    rd = [(s, x) for s, _ in O for x in s["read"]]
    for s, x in rd: need = max(1.0, len(re.findall(r"\w+", x)) / 3.2 + .5); d = s["frames"] / fps; add("ok" if d >= need else "WARN", f'6. To be read: "{x}" is on screen {d:.1f} s in {s["id"]}, a viewer needs about {need:.1f} s')
    if not rd: add("look", "6. No shot says which writing the plot depends on (read: [...])")
    qt = [(s["id"], b - a) for s, _ in O for a, b in s["quiet"]]; add("ok" if qt else "look", "7. Quiet moments: " + (", ".join(f"{i} {d:.1f} s" for i, d in qt) + " (music is silent there)" if qt else "none marked"))
    words = " ".join([str(S.get("title", ""))] + [str(s.get("card", "")) for s, _ in O] + [l["text"] for s, t in O[:2] for l in s["lines"]]).lower(); g = [x for x in ("you won't believe", "wait for it", "gone wrong", "shocking", "watch till the end", "watch until the end", "what happens next", "will blow your mind", "nobody expected") if x in words]; add("WARN" if g else "ok", "8. No generic shock line in title or opening" + (f": found {g}" if g else ""))
    add("ok" if P["size"][1] > P["size"][0] else "look", f"Format: {P['size'][0]}x{P['size'][1]}, {T:.1f} s" + ("" if P["size"][1] > P["size"][0] else " (Reels want upright 1080x1920)") + (f", script says {S['length']:g} s" if S.get("length") else "")); 
    if S.get("length") and abs(S["length"] - T) > .1: add("WARN", f"   {abs(S['length'] - T):.2f} s {'longer' if T > S['length'] else 'shorter'} than the script")
    return R

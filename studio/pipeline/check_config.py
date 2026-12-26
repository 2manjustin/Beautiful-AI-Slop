"""check_config.py SERIES/EP          checks the settings file and names every problem in plain words. Needs no voices, pictures or graphics card
   check_config.py PATH/config.json   the same for a file anywhere
   add --final                        also what only stops a final: rejected or held-back shots and lines
FAULT = stops preview and final (render_episode.py runs this check first). NOTE = look at it once. Ends with code 1 when there are faults."""
import difflib, os, re, sys
sys.dont_write_bytecode = True; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)) + "/lib")
import machine, manifest as M

# every field the pipeline or the handoff knows. HANDOFF.md explains them
FIELDS = {
    "file": "episode title fps size max_seconds target_seconds loudness open_loop props shots vo_lines sfx music music_mute_windows hud_states graphics captions open_points approval status end_fade end_card headline cover",
    "shot": "id beat frames visual prompt beats pictures hold cuts_inside speaker expressions lines camera props approval scores notes",
    "voice line": "id character text at say delivery take voice_settings import_from yell yell_from scream talk loud duck file_gain gain echo caption speech_seconds slot on_camera level_note bleep_words approval avoid_takes notes",
    "sound": "sound at gain bus opts until fill gap_after notes",
    "music cue": "style from until gain opts fade_in climb_under_voice notes",
    "silence": "before seconds why notes",
    "HUD panel": "title lines color from to pop xy pos size tilt bar percent count flash alpha notes",
    "graphic": "file from to xy w notes",
    "approval": "status by user_words date",
}
BUSES = ("music", "sfx", "amb", "front", "free")
STATUS = ("pending", "approved", "rejected")
TIME = re.compile(r"(.+?)([+-]\d+(?:\.\d+)?|[+-]\.\d+)?")


class Check:
    def __init__(self, ref, final=False):
        self.project, self.series, self.name, self.path = machine.locate(ref)
        self.final, self.faults, self.notes = final, [], []
        if not os.path.exists(self.path): machine.stop(f"there is no settings file {self.path}")
        try: self.d = M.J(self.path)
        except ValueError as e: self.fault(f"the file is not valid JSON: {e}"); return
        if not isinstance(self.d, dict): self.fault("the file must be one { ... } block"); return
        self.run()

    def fault(self, t): self.faults.append(t)
    def note(self, t): self.notes.append(t)

    def fields(self, kind, where, x):
        """unknown names are nearly always typing mistakes"""
        known = FIELDS[kind].split()
        for k in x:
            if k.startswith("_") or k in known: continue
            near = difflib.get_close_matches(k, known, 1)
            self.note(f"{where}: unknown field '{k}'" + (f", did you mean '{near[0]}'?" if near else ", it is ignored"))

    def number(self, where, x, key, low=None, whole=False):
        v = x.get(key)
        if isinstance(v, bool) or not isinstance(v, int if whole else (int, float)): self.fault(f"{where}: '{key}' must be a {'whole ' if whole else ''}number, it is {v!r}"); return False
        if low is not None and v < low: self.fault(f"{where}: '{key}' must be at least {low}, it is {v}"); return False
        return True

    def approval(self, where, x):
        a = x.get("approval")
        if a is None: return
        if not isinstance(a, dict): self.fault(f"{where}: 'approval' must be a block with status, by, user_words, date"); return
        self.fields("approval", where + " approval", a); s = a.get("status")
        if s not in STATUS: self.fault(f"{where}: approval status is {s!r}, use {', '.join(STATUS)}")
        if s == "approved" and not a.get("user_words"): self.note(f"{where}: approved, but the user's own words are missing (approval.user_words)")
        if s == "rejected": (self.fault if self.final else self.note)(f"{where}: is marked as rejected" + (" and cannot be in a final" if self.final else ""))

    def todo(self, x, where=""):
        if isinstance(x, dict):
            for k, v in x.items():
                if not k.startswith("_"): self.todo(v, f"{where}.{k}" if where else k)
        elif isinstance(x, list):
            for n, v in enumerate(x, 1): self.todo(v, f"{where}[{v['id'] if isinstance(v, dict) and v.get('id') else n}]")
        elif isinstance(x, str) and "TODO" in x: self.fault(f"still to fill in: {where}")

    def time(self, x, where):
        """checks a time and gives its film second, or None when it hangs on a voice line (known only after the voice is measured)"""
        if isinstance(x, bool) or not isinstance(x, (int, float, str)): self.fault(f"{where}: the time is missing or not readable ({x!r})"); return None
        if isinstance(x, (int, float)): return float(x)
        m = TIME.fullmatch(x.replace(" ", ""))
        if not m: self.fault(f"{where}: cannot read the time '{x}'"); return None
        a, plus = m[1], float(m[2] or 0)
        if re.fullmatch(r"\d+(\.\d+)?", a): return float(a) + plus
        if ":" in a:
            i, w = a.split(":", 1); w = w[:-4] if w.endswith(".end") else w
            if i not in self.lines: self.fault(f"{where}: '{x}' names the voice line '{i}', which does not exist. Lines: {' '.join(self.lines) or 'none'}")
            elif M.plain(w) not in [M.plain(t) for t in M.tokens(self.lines[i].get("text", ""))]: self.fault(f"{where}: '{x}' names the word '{w}', which is not in line {i}: \"{self.lines[i].get('text', '')}\"")
            return None
        i, _, b = a.partition(".")
        if i in self.lines:
            if b not in ("start", "end"): self.fault(f"{where}: '{x}': a voice line has only .start and .end (or line:word)")
            return None
        if i not in self.shots: self.fault(f"{where}: '{x}' names '{i}', which is neither a shot nor a voice line"); return None
        c = self.shots[i]
        if not b: return c["t"] + plus
        if b == "end": return c["t"] + c["l"] + plus
        if b not in c["beats"]: self.fault(f"{where}: shot {i} has no beat '{b}' ('{x}'). Beats: {' '.join(c['beats']) or 'none'}"); return None
        return c["t"] + c["beats"][b] + plus

    def span(self, x, a, b, where):
        p, q = self.time(x.get(a), f"{where} '{a}'"), self.time(x.get(b), f"{where} '{b}'")
        if p is not None and q is not None and q <= p: self.fault(f"{where}: it ends ({q:.2f} s) before it starts ({p:.2f} s)")

    def blocks(self, key, kind, name, required):
        """the entries of a list; required fields named; ids unique"""
        out = self.d.get(key, [])
        if not isinstance(out, list): self.fault(f"'{key}' must be a list [ ... ]"); return []
        good = []
        for n, x in enumerate(out, 1):
            if not isinstance(x, dict): self.fault(f"{kind} number {n} must be a {{ ... }} block"); continue
            where = f"{kind} {x.get(name) or f'number {n}'}"; self.fields(kind, where, x)
            miss = [r for r in required if x.get(r) in (None, "")]
            for r in miss: self.fault(f"{where}: '{r}' is missing")
            good.append((where, x))
        return good

    def run(self):
        d = self.d; self.fields("file", "settings file", d); self.todo(d); self.shots, self.lines = {}, {}
        if not d.get("title"): self.note("the title is missing")
        ok_fps = self.number("settings file", d, "fps", 1, True); self.number("settings file", d, "max_seconds", 1)
        if ok_fps and d["fps"] != 24: self.note(f"fps is {d['fps']}, the approved format is 24")
        if d.get("size") != [1080, 1920]: self.fault(f"size must be [1080, 1920] (upright), it is {d.get('size')}")
        if isinstance(d.get("max_seconds"), (int, float)) and d["max_seconds"] > 45: self.note("max_seconds is over 45, the hard limit of the newest format")
        for k in ("vo_lines", "sfx", "music", "music_mute_windows"):
            if k not in d: self.fault(f"'{k}' is missing. Write \"{k}\": [] when there is none")
        fps = d["fps"] if ok_fps else 24; n = 0
        S = self.blocks("shots", "shot", "id", ("id", "frames")); V = self.blocks("vo_lines", "voice line", "id", ("id", "character", "text", "at"))
        if not S: self.fault("there are no shots")
        for where, c in S:
            i = str(c.get("id")); fr = c["frames"] if self.number(where, c, "frames", 1, True) else 0; b = c.get("beats", {})
            if i in self.shots: self.fault(f"{where}: this id is used twice")
            if not re.fullmatch(r"[A-Za-z0-9_-]+", i) or re.search(r"[+-]\d", i): self.fault(f"{where}: an id may only have letters, digits and _")
            bad = {k: v for k, v in b.items() if isinstance(v, bool) or not isinstance(v, (int, float))} if isinstance(b, dict) else {"beats": b}
            for k, v in bad.items(): self.fault(f"{where}: beat '{k}' must be seconds from the start of the shot, it is {v!r}")
            b = {k: v for k, v in b.items() if k not in bad} if isinstance(b, dict) else {}
            for k, v in b.items():
                if v < 0 or v > fr / fps + 1e-6: self.note(f"{where}: beat '{k}' at {v} s is outside the shot ({fr / fps:.2f} s)")
            self.shots[i] = dict(t=n / fps, l=fr / fps, beats=b); n += fr; self.approval(where, c)
            if c.get("hold"): (self.fault if self.final else self.note)(f"{where}: is on hold: {c['hold']}")
            p = c.get("pictures")
            if not isinstance(p, dict) or not p.get("final"): self.note(f"{where}: pictures.final is not set, so it stays a grey card")
            elif machine.foreign(machine.mapped(p["final"])): self.foreign = True
        self.length = n / fps
        if isinstance(d.get("max_seconds"), (int, float)) and self.length > d["max_seconds"] + 1e-6: self.fault(f"the shots add up to {self.length:.2f} s, at most {d['max_seconds']} s are allowed")
        for where, l in V:
            if l.get("id") in self.lines: self.fault(f"{where}: this id is used twice")
            if l.get("id") in self.shots: self.fault(f"{where}: a shot has the same id")
            self.lines[str(l.get("id"))] = l
        for where, c in S:
            for i in c.get("lines", []):
                if i not in self.lines: self.fault(f"{where}: 'lines' names the voice line '{i}', which does not exist")
        for where, l in V: self.line(where, l)
        self.sounds(d); self.pictures(d); self.captions(d); self.story(d)
        if getattr(self, "foreign", False): self.note("pictures are on a Windows drive that this computer does not have: set path_map in studio/pipeline/machine.local.json, otherwise the shots are grey cards")
        for name, L in (("shots", S), ("voice lines", V)):
            wait = [str(x.get("id")) for _, x in L if isinstance(x.get("approval"), dict) and x["approval"].get("status") == "pending"]
            if self.final and wait: self.note(f"the user has not approved these {name} yet: {' '.join(wait)}")
        if d.get("open_points"): self.note(f"{len(d['open_points'])} open points are written in the file")

    def line(self, where, l):
        self.levels(where, l)
        T = M.tokens(str(l.get("text", ""))); W = M.tokens(str(l.get("say") or l.get("text", ""))); self.time(l.get("at"), f"{where} 'at'"); self.approval(where, l)
        if "say" in l and len(W) != len(T): self.note(f"{where}: 'say' has {len(W)} words and 'text' has {len(T)}. Whisper cannot match them: give the word times in a .json beside the take")
        if re.search(r"[^\x00-\x7f—…’\u3400-\u9fff\u3000-\u303f\uff00-\uffef]", " ".join(W)): self.note(f"{where}: special letters or quotation marks in the spoken words are timed like a foreign exclamation. Use plain letters in 'say'")
        if re.search(r"[\u3400-\u9fff]", str(l.get("text", ""))): self.fault(f"{where}: captions are always English. Put the other language into 'say' and the English into 'text'")
        if "[BLEEP]" in str(l.get("text")):
            if not l.get("say"): self.fault(f"{where}: a bleeped word needs the spoken words in 'say'")
            if not any(isinstance(s, dict) and s.get("sound") == "bleep_1khz" for s in self.d.get("sfx", [])): self.fault(f"{where}: there is a [BLEEP] but no sound 'bleep_1khz' in sfx, so the word would be heard")
        if l.get("caption") not in (None, l.get("text")): self.fault(f"{where}: 'caption' and 'text' differ. 'text' is what is shown, 'say' is what is spoken")
        if l.get("yell_from") and M.plain(l["yell_from"]) not in [M.plain(t) for t in T]: self.fault(f"{where}: yell_from '{l['yell_from']}' is not a word of the line")
        for q in l.get("scream") or []:
            if not (isinstance(q, list) and len(q) == 2 and all(isinstance(v, int) for v in q) and 0 <= q[0] <= q[1] < len(T)): self.fault(f"{where}: scream {q} must be [first word, last word], counted from 0 to {len(T) - 1}")
        if not (l.get("voice_settings") or {}).get("language"): self.note(f"{where}: voice_settings.language is missing, a voice cannot be made without it")
        if l.get("import_from") and any(isinstance(a, dict) and a.get("take") in (l["import_from"], os.path.basename(l["import_from"]), l.get("take")) for a in l.get("avoid_takes", [])): self.fault(f"{where}: the chosen take is in its own avoid_takes list")

    def levels(self, where, x):
        for k in ("gain", "file_gain", "talk", "loud", "duck", "fade_in"):
            if k in x and x[k] is not None: self.number(where, x, k)

    def sounds(self, d):
        import sound_kit
        reg = {k for k in M.J(M.ROOT + "/templates/sfx.json") if k != "_"} | {f[:-4] for f in M.own_sounds(self.project)}
        for where, s in self.blocks("sfx", "sound", "sound", ("sound", "at")):
            self.levels(where, s); a = self.time(s.get("at"), f"{where} 'at'"); name = str(s.get("sound"))
            if name not in reg: near = difflib.get_close_matches(name, reg, 1); self.fault(f"{where}: there is no such sound" + (f", did you mean '{near[0]}'?" if near else f". See templates/sfx.json or put {name}.wav into projects/{self.series}/sounds"))
            if s.get("bus", "sfx") not in BUSES: self.fault(f"{where}: bus '{s['bus']}' is unknown, use {', '.join(BUSES)}")
            if "until" in s: b = self.time(s["until"], f"{where} 'until'"); a is not None and b is not None and b <= a and self.fault(f"{where}: it ends before it starts")
            elif s.get("fill") or s.get("gap_after"): self.fault(f"{where}: 'fill' and 'gap_after' need 'until'")
            if s.get("gap_after"): self.time(s["gap_after"] + ".end", f"{where} 'gap_after'")
        for where, s in self.blocks("music", "music cue", "style", ("style", "from", "until")):
            self.levels(where, s); self.span(s, "from", "until", where)
            if s.get("style") not in sound_kit.STYLES: self.fault(f"{where}: unknown style, use {', '.join(sound_kit.STYLES)}")
        for where, s in self.blocks("music_mute_windows", "silence", "why", ("before",)): self.time(s.get("before"), f"{where} 'before'")

    def pictures(self, d):
        import finish_kit
        for where, p in self.blocks("hud_states", "HUD panel", "title", ("title", "from", "to")):
            self.span(p, "from", "to", where); c = str(p.get("color", "cyan"))
            if c not in finish_kit.COL and not re.fullmatch(r"#[0-9a-fA-F]{6}", c): self.fault(f"{where}: unknown colour '{c}', use {', '.join(finish_kit.COL)} or \"#RRGGBB\"")
        for where, g in self.blocks("graphics", "graphic", "file", ("file", "from", "to", "xy", "w")):
            self.span(g, "from", "to", where); p = machine.mapped(g.get("file") or "")
            if machine.foreign(p): self.foreign = True

    def captions(self, d):
        c = d.get("captions") or {}; st = M.merged("captions", self.project)
        for o in c.get("overrides", []):
            if o.get("line") not in self.lines: self.fault(f"captions.overrides names the voice line '{o.get('line')}', which does not exist")
        for n, o in enumerate(c.get("fixed") or [], 1):      # caption texts the user wrote; they replace the automatic ones of that line
            where = f"caption {o.get('text') or n}"; self.span(o, "from", "to", where)
            if o.get("line") not in self.lines: self.fault(f"{where}: names the voice line '{o.get('line')}', which does not exist")
            if not o.get("text"): self.fault(f"{where}: the text is missing")
        for i, p in (c.get("parts") or {}).items():
            if i not in self.lines: self.fault(f"captions.parts names the voice line '{i}', which does not exist")
            elif sum(p) != len(M.tokens(str(self.lines[i].get("text", "")))): self.fault(f"captions.parts of line {i}: {p} does not add up to its {len(M.tokens(str(self.lines[i].get('text', ''))))} words")
        for i in c["strict"] if isinstance(c.get("strict"), list) else []:
            if i not in self.lines: self.fault(f"captions.strict names the voice line '{i}', which does not exist")
        for who in sorted({str(l.get("character")) for l in self.lines.values()} - set(st["colors"])): self.note(f"no caption colour for '{who}' in projects/{self.series}/captions.json, so white is used")

    def story(self, d):
        o = d.get("open_loop")
        if not o: self.fault("open_loop is missing: question, opens, second_loop, answered. The check before a final needs it")
        else:
            for k in ("opens", "second_loop", "answered"): self.time(o.get(k), f"open_loop '{k}'")
        for p in d.get("props", []):
            for k in ("planted", "returns"): self.time(p.get(k), f"prop {p.get('name')} '{k}'")


def report(ref, final=False, quiet=False):
    """prints the result, gives the number of faults"""
    c = Check(ref, final)
    if not quiet:
        for t in c.faults: print("  FAULT  " + t)
        for t in c.notes: print("  NOTE   " + t)
        print(f"SETTINGS {c.series}/{c.name}: {'FAULTS' if c.faults else 'OK'}, {len(c.faults)} faults, {len(c.notes)} notes" + (f", {len(c.shots)} shots, {c.length:.2f} s, {len(c.lines)} voice lines" if hasattr(c, "length") else ""))
    return len(c.faults)


if __name__ == "__main__":
    a = [x for x in sys.argv[1:] if not x.startswith("--")]
    if len(a) != 1 or set(sys.argv[1:]) - set(a) - {"--final"}: sys.exit(__doc__)
    sys.exit(1 if report(a[0], "--final" in sys.argv) else 0)

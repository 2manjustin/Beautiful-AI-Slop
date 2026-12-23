"""episode.py : reads the settings file of an episode (paths.episode_config) and turns every time into film seconds.

Times: 12.5 | "s3" (start of shot) | "s3.end" | "s3.slam" (a beat) | "2_leo.start" | "2_leo.end" | "4_mom:thing" (a spoken word)
       | "4_mom:thing.end". Each may be followed by +0.1 or -0.2"""
import re
from pathlib import Path

import common
from common import NoVoice, Stop, paths

DASH = "\u2014"


def plain(text):
    return re.sub(r"[^a-z0-9]+", "", text.lower())


def tokens(text):
    """words as the captions count them; a dash inside a sentence splits, a bleeped word (f-[BLEEP]-ing) stays one word"""
    text = re.sub(r"\S*\[BLEEP\][^\s.,?!]*", lambda m: m[0].replace(DASH, "\0"), text)
    return [w.replace("\0", DASH) for w in re.sub(DASH + r"(?=\w)", DASH + " ", text).split()]


def spoken(text):
    """the text with difficult words written the way they are said (templates/pronunciations.json)"""
    table = {k: v for k, v in common.template("pronunciations.json").items() if k != "_"}
    for k in sorted(table, key=len, reverse=True):
        text = re.sub(r"(?<!\w)" + re.escape(k) + r"(?!\w)", table[k], text)
    return text


def voice_key(line):
    code = common.sha(line["character"], spoken(line.get("say", line["text"])), line.get("voice_settings", {}), line.get("take", 1))
    return f"{line['character']}_{line['id']}_{code[:12]}"


class Episode:
    def __init__(self, n, config=None):
        self.name = paths.episode_name(n)
        self.folder = paths.episode_dir(n)
        self.path = Path(config) if config else paths.episode_config(n)
        if not self.path.exists():
            raise Stop(f"the settings file {self.path} is missing")
        self.d = d = common.load(self.path)
        self.fps, self.size = d["fps"], tuple(d["size"])
        self.shots, self.shot, first = d["shots"], {}, 0
        for c in self.shots:
            c.update(first=first, start=first / self.fps, length=c["frames"] / self.fps)
            self.shot[c["id"]] = c
            first += c["frames"]
        self.frames, self.length = first, first / self.fps
        self.lines = {l["id"]: l for l in d.get("vo_lines", [])}
        if len(self.lines) != len(d.get("vo_lines", [])):
            raise Stop("two spoken lines have the same id")
        self.missing = []
        for line in self.lines.values():
            line["key"] = voice_key(line)
            line["wav"] = str(common.assets("voice_cache") / (line["key"] + ".wav"))
            line["words"], line["timing"] = [], None
        todo = list(self.lines.values())
        while todo:      # a line may start at the end of another line, in any order in the file
            later = [l for l in todo if not self._voice(l)]
            if len(later) == len(todo):
                raise Stop("these lines wait for each other or for a missing voice: " + " ".join(l["id"] for l in later))
            todo = later

    def _voice(self, line):
        """fills in the word times; False when its start depends on a line that is not read yet"""
        info = Path(line["wav"]).with_suffix(".json")
        if not (info.exists() and Path(line["wav"]).exists()):
            self.missing.append(line["id"])
            return True
        try:
            at = self.t(line["at"])
        except NoVoice as e:
            if str(e).split("'")[1] in self.missing:
                self.missing.append(line["id"])
                return True
            return False
        v = common.load(info)
        line["t"] = at - v["lead"]
        line["words"] = [[w, line["t"] + a, line["t"] + b] for w, a, b in v["words"]]
        line["start"], line["end"], line["timing"] = at, line["t"] + v["end"], v
        return True

    def t(self, x):
        """a time from the settings file -> film seconds"""
        if isinstance(x, (int, float)):
            return float(x)
        m = re.fullmatch(r"(.+?)([+-]\d+(?:\.\d+)?|[+-]\.\d+)?", x.replace(" ", ""))
        a, plus = m[1], float(m[2] or 0)
        if re.fullmatch(r"\d+(\.\d+)?", a):
            return float(a) + plus
        if ":" in a:
            name, word = a.split(":", 1)
            end = word.endswith(".end")
            word = word[:-4] if end else word
            if name not in self.lines:
                raise Stop(f"no line '{name}' ({x})")
            if not self.lines[name]["words"]:
                raise NoVoice(f"line '{name}' has no voice yet ({x})")
            hit = [w for w in self.lines[name]["words"] if plain(w[0]) == plain(word)]
            if not hit:
                raise Stop(f"line {name} has no measured word '{word}' ({x})")
            return hit[0][2 if end else 1] + plus
        name, _, part = a.partition(".")
        if name in self.lines:
            if part not in ("start", "end"):
                raise Stop(f"after a line write .start or .end ({x})")
            if part not in self.lines[name]:
                raise NoVoice(f"line '{name}' has no voice yet ({x})")
            return self.lines[name][part] + plus
        if name not in self.shot:
            raise Stop(f"no shot or line '{name}' ({x})")
        c = self.shot[name]
        if part == "end":
            return c["start"] + c["length"] + plus
        if part and part not in c.get("beats", {}):
            raise Stop(f"shot {name} has no beat '{part}' ({x})")
        return c["start"] + (c["beats"][part] if part else 0) + plus

    def hud(self):
        look = common.template("captions.json")["hud"]
        out = []
        for p in self.d.get("hud_states", []):
            own = {k: v for k, v in p.items() if k not in ("from", "to")}
            out.append(dict(look, **own, t0=self.t(p["from"]), t1=self.t(p["to"])))
        return out

    def graphics(self):
        """own pictures on top: {"file", "from", "to", "xy": [centre x, y], "w": width 0-1}"""
        return [dict(g, t0=self.t(g["from"]), t1=self.t(g["to"])) for g in self.d.get("graphics", [])]

    def pictures(self, c):
        """folder with the finished pictures 0001.png .. of a shot"""
        own = (c.get("pictures") or {}).get("final")
        return self._folder(own) if own else paths.finals(self.name, c["id"]) / "graded"

    def tests(self, c):
        return [self._folder(p) for p in (c.get("pictures") or {}).get("tests", [])]

    def _folder(self, text):
        p = Path(text.replace("EPISODE_FOLDER", self.folder.as_posix()))
        return p if p.is_absolute() else self.folder / p

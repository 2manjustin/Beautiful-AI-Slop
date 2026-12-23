"""handoff.py SERIES/EP     one shot list for every helper, made from the settings file -> build/SERIES/EP/handoff.json, and a short table on the screen.
Works at every stage: before the voices exist their times are null, afterwards every spoken word has its time inside the shot. Never edit handoff.json: change the settings file and run this again."""
import os, sys
sys.dont_write_bytecode = True; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)) + "/lib")
import machine, manifest as M

SHOT = ("beat", "visual", "speaker", "expressions", "camera", "props", "beats", "hold", "approval", "scores", "notes")
LINE = ("character", "text", "say", "delivery", "take", "slot", "on_camera", "level_note", "bleep_words", "approval", "avoid_takes", "notes")


def build(E):
    import finish_kit as K
    r = lambda v: None if v is None else round(v, 3)
    def when(f):      # a time that hangs on a missing voice is not known yet
        try: return f()
        except SystemExit: return None
    W, H = E.d["size"]; panels = []
    for p in E.d.get("hud_states", []):
        q = dict(M.merged("captions", E.project)["hud"], **{k: v for k, v in p.items() if k not in ("from", "to")}); t0, t1 = when(lambda: E.t(p["from"])), when(lambda: E.t(p["to"]))
        L, g = K.panel_at(dict(q, t0=0, t1=9), .3, W, H); x, y = K._spot(q, L, g, W, H); panels.append(dict(title=p["title"], t0=t0, t1=t1, box=[r((x + g) / W), r((y + g) / H), r((x + L.width - g) / W), r((y + L.height - g) / H)]))
    lines, known = {}, E.takes()
    for l in E.d["vo_lines"]:
        d = {k: l[k] for k in LINE if k in l}; d.update(id=l["id"], spoken=M.spoken(l.get("say", l["text"]), E.pron), language=(l.get("voice_settings") or {}).get("language"), voice_ready=bool(l["words"]), file=l["wav"] if l["words"] else None, start=r(l.get("start", when(lambda: E.t(l["at"])))), end=r(l.get("end")))
        k = known.get(l["id"], {}); d["take_file"] = E.source(l)
        if "approval" not in d and k.get("status"): d["approval"] = dict(status=k["status"], user_words=k.get("user_words"), source="voices/takes approved.json")
        d["speech_seconds"] = r(l["end"] - l["start"]) if l["words"] else l.get("speech_seconds", k.get("speech_seconds")); d["words"] = [[w, r(a), r(b)] for w, a, b in l["words"]]; lines[l["id"]] = d
    shots = []
    for c in E.shots:
        a, b = c["start"], c["start"] + c["length"]; said = []
        for i, l in lines.items():
            if l["words"] and l["end"] > a and l["start"] < b: said.append(dict(line=i, character=l["character"], on_camera=l.get("on_camera"), words=[[w, r(p - a), r(q - a)] for w, p, q in l["words"] if q > a and p < b]))
            elif not l["words"] and (i in c.get("lines", []) or (l["start"] is not None and a <= l["start"] < b)): said.append(dict(line=i, character=l["character"], on_camera=l.get("on_camera"), words=None))
        shots.append(dict(id=c["id"], first_frame=c["first"], frames=c["frames"], start=r(a), seconds=r(c["length"]), pictures=c["pictures"].get("final"), spoken=said,
                          hud=[dict(title=p["title"], t0=r(max(0, p["t0"] - a)), t1=r(min(b, p["t1"]) - a), box=p["box"]) for p in panels if None not in (p["t0"], p["t1"]) and p["t1"] > a and p["t0"] < b], **{k: c[k] for k in SHOT if k in c}))
    zones = {k: v for k, v in M.merged("safe_zones", E.project).items() if k != "_"}
    return dict(_="Made by handoff.py from the settings file. Do not edit. Times in 'spoken' and 'hud' are seconds from the start of the shot; boxes are parts of the picture [x0, y0, x1, y1].", episode=f"{E.series}/{E.name}", settings=E.path, fps=E.fps, frames=E.frames, seconds=r(E.length), size=[W, H], keep_clear=zones, lines=list(lines.values()), shots=shots)


def main(ref):
    E = M.Episode(ref); d = build(E); p = E.build + "/handoff.json"; M.dump(p, d)
    for c in d["shots"]: print(f"  {c['id']:5} {c['start']:6.2f} s {c['frames']:4} frames  " + (", ".join(f"{s['line']}{'' if s['words'] is not None else ' (no voice yet)'}" for s in c["spoken"]) or "-") + "  | " + (str(c.get("visual") or "")[:70]))
    for l in d["lines"]: print(f"  {l['id']:8} {l['character']:10} {'voice ready' if l['voice_ready'] else 'take found ' if l['take_file'] else 'NO VOICE   '} {(l.get('approval') or {}).get('status', 'no approval noted'):18} {l['text'][:70]}")
    print(p); return d


if __name__ == "__main__":
    if len(sys.argv) != 2: sys.exit(__doc__)
    main(sys.argv[1])

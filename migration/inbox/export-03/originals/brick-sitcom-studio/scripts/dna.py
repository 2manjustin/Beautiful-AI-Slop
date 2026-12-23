"""dna.py: Character DNA, the single source of truth for every character.

One file per character in characters/<ID>.json (see references/character-creation.md for the fields).
Used by cast.py (Blender look + Kokoro voice), dual.py (Higgsfield identity locks and reference images)
and character_forge.py (the staged character-creation workflow).

No bpy import here, so it works in plain Python on any machine.
"""
import json
from pathlib import Path

SKILL = Path(__file__).resolve().parent.parent
CHARS = SKILL / "characters"
ASSETS = SKILL / "assets"

# Approved reference images, in the order video models should see them (most identity-critical first).
# characters/<ID>/refs/<stage>.png|jpg|webp
REF_STAGES = ["turnaround", "expressions", "hero", "details", "actions"]
REF_EXT = (".png", ".jpg", ".jpeg", ".webp")


def ids():
    """Character ids in cast order (the order the files list in characters/_order.json, then the rest)."""
    found = sorted(p.stem for p in CHARS.glob("*.json") if not p.stem.startswith("_"))
    order_f = CHARS / "_order.json"
    order = json.loads(order_f.read_text()) if order_f.exists() else []
    return [i for i in order if i in found] + [i for i in found if i not in order]


def load(cid):
    f = CHARS / f"{cid}.json"
    if not f.exists():
        raise SystemExit(f"no character DNA {f}")
    d = json.loads(f.read_text(encoding="utf-8"))
    d.setdefault("id", cid)
    return d


def all_dna():
    return {cid: load(cid) for cid in ids()}


def ref_dir(cid):
    return CHARS / cid / "refs"


def ref_file(cid, stage):
    for ext in REF_EXT:
        p = ref_dir(cid) / f"{stage}{ext}"
        if p.exists():
            return p
    return None


def refs(cid, stages=REF_STAGES):
    """Approved reference images that exist for this character, most important first."""
    return [p for p in (ref_file(cid, s) for s in stages) if p]


def voice_ref(cid):
    for ext in (".wav", ".mp3", ".m4a"):
        p = ref_dir(cid) / f"voice{ext}"
        if p.exists():
            return p
    return None


def lineup_sheet(d):
    sh = d.get("sheet") or {}
    p = ASSETS / sh["file"] if sh.get("file") else None
    return p if p and p.exists() else None


def _clean(s):
    return (s or "").strip().rstrip(".")


def lock(d, short=False):
    """Identity lock: the exact words every prompt uses for this character.
    short=True gives a one-line version for crowded multi-character prompts."""
    h, hair = d.get("head", {}), d.get("hair", {})
    wear = [f"{o['item']} in {o['color']}" + (f" ({_clean(o.get('material'))}; {_clean(o.get('detail'))})"
                                               if o.get("detail") and not short else "")
            for o in d.get("outfit", [])]
    acc = [a for a in d.get("accessories", []) if a]
    if short:
        bits = [_clean(d.get("silhouette")), "wearing " + ", ".join(wear)]
        if acc:
            bits.append("with " + ", ".join(acc))
        return f"{d['display']}: " + "; ".join(b for b in bits if b) + "."
    parts = [f"{d['display']} ({d.get('age', '')}): {_clean(d.get('silhouette'))}."]
    b = d.get("build", {})
    if b:
        parts.append("Build: " + "; ".join(_clean(b[k]) for k in ("height", "body", "head") if b.get(k)) + ".")
    if hair.get("style") and hair.get("style") != "none":
        parts.append(f"Hair ({hair.get('color', '')}): {_clean(hair['style'])}" + (f"; {_clean(hair['detail'])}" if hair.get("detail") else "") + ".")
    face = [f"{h['skin']} skin" if h.get("skin") else "", _clean(h.get("eyes")), _clean(h.get("brows")),
            _clean(h.get("mouth")), _clean(h.get("nose")) if h.get("nose", "").lower() not in ("", "none") else "",
            _clean(h.get("extras"))]
    parts.append("Face (printed on the plastic head): " + "; ".join(f for f in face if f) + ".")
    parts.append("Wears: " + "; ".join(wear) + ".")
    if d.get("hands"):
        parts.append(f"Hands: {_clean(d['hands'])}.")
    if acc:
        parts.append("Always has: " + ", ".join(acc) + ".")
    return " ".join(parts)


def guards(d):
    """Drift guards: things that must never change (sent as a 'never' list)."""
    return [_clean(x) for x in d.get("never", []) if x]


def blender_look(d):
    return dict(d.get("blender", {}))

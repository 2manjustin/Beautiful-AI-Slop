"""Series cast for "Main Quest" (the family-restaurant show).

Characters live in characters/<ID>.json (Character DNA). Edit or add them there, not here:
  python scripts/character_forge.py new ID "NAME" "one-line brief"

look    = figure_hq.Figure spec (the DNA's "blender" block: colours, clothing options, hair style, accessories)
voice   = Kokoro voice id, speed, sox pitch shift in cents, optional robot filter (the DNA's "voice" block)
display = on-screen name
"""
import dna

CAST = {}
for _cid, _d in dna.all_dna().items():
    _v = {k: _d.get("voice", {})[k] for k in ("kokoro", "speed", "cents", "robot") if k in _d.get("voice", {})}
    CAST[_cid] = {"look": dna.blender_look(_d), "voice": _v, "display": _d["display"]}


def look(name):
    return dict(CAST[name]["look"])

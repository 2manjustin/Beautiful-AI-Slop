"""kit.py : loads the figure, set, prop and movement kits of blender-kit, wherever the repository lies.

    import kit;  K = kit.load(OUT)      K.A poses, K.M movement, K.SK rooms, K.PL Episode 4 places, K.P props, K.C4 people and faces ...

Folders come from ../paths.py. New pictures (faces, book covers) go to OUT/tex and new hand shapes to the work folder,
so nothing is written into blender-kit. Needs Python with bpy 5.x, numpy, Pillow and the Windows fonts."""
import os
import sys
from pathlib import Path
from types import SimpleNamespace

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import paths  # noqa: E402

PEOPLE = {"leo": "TEEN", "mei": "GIRL", "mom": "MOM", "nainai": "GRANDMA", "grandma": "GRANDMA", "grandpa": "GRANDPA"}


def load(out):
    sys.dont_write_bytecode = True
    base = paths.kit("E4")
    if not base.is_dir():
        sys.exit(f"STOP: no figure kit in {base}. Check \"kit\" in pipeline/paths.json")
    tex = Path(out).resolve() / "tex"
    tex.mkdir(parents=True, exist_ok=True)
    folders = [base / "shots/kit", base / "shots/kit/skill/scripts", base / "cast", base / "places"]
    sys.path[:0] = [str(p) for p in folders]
    sys.path.append(str(paths.kit("scripts/shot_examples/episode4_shared")))
    import kit_env
    import act_kit
    import set_kit
    import props_kit
    import figure_e
    import move_kit
    import places_ep4
    import cast_ep4
    import rest_hand
    props_kit.OUT = places_ep4.TX = cast_ep4.TEX = tex.as_posix()
    move_kit.CACHE = str(paths.temp("hand_shapes"))
    cast_ep4.hook()
    return SimpleNamespace(env=kit_env, A=act_kit, SK=set_kit, P=props_kit, FE=figure_e, M=move_kit, PL=places_ep4, C4=cast_ep4, RH=rest_hand,
                           tex=tex, bpy=kit_env.bpy)


def person(K, who):
    """leo, mei, mom, nainai, grandpa, or any name of the Episode 4 cast (dad4, mum4, angry1 ...) and of the cast presets"""
    if who.lower() in PEOPLE:
        cid = PEOPLE[who.lower()]
        return K.FE.Figure(cid, cid=cid)
    if who not in K.C4.CK.PRESETS:
        sys.exit(f"STOP: nobody is called {who!r}. Known: {sorted([*PEOPLE, *K.C4.CK.PRESETS])}")
    return K.C4.make(who)

"""kit.py : loads the figure, set, prop and movement kits of blender-kit, wherever the repository lies.

    import kit;  K = kit.load(OUT)      K.A poses, K.M movement, K.SK rooms, K.PL Episode 4 places, K.P props, K.C4 people and faces ...
    S = kit.room(K, "kitchen", "evening", focus, True)      builds a place; ROOMS lists them all

Folders come from ../paths.py. New pictures (faces, book covers) go to OUT/tex and new hand shapes to the work folder,
so nothing is written into blender-kit. Needs Python with bpy 5.x, numpy, Pillow and the Windows fonts."""
import importlib.util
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
    import places_kit
    import cast_ep4
    import rest_hand
    props_kit.OUT = places_ep4.TX = cast_ep4.TEX = tex.as_posix()
    move_kit.CACHE = str(paths.temp("hand_shapes"))
    cast_ep4.hook()
    # room2.py is loaded by its file: the old helper files beside it (props.py ...) must not come before the kit's own
    spec = importlib.util.spec_from_file_location("room2", paths.kit("scripts/shot_examples/episode2_modules/room2.py"))
    room2 = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(room2)
    return SimpleNamespace(env=kit_env, A=act_kit, SK=set_kit, P=props_kit, FE=figure_e, M=move_kit, PL=places_ep4, C4=cast_ep4, RH=rest_hand,
                           PK=places_kit, R2=room2,
                           tex=tex, bpy=kit_env.bpy)


def person(K, who):
    """leo, mei, mom, nainai, grandpa, or any name of the Episode 4 cast (dad4, mum4, angry1 ...) and of the cast presets"""
    if who.lower() in PEOPLE:
        cid = PEOPLE[who.lower()]
        return K.FE.Figure(cid, cid=cid)
    if who not in K.C4.CK.PRESETS:
        sys.exit(f"STOP: nobody is called {who!r}. Known: {sorted([*PEOPLE, *K.C4.CK.PRESETS])}")
    return K.C4.make(who)


# ------------------------------------------------------------------ places
# what the text file may ask for. mood: the first one is normal. table: name in S["tables"]; near: places at that table;
# recipe: normal light; surface: height for props when there is no table
ROOMS = {
    "restaurant": dict(moods=("evening", "day", "rush", "closed", "night"), table="hero", near=("booth4", "hero"), recipe="booth_four"),
    "booth_two": dict(moods=("evening", "day", "rush", "night"), table="e2", near=("ep4_parent",), recipe="booth_two"),
    "street": dict(moods=("evening",), table=None, near=(), recipe="street", surface=0.0),
    "kitchen": dict(moods=("evening", "day", "night"), table=None, near=(), recipe="room_rig", surface=2.16),
    "laundry": dict(moods=("evening", "day", "night"), table="folding", near=(), recipe="room_rig"),
}


def room(K, name, mood, focus, night_outside):
    """builds a place of ROOMS -> the room dictionary of set_kit (marks, tables, walls, hide ...)"""
    if name == "kitchen":
        S = K.PK.blank(mood)
        K.R2.sink(S)
        for o in K.bpy.data.objects:
            if o.name.startswith("k2_light"):
                o.data.energy = 60                       # Episode 3 (ep3.py) turned this lamp down from 210
        S["hide"] += [o for o in K.bpy.data.objects if o.name.startswith("k2_side")]
        K.SK.seal(S)
        return S
    if name == "laundry":
        return K.PK.laundry_room(mood=mood)
    if name == "street" or night_outside:
        K.PL.night_windows()
    S = K.SK.restaurant(mood=mood, focus=focus)
    if name == "booth_two":
        K.PL.booth_two(S)
    if name == "street":
        K.PL.front_door(S)
        K.PL.outside(S)
    return S


def light(K, name, S, eye, head, recipe, strength):
    """the light on the people. recipe "room_rig" = the plain light of the room's mood, "street" = places_ep4.night_light"""
    if recipe == "street":
        return K.PL.night_light(S, eye, head, key=400 * strength, fill=250 * strength, rim=420 * strength)
    if recipe == "room_rig":
        key, fill, rim, _ = K.SK.MOOD[S["mood"]]["rig"]
        return K.SK.light(S, eye, head, key=key * strength, fill=fill * strength, rim=rim * strength)
    return K.SK.light(S, eye, head, **{k: v * strength for k, v in K.PL.rig(S, recipe).items()})


def clear_view(K, name, S, eyes, faces):
    """hides from the camera what stands between it and the faces -> names"""
    if name == "street":                                 # as in places/stage.py: only the inner paint of the front wall gives way
        for o in S["walls"]["s"].g.children:
            if o.name.startswith("wall_s_paint"):
                o.visible_camera = False
        return []
    return (K.PK if name == "laundry" else K.SK).clear_view(S, eyes, faces, near=1.4)

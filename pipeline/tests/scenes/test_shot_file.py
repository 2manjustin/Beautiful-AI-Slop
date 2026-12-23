"""Mistakes in a shot file are found before Blender starts, with a sentence that names the place. Needs no bpy; a few seconds.
    python -X utf8 test_shot_file.py"""
import copy
import json
import sys
import tempfile
import unittest
from pathlib import Path

SCENES = Path(__file__).resolve().parents[2] / "scenes"
sys.path[:0] = [str(SCENES), str(SCENES.parent)]
import build_scene as B  # noqa: E402
import moves as MV  # noqa: E402
import paths  # noqa: E402

GOOD = json.loads((SCENES / "examples/leo_and_mom.json").read_text(encoding="utf-8"))


def read(shot):
    with tempfile.TemporaryDirectory(dir=paths.temp("tests")) as d:
        f = Path(d) / "shot.json"
        f.write_text(shot if isinstance(shot, str) else json.dumps(shot), encoding="utf-8")
        return B.read(f)


class ShotFile(unittest.TestCase):
    def wrong(self, words, change):
        shot = copy.deepcopy(GOOD)
        change(shot)
        with self.assertRaises(MV.Mistake) as e:
            read(shot)
        for w in words:
            self.assertIn(w, str(e.exception))

    def test_examples_are_right(self):
        for f in (SCENES / "examples").glob("*.json"):
            B.read(f)

    def test_not_json(self):
        with self.assertRaises(MV.Mistake) as e:
            read('{"shot": "x",\n "seconds": }')
        self.assertIn("line 2", str(e.exception))

    def test_misspelled_word(self):
        self.wrong(["secnds"], lambda s: s.update(secnds=3))
        self.wrong(["degrees_"], lambda s: s["moves"].append(dict(who="mom", move="lean_in", at=1, degrees_=3)))

    def test_unknown_move_camera_person(self):
        self.wrong(["moonwalk", "not in the library"], lambda s: s["moves"].append(dict(who="mom", move="moonwalk", at=1)))
        self.wrong(["drone"], lambda s: s["camera"].update(kind="drone"))
        self.wrong(["grandpa", "not in the shot"], lambda s: s["moves"].append(dict(who="grandpa", move="nod", at=1)))
        self.wrong(["teapot"], lambda s: s["moves"].append(dict(who="mom", move="look_at", at=1, to="teapot")))

    def test_unknown_place_or_mood(self):
        self.wrong(["moon", "kitchen", "street"], lambda s: s["place"].update(room="moon"))
        self.wrong(["street", "'day'", "evening"], lambda s: s["place"].update(room="street", mood="day"))

    def test_outside_of_the_safe_limits(self):
        self.wrong(["yaw", "90", "-40 to 40"], lambda s: s["moves"].append(dict(who="mom", move="head_turn", at=1, yaw=90)))
        self.wrong(["lens"], lambda s: s["camera"].update(lens=5))

    def test_times(self):
        self.wrong(["outside of the shot"], lambda s: s["moves"].append(dict(who="mom", move="nod", at=9)))
        self.wrong(["the shot ends at"], lambda s: s["lines"][0].update(at=4.2))
        self.wrong(["do not go forward"], lambda s: s["lines"][0].update(mouth=[[.5, "AH"], [.2, "EE"]]))

    def test_every_normal_value_is_inside_its_limits(self):
        for book in (MV.MOVES, MV.CAMERAS):
            for name, m in book.items():
                given = {k: "x" for k, v in m["values"].items() if v[1] == "needed"}
                MV.values_for(book, name, given, name)

    def test_readme_lists_everything(self):
        text = (SCENES / "README.md").read_text(encoding="utf-8")
        for name in (*MV.MOVES, *MV.CAMERAS):
            self.assertIn(f"**{name}**", text, "run: python moves.py --markdown and paste it into README.md")


if __name__ == "__main__":
    unittest.main()

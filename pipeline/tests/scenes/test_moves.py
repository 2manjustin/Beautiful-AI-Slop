"""The repaired movements, measured on the real figures without saving a file and without rendering. About a minute.
Every test here failed with the movements as they were first written; the old value stands beside each limit.
    python -X utf8 test_moves.py"""
import json
import math
import sys
import unittest
from pathlib import Path
from types import SimpleNamespace

SCENES = Path(__file__).resolve().parents[2] / "scenes"
sys.path[:0] = [str(SCENES), str(SCENES.parent)]
import build_scene as B  # noqa: E402
import moves as MV  # noqa: E402
import paths  # noqa: E402


def shot(name, seconds, people, moves, camera="slow_push"):
    """builds the shot up to the time line, without faces, light and file"""
    folder = paths.temp("tests") / "moves"
    folder.mkdir(parents=True, exist_ok=True)
    file = folder / f"{name}.json"
    file.write_text(json.dumps(dict(shot=name, seconds=seconds, place=dict(room="restaurant"), people=people, moves=moves,
                                    camera=dict(kind=camera, who=people[0]["who"]))), encoding="utf-8")
    J = B.read(file)
    J["_folder"] = str(folder)
    S = B.Shot(J, folder)
    S.stage(False)
    S.act()
    return S


def play(S, name):
    """yields (second, person) with the figure in the pose of every frame, as Shot.film does it"""
    p = S.people[name]
    for i in range(S.frames):
        t = i / S.fps
        p.actor.body(t)
        S.K.M._knees(p.fig)
        S.lift_elbows(p)
        for s in "LR":
            p.actor.sethand(s, t)
            S.one_hand(p, s, t)
        S.K.A.upd()
        yield t, p


LEO = dict(who="leo", at="booth4_leo", pose="arms_on_table", pose_values={"wide": .55})
FREE = dict(at="table3_e", turn=90, shift=[1.5, -1.5], pose="sit")


class NoBlender(unittest.TestCase):
    def test_ease_never_goes_over_one(self):
        """the engine's smooth() can give 1.0000000000000002; (sin(pi * that)) ** 1.5 is a complex number and stopped the build"""
        M = SimpleNamespace(smooth=lambda u: 1.0000000000000002)
        self.assertIsInstance(math.sin(math.pi * M.smooth(1)) ** 1.5, complex)
        MV._exact(M)
        self.assertIsInstance(math.sin(math.pi * M.smooth(1)) ** 1.5, float)


class Moves(unittest.TestCase):
    def test_hands_of_leo(self):
        """table_slam: the hand stays in the white cuff (was .11 through it). point with a long arm: no elbow jump (was .30 in one frame)"""
        import check_scene as C
        import numpy as np
        S = shot("leo_hands", 3.4, [LEO], [
            dict(who="leo", move="table_slam", at=.8, side="R", lean=7),
            dict(who="leo", move="point", at=2.0, to="camera", side="R", stretch=.95, seconds=.3, hold=.3)])
        cuff, last, elbow = 0, None, []
        for t, p in play(S, "leo"):
            f = p.fig
            if t < 1.9:
                hand = next(o for o in f.hands["R"].values() if not o.hide_render)
                points = C.move(np.array([v.co for v in hand.data.vertices]), hand.matrix_world)
                cuff = max(cuff, C.through_cuff(points, f.elbows["R"].matrix_world))
            else:
                place = f.elbows["R"].matrix_world.translation.copy()
                elbow.append((place - last).length if last else 0)
                last = place
        self.assertLess(cuff, .03)
        self.assertLess(max(elbow), .16)

    def test_walk_and_turn(self):
        """the camera goes along (the face was 2 units beside the picture's middle) and the face stays towards us (was 90 degrees away)"""
        S = shot("mom_walks", 3.6, [dict(who="mom", at=[1.5, -4.5], pose="stand")], [
            dict(who="mom", move="step_to", at=.2, to=[-.8, -5.0], face=0, seconds=1.8),
            dict(who="mom", move="turn_body", at=2.4, to=90)])
        for t, p in play(S, "mom"):
            eye, look, _ = S.path(t)
            face = S.face("mom")
            self.assertLess((look - face).xy.length, .6, f"second {t:.2f}")
        head = S.K.M.wm(p.fig.head).to_3x3() @ S.V(0, -1, 0)
        self.assertLess(math.degrees(head.angle(eye - face)), 75)

        walk = MV.MOVES["step_to"]["fn"]
        values = dict(to=[-.8, -7.0], face=0, style="walk")
        with self.assertRaises(MV.Mistake) as e:                # .5 s moved the hands .9 units in one frame
            walk(S, p, 3.4, seconds=.6, **values)
        self.assertIn("possible is", str(e.exception))
        with self.assertRaises(MV.Mistake):
            walk(S, p, 3.4, seconds=19, **values)
        with self.assertRaises(MV.Mistake):
            walk(S, p, 3.4, seconds=None, **dict(values, to=[-.8, -5.0]))
        MV.MOVES["turn_body"]["fn"](S, p, 3.0, to=180, seconds=None)
        self.assertIn("away from the camera", S.notes[-1])

    def test_stand_up(self):
        """the soles stand on the floor before, during and after (were .3 over it, then .2 and at the end .16 under it)"""
        S = shot("mom_stands_up", 1.6, [dict(who="mom", **FREE)], [dict(who="mom", move="stand_up", at=.3)])
        shoes = [o for o in S.people["mom"].fig.root.children_recursive if "_shoe" in o.name and not o.hide_render]
        ways = []
        for t, p in play(S, "mom"):
            corners = [o.matrix_world @ S.V(*c) for o in shoes for c in o.bound_box]
            self.assertAlmostEqual(min(c.z for c in corners), 0, delta=.03, msg=f"second {t:.2f}")
            ways.append(sum(c.y for c in corners) / len(corners))
        self.assertLess(max(ways) - min(ways), .06, "the feet must not slide")
        self.assertAlmostEqual(p.fig.root.location.z, 0, delta=.02)
        self.assertEqual(len([o for o in S.K.bpy.data.objects if o.name.startswith("stool_mom_seat")]), 1)

    def test_no_standing_up_through_a_table(self):
        with self.assertRaises(MV.Mistake) as e:
            shot("mom_table", 1.6, [dict(who="mom", at="table3_e", pose="sit")], [dict(who="mom", move="stand_up", at=.3)])
        self.assertIn("table3", str(e.exception))


if __name__ == "__main__":
    unittest.main(warnings="ignore")

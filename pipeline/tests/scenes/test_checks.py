"""Every check of check_scene.py must pass a good scene and fail its own deliberately bad one. Real figures (Leo and Mom), a plain
table, 24 frames, no room, no render. About a minute.   python -X utf8 test_checks.py"""
import math
import sys
import unittest
from pathlib import Path

SCENES = Path(__file__).resolve().parents[2] / "scenes"
sys.path[:0] = [str(SCENES), str(SCENES.parent)]
import kit  # noqa: E402
import paths  # noqa: E402

N = 24


class Checks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        K = cls.K = kit.load(paths.temp("tests") / "checks")
        import check_scene
        cls.C = check_scene
        from mathutils import Vector
        cls.V = staticmethod(lambda *a: Vector(a))
        cls.cam, cls.aim = K.env.start((1080, 1920))
        K.bpy.context.scene.frame_start, K.bpy.context.scene.frame_end = 1, N
        cls.table = K.env.FS.block("table_test_top", (4.2, 2.6, .13), (0, 0, 1.775), K.env.FS.pmat("t", "#885533", .5, 0), None, 0)
        cls.post = K.env.FS.block("post", (1.6, .1, 1.6), (0, -30, 3), K.env.FS.pmat("t", "#885533", .5, 0), None, 0)
        cls.leo = kit.person(K, "leo")
        K.A.place(cls.leo, dict(pos=(0, 2.1, 1.3), rot=0, seated=True, seat=1.3), table=cls.table)
        K.A.pose(cls.leo, "arms_on_table", table=cls.table, wide=.55)
        cls.mom = kit.person(K, "mom")
        K.A.place(cls.mom, dict(pos=(3.4, .6), rot=-60))
        K.A.pose(cls.mom, "stand")
        cls.start = {f.name: K.A.snap(f) for f in (cls.leo, cls.mom)}

    def run_scene(self, fault=None):
        """keys the quiet scene; fault(frame) may change anything before the frame is keyed -> names of the checks that failed"""
        K, V = self.K, self.V
        for f in range(1, N + 1):
            for p in (self.leo, self.mom):
                K.A.load(p, self.start[p.name])
            self.leo.head.rotation_euler.z += math.radians(8 * math.sin(f / 6))
            self.cam.location, self.aim.location, self.post.location = V(1.0, -11, 4.2), V(1.2, 1.2, 3.1), V(0, -30, 3)
            if fault:
                K.A.upd()
                fault(f)
            K.A.upd()
            for p in (self.leo, self.mom):
                K.A.key(p, f)
            for o in (self.cam, self.aim, self.post):
                o.keyframe_insert("location", frame=f)
        r = self.C.check(["TEEN", "MOM"], say=lambda *_: None)
        return [c for c, (ok, _) in r["results"].items() if not ok], r

    def only(self, check, fault):
        failed, r = self.run_scene(fault)
        self.assertIn(check, failed, r["results"][check])
        self.assertFalse(r["ok"])
        return r["results"][check][1]

    def test_good_scene_passes(self):
        failed, r = self.run_scene()
        self.assertEqual(failed, [], r["results"])

    def test_elbow_flip(self):
        def fault(f):
            hand = self.leo.props["handR"].matrix_world.translation + self.V(.1, .3, .5)       # a bent arm in the air, hand still
            side = self.V(.8, .1, -.5) if f != 12 else self.V(-.3, .1, 1)
            self.leo.reach("R", hand, self.leo.torso.matrix_world.to_3x3() @ side)
        self.assertIn("elbow R", self.only("elbow_flip", fault))

    def test_jump_of_a_head(self):
        def fault(f):
            if f == 12:
                self.leo.head.rotation_euler.z += math.radians(28)
        self.assertIn("12", self.only("jump", fault))

    def test_jump_of_the_camera(self):
        def fault(f):
            if f >= 12:
                self.cam.location.x += 1.5
        self.assertIn("camera", self.only("jump", fault))

    def test_hand_in_the_table(self):
        def fault(f):
            hand = self.leo.props["handR"].matrix_world.translation - self.V(0, 0, .02 * max(0, f - 6))
            self.leo.reach("R", hand, self.leo.torso.matrix_world.to_3x3() @ self.V(.6, .3, -.3))
        self.assertIn("TEEN", self.only("into_table", fault))

    def test_body_in_the_table(self):
        def fault(f):
            self.leo.torso.rotation_euler.x += math.radians(3.2 * f)
        self.assertIn("head or chest", self.only("into_table", fault))

    def test_people_in_each_other(self):
        def fault(f):
            self.mom.root.location.x -= .11 * f
            self.mom.root.location.y += .05 * f
        self.only("into_person", fault)

    def test_hand_in_the_own_chest(self):
        def fault(f):
            goal = self.mom.torso.matrix_world @ self.V(.15, 0, .8)
            u = min(1, f / 18)
            hand = self.mom.props["handL"].matrix_world.translation.lerp(goal, u)
            self.mom.reach("L", hand, self.mom.torso.matrix_world.to_3x3() @ self.V(-1, .2, -.2))
        self.assertIn("MOM hand L", self.only("into_self", fault))

    def test_face_outside_the_picture(self):
        def fault(f):
            self.cam.location.x -= .2 * f
            self.aim.location.x -= .2 * f
        self.assertIn("MOM", self.only("face_in_frame", fault))

    def test_face_hidden_by_a_thing(self):
        def fault(f):
            self.post.location = self.V(.2, -2.5, 3.4)
        self.assertIn("TEEN", self.only("face_visible", fault))

    def test_face_turned_away(self):
        def fault(f):
            self.mom.root.rotation_euler.z += math.radians(8 * f)
        self.assertIn("MOM", self.only("face_visible", fault))


if __name__ == "__main__":
    unittest.main(warnings="ignore")

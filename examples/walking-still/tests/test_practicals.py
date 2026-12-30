"""Check moving light sources in both camera gates, without rendering a frame."""

from pathlib import Path
import sys
import unittest

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from score import BY_NAME
from film import Exposure
from camera import direct
import beyond, dawn, future, walker


def expose(name, t, ar):
    f = Exposure(BY_NAME[name], t, ar)
    walker.rig(f)
    stage = {"dawn": dawn, "future": future, "beyond": beyond}[BY_NAME[name].unit]
    stage.rig(f)
    direct(f)
    return f


def gate(f, xyz, w=1.0):
    """Normalized position in the frame. Use w=0 for light at infinity."""
    view, _ = f.matrices((0, 0), np.zeros(2))
    p = view @ np.r_[xyz, w]
    return np.array([0.5 + 0.5 * p[0] / p[3], 0.5 - 0.5 * p[1] / p[3]])


class Lighting(unittest.TestCase):
    def test_one_flame_follows_the_wood_across_the_blizzard(self):
        # The emitter, its skin reflections and focus use the actual tip.
        # The fourth component of aux[5] belongs to the shutter sampler.
        transition = BY_NAME["ice"]
        for t in (
            transition.time - transition.handle,
            transition.time,
            transition.time + transition.handle,
        ):
            for ar in (16 / 9, 9 / 16):
                a, b = (expose(name, t, ar) for name in ("fire", "ice"))
                for f in (a, b):
                    tip = f.aux[5, :3]
                    np.testing.assert_allclose(f.torch, tip, atol=1.0e-6)
                    np.testing.assert_allclose(f.light[0][:3], tip, atol=1.0e-6)
                    self.assertEqual(f.aux[5, 3], 0.0)
                    self.assertGreater(gate(f, tip)[0], gate(f, f.head)[0])
                np.testing.assert_allclose(a.aux[5], b.aux[5])
        sizes = []
        for t in np.linspace(39.6, 41.96, 32):
            f = expose("ice", t, 16 / 9)
            np.testing.assert_allclose(f.light[0][:3], f.aux[5, :3], atol=1.0e-6)
            sizes.append(f.aux[1, 2])
        self.assertEqual((sizes[0], sizes[-1]), (1.0, 0.0))
        self.assertTrue(np.all(np.diff(sizes) <= 0.0))

    def test_hot_end_stays_on_the_lance_and_clear_of_the_hand(self):
        from score import step
        from walker_pose import pose, xyz
        from walker_props import char_matrix, lance_scale

        last = 0.0
        for frame in range(40 * 60 + 29, 42 * 60):
            t = frame / 60.0
            actor = pose(t, step(t))
            shaft = actor.shaft
            ember = xyz(char_matrix(actor, t), np.array([0.0, 0.316, 0.0]))
            tip = shaft[:3, :3].T @ (ember - actor.grip)
            width, length = lance_scale(t)
            self.assertGreaterEqual(length, last)
            self.assertGreater(tip[1], 0.287)
            if length > 0.198:
                self.assertGreater(width, 0.938)
            if length > 0.286:
                self.assertLess(np.linalg.norm(tip[[0, 2]]), 0.029)
            f = expose("ice", t, 16 / 9)
            np.testing.assert_allclose(f.aux[5, :3], ember, atol=1.0e-6)
            last = length
        self.assertEqual(lance_scale(42.71), (1.0, 1.0))

    def test_tower_reflection_ends_before_the_footbridge(self):
        for ar in (16 / 9, 9 / 16):
            path = []
            for t in (112.17, 112.46, 112.81, 113.38):
                f = expose("city", t, ar)
                panel, rim, bounce = f.light[3:]
                path.append(panel[0])
                self.assertGreater(panel[1], f.head[1])
                self.assertLess(bounce[1], f.head[1])
                self.assertGreater(panel[6], panel[4])
                self.assertGreater(rim[4], rim[6])
            self.assertTrue(np.all(np.diff(path) < 0.0))
            # On the shared boulevard the street lights and the welding
            # torch must match on both sides, even during the overlap.
            for before, after in (("street", "city"), ("city", "bridge")):
                edge = BY_NAME[after]
                for t in (edge.time - edge.handle, edge.time, edge.time + edge.handle):
                    a, b = (expose(name, t, ar) for name in (before, after))
                    np.testing.assert_allclose(a.light[3:], b.light[3:], atol=2.0e-5)
            for t in (106.71, 114.64):
                f = expose("city", t, ar)
                self.assertFalse(np.any(np.array(f.light[3:])[:, 4:7]))

    def test_look_up_leave_the_cliff_then_meet_the_sun(self):
        for ar in (16 / 9, 9 / 16):
            with self.subTest(aspect=ar):
                # The portrait lights survive the entire dissolve.
                transition = BY_NAME["ascent"]
                for t in (
                    transition.time - transition.handle,
                    transition.time,
                    transition.time + transition.handle,
                ):
                    a, b = (expose(name, t, ar) for name in ("meadow", "ascent"))
                    np.testing.assert_allclose(a.light[3:], b.light[3:])
                # The sun clears his face and stays inside the frame in
                # both compositions until the camera begins its orbit.
                for t in np.linspace(146.26, 148.12, 16):
                    f = expose("ascent", t, ar)
                    x, y = gate(f, f.sun, 0.0)
                    px, py = gate(f, f.head)
                    self.assertTrue(0.25 < px < 0.50 and 0.25 < py < 0.45)
                    self.assertTrue(px + 0.2 < x < 0.93 and py < y < 0.71)


if __name__ == "__main__":
    unittest.main()

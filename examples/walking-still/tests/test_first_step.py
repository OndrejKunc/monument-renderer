"""The reflection, the first stance and the ochre shelter share a metric frame."""

from pathlib import Path
import sys
import unittest

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from score import BY_NAME, step
from film import Exposure
from camera import direct
from springs import recent
from springs_shelter import cliff
from walker import rig
from walker_form import FOOT, TOE, OTHER, vec
from walker_pose import landing, pose
from walker_stride import gait


class FirstLight(unittest.TestCase):
    def test_pool_receives_the_two_bare_feet_and_their_wakes(self):
        # Reflections move with the live feet. Ripples stay at the last
        # four contacts, even after the advancing foot has left the water.
        for w, h in ((1920, 1080), (1080, 1920)):
            for t in (0.0, 0.11, 0.4, 0.86, 1.71, 2.81, 3.95):
                frame = Exposure(BY_NAME["pond"], t, w / h)
                rig(frame)
                direct(frame)
                block = frame.uniform(w, h)[-40:].reshape(10, 4)
                p = pose(t, step(t))
                np.testing.assert_allclose(
                    block[:4, :3], (p.foot, p.left_foot, p.heel, p.left_heel), atol=1e-6
                )
                np.testing.assert_allclose(block[4:8], recent(t), atol=1e-6)

    def test_dip_keeps_the_foot_trajectory(self):
        # The water contacts were authored on a standing stride. Solver
        # changes may bend both knees, never move either ankle or toe.
        for t in np.arange(0.0, 4.91, 0.083):
            s = step(float(t))
            p = pose(float(t), s)
            for sample, k, j in zip(gait(s, False), (1, -1), (0, OTHER)):
                _, foot, toe = landing(p.form, sample, k, vec([0.0, -0.0067, 0.0]), t, 0.0, 0.0, s)
                np.testing.assert_allclose(p.bones[j + FOOT], foot, atol=2e-6)
                np.testing.assert_allclose(p.bones[j + TOE], toe, atol=2e-6)
        heights = [pose(t, step(t)).head[1] for t in (2.71, 3.55, 4.78)]
        self.assertLess(heights[0] + 0.24, heights[2])
        self.assertTrue(heights[0] < heights[1] < heights[2])

    def test_overhang_and_pigment(self):
        stone = cliff().data
        self.assertTrue(np.isfinite(stone).all())
        self.assertGreater(stone[np.abs(stone[:, 2]) < 0.47, 1].min(), 2.04)
        self.assertLess(stone[stone[:, 1] < 1.9, 2].max(), -0.66)
        self.assertTrue((stone[:, 6:8].max(0) > 0.9).all())


if __name__ == "__main__":
    unittest.main()

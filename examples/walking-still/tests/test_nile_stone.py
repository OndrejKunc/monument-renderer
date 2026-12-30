"""An assembled stone course must keep a fine, closed, positive bond."""

from pathlib import Path
import sys
import unittest

import numpy as np

sys.path.append(str(Path(__file__).resolve().parents[1] / "src"))
import score  # noqa: F401
from monument.geometry import Scene
from history_nile import pyramid, pyramidion


class Pyramid(unittest.TestCase):
    def test_pyramidion_has_four_sunward_planes(self):
        crown = pyramidion().data.reshape(4, 3, 9)
        n = crown[:, :, 3:6]
        np.testing.assert_allclose(n[:, 1], n[:, 0], atol=1e-6)
        np.testing.assert_allclose(n[:, 2], n[:, 0], atol=1e-6)
        self.assertTrue((n[:, 0, 1] > 0.1).all())
        self.assertTrue((np.sum(n[:, 0, :] * crown[:, 0, :3], axis=1) > 0.0).all())
        np.testing.assert_allclose(crown[:, 1, :3], np.roll(crown[:, 0, :3], -1, axis=0))

    def test_rows_do_not_overlap(self):
        scene = Scene()
        height, steps = 31.57, 83
        pyramid(scene, 7.896, -54.0, height, 0.571, 219, steps, 0.089)
        _, blocks, attrs, _, _ = scene.items[1]
        self.assertTrue((attrs[:, 11] == -83.0).all())
        widths = blocks[:, 0, 0]
        self.assertGreater(widths.min(), 0.11)
        centers = blocks[:, 0, 3]
        rows = blocks[:, 1, 3]
        same = np.diff(rows) == 0.0
        joints = np.diff(centers) - 0.5 * (widths[:-1] + widths[1:])
        np.testing.assert_allclose(joints[same], height / steps * 0.013, atol=6e-6)
        self.assertGreater(np.unique(rows).size, 68)

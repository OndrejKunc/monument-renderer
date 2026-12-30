"""Run the actual city cutting pattern and grip through the rendered weights."""

from pathlib import Path
import sys
import unittest

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from score import FPS, step
from monument import Scene
from walker_bionic_fit import tailoring
from walker_form import FINGERTIPS, FOREARM, OPPOSITION
from walker_mesh import Actor
from walker_pose import pose, xyz


class City(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        scene = Scene()
        tailoring(Actor(scene, "street"), False)
        cls.skin = next(piece for piece, _, mat, _, _ in scene.items if mat[7] == 100)
        cls.shirt = [
            piece for piece, _, mat, _, _ in scene.items if mat[7] == 105 and mat[9] in (-61, -63)
        ]

    def test_short_sleeves_do_not_expose_a_patch_of_ribs(self):
        for piece in self.shirt:
            self.assertTrue(np.all(np.isfinite(piece.data)))
        self.assertGreater(len(self.shirt), 4)
        _, y, z = self.skin.data[:, :3].T
        armpit = (y > 1.085) & (y < 1.175) & (abs(z) < 0.196)
        self.assertFalse(armpit.any())

    def test_hand_does_not_break_as_the_phone_rises_and_falls(self):
        for i in range(round(89.25 * FPS), round(107.06 * FPS)):
            t = i / FPS
            p = pose(t, step(t))
            axis = p.wrist - xyz(p.bones[FOREARM], p.form.elbow)
            self.assertGreater(
                float(-p.palm[:, 1] @ axis / np.linalg.norm(axis)), np.cos(np.deg2rad(12.0)), t
            )

    def test_trouser_taper_does_not_drag_the_fingers_through_the_glass(self):
        # Exercise the subdivided, dressed hand. Testing the input anatomy
        # misses side effects of the clothing fit on the fingertips.
        vertices = self.skin.data
        wrist = vertices[(vertices[:, 1] < 0.909) & (vertices[:, 2] > 0.279)]
        pair = wrist[:, 6:8].astype("i")
        bone = np.stack((pair >> 19, (pair >> 14) & 31), axis=2).reshape(-1, 4)
        weight = np.stack(((pair >> 7) & 127, pair & 127), axis=2).reshape(-1, 4)
        weight = weight / weight.sum(1, keepdims=True)
        pts = np.column_stack([wrist[:, :3], np.ones(len(wrist))])
        for t in (92.14, 97.91, 102.91):
            p = pose(t, step(t))
            transforms = (np.linalg.inv(p.phone_matrix) @ p.bones)[:, :3, :]
            local = np.einsum("ni,nijk,nk->nj", weight, transforms[bone], pts) * 1000.0
            # Signed distance in mm from the 77 x 160 mm rounded case.
            xy = np.abs(local[:, :2]) - [26.4, 67.9]
            edge = np.linalg.norm(np.maximum(xy, 0), axis=1) + np.minimum(xy.max(1), 0) - 12.1
            q = np.stack([edge, abs(local[:, 2] - 0.1) - 4.96], axis=1)
            clearance = np.linalg.norm(np.maximum(q, 0), axis=1) + np.minimum(q.max(1), 0)
            for i in range(FINGERTIPS, OPPOSITION):
                mask = ((bone == i) & (weight > 0.36)).any(1)
                gap = float(clearance[mask].min())
                self.assertTrue(-0.5 < gap < 1.3, (t, i, gap))
            # The thumb pad compresses a little at the tap.
            self.assertGreater(float(clearance.min()), -1.6, t)


if __name__ == "__main__":
    unittest.main()

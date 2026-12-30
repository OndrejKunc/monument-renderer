"""A moving fastening has one rivet shared by every part of the collar."""

from pathlib import Path
import sys
import unittest

import numpy as np
from scipy.spatial import cKDTree

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
import score
from walker_linen import shawl
from walker_mesh import Actor


class Capture:
    def __init__(self):
        self.parts = []

    def add(self, mesh, m=None, material=None, extra=None, parent=None):
        if material is not None:
            self.parts.append((mesh.data[:, :3].copy(), material, extra[:3]))


class Fastening(unittest.TestCase):
    def test_pierce_only_at_the_rivet(self):
        for woman in (False, True):
            with self.subTest(woman=woman):
                sc = Capture()
                actor = Actor(sc, "answer", woman=woman)
                shawl(actor, "215962", "e2bb79")
                self.assertEqual(actor.anchor, (0.0, 0.0, 0.0))
                wrap, _, anchor = sc.parts[0]
                self.assertEqual(np.sign(anchor[2]), -1 if woman else 1)
                tree = cKDTree(wrap)
                self.assertLess(tree.query(anchor)[0], 0.003)
                found = set()
                for points, mat, pivot in sc.parts:
                    tag, code = mat[7:9]
                    if tag == 107:  # Loose tails behind the shoulders.
                        self.assertEqual(pivot, (0.0, 0.0, 0.0))
                        continue
                    self.assertEqual(code, 3 if woman else 2)
                    np.testing.assert_array_equal(anchor, pivot)
                    if tag in (105, 108):
                        continue
                    found.add(tag)
                    # The underside of the backing plate holds the pin.
                    # The decorated face and every feather sit clear of it.
                    radial = np.linalg.norm(points - anchor, axis=1)
                    d = tree.query(points[radial > 0.019])[0]
                    if len(d):
                        self.assertGreater(d.min(), 0.003)
                    if tag in (161, 162, 163, 164):
                        self.assertGreater(tree.query(points)[0].min(), 0.007)
                self.assertEqual(found, {160, 161, 162, 163, 164} if woman else {109})

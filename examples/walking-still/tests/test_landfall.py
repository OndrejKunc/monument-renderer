"""The bar, the breaking water and the garden share one physical beach."""

from pathlib import Path
import sys
import unittest

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
import score
from landfall import (
    high_water,
    ocean,
    shore_stones,
    strand_bar,
    strand_height,
    strand_sand,
    wave_setup,
)
from landfall_garden import garden


class Beach:
    small = False

    def __init__(self):
        self.instances = []

    def add(self, shape, m=None, surf=None):
        if m is None:
            self.water = shape.data
        else:
            self.instances.append((shape.data[:, :3], m, surf[7]))


class Landfall(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        s = Beach()
        sand, floor = strand_sand(s)
        contacts = shore_stones(s, floor)
        garden(s, floor)
        ocean(s, contacts, sand, floor)
        cls.floor = staticmethod(floor)
        cls.beach = s

    def test_both_lanes_clear_the_swash(self):
        for start, z0, z1 in ((194.65, -0.26, 0.24), (212.55, -1.02, -0.39)):
            x, z = np.meshgrid(
                np.linspace(score.travel(start), score.travel(226.5), 117) - score.travel(191.50),
                np.linspace(z0, z1, 11),
            )
            self.assertTrue(np.all(-z < high_water(x)))
            height = self.floor(x, z)
            self.assertGreater(float(height.min()), -0.006)
            self.assertLess(float(height.max()), 0.001)

    def test_bar_meets_the_mean_waterline(self):
        x = np.linspace(0.0, 36.0, 241)
        seaward = strand_bar(x)
        self.assertGreater(float((seaward - high_water(x)).min()), 1.12)
        np.testing.assert_allclose(
            strand_height(x, -seaward), -0.417 + wave_setup(-seaward), atol=0.028
        )

    def test_water_knows_the_triangle_below_it(self):
        mesh = self.beach.water
        x, z = mesh[:, 0], mesh[:, 2]
        keep = (x > 0.0) & (x < 36.0) & (z > -7.0)
        np.testing.assert_allclose(mesh[keep, 6], self.floor(x[keep], z[keep]), atol=5.0e-6)

    def test_stones_and_flowers_are_grounded(self):
        for vertices, instances, tag in self.beach.instances:
            if tag not in (411, 455):
                continue
            points = instances[:, None, :3, 3] + vertices[None] @ instances[:, :3, :3].transpose(
                0, 2, 1
            )
            gap = points[:, :, 1] - self.floor(points[:, :, 0], points[:, :, 2])
            self.assertLess(float(np.max(gap.min(axis=1))), 0.0002, tag)


if __name__ == "__main__":
    unittest.main()

"""Settlement geometry and the sources of the village's blue-hour lights."""

from pathlib import Path
import sys
import unittest

import numpy as np
from scipy.spatial.distance import cdist

sys.path.append(str(Path(__file__).resolve().parents[1] / "src"))
import score  # noqa: F401  Preserve the same local Monument path as the film.
from history_fields import PORT_SEED, cooking_fires, river, terrain, width
from history_reedbank import courts, light_vectors, reed_cap


class Port(unittest.TestCase):
    def setUp(self):
        self.homes, self.hearths = courts(PORT_SEED, river, width, terrain)

    def test_house_and_fire_clearances(self):
        h, f = self.homes, self.hearths
        self.assertEqual(len(set(h[:, 0])), 5)
        self.assertGreater(len(h), 150)
        self.assertGreater(len(f), 32)
        house, court, radius = h[:, (1, 3)], f[:, (0, 2)], h[:, 6]
        d = cdist(house, house) - radius[:, None] - radius[None, :]
        np.fill_diagonal(d, 1.0)
        self.assertGreaterEqual(d.min(), 0.0)
        fire_gap = cdist(house, court) - radius[:, None] - 0.315 * f[None, :, 3]
        self.assertGreater(fire_gap.min(), 0.3)
        bank = abs(h[:, 1] - river(h[:, 3])) - width(h[:, 3]) - radius
        self.assertGreaterEqual(bank.min(), 1.35)
        self.assertTrue(np.all(np.bincount(h[:, 7].astype(int)) > 0))

    def test_light_and_smoke_rise_from_the_same_hearth(self):
        h, f = self.homes, self.hearths
        ids = h[:, 7].astype(int)
        lamps = light_vectors(f, ids)
        np.testing.assert_allclose(lamps[:, (0, 2)], 0.529 * f[ids][:, (0, 2)])
        np.testing.assert_allclose(lamps[:, 3], f[ids, 4])
        self.assertTrue((lamps[:, 1] > 0.529 * f[ids, 1]).all())
        origins = cooking_fires().reshape(2, 2)
        self.assertGreater(np.linalg.norm(origins[1] - origins[0]), 1.0)
        self.assertLess(cdist(origins, lamps[:, (0, 2)]).min(axis=1).max(), 1e-5)

    def test_round_eaves_never_extend_past_their_reserve(self):
        for style in range(3):
            homes = self.homes[self.homes[:, 0] == style]
            radius = np.min(homes[:, 6] / homes[:, 5])
            for n in (33, 53):
                cap = reed_cap(style, n).data
                self.assertTrue(np.isfinite(cap).all())
                self.assertLessEqual(np.linalg.norm(cap[:, (0, 2)], axis=1).max(), radius)
                rings = cap.reshape(-1, n + 1, 9)
                np.testing.assert_allclose(rings[:, 0, :6], rings[:, -1, :6], atol=1e-5)
                np.testing.assert_allclose(rings[:, -1, 6] - rings[:, 0, 6], 1.0)

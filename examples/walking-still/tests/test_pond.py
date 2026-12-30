"""Anatomical and contact checks for the opening, without a GPU."""

from pathlib import Path
import sys
import unittest

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from score import step, travel
from springs import contacts, recent
from walker_form import Form
from walker_mesh import anatomy, refined_ends, select
from walker_pose import pose
from walker_sole import sculpt, samples


class Pond(unittest.TestCase):
    def test_wave_front_starts_where_the_foot_actually_crosses_the_pool(self):
        hits = contacts()
        self.assertEqual(len(hits), 28)
        last = -1.0
        for i, (x, z, t, fore) in enumerate(hits):
            self.assertGreater(t, last)
            self.assertEqual(fore, i % 2)
            last = t
            right = i % 4 < 2
            actor = pose(t, step(t))
            if fore:
                node = actor.foot if right else actor.left_foot
                self.assertAlmostEqual(float(node[1]), 0.035, places=5)
            else:
                node = actor.heel if right else actor.left_heel
                self.assertAlmostEqual(float(node[1]), 0.021, places=5)
            self.assertAlmostEqual(x, float(node[0]) + travel(t) - travel(0.0), places=5)
            self.assertAlmostEqual(z, float(node[2]), places=5)
            self.assertEqual(recent(t)[-1], hits[i])
            if i >= 4:
                self.assertGreater(t - hits[i - 4][2], 0.984)

    def test_sculpt_keeps_plantar_contact_and_skin_weights(self):
        raw = anatomy(False)
        lower = select(raw, (raw.data[raw.indices, 1] < 0.615).all(1))
        base = refined_ends(lower)
        skin = sculpt(base, Form(False))
        self.assertTrue(np.all(np.isfinite(skin.data)))
        self.assertGreater(len(skin.data), len(base.data))
        old = base.data
        retained = skin.data[: len(old)]
        contact = old[:, 1] < 0.0017
        self.assertGreater(contact.sum(), 8)
        np.testing.assert_array_equal(retained[:, 6:8], old[:, 6:8])
        # A broader ball of the foot spreads laterally by a few mm.
        # The load-bearing surface must remain at exactly its old height.
        np.testing.assert_allclose(retained[contact, 1], old[contact, 1], atol=2e-7)
        spread = np.linalg.norm(retained[contact, :3] - old[contact, :3], axis=1)
        self.assertLess(float(spread.max()), 0.006)
        keep = (skin.data[:, 1] > 0.071) & (skin.data[:, 1] < 0.585)
        root, n, w = samples(skin, 5000, keep, np.random.default_rng(311))
        self.assertTrue(np.isfinite(root).all())
        np.testing.assert_allclose(np.linalg.norm(n, axis=1), 1.0, atol=0.0002)
        bits = w.astype(np.int32)
        total = (((bits >> 7) & 127) + (bits & 127)).sum(1)
        self.assertTrue(np.all((total >= 125) & (total <= 129)))


if __name__ == "__main__":
    unittest.main()

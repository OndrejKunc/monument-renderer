from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
import numpy as np

from monument.cache import texture, fingerprint, record, matches


class Cache(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.folder = Path(tmp.name)

    def test_texture_validates_both_builder_and_existing_cache(self):
        path = self.folder / "cached.npy"
        shape = (8, 8, 2)
        with self.assertRaises(ValueError):
            texture(path, shape, lambda: np.zeros(shape, "f"))
        self.assertFalse(path.exists())
        a = texture(path, shape, lambda: np.full(shape, 37, "u1"))
        np.testing.assert_array_equal(texture(path, shape, None), a)
        with self.assertRaisesRegex(ValueError, "Unexpected texture"):
            texture(path, (4, 4, 1), None)

    def test_changed_recipe_or_corrupt_frame_never_pass(self):
        path = self.folder / "shot.mp4"
        settings = {"size": [640, 360], "samples": 1}
        self.assertFalse(matches(path, settings))
        path.write_bytes(b"first")
        self.assertFalse(matches(path, settings))
        record(path, settings)
        self.assertTrue(matches(path, settings))
        self.assertFalse(matches(path, {**settings, "samples": 12}))
        path.write_bytes(b"other")
        self.assertFalse(matches(path, settings))
        record(path, settings)
        self.assertTrue(matches(path, settings))
        path.with_suffix(".mp4.json").write_bytes(b"cut")
        self.assertFalse(matches(path, settings))

    def test_fingerprint_tracks_logical_name_and_content(self):
        a, b = self.folder / "a", self.folder / "b"
        a.write_bytes(b"A")
        b.write_bytes(b"B")
        stamp = fingerprint({"scene": a, "lens": b})
        self.assertEqual(stamp, fingerprint({"lens": b, "scene": a}))
        self.assertNotEqual(stamp, fingerprint({"model": a, "lens": b}))
        b.write_bytes(b"C")
        self.assertNotEqual(stamp, fingerprint({"scene": a, "lens": b}))

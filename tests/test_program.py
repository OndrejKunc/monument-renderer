"""Verify the composition boundary without starting a GPU."""

from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from monument import Program
from monument.engine import film_samples


class Expansion(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.folder = Path(tmp.name)

    def stage(self, name, text):
        (self.folder / (name + ".wgsl")).write_text(text, encoding="utf-8")

    def test_order_and_isolation(self):
        self.stage("first_surface", "// HELP_FIRST\n// BODY\n// COAT")
        self.stage("second_surface", "// HELP_SECOND\n// BODY\n// DUST")
        self.stage("edge", "// FRESNEL")
        self.stage("common", "// OVERRIDE")
        p = Program(self.folder, modules=("first", "second"), inserts=(("SURFACE_FINISH", "edge"),))
        source = p.source("geo", "surface")
        self.assertLess(source.index("// COAT"), source.index("// DUST"))
        self.assertLess(source.index("// DUST"), source.index("// FRESNEL"))
        self.assertEqual(source.count("// HELP_FIRST"), 1)
        self.assertNotIn("// OVERRIDE", source)
        self.assertNotIn("// COAT", p.source("post"))
        self.assertNotIn("// COAT", Program().source("surface"))

    def test_invalid_module_or_hook(self):
        self.stage("sample_geo", "// Omitted separator")
        with self.assertRaises(ValueError):
            Program(self.folder, modules=("sample", "sample"))
        with self.assertRaises(FileNotFoundError):
            Program(self.folder, modules=("unknown",))
        with self.assertRaisesRegex(ValueError, "BODY"):
            Program(self.folder, modules=("sample",)).source("geo")
        with self.assertRaisesRegex(ValueError, "hook"):
            Program(self.folder, inserts=(("UNKNOWN", "test"),)).source("surface")
        with self.assertRaises(ValueError):
            Program(self.folder).source("../other")
        with self.assertRaises(ValueError):
            Program(self.folder, modules=("../other",))

    def test_shutter_series_is_repeatable_and_stratified(self):
        with self.assertRaises(ValueError):
            film_samples(0)
        self.assertEqual(film_samples(1)[0], (0, (0, 0), (0, 0)))
        samples = film_samples(23)
        self.assertEqual(samples, film_samples(23))
        self.assertAlmostEqual(samples[-1][0], 0.0)
        self.assertEqual(sorted(int((s[0] + 0.5) * 23) for s in samples), list(range(23)))
        self.assertTrue(all(x * x + y * y < 1 for _, _, (x, y) in samples))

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
        path = self.folder / (name + ".wgsl")
        path.write_text(text, encoding="utf-8")
        return path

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

    def test_external_modules_preserve_order_and_capture_only_selected_files(self):
        (self.folder / "library").mkdir()
        self.stage("base_surface", "// BODY\n// BASE")
        geo = self.stage("library/wing_tip_geo", "// BODY\n// TIP\n// NORMAL\n// TIP_NORMAL")
        dust = self.stage("dust_surface", "// BODY\n// DUST")
        coat = self.stage("wing_tip_surface", "// HELP_TIP\n// BODY\n// COAT")
        self.stage("wing_tip_lens", "// BODY\n// UNSELECTED")
        base = Program(self.folder, modules=("base",), masked_tags=(3.0,))
        program = base.with_modules(iter([geo, dust, coat]))
        self.assertEqual(program.modules, ("base", "wing_tip", "dust"))
        self.assertEqual(program.masked_tags, base.masked_tags)
        self.assertEqual(base.modules, ("base",))
        self.assertFalse((self.folder / "wing_tip_geo.wgsl").exists())
        self.assertNotIn("// COAT", base.source("surface"))

        coat.write_text("// BODY\n// CHANGED", encoding="utf-8")
        source = program.source(*program.stages)
        self.assertLess(source.index("// BASE"), source.index("// COAT"))
        self.assertLess(source.index("// COAT"), source.index("// DUST"))
        self.assertIn("// TIP_NORMAL", source)
        self.assertEqual(source.count("// HELP_TIP"), 1)
        self.assertNotIn("// UNSELECTED", source)
        self.assertNotIn("// TIP_NORMAL", program.source("surface"))
        lens = self.stage("mist_lens", "// BODY\n// MIST")
        self.assertIn("// MIST", program.with_modules([lens]).source("light"))

    def test_invalid_external_modules(self):
        path = self.stage("oak_surface", "// BODY\n// OAK")
        base = Program(self.folder)
        for name in ("oak.wgsl", "oak_geo.txt", "oak_post.wgsl", "bad-name_geo.wgsl"):
            with self.subTest(name=name), self.assertRaises(ValueError):
                base.with_modules([self.folder / name])
        with self.assertRaises(FileNotFoundError):
            base.with_modules([self.folder / "missing_geo.wgsl"])
        with self.assertRaisesRegex(ValueError, "Duplicate"):
            base.with_modules([path, path])
        with self.assertRaisesRegex(ValueError, "Duplicate"):
            Program(self.folder, modules=("oak",)).with_modules([path])
        with self.assertRaisesRegex(ValueError, "BODY"):
            base.with_modules([self.stage("pine_geo", "// Missing")]).source("geo")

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

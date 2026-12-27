"""Prove that a cached draft cannot silently stand in for a release negative."""

from pathlib import Path
import sys
from tempfile import TemporaryDirectory
from types import SimpleNamespace
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
import render
from monument.cache import record


class ExposurePlan(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.args = SimpleNamespace(
            work=Path(tmp.name),
            w=1920,
            h=1080,
            shadow=2048,
            spp=2,
            quality=1,
            edition=False,
            begin=4,
            stop=8,
            shots=None,
            force=False,
        )
        self.shot = SimpleNamespace(name="arc", first=2, samples=6, shutter=0.53)
        self.units = [(self.shot, 10)]
        self.enterContext(patch.object(render, "recipe_sources", return_value="geometry v1"))
        self.enterContext(patch.object(render, "complete", return_value=True))
        self.enterContext(patch.object(render, "production_rates", return_value={"arc": 12}))

    def cache(self):
        [(_, _, _, dest, recipe)] = render.plan(self.args, self.units)
        dest.write_bytes(b"encoded data")
        record(dest, recipe)
        return dest

    def test_partial_interval_exposes_the_whole_take(self):
        [(shot, last, rate, _, settings)] = render.plan(self.args, self.units)
        self.assertEqual((shot.first, last, rate), (2, 10, 2))
        self.assertEqual(settings["gate"], [1920, 1080])
        self.assertFalse(settings["edition"])

    def test_edition_or_changed_content_does_not_resume_a_draft(self):
        dest = self.cache()
        self.assertEqual(render.plan(self.args, self.units), [])
        for name, value in [("edition", True), ("shadow", 4096), ("spp", 8), ("w", 2048)]:
            with (
                patch.object(self.args, name, value),
                self.assertRaisesRegex(ValueError, "--cache"),
            ):
                render.plan(self.args, self.units)
        with (
            patch.object(render, "recipe_sources", return_value="geometry v2"),
            self.assertRaises(ValueError),
        ):
            render.plan(self.args, self.units)
        dest.write_bytes(b"modified data")
        with self.assertRaises(ValueError):
            render.plan(self.args, self.units)
        self.args.force = True
        self.assertEqual(len(render.plan(self.args, self.units)), 1)
        self.assertEqual(dest.read_bytes(), b"modified data")

    def test_invalid_selection_or_rate_fails_before_exposure(self):
        self.args.shots = ["another"]
        with self.assertRaisesRegex(ValueError, "another"):
            render.plan(self.args, self.units)
        self.args.shots = None
        self.args.quality = 0.01
        self.args.spp = 0
        with self.assertRaisesRegex(ValueError, "quality"):
            render.plan(self.args, self.units)

    def test_absent_audio_fails_early(self):
        with (
            patch.object(render, "AUDIO", self.args.work / "absent.wav"),
            self.assertRaisesRegex(ValueError, "expose"),
        ):
            render.validate_media()

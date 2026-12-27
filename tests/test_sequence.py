"""No device required. The recorder samples the same callback a GPU would use."""

from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

import numpy as np
from PIL import Image

from monument import Scene, Take, Timeline
from monument.output import write


class Recorder:
    width = 8
    height = 4
    aspect = 2

    def __init__(self):
        self.builds = []
        self.calls = []

    def use(self, scene):
        self.builds.append(scene)

    def expose(self, settings, count):
        state = settings(0.0)
        self.calls.append((state.name, count, state.t))
        return np.full((self.height, self.width, 4), int(40 * state.t), np.uint8)


def rig(f):
    f.camera((1, 2, 3), (0, 0, 0))


class Sequence(unittest.TestCase):
    def setUp(self):
        self.edit = Timeline(
            [
                Take("wide", 10, Scene, rig, 4),
                Take("close", 3, Scene, rig, 8, 1),
                Take("outside", 7, lambda: Scene(), rig),
            ],
            fps=10,
            pulse=lambda t: 2 * t,
        )
        self.rec = Recorder()

    def test_exact_cuts_and_exposure(self):
        self.assertEqual(self.edit.frames, 20)
        self.assertEqual(self.edit.cuts, (0, 10, 13, 20))
        self.assertEqual([self.edit.locate(i) for i in [9, 10, 12, 13, 19]], [0, 1, 1, 2, 2])
        f = self.edit.state(10, -0.5, 2)
        self.assertEqual(
            (f.name, f.t, f.local, f.u, f.begin, f.end, f.pulse, f.ar),
            ("close", 1, 0, 0, 1, 1.3, 2, 2),
        )
        tail = self.edit.state(12, 0.5, 2)
        self.assertLess(tail.t, tail.end)
        self.assertGreater(tail.u, 0.999)

    def test_adjacent_rigs_reuse_the_set_and_support_seeking(self):
        frames = list(self.edit.expose(self.rec, [9, 10, 12, 13, 0]))
        self.assertEqual(len(frames), 5)
        self.assertEqual(len(self.rec.builds), 3)
        self.assertEqual(self.rec.calls[:2], [("wide", 4, 0.95), ("close", 8, 1.05)])
        list(self.edit.expose(self.rec, [18], samples=1))
        self.assertEqual(self.rec.calls[-1], ("outside", 1, 1.85))

    def test_invalid_inputs_fail_before_building(self):
        with self.assertRaises(ValueError):
            Timeline([])
        with self.assertRaises(ValueError):
            Timeline([self.edit.takes[0]] * 2)
        for kwargs in [dict(shutter=1.5), dict(shutter=float("nan")), dict(samples=0)]:
            with self.assertRaises(ValueError):
                Take("bad", 1, Scene, rig, **kwargs)
        for i in (-1, 20, 0.5, True):
            with self.assertRaises(IndexError):
                self.edit.locate(i)
        with self.assertRaises(ValueError):
            self.edit.state(5, 0.51, 1.0)
        with self.assertRaises(ValueError):
            list(self.edit.expose(self.rec, [5], samples=0))
        self.assertFalse(self.rec.builds)

    def test_render_single_frame_with_implicit_midpoint(self):
        with TemporaryDirectory() as tmp:
            out = Path(tmp) / "nested" / "frame.png"
            self.assertEqual(self.edit.render(self.rec, out), out)
            self.assertEqual(self.rec.calls, [("close", 8, 1.05)])
            self.assertEqual(len(self.rec.builds), 1)
            with Image.open(out) as image:
                self.assertEqual(image.size, (8, 4))
                self.assertEqual(image.getpixel((0, 0)), (42, 42, 42))

    def test_interrupted_or_invalid_output_preserves_previous_file(self):
        with TemporaryDirectory() as tmp:
            path = Path(tmp) / "frame.png"
            path.write_bytes(b"last good print")
            a = np.zeros((4, 8, 4), np.uint8)

            def interrupted():
                yield a
                raise RuntimeError("cancelled")

            for data in [[], [a, a], [a[:2]], [a.astype("f")], interrupted()]:
                with self.assertRaises((ValueError, RuntimeError)):
                    write(path, data, size=(8, 4), fps=24, count=1)
                self.assertEqual(path.read_bytes(), b"last good print")
                self.assertEqual(list(path.parent.iterdir()), [path])
            with self.assertRaisesRegex(ValueError, "even"):
                write(path.with_suffix(".mp4"), [], size=(7, 4), fps=24, count=1)
            with self.assertRaisesRegex(ValueError, "still"):
                self.edit.render(self.rec, path.with_suffix(".mp4"), still=0)

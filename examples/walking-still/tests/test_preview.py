"""Check the silent preview clock and overlap buffer without opening a GPU."""

from contextlib import nullcontext, redirect_stdout
from io import StringIO
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from render import FPS, N, SETS, images


class Preview(unittest.TestCase):
    def check_frames(self, indices):
        names = [s.name for s in SETS]
        loaded = []
        overlaps = {}
        for i, stage in enumerate(SETS[1:], 1):
            left = round((stage.time - stage.handle) * FPS)
            right = round((stage.time + stage.handle) * FPS)
            for frame in range(left, right):
                overlaps[frame] = (i, (frame - left + 0.5) / (right - left))

        class Camera:
            def load(self, name):
                loaded.append(name)

            def shoot(self, t, samples, *, layers):
                # Encode time, set and depth into a single pixel.
                hi, lo = divmod(round(t * FPS), 256)
                return np.array([[[hi, lo, names.index(loaded[-1]), 42]]], dtype="u1")

        def join(before, after, name, phase):
            hi, lo, stage, depth = after[0, 0].tolist()
            self.assertEqual(before[0, 0].tolist(), [hi, lo, stage - 1, 42])
            self.assertEqual((stage, phase), overlaps[256 * hi + lo])
            self.assertEqual((name, depth), (names[stage], 42))
            return before[:, :, :3]

        with (
            patch("film.Camera", return_value=nullcontext(Camera())),
            patch("transition.join", join),
            redirect_stdout(StringIO()),
        ):
            frames = images(indices, (1, 1), shadow=1, samples=1)
            for expected, (index, label, pixel) in zip(indices, frames, strict=True):
                self.assertEqual(index, expected)
                hi, lo, stage, alpha = pixel[0, 0].tolist()
                self.assertEqual((256 * hi + lo, alpha), (index, 255))
                if index in overlaps:
                    self.assertEqual(label, f"{names[stage]}-{names[stage + 1]}")
                else:
                    self.assertEqual(label, names[stage])
        self.assertEqual(len(loaded), len(set(loaded)))

    def test_complete_walk(self):
        self.check_frames(range(N))

    def test_sparse_frames_inside_and_across_overlaps(self):
        self.check_frames([0, 5193, 5199, 5205, 5448, 6250, 12723, N - 1])

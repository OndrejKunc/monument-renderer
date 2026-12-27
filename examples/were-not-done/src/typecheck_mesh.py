"""Check the filled surface of a raised letter against the font's rasterizer."""

from typefoundry import ink, face, letter
import freetype
import numpy as np
import unittest


class MintTest(unittest.TestCase):
    def test_fill(self):
        outer = np.array([(0, 0), (6, 0), (6, 6), (0, 6)])
        aperture = np.array([(2, 2), (4, 2), (4, 4), (2, 4)])[::-1]
        top = np.array([(0, 5), (8, 5), (8, 6), (0, 6)])
        shapes = ink([outer, aperture, top])
        self.assertEqual(len(shapes), 1)
        self.assertEqual(len(shapes[0].interiors), 1)
        self.assertAlmostEqual(shapes[0].area, 34.0)
        self.assertFalse(ink([outer, outer[::-1]]))

    def test_type(self):
        size = 448
        for weight, alphabet in [
            (560, "XVI"),
            (663, "STEAM"),
            (697, "WE’RE NOT"),
            (741, "DONE"),
            (793, "EUROPE"),
        ]:
            f = face("Cinzel", weight)
            f.set_pixel_sizes(0, size)
            for letterform in sorted(set(alphabet) - {" "}):
                with self.subTest(weight=weight, letter=letterform):
                    mesh, _ = letter(letterform, weight)
                    triangles = mesh.data[mesh.indices, :3].astype("d")
                    front = triangles[triangles[:, :, 2].min(axis=1) > 0.0]
                    a, b, c = np.transpose(front, (1, 0, 2))
                    area = np.cross(b - a, c - a)[:, 2].sum() * 0.5
                    f.load_char(letterform, freetype.FT_LOAD_RENDER | freetype.FT_LOAD_NO_HINTING)
                    raster = sum(f.glyph.bitmap.buffer) / (size * size * 255.0)
                    self.assertLess(abs(area / raster - 1.0), 0.01)


if __name__ == "__main__":
    unittest.main()

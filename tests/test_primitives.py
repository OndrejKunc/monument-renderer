"""Mesh primitives and the material record the shaders read. No GPU required."""

from math import pi, tau
import unittest

import numpy as np

from monument import Scene, lit, mat
from monument.geometry import (
    Shape,
    arch,
    ball,
    cube,
    drum,
    gridcols,
    join,
    lathe,
    panel,
    ribbon,
    rim,
    solid,
    surface,
    wheel,
)
from monument.space import S, Y


def radii(points):
    return np.hypot(points[:, 0], points[:, 2])


class Mesh(unittest.TestCase):
    def test_place_keeps_normals_perpendicular_under_rotation_and_scale(self):
        plane = Shape([(0, 0, 0), (1, 0, 0), (0, 1, 0)], [(0, 1, 2)])
        np.testing.assert_allclose(plane.data[:, 3:6], [[0, 0, 1]] * 3)
        moved = plane.place(Y(pi / 2) @ S(1, 1, 2))
        np.testing.assert_allclose(moved.data[:, 3:6], [[1, 0, 0]] * 3, atol=1e-6)
        np.testing.assert_allclose(moved.data[:, :3], [[0, 0, 0], [0, 0, -1], [0, 1, 0]], atol=1e-6)

    def test_gridcols_closes_only_the_wrapped_columns(self):
        opened = gridcols(3, 2, closed=False)
        closed = gridcols(3, 2, closed=True)
        self.assertEqual(len(opened), 4)
        self.assertEqual(len(closed), 6)
        seam = (closed[:, 0] == 2) & (closed[:, 1] == 0)
        self.assertEqual(int(seam.sum()), 1)
        self.assertFalse(((opened[:, 0] == 2) & (opened[:, 1] == 0)).any())

    def test_surface_flip_reverses_winding_without_moving_points(self):
        y, x = np.mgrid[0:3, 0:4]
        a = surface(x, y, 0.0)
        b = surface(x, y, 0.0, flip=True)
        np.testing.assert_array_equal(a.data[:, :3], b.data[:, :3])
        np.testing.assert_array_equal(a.data[:, 6:], b.data[:, 6:])
        np.testing.assert_array_equal(a.indices, b.indices[:, ::-1])
        np.testing.assert_allclose(a.data[:, 5], -b.data[:, 5])

    def test_cube_without_bevel_is_six_flat_squares(self):
        box = cube(0, 1)
        self.assertEqual(len(box.data), 24)
        self.assertEqual(len(box.indices), 12)
        normals = box.data[:, 3:6]
        axes = np.eye(3)[np.argmax(np.abs(normals), axis=1)]
        np.testing.assert_allclose(np.abs(normals), axes, atol=1e-6)
        self.assertLessEqual(float(np.abs(box.data[:, :3]).max()), 0.5 + 1e-6)
        rounded = cube()
        self.assertLessEqual(float(np.abs(rounded.data[:, :3]).max()), 0.5 + 1e-6)
        np.testing.assert_allclose(np.linalg.norm(rounded.data[:, 3:6], axis=1), 1.0, atol=1e-5)

    def test_panel_is_one_unit_quad_facing_plus_z(self):
        quad = panel(2, 3)
        self.assertEqual(len(quad.data), 12)
        self.assertEqual(len(quad.indices), 12)
        np.testing.assert_allclose(quad.data[:, :3].min(axis=0), [-0.5, -0.5, 0])
        np.testing.assert_allclose(quad.data[:, :3].max(axis=0), [0.5, 0.5, 0])
        np.testing.assert_allclose(quad.data[:, 3:6], [[0, 0, 1]] * 12)

    def test_join_offsets_every_index_into_the_combined_mesh(self):
        a, b = panel(1, 1), ball(8, 4)
        merged = join(a, b)
        self.assertEqual(len(merged.data), len(a.data) + len(b.data))
        np.testing.assert_array_equal(merged.indices[: len(a.indices)], a.indices)
        np.testing.assert_array_equal(merged.indices[len(a.indices) :], b.indices + len(a.data))


class Lathe(unittest.TestCase):
    def test_drum_turns_its_profile_into_a_closed_ring(self):
        profile = [(0, -0.5), (1, -0.5), (1, 0.5), (0, 0.5)]
        mesh = lathe(profile, n=24)
        self.assertEqual(len(mesh.data), 6 * 24)
        r = radii(mesh.data[:, :3])
        self.assertAlmostEqual(float(r.max()), 1.0, places=5)
        self.assertAlmostEqual(float(r.min()), 0.0, places=5)
        np.testing.assert_allclose(np.linalg.norm(mesh.data[:, 3:6], axis=1), 1.0, atol=1e-5)

    def test_ripple_scallops_the_radius_by_flute_count(self):
        mesh = lathe([(1, 0), (1, 1)], n=64, flutes=8, ripple=0.2)
        r = radii(mesh.data[:, :3])
        self.assertAlmostEqual(float(r.max()), 1.2, places=5)
        self.assertAlmostEqual(float(r.min()), 0.8, places=5)
        np.testing.assert_allclose(np.linalg.norm(mesh.data[:, 3:6], axis=1), 1.0, atol=1e-5)

    def test_smooth_lathe_keeps_every_ring_vertex(self):
        profile = [(0, -1), (1, -1), (1, 1), (0, 1)]
        flat = lathe(profile, n=16)
        smooth = lathe(profile, n=16, smoothness=True)
        self.assertEqual(len(flat.data), 6 * 16)
        self.assertEqual(len(smooth.data), 4 * 16)
        self.assertGreater(len(smooth.indices), 0)

    def test_ball_sits_on_the_unit_sphere_with_matching_normals(self):
        mesh = ball(24, 12)
        np.testing.assert_allclose(np.linalg.norm(mesh.data[:, :3], axis=1), 1.0, atol=1e-5)
        np.testing.assert_allclose(mesh.data[:, 3:6], mesh.data[:, :3], atol=1e-5)
        self.assertAlmostEqual(float(mesh.data[:, 1].min()), -1.0, places=5)
        self.assertAlmostEqual(float(mesh.data[:, 1].max()), 1.0, places=5)

    def test_drum_and_wheel_bound_their_cross_sections(self):
        d = drum(32, 0.035)
        self.assertAlmostEqual(float(radii(d.data[:, :3]).max()), 1.0, places=5)
        self.assertLessEqual(float(np.abs(d.data[:, 1]).max()), 0.5 + 1e-6)
        w = wheel(0.83, 32)
        r = radii(w.data[:, :3])
        self.assertAlmostEqual(float(r.min()), 0.83, places=5)
        self.assertAlmostEqual(float(r.max()), 1.0, places=5)
        ring = rim(0.08, 32, 4)
        rr = radii(ring.data[:, :3])
        self.assertAlmostEqual(float(rr.min()), 0.92, places=5)
        self.assertAlmostEqual(float(rr.max()), 1.08, places=5)

    def test_ribbon_keeps_its_radius_around_the_centre_line(self):
        points = [(0, 0, 0), (1, 0, 0), (2, 0, 0), (3, 0, 0)]
        tube = ribbon(points, 0.1, sub=8)
        p = tube.data[:, :3]
        self.assertEqual(len(p), 4 * 8)
        np.testing.assert_allclose(np.hypot(p[:, 1], p[:, 2]), 0.1, atol=1e-5)
        self.assertEqual(sorted(set(float(x) for x in p[:, 0])), [0.0, 1.0, 2.0, 3.0])
        np.testing.assert_allclose(np.linalg.norm(tube.data[:, 3:6], axis=1), 1.0, atol=1e-5)


class Extrusion(unittest.TestCase):
    square = [(0, 0), (1, 0), (1, 1), (0, 1)]
    hole = [(0.25, 0.25), (0.25, 0.75), (0.75, 0.75), (0.75, 0.25)]

    def volume(self, mesh):
        a, b, c = mesh.data[mesh.indices, :3].transpose(1, 0, 2)
        return float(np.einsum("ij,ij->i", a, np.cross(b, c)).sum() / 6)

    def test_square_prism_faces_outwards_and_closes(self):
        mesh = solid(self.square, depth=0.2)
        self.assertEqual(len(mesh.data), 24)
        self.assertEqual(len(mesh.indices), 12)
        np.testing.assert_allclose(np.abs(mesh.data[:, 2]), 0.1, atol=1e-6)
        self.assertAlmostEqual(abs(self.volume(mesh)), 0.2, places=6)
        top = mesh.data[mesh.indices][:, :, 2].mean(axis=1) > 0.05
        a, b, c = mesh.data[mesh.indices[top], :3].transpose(1, 0, 2)
        self.assertTrue((np.cross(b - a, c - a)[:, 2] > 0).all())
        self.assertTrue((mesh.data[mesh.indices[top]][:, :, 8] > 0.9).all())

    def test_hole_reduces_the_volume_and_adds_faces(self):
        mesh = solid(self.square, depth=0.2, holes=[self.hole])
        self.assertEqual(len(mesh.data), 48)
        self.assertEqual(len(mesh.indices), 32)
        self.assertAlmostEqual(abs(self.volume(mesh)), (1.0 - 0.25) * 0.2, places=6)

    def test_arch_is_a_ring_around_the_origin(self):
        half = arch(1.0, 1.3, 0.5, 0, pi, 16)
        r = np.hypot(half.data[:, 0], half.data[:, 1])
        self.assertGreaterEqual(float(r.min()), 1.0 - 1e-5)
        self.assertLessEqual(float(r.max()), 1.3 + 1e-5)
        self.assertGreaterEqual(float(half.data[:, 1].min()), -1e-5)
        np.testing.assert_allclose(np.abs(half.data[:, 2]), 0.25, atol=1e-6)
        full = arch(1.0, 1.3, 0.5, 0, tau, 24)
        rr = np.hypot(full.data[:, 0], full.data[:, 1])
        self.assertGreaterEqual(float(rr.min()), 1.0 - 1e-5)
        self.assertLessEqual(float(rr.max()), 1.3 + 1e-5)
        self.assertLess(float(full.data[:, 1].min()), -1.0)


class Materials(unittest.TestCase):
    def test_mat_converts_hex_to_linear_and_keeps_the_argument_order(self):
        m = mat("#808080", metal=0.8, rough=0.3, bright=2, wear=0.1, kind=3, p1=4, p2=5)
        self.assertEqual(len(m), 12)
        expected = (128 / 255) ** 2.15
        np.testing.assert_allclose(m[:3], [expected] * 3, rtol=1e-5)
        np.testing.assert_allclose(m[3:], [0.8, 0.3, 2, 0.1, 3, 4, 5, 0, 0])
        vec = mat((0.1, 0.2, 0.3))
        np.testing.assert_allclose(vec[:3], [0.1, 0.2, 0.3])
        np.testing.assert_allclose(vec[3:], [0, 0.52, 0, 0.2, 0, 0, 0, 0, 0])

    def test_lit_is_matte_emission(self):
        glow = lit("ff8000", 3.0)
        self.assertEqual(glow[3], 0.0)
        self.assertEqual(glow[4], 0.4)
        self.assertEqual(glow[5], 3.0)
        self.assertEqual(glow[6], 0.0)
        np.testing.assert_allclose(glow[:3], mat("ff8000")[:3])

    def test_scene_packs_pigment_detail_params_and_motion(self):
        s = Scene()
        material = mat("808080", metal=0.75, rough=0.25, bright=1.5, wear=0.5, kind=7, p1=8, p2=9)
        s.cyl((0, 0, 0), 0.5, 2.0, material, n=12, extra=(1, 2, 3, 4))
        s.finalize()
        self.assertEqual(s.base.shape, (1, 8, 4))
        pigment, detail, params, motion = s.base[0, 4:8]
        expected = (128 / 255) ** 2.15
        np.testing.assert_allclose(pigment[:3], [expected] * 3, rtol=1e-5)
        np.testing.assert_allclose(pigment[3], 0.75)
        np.testing.assert_allclose(detail, [0.25, 1.5, 0.5, 7.0])
        np.testing.assert_allclose(params, [8, 9, 0, 0])
        np.testing.assert_allclose(motion, [1, 2, 3, 4])

    def test_scene_default_material_and_zero_extra(self):
        s = Scene()
        s.box((0, 0, 0), (1, 1, 1))
        s.finalize()
        np.testing.assert_allclose(s.base[0, 7], 0.0)
        np.testing.assert_allclose(s.base[0, 4], [0.2234, 0.2630, 0.3105, 0.89], atol=1e-3)


if __name__ == "__main__":
    unittest.main()

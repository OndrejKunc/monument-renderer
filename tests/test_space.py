"""CPU contract for camera projection, lights and the shared uniform layout."""

from math import pi, tan
import unittest

import numpy as np

from monument import Frame
from monument.space import I, T, X, Y, Z, bar, projection, series, unit


class Transforms(unittest.TestCase):
    def test_rotation_axes_stay_orthonormal(self):
        for angle in (0.0, 0.31, -1.2, 2.9):
            for matrix in (X(angle), Y(angle), Z(angle)):
                r = matrix[:3, :3]
                np.testing.assert_allclose(r.T @ r, np.eye(3), atol=1e-6)
                self.assertAlmostEqual(float(np.linalg.det(r)), 1.0, places=6)

    def test_yaw_quarter_turn_sends_x_to_negative_z(self):
        moved = Y(pi / 2) @ np.array([1.0, 0.0, 0.0, 1.0])
        np.testing.assert_allclose(moved, [0, 0, -1, 1], atol=1e-6)
        np.testing.assert_allclose(T(1, 2, 3) @ np.array([0.0, 0, 0, 1]), [1, 2, 3, 1], atol=1e-6)

    def test_series_places_each_copy_at_its_own_origin_and_scale(self):
        moves = series([[1, 2, 3], [4, 5, 6], [7, 8, 9]], scale=[1, 2, 3])
        self.assertEqual(moves.shape, (3, 4, 4))
        for row, (origin, scale) in enumerate(
            (([1, 2, 3], 1), ([4, 5, 6], 2), ([7, 8, 9], 3))
        ):
            np.testing.assert_allclose(moves[row, :3, 3], origin)
            np.testing.assert_allclose(moves[row, :3, :3], np.eye(3) * scale)
            np.testing.assert_array_equal(moves[row, 3], [0, 0, 0, 1])

    def test_bar_matches_segment_span_and_midpoint(self):
        a, b = (1.0, 2.0, 3.0), (4.0, -1.0, 2.0)
        m = bar(a, b, 0.5, 0.25)
        delta = np.subtract(b, a)
        np.testing.assert_allclose(m[:3, 3], np.add(a, b) * 0.5, atol=1e-6)
        np.testing.assert_allclose(m[:3, 1], delta, atol=1e-6)
        lengths = m[:3, :3].T @ m[:3, :3]
        np.testing.assert_allclose(lengths, np.diag([0.25, delta @ delta, 0.0625]), atol=1e-5)
        np.testing.assert_array_equal(m[3], [0, 0, 0, 1])

    def test_unit_returns_zero_for_a_zero_vector(self):
        out = unit(np.zeros((4, 3)))
        self.assertTrue(np.isfinite(out).all())
        np.testing.assert_allclose(unit(np.array([3.0, 4.0, 0.0])), [0.6, 0.8, 0.0])


class Lights(unittest.TestCase):
    def test_light_projection_centres_the_target_and_keeps_it_in_front(self):
        matrix, actual = projection((0, 0, 10, 0.2), (0, 0, 0), 1.0, 4.0, (0.0, 0.0))
        np.testing.assert_allclose(actual, [0, 0, 10])
        clip = matrix @ np.array([0.0, 0, 0, 1])
        self.assertAlmostEqual(float(clip[0] / clip[3]), 0.0, places=6)
        self.assertAlmostEqual(float(clip[1] / clip[3]), 0.0, places=6)
        self.assertAlmostEqual(float(clip[3]), 10.0, places=4)

    def test_light_projection_jitters_with_the_sampled_pupil(self):
        _, still = projection((0, 0, 10, 0.2), (0, 0, 0), 1.0, 4.0, (0.0, 0.0))
        _, moved = projection((0, 0, 10, 0.2), (0, 0, 0), 1.0, 4.0, (0.5, -0.5))
        self.assertAlmostEqual(float(np.linalg.norm(moved - still)), 0.2 * 0.5**0.5, places=5)
        self.assertAlmostEqual(float(np.dot(moved - still, still)), 0.0, places=4)

    def test_light_projection_pushes_points_behind_the_lamp(self):
        matrix, _ = projection((0, 0, 10, 0.2), (0, 0, 0), 1.0, 4.0, (0.0, 0.0))
        behind = matrix @ np.array([0.0, 0, 25.0, 1])
        front = matrix @ np.array([0.0, 0, -5.0, 1])
        self.assertLess(float(behind[3]), 0.0)
        self.assertGreater(float(front[3]), 0.0)


class Camera(unittest.TestCase):
    def frame(self, aspect=16 / 9, **kw):
        f = Frame(0.0, 0.0, aspect)
        f.camera([0, 0, 8], [0, 0, 0], **kw)
        return f

    def test_target_lands_on_the_optical_centre_at_its_view_depth(self):
        f = self.frame()
        vp, eye = f.matrices((0.0, 0.0), (0.0, 0.0))
        np.testing.assert_allclose(eye, [0, 0, 8])
        clip = vp @ np.array([0.0, 0, 0, 1])
        self.assertAlmostEqual(float(clip[0] / clip[3]), 0.0, places=6)
        self.assertAlmostEqual(float(clip[1] / clip[3]), 0.0, places=6)
        self.assertAlmostEqual(float(clip[3]), 8.0, places=5)

    def test_depth_grows_with_distance_between_near_and_far(self):
        f = self.frame(near=0.028, far=2200)
        vp, _ = f.matrices((0.0, 0.0), (0.0, 0.0))
        depths = []
        for distance in (1.0, 2.0, 4.0, 7.0, 15.0):
            clip = vp @ np.array([0.0, 0, 8.0 - distance, 1])
            self.assertAlmostEqual(float(clip[3]), distance, places=5)
            depths.append(float(clip[2] / clip[3]))
        self.assertTrue(all(a < b for a, b in zip(depths, depths[1:])))
        self.assertTrue(all(0.0 < d < 1.0 for d in depths))

    def test_zero_aperture_keeps_the_eye_fixed_across_the_pupil(self):
        f = self.frame(aperture=0.0, focus=5.0)
        eyes = [f.matrices((0.0, 0.0), lens)[1] for lens in ((0.0, 0.0), (1.0, -1.0))]
        np.testing.assert_allclose(eyes[0], eyes[1])
        np.testing.assert_allclose(eyes[0], [0, 0, 8])

    def test_aperture_moves_the_eye_around_the_focal_plane(self):
        f = self.frame(aperture=0.05, focus=5.0)
        _, centre = f.matrices((0.0, 0.0), (0.0, 0.0))
        _, moved = f.matrices((0.0, 0.0), (1.0, -1.0))
        self.assertGreater(float(np.linalg.norm(moved - centre)), 1e-4)
        self.assertAlmostEqual(float(np.dot(moved - centre, f.eye - f.target)), 0.0, places=6)

    def test_pixel_jitter_moves_the_ray_without_moving_the_eye(self):
        f = self.frame()
        a, eye_a = f.matrices((0.0, 0.0), (0.0, 0.0))
        b, eye_b = f.matrices((0.25, -0.5), (0.0, 0.0))
        np.testing.assert_allclose(eye_a, eye_b)
        delta = b - a
        self.assertAlmostEqual(float(delta[0, 2]), -0.25 / f.ar, places=6)
        self.assertAlmostEqual(float(delta[1, 2]), 0.5, places=6)
        np.testing.assert_array_equal(delta[2:], 0.0)

    def test_focus_defaults_to_the_target_distance(self):
        f = Frame(0.0, 0.0, 1.5)
        f.camera([0, 3, 4], [0, 0, 0])
        self.assertAlmostEqual(f.focus, 5.0)
        f.camera([0, 3, 4], [0, 0, 0], focus=2.0)
        self.assertAlmostEqual(f.focus, 2.0)

    def test_roll_turns_the_horizon_ninety_degrees(self):
        level = self.frame(roll=0)
        rolled = self.frame(roll=90)
        self.assertAlmostEqual(rolled.roll, pi / 2)
        point = np.array([1.0, 0.0, 0.0, 1.0])
        a = level.matrices((0.0, 0.0), (0.0, 0.0))[0] @ point
        b = rolled.matrices((0.0, 0.0), (0.0, 0.0))[0] @ point
        self.assertAlmostEqual(float(a[1] / a[3]), 0.0, places=6)
        self.assertGreater(float(a[0] / a[3]), 0.0)
        self.assertAlmostEqual(float(b[0] / b[3]), 0.0, places=6)
        self.assertLess(float(b[1] / b[3]), 0.0)

    def test_track_interpolates_eye_target_and_fov_by_shot_progress(self):
        f = Frame(0.0, 0.0, 1.5)
        f.track((0, 0, 10), (0, 4, 20), (0, 0, 0), (2, 0, 0), angle=30, fov2=50)
        np.testing.assert_allclose(f.eye, [0, 0, 10])
        np.testing.assert_allclose(f.target, [0, 0, 0])
        self.assertAlmostEqual(f.fov, 30.0)
        f.u = 0.5
        f.track((0, 0, 10), (0, 4, 20), (0, 0, 0), (2, 0, 0), angle=30, fov2=50)
        np.testing.assert_allclose(f.eye, [0, 2, 15])
        np.testing.assert_allclose(f.target, [1, 0, 0])
        self.assertAlmostEqual(f.fov, 40.0)
        f.u = 1.0
        f.track((0, 0, 10), (0, 4, 20), (0, 0, 0), (2, 0, 0), angle=30, fov2=50)
        np.testing.assert_allclose(f.eye, [0, 4, 20])
        np.testing.assert_allclose(f.target, [2, 0, 0])
        self.assertAlmostEqual(f.fov, 50.0)

    def test_tall_flag_tracks_aspect_ratio(self):
        self.assertTrue(Frame(0.0, 0.0, 0.9).tall)
        self.assertFalse(Frame(0.0, 0.0, 1.0).tall)
        self.assertFalse(Frame(0.0, 0.0, 1.7).tall)


class Lamps(unittest.TestCase):
    def test_lamp_fills_one_of_six_fixed_slots(self):
        f = Frame(0.0, 0.0, 1.5)
        f.lamp(2, (1, 2, 3), (4, 5, 6), radius=0.25, rng=1.5)
        entry = f.light[2]
        self.assertEqual(tuple(float(x) for x in entry[:3]), (1.0, 2.0, 3.0))
        self.assertEqual(tuple(float(x) for x in entry[3:7]), (0.25, 4.0, 5.0, 6.0))
        self.assertAlmostEqual(float(entry[7]), 1.5)
        for i, slot in enumerate(f.light):
            if i != 2:
                self.assertEqual(tuple(slot), (0.0,) * 8)
        with self.assertRaises(IndexError):
            f.lamp(6, (0, 0, 0), (1, 1, 1))
        with self.assertRaises(IndexError):
            f.lamp(-1, (0, 0, 0), (1, 1, 1))

    def test_shade_caps_at_two_shadowing_lights(self):
        f = Frame(0.0, 0.0, 1.5)
        for i in range(6):
            f.lamp(i, (0, 0, i + 1), (1, 1, 1))
        f.shade(0, 0.5, (0, 0, 0), 2.0)
        f.shade(1, 0.5, (0, 0, 0), 2.0)
        with self.assertRaisesRegex(ValueError, "two"):
            f.shade(2)
        with self.assertRaises(ValueError):
            Frame(0.0, 0.0, 1.5).shade(6)


class Uniform(unittest.TestCase):
    """Offsets, in float32 scalars, of the Lens struct in common.wgsl.

    The WGSL side declares one flat struct; the Python side must stay in the
    same order for every field to land in the slot its shader reads.
    """

    VP, INV, LIGHT = 0, 16, 32
    EYE, SUN, KEY, SKY, HORIZON, FOG = 48, 52, 56, 60, 64, 68
    RESOLUTION, TICK, FX, OPTICS, FOCUS = 72, 76, 80, 84, 88
    LAMPS, AUX, PROBE, FILM, LENS, BOKEH = 92, 140, 164, 168, 172, 176
    SPOTS, CASTERS, SIZE = 180, 212, 216

    def setUp(self):
        self.f = Frame(1.25, 0.5, 1.6)
        self.f.camera([0, 1, 6], [0, 0, 0], fov=40, aperture=0.02)
        self.f.lamp(0, (1, 2, 3), (4, 5, 6), radius=0.1, rng=2.0)
        self.f.lamp(5, (-1, 0.5, 2), (7, 8, 9), radius=0.2)
        self.f.shade(0, 0.4, (0, 0, 0), 3.0)
        self.f.shade(5, 0.6, None, None)
        self.f.aux[2, 3] = 7.0
        self.raw = self.f.uniform(1920, 1080)

    def vec(self, index):
        return self.raw[index : index + 4]

    def mat(self, index):
        return self.raw[index : index + 16].reshape(4, 4).T

    def test_one_float32_record_of_216_scalars(self):
        self.assertEqual(self.raw.dtype, "float32")
        self.assertEqual(self.raw.size, self.SIZE)
        self.assertTrue(np.all(np.isfinite(self.raw)))

    def test_matrices_are_column_major_and_invert_each_other(self):
        vp = self.mat(self.VP)
        inv = self.mat(self.INV)
        np.testing.assert_allclose(inv @ vp, np.eye(4), atol=1e-4)
        self.assertAlmostEqual(float(self.mat(self.LIGHT)[2, 3]), 0.5, places=4)

    def test_headers_carry_eye_time_and_resolution(self):
        np.testing.assert_allclose(self.vec(self.EYE), [0, 1, 6, 1.25])
        np.testing.assert_allclose(self.vec(self.RESOLUTION), [1920, 1080, 1.6, 0])
        np.testing.assert_allclose(self.vec(self.TICK), [0.5, 0.0, 1.0, 1.0])
        distance = float(np.linalg.norm([0, 1, 6]))
        np.testing.assert_allclose(self.vec(self.FOCUS), [distance, 0.02, 0.0, 1.0], atol=1e-6)

    def test_optics_exposes_near_far_and_the_shadow_extent(self):
        np.testing.assert_allclose(self.vec(self.OPTICS), [1.0, 18.0, 0.028, 2200.0])

    def test_six_lamps_occupy_paired_vec4_slots(self):
        lamps = self.raw[self.LAMPS : self.LAMPS + 48]
        np.testing.assert_allclose(lamps[0:4], [1, 2, 3, 0.1])
        np.testing.assert_allclose(lamps[4:8], [4, 5, 6, 2.0])
        np.testing.assert_allclose(lamps[40:44], [-1, 0.5, 2, 0.2])
        np.testing.assert_allclose(lamps[44:48], [7, 8, 9, 0])
        empty = np.zeros((6, 8), "f")
        empty[[0, 5]] = lamps.reshape(6, 8)[[0, 5]]
        np.testing.assert_allclose(lamps.reshape(6, 8), empty)

    def test_aux_matches_the_six_by_four_scratch_grid(self):
        aux = self.raw[self.AUX : self.AUX + 24].reshape(6, 4)
        np.testing.assert_array_equal(aux, self.f.aux)

    def test_focal_pixels_follow_the_vertical_field_of_view(self):
        self.assertAlmostEqual(float(self.vec(self.LENS)[0]), 540.0 / tan(40 * pi / 360), places=2)
        np.testing.assert_allclose(self.vec(self.BOKEH)[:2], [2.0, 1.0])

    def test_two_shadow_matrices_lead_points_to_the_same_centre(self):
        spots = self.raw[self.SPOTS : self.SPOTS + 32].reshape(2, 4, 4).transpose(0, 2, 1)
        targets = [(0, 0, 0), (0, 0, 0)]
        for matrix, target in zip(spots, targets):
            clip = matrix @ np.array([*target, 1.0])
            self.assertGreater(float(clip[3]), 0.0)
            self.assertLess(abs(float(clip[0] / clip[3])), 0.02)
            self.assertLess(abs(float(clip[1] / clip[3])), 0.02)

    def test_caster_keys_name_the_two_shadowing_lamps(self):
        np.testing.assert_allclose(self.vec(self.CASTERS), [0.0, 5.0, 0.0, 0.0])

    def test_repeated_uniform_calls_are_identical(self):
        np.testing.assert_array_equal(self.f.uniform(1920, 1080), self.raw)


if __name__ == "__main__":
    unittest.main()

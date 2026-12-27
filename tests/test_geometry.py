"""CPU contract for the transform planner and the GPU's packed instance rows."""

import unittest
import numpy as np

from monument import Frame, Scene, mat
from monument.geometry import _spans, cube, drum
from monument.space import I, T, S, Y, Z


class Planning(unittest.TestCase):
    def test_scopes_restore_the_parent_on_exception(self):
        s = Scene()
        with s.scope(Y(0.3)) as a:
            with self.assertRaises(RuntimeError):
                with s.scope(T(2, 0, 0)):
                    raise RuntimeError("abort build")
            self.assertEqual(s.parent, a)
        self.assertEqual(s.parent, 0)

    def test_batch_rows_are_grouped_by_mesh_without_reordering_materials(self):
        s = Scene()
        a, b = cube(), drum()
        blue, gold = mat("143455"), mat("a89944")
        s.add(a, np.stack([I, T(2, 0, 0)]), blue, extra=(0, 1, 2, 3))
        s.add(b, I, blue)
        s.add(a, Y(0.6), gold)
        vertices, indices = s.finalize()
        self.assertEqual(len(vertices), len(a.data) + len(b.data))
        self.assertEqual(indices.size, a.indices.size + b.indices.size)
        np.testing.assert_array_equal(indices[len(a.indices) :], b.indices + len(a.data))
        self.assertEqual(
            s.ranges, [(a.indices.size, 3, 0, 0, 0), (b.indices.size, 1, a.indices.size, 0, 3)]
        )
        self.assertEqual(s.base.strides[0], 128)
        np.testing.assert_array_equal(s.base[:2, 7], [[0, 1, 2, 3]] * 2)
        np.testing.assert_array_equal(s.base[2, 4:7].ravel(), np.asarray(gold, dtype="f").ravel())
        self.assertFalse(s.updates)

    def test_nested_motion_matches_full_parent_first_evaluation(self):
        s = Scene()
        a = cube()
        with s.scope(T(7, -1, 0)):
            s.add(a, S(2))
            with s.scope(lambda f: Y(f.t)):
                s.add(a, S(1.5))
                with s.scope(T(1, 2, 3)):
                    s.add(a, np.stack([I, T(1, 2, 0)]))
                    s.add(a, lambda f: Z(0.9 * f.u))
            s.add(a, T(3, 0.5, 1))
        s.add(a)
        s.finalize()
        self.assertEqual(s.updates, (slice(1, 5),))
        for t in (0.0, 0.1, 0.7, 0.07, 0.0):
            f = Frame(t, t, 1.0)
            parents = [I]
            for parent, transform in s.transforms[1:]:
                parents.append(
                    parents[parent] @ (transform(f) if callable(transform) else transform)
                )
            oracle = s.base.copy()
            for row, group in enumerate(s.groups):
                oracle[row, :4] = s.base[row, :4] @ parents[group].T
            np.testing.assert_array_equal(s.pose(f), oracle)

    def test_arbitrary_event_can_touch_even_unparented_rows(self):
        s = Scene()
        s.add(cube())
        with s.scope(T(1, 0, 0)):
            s.add(cube())

        def paint(f, rows, base):
            rows[0, 7, 2] = f.t
            rows[1, 3, 0] += f.u

        s.events.append(paint)
        s.finalize()
        self.assertEqual(s.updates, (slice(0, 2),))
        for t in (1, 2, 1):
            posed = s.pose(Frame(t, 0.5, 1.0))
            self.assertEqual(posed[0, 7, 2], t)
            self.assertEqual(posed[1, 3, 0], 1.5)
            self.assertEqual(s.base[0, 7, 2], 0)

    def test_sparse_uploads_cover_every_active_row_and_cap_command_count(self):
        rows = np.array([0, 5, 257, 800, 4000, 4001, 4800, 7900, 7905])
        self.assertEqual(
            _spans(rows, max_writes=3), (slice(0, 801), slice(4000, 4801), slice(7900, 7906))
        )
        for limit in (1, 2, 6, 8):
            spans = _spans(np.arange(47) * 333, max_writes=limit)
            self.assertLessEqual(len(spans), limit)
            for x in np.arange(47) * 333:
                self.assertEqual(sum(r.start <= x < r.stop for r in spans), 1)
        self.assertFalse(_spans([]))

    def test_reject_empty_and_invalid_graphs(self):
        with self.assertRaisesRegex(ValueError, "mesh"):
            Scene().finalize()
        s = Scene()
        s.add(cube(), parent=1)
        with self.assertRaisesRegex(ValueError, "missing"):
            s.finalize()
        s.group(parent=1)
        with self.assertRaisesRegex(ValueError, "parent"):
            s.finalize()

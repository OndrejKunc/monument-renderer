"""The ford is a shared stage. Routes have to clear it in both views."""

from contextlib import contextmanager
from pathlib import Path
import sys
import unittest

import numpy as np
from scipy.spatial import ConvexHull

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from score import BY_NAME, travel
from camera import direct
from dawn import ACACIAS
from earthwork import land_height, thorn
from film import Exposure
from tundra import procession
from tundra_gait import LEG, LEGS, HZ, PHASE, NOSE, SNOUT, map_point, sample, stance_fraction


class Survey:
    """Collect actual fork, leaf and stem vertices, including site orientation."""

    def __init__(self):
        self.parts = []

    @contextmanager
    def scope(self, transform):
        self.frame = transform
        yield

    def add(self, mesh, **_):
        self.parts.append(mesh.data[:, :3] @ self.frame[:3, :3].T + self.frame[:3, 3])


class Wildlife(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.herd = tuple(procession(False))
        cls.crowns = []
        for x, y, z, size, seed, angle in ACACIAS:
            survey = Survey()
            thorn(survey, (x, y, z), size, seed, angle=angle, rounded=True)
            mesh = np.vstack(survey.parts)
            cls.crowns.append(mesh[ConvexHull(mesh).vertices])

    def test_swept_routes_clear_the_entire_crown(self):
        # Continuous closest point on the route, including both handles.
        # Inflate each body to include its nose and both tusks, and each
        # tree by more than the maximum wind displacement of the leaves.
        for site, tree in zip(ACACIAS, self.crowns):
            root = np.array([site[0], site[2]])
            radius = np.linalg.norm(tree[:, [0, 2]] - root, axis=1).max() + 0.06
            for i, a in enumerate(self.herd):
                start = a.transform(0.0)[[0, 2], 3]
                velocity = a.transform(1.0)[[0, 2], 3] - start
                t = np.clip((root - start) @ velocity / (velocity @ velocity), -1.0, 29.4)
                clearance = np.linalg.norm(root - start - t * velocity) - radius - 5.0 * a.size
                self.assertGreater(clearance, 1.0, (site[4], i, t))

    def test_no_projected_tree_crossing_in_either_camera(self):
        # Horizontal supporting planes through the eye and the edges of
        # the projected crown. A tapered proxy includes the ears, ivory
        # and tail brush. The test allows a soft edge for defocus.
        plan = (
            (-2.61, 0.91),
            (-1.41, 1.31),
            (0.49, 2.17),
            (1.69, 2.17),
            (2.81, 1.47),
            (4.71, 1.61),
        )
        hull = np.array([(x, y, z, 1.0) for x, d in plan for y in (-0.41, 4.1) for z in (-d, d)])
        start = np.array([a.transform(0.0) for a in self.herd])
        speed = np.array([a.transform(1.0) for a in self.herd]) - start
        for t in np.arange(0.0, 28.4, 1.0 / 12.0):
            bodies = hull @ (start + t * speed).transpose(0, 2, 1)
            stage = BY_NAME["savanna" if t >= 7.9 else "pond"]
            for aspect in (16.0 / 9.0, 9.0 / 16.0):
                c = Exposure(stage, t, aspect)
                direct(c)
                matrix, eye = c.matrices((0.0, 0.0), (0.0, 0.0))
                eye[0] += travel(t) - travel(0.0)
                frame = matrix[[0, 3], :3].T
                herd = (bodies[..., :3] - eye) @ frame
                for site, tree in zip(ACACIAS, self.crowns):
                    points = (tree - eye) @ frame
                    points = points[points[:, 1] > 0.01]
                    if not len(points):
                        continue
                    u = points[:, 0] / points[:, 1]
                    left, right = max(-1.0, u.min() - 0.02), min(1.0, u.max() + 0.02)
                    if left >= right:
                        continue
                    ahead = (herd[..., 1] > 0.01).any(axis=1)
                    after = (herd[..., 0] > left * herd[..., 1]).any(axis=1)
                    before = (herd[..., 0] < right * herd[..., 1]).any(axis=1)
                    ids = np.flatnonzero(ahead & after & before)
                    self.assertFalse(len(ids), (site[4], aspect, t, ids))

    def test_near_feet_hold_the_terrain_and_trunks_clear_it(self):
        for ice in (False, True):
            kind = "ice" if ice else "pond"
            times = np.arange(-HZ, int(HZ * (6.51 if ice else 29.3)) + 2) / HZ
            for a in procession(ice):
                if not a.close:
                    continue
                matrices = np.array([a.transform(t) for t in times])
                pose = sample(a, times, kind, 0.0)
                cycle = a.phase + times * a.pace / (a.stride * a.size)
                for i, (rest, side) in enumerate(LEGS):
                    pad = matrices @ pose[:, LEG + 4 * i + 3]
                    p = map_point(pad, (rest[-1, 0], 0.0, side * a.tracks))
                    on = (cycle + PHASE[i]) % 1.0 < stance_fraction(a, i)
                    movement = np.diff(p, axis=0)[on[:-1] & on[1:]]
                    bed = land_height(p[:, 0], p[:, 2], kind)
                    self.assertLess(float(np.max(np.abs(movement))), 0.00005)
                    self.assertLess(float(np.max(np.abs(p[on, 1] - bed[on]))), 0.062)
                for i in range(7, len(SNOUT)):
                    tip = map_point(matrices @ pose[:, NOSE + i], SNOUT[i])
                    bed = land_height(tip[:, 0], tip[:, 2], kind)
                    if not ice:
                        bed = np.maximum(bed, 0.021)
                    self.assertGreater(float(np.min(tip[:, 1] - bed)), 0.11 * a.size)

"""Regressions for the public walk cycle and the hero's grip, measured in metres."""

from pathlib import Path
import sys
import unittest

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from score import step
from walker_form import THIGH, SHIN, FOOT, OTHER, ARM, FOREARM, PALM, side
from walker_pose import pose, xyz
from walker_stride import gait


class Stride(unittest.TestCase):
    def test_splash_and_hat_do_not_break_the_stride(self):
        # A plain cycle test misses one-off edits near the first heel
        # strike, the sculptor's tool and the officer's raised arm.
        for start, end, joint, attr, limit in (
            (0.0, 0.39, SHIN, "knee", 21.0),
            (77.5, 82.4, FOREARM, "elbow", 37.0),
        ):
            positions = []
            for frame in range(round(60 * start), round(60 * end)):
                t = frame / 60
                p = pose(t, step(t))
                positions.append(xyz(p.bones[joint], getattr(p.form, attr)))
            acceleration = np.diff(positions, n=2, axis=0) * 3600.0
            self.assertLess(float(np.max(np.linalg.norm(acceleration, axis=1))), limit)

    def test_anatomy_and_continuity_at_both_heel_strikes(self):
        for woman in (False, True):
            # One complete periodic cycle, including the wrap interval.
            skeletons = [pose(217.37 if woman else 84.0, i / 32.0, woman) for i in range(64)]
            a = skeletons[0].form

            def acceleration(positions):
                v = (np.roll(positions, -1, axis=0) - positions) * 60.0
                return np.linalg.norm(np.diff(v, axis=0, append=v[:1]) * 60.0, axis=1)

            for k, offset in ((1, 0), (-1, OTHER)):

                def at(index, mark):
                    q = side(mark, k)
                    return np.array([xyz(f.bones[index + offset], q) for f in skeletons])

                def span(a0, a1, b0, b1):
                    np.testing.assert_allclose(
                        np.linalg.norm(a0 - a1, axis=1),
                        a.scale * np.linalg.norm(b0 - b1),
                        atol=0.00002,
                    )

                hip = at(THIGH, a.hip)
                knee = at(SHIN, a.knee)
                ankle = at(FOOT, a.ankle)
                span(hip, knee, a.hip, a.knee)
                span(knee, ankle, a.knee, a.ankle)
                self.assertLess(float(acceleration(knee).max()), 24.0)
                self.assertLess(float(acceleration(ankle).max()), 54.0)
                if not woman:
                    shoulder = at(ARM, a.shoulder)
                    elbow = at(FOREARM, a.elbow)
                    wrist = at(PALM, a.wrist)
                    span(shoulder, elbow, a.shoulder, a.elbow)
                    span(elbow, wrist, a.elbow, a.wrist)
                    self.assertLess(float(acceleration(wrist).max()), 18.0)

    def test_feet_stay_on_the_floor_through_the_support_interval(self):
        for woman in (False, True):
            for phase in np.linspace(0.28, 0.604, 66):
                right, left = gait(phase, woman)
                pos = right[8:11]
                self.assertAlmostEqual(pos[0] + 0.68 * phase, 0.336, delta=0.00004)
                self.assertLess(abs(float(right[11])), 0.0001)
                np.testing.assert_allclose(left, gait(phase + 1, woman)[0], atol=1.0e-7)
                np.testing.assert_allclose(right[:2], left[:2], atol=1.0e-7)
                np.testing.assert_allclose(right[2:5], -left[2:5], atol=1.0e-7)

    def test_holding_the_flame_does_not_break_the_wrist(self):
        for t in np.arange(32.0, 37.5, 0.117):
            p = pose(t, step(t))
            axis = p.wrist - xyz(p.bones[FOREARM], p.form.elbow)
            self.assertGreater(float(-p.palm[:, 1] @ axis / np.linalg.norm(axis)), 0.978)


if __name__ == "__main__":
    unittest.main()

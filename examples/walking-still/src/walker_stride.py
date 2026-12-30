"""Anatomical gait in actor space, sampled by heel-strike phase.

The offline fit locked each contact to 68 cm of world travel. Read both
sides of one periodic curve in a single call, even across a speed change.
No per-frame inverse kinematics or history buffer is needed to walk.
"""

from functools import lru_cache
from pathlib import Path

import numpy as np
from scipy.interpolate import CubicSpline

LIBRARY = Path(__file__).resolve().parents[1] / "assets" / "walker"


@lru_cache(2)
def _load(woman):
    table = np.loadtxt(LIBRARY / ("woman.tsv" if woman else "man.tsv"))
    if table.shape != (128, 20) or not np.isfinite(table).all():
        raise ValueError("Malformed stride library")
    t = np.linspace(0.0, 2.0, len(table) + 1)
    return CubicSpline(t, np.vstack((table, table[0])), bc_type="periodic")


def gait(step, woman=False):
    """Right and mirrored left samples. Positions are in m, angles in rad.

    0:3 hip centre, 3:5 yaw and bank, 5:8 knee, 8:11 ankle, 11:14
    hindfoot pitch, toe pitch and turnout, 14:16 shoulder yaw and bank,
    16:18 arm swings, 18:20 lateral direction cosines of those swings.
    """
    return _load(woman)([step % 2.0, (step + 1.0) % 2.0]).astype("f")

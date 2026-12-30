"""Two gait clocks for the last beach.

The shared clock comes to rest for the echoed gesture. She takes the
initiative, advancing her own clock by exactly the extra ground covered.
"""

from monument.space import T, smooth
from score import travel


def catch_up(t):
    return 0.49 * smooth(215.0, 218.18, t) + 0.19 * smooth(216.389, 219.27, t)


def ahead(t):
    # At her first heel strike he has barely started transferring weight.
    return 0.753 * smooth(221.28, 222.682, t) - 0.583 * smooth(223.031, 226.98, t)


def distance(t):
    return catch_up(t) + ahead(t)


def release(t, woman):
    return smooth(221.24, 222.034, t) if woman else smooth(221.85, 222.654, t)


# Origin of the shared tidal shelf and mountain fan, in beach metres.
# The same fixed relief is visible from both sides of the camera orbit.
REST = 219.93


def mountains(c):
    return T(travel(REST) - travel(c.begin))


def pickup(t, woman):
    # Near the stationary pose the last step has been shortened by
    # 18 / 15.7 cm. Restart the measured roll at the *same* ankle
    # position. Returning to the old phase would drag the locked toe
    # backwards or stretch the shin as the pelvis crossed it.
    return (0.18 if woman else 0.157) / 0.68 * smooth(220.0, 221.13, t)

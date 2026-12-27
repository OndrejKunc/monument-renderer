"""Lift and pitch program of the imagined Hermes carrier. Vehicle +Y points up.
Local y=0 is the plane of the central engine skirt at the exit.
All distances metres. Zero pad height is MSL for the low altitude shots.
Orbital shots use an origin travelling with the stack, axes east/up/south.
"""

from space import *

ROLL = pi * 0.25
DECK = 14.75
MAIN_BELL = 1.171
BOOSTER_BELL = 0.872
BOOSTER_XZ = 3.144
BOOSTER_TOP = 34.81
CORE_TOP = 49.61
ORB_PLACEMENT = T(y=CORE_TOP + 9.93) @ Y(pi) @ X(-pi / 2)
BURN = 146.657
LIGHT = 148.867
LIFT = 149.24
SEPARATE = 154.55
JETTISON_SHOT = round(154.485 * FPS) / FPS
AIR_SHOT = round(153.327 * FPS) / FPS
FOUR = [(1, 1), (1, -1), (-1, -1), (-1, 1)]
BOOST_POS = [v((i * BOOSTER_XZ, 0.31, j * BOOSTER_XZ)) for i, j in FOUR]


def thrust(t):
    return smooth(BURN, BURN + 0.487, t), smooth(LIGHT, LIGHT + 0.188, t) * (
        1 - smooth(154.177, 154.501, t)
    )


def climb(t):
    # Half a cut elides 1.7 seconds as the camera moves to the ground
    # looking up. No discontinuity within any shot.
    q = max(0.0, t - LIFT) + (1.72 if t >= 152.15 else 0.0)
    return q * q * (3.624 + 0.11 * q)


def launch_pose(t):
    if t < AIR_SHOT:
        return T(y=DECK + climb(t))
    # Time ellipses across two cuts. The vehicle has already entered
    # the pitch programme, following the Atlantic toward the east.
    pitch = 41.0 + (t - 153.327) * 1.48 if t < JETTISON_SHOT else 63.0 + (t - 154.485) * 1.02
    return Z(-pitch * rad) @ Y((11.0 + (t - AIR_SHOT) * 0.3) * rad)


def orbit_h(t):
    return (
        40.3 + (t - AIR_SHOT) * 1.034 if t < JETTISON_SHOT else 77.1 + (t - JETTISON_SHOT) * 1.278
    )


def booster(t, k):
    off = BOOST_POS[k]
    q = max(0.0, t - SEPARATE)
    # Pairs separate radially. The nose begins to clear the core first.
    side = unit(off * v((1, 0, 1)))
    a = atan2(side[0], side[2])
    return (
        T(off + side * (4.6 * q + 0.91 * q * q) + v((0.0, -q * (0.12 + 9.1 * q), 0.0)))
        @ Y(a)
        @ X(q * 0.128)
        @ Y(-a)
    )


def burning(t):
    m = launch_pose(t)
    return [m] + [m @ booster(t, k) for k in range(4)]


def prime_fx(c):
    """Upload world-space nozzle directions for the 5 plumes. Before the
    booster separation cue all five nozzles are parallel. After that the
    four solids are dark. aux[3] remains free for pad hardware.
    """
    m = launch_pose(c.t)
    a, b = thrust(c.t)
    c.aux[0] = (*m[:3, 3], a)
    c.aux[1] = (*m[:3, 1], b)
    c.aux[2] = (*m[:3, 0], climb(c.t) if c.t < AIR_SHOT else -orbit_h(c.t))
    return c

"""The bridge, built while the walker is already crossing it.

The two abutments send out a matching sequence of castings. A leaf closes
under each step. The last three travel the other way and leave a single
keystone to be welded in front of the metal foot.
"""

from functools import lru_cache
from math import atan2, cos, sin, sqrt, pi, tau

import numpy as np
from monument.geometry import ball, drum, lathe, mat, ribbon, solid, wheel
from monument.space import I, T, S, X, Y, Z, bar, series, smooth, unit, v
from future import STATIONS
from future_city import BEACON, ENAMEL, GLAZE, INSET, PLUME, ROAD
from future_works import (
    BLACK,
    BRASS,
    CARBON,
    CERAMIC,
    EDGE,
    HONEY,
    ICE,
    LUMEN,
    NICKEL,
    SLATE,
    WHITE,
    Parts,
    box,
    gasket,
    hoop_xy,
    install,
    pipe,
    stick,
)

CINNABAR = mat("69291e", 0.673, 0.217, 0.0, 0.074, 320)
BEGIN = 0.91
END = STATIONS["ring"] - STATIONS["bridge"] - 0.77
BAYS = 18
PITCH = (END - BEGIN) / BAYS
JOINT = 15
KEYSTONE = BEGIN + (JOINT + 0.5) * PITCH
HYDRAULIC = mat("c4803c", 0.784, 0.227, 0.0, 0.147, 320)
WEAVE = mat("222c32", 0.216, 0.491, 0.0, 0.114, 335)
PEWTER = mat("7e898c", 0.621, 0.246, 0.0, 0.147, 320)
TOP = mat("9e9a8d", 0.426, 0.287, 0.0, 0.121, 334)
PIN = mat("191e22", 0.443, 0.337, 0.0, 0.116, 320)
WAKE = mat("73d6f1", 0.083, 0.2, 1.913, 0.0, 333, 1.0)
FIRE = mat("ff9d37", 0.088, 0.214, 2.767, 0.0, 333, 2.0)
GOLD = mat("ffb959", 0.137, 0.279, 1.637, 0.0, 333, 3.0)
ARC = mat("b7efff", 0.033, 0.206, 16.0, 0.0, 336)
FILINGS = mat("ff992e", 0.052, 0.26, 9.3, 0.0, 337)
HANDRAIL = mat("bd7433", 0.906, 0.258, 0.0, 0.067, 338)
FERRULE = mat("d19751", 0.891, 0.207, 0.0, 0.071, 338, 1.0)
JOINT_LIGHT = mat("aedfea", 0.097, 0.226, 1.86, 0.0, 339)


def arrest(t):
    """Zero velocity at the latch followed by a short damped rebound."""
    return smooth(0.0, 1.0, t) + 0.014 * sin(18.9 * max(0.0, t - 1.0)) * smooth(1.43, 1.0, t)


def address(i):
    x = BEGIN + (i + 0.5) * PITCH
    reverse = i > JOINT
    latch = x - 0.667 if not reverse else KEYSTONE - 1.073 - 0.531 * (i - JOINT - 1)
    return x, latch, -1.0 if reverse else 1.0


def keel(c, i):
    x, latch, sign = address(i)
    u = 1.0 - arrest((c.span - latch + 2.71) / 1.969)
    d = 0.19 * sin(4.41 * u)
    return (
        T(x + sign * (1.71 * u + d), -0.216 * u - 4.243 * u * u, 0.396 * sin(4.11 * u) * sign)
        @ Z(-sign * 0.413 * u)
        @ X(0.693 * u)
        @ Y(-0.376 * u)
        @ S(max(0.001, 1.0 - smooth(0.91, 1.0, u)))
    )


def fold(c, i, side):
    x, latch, sign = address(i)
    offset = 0.127 if side < 0 else 0.0
    # The hydraulic spar absorbs the recoil. The load-bearing surface stops
    # against the detent so the planted boot never rides a bouncing leaf.
    u = 1.0 - smooth(latch - 1.883 - offset, latch - offset, c.span)
    # A shallow cam track lifts the two halves above the squeeze line.
    arc = sin(pi * u)
    rise = 0.183 * arc - 0.21 * u - 2.861 * u * u
    slip = 1.22 * u + 0.146 * arc
    out = side * (0.643 * arc + 1.66 * u)
    return (
        T(x + slip * sign, rise, out)
        @ X(-side * u * 1.173)
        @ Z(-sign * 0.193 * arc)
        @ Y(0.287 * side * arc)
        @ S(1.0, 1.0, side)
        @ S(max(0.001, 1.0 - smooth(0.91, 1.0, u)))
    )


def crown(c, i):
    x, latch, sign = address(i)
    # The upper run latches with a dead stop. The last five pieces travel
    # from the far shore first, forming a continuous, rigid handhold while
    # the bottom truss and the deck are still being built below it.
    if i >= 13:
        latch, sign = 8.429 - 0.389 * (i - 13), -1.0
    else:
        latch -= 0.05 + 0.26 * smooth(8, 12, i)
    u = 1.0 - smooth(latch - 1.167, latch, c.span)
    return (
        T(x + sign * 0.526 * u, -0.27 * u, -0.087 * u - 0.89 * sin(1.36 * u))
        @ X(-1.677 * u)
        @ S(max(0.001, 1.0 - smooth(0.88, 1.0, u)))
    )


def stanchion(c, i):
    # A nested strut extends downwards after its foot plate arrives.
    latch = address(i)[1]
    h = 0.073 + 0.927 * smooth(latch - 0.383, latch + 0.041, c.span)
    return crown(c, i) @ T(y=0.907 * (1.0 - h)) @ S(1.0, h, 1.0)


@lru_cache(None)
def spar():
    o = Parts()
    b = 0.5 * PITCH
    poly = [
        (-b, -0.201),
        (-b + 0.047, -0.417),
        (-0.129, -0.556),
        (0.129, -0.556),
        (b - 0.047, -0.417),
        (b, -0.201),
        (b, -0.131),
        (-b, -0.131),
    ]
    o.set(WEAVE, solid(poly, 0.818))
    o.set(TOP, box((0.0, -0.031, 0.0), (PITCH - 0.008, 0.062, 0.223), 0.036))
    o.set(INSET, box((0.0, -0.11, 0.0), (PITCH - 0.013, 0.144, 0.27), 0.043))
    for k in (-1.0, 1.0):
        o.set(
            SLATE,
            stick((-0.259, -0.216, k * 0.897), (0.174, -0.413, k * 0.379), 0.17, 0.086),
            stick((0.259, -0.216, k * 0.897), (-0.174, -0.413, k * 0.379), 0.17, 0.086),
        )
        o.set(PEWTER, gasket((0.0, -0.23, k * 0.598), 0.067, 0.877, 12, X(pi * 0.5)))
        o.set(HYDRAULIC, gasket((0.0, -0.23, k * 0.588), 0.097, 0.193, 14, X(pi * 0.5)))
        o.set(CARBON, gasket((0.0, -0.23, k * 0.887), 0.109, 0.167, 14, X(pi * 0.5)))
        o.set(EDGE, gasket((0.0, -0.23, k * 0.973), 0.079, 0.02, 14, X(pi * 0.5)))
        o.set(WAKE, gasket((0.0, -0.23, k * 0.986), 0.047, 0.013, 12, X(pi * 0.5)))
        for j in range(3):
            x = -0.19 + 0.19 * j
            o.set(NICKEL, box((x, -0.326, k * 0.498), (0.047, 0.291, 0.167), 0.0, Z(-0.31 * x)))
        o.set(BRASS, pipe((-0.336, -0.407, k * 0.316), (0.336, -0.407, k * 0.316), 0.029, 7))
    o.set(WHITE, box((0.0, -0.56, 0.0), (PITCH - 0.17, 0.091, 0.263), 0.151))
    o.set(FIRE, box((0.0, -0.607, 0.0), (PITCH - 0.24, 0.013, 0.123)))
    return o.freeze()


@lru_cache(None)
def leaf():
    o = Parts()
    b = 0.5 * PITCH - 0.004

    def slab(poly, level, height):
        return solid(poly, height).place(T(y=level) @ X(pi * 0.5))

    shell = [
        (-b, 0.166),
        (-b + 0.021, 0.116),
        (b - 0.037, 0.116),
        (b, 0.17),
        (b, 0.663),
        (b - 0.12, 0.857),
        (-b + 0.066, 0.857),
        (-b, 0.664),
    ]
    o.set(TOP, slab(shell, -0.036, 0.072))
    o.set(PEWTER, box((0.0, -0.023, 0.811), (PITCH - 0.009, 0.032, 0.201), 0.067))
    o.set(PIN, box((0.0, -0.103, 0.512), (PITCH - 0.019, 0.064, 0.797), 0.066))
    o.set(
        BRASS,
        box((0.0, -0.003, 0.13), (PITCH - 0.036, 0.008, 0.017)),
        box((0.0, -0.064, 0.919), (PITCH - 0.014, 0.043, 0.035)),
    )
    for k in (-1.0, 1.0):
        o.set(WHITE, stick((k * 0.231, -0.108, 0.73), (k * 0.066, -0.286, 0.982), 0.114, 0.14))
        o.set(EDGE, stick((k * 0.241, -0.119, 0.761), (k * 0.069, -0.286, 1.027), 0.032))
        o.set(WEAVE, gasket((k * 0.251, -0.002, 0.212), 0.018, 0.006, 7))
        o.set(HYDRAULIC, gasket((k * 0.251, 0.002, 0.212), 0.011, 0.004, 6))
        o.set(FIRE, box((k * 0.292, -0.003, 0.449), (0.017, 0.009, 0.316)))
        o.set(BLACK, box((k * 0.276, -0.173, 0.91), (0.083, 0.132, 0.154), 0.071))
        o.set(NICKEL, gasket((k * 0.272, -0.182, 0.992), 0.047, 0.057, 10, X(pi * 0.5)))
        o.set(BRASS, gasket((k * 0.272, -0.182, 1.021), 0.036, 0.011, 10, X(pi * 0.5)))
        o.set(PIN, gasket((k * 0.272, -0.182, 1.028), 0.017, 0.012, 6, X(pi * 0.5)))
    o.set(CERAMIC, box((0.0, -0.064, 0.947), (PITCH - 0.009, 0.101, 0.089), 0.076))
    o.set(EDGE, box((0.0, -0.028, 0.925), (PITCH - 0.014, 0.024, 0.031)))
    o.set(WAKE, box((0.0, -0.079, 0.994), (PITCH - 0.033, 0.013, 0.017)))
    o.set(GOLD, box((0.0, -0.003, 0.831), (PITCH - 0.201, 0.0076, 0.031)))
    o.set(SLATE, box((0.0, -0.144, 0.806), (0.141, 0.137, 0.127), 0.076))
    for j in range(7):
        o.set(INSET, box((-0.183 + 0.061 * j, -0.002, 0.683), (0.015, 0.009, 0.082), 0.0, Y(-0.45)))
    return o.freeze()


@lru_cache(None)
def railing(post, shaft=True):
    o = Parts()
    a = -0.5 * PITCH
    b = 0.5 * PITCH
    if shaft:

        def turn(x, profile, n=24):
            return lathe(profile, n).place(T(x, 0.93, -0.447) @ Z(-pi * 0.5))

        # Millimetre bevels catch the sky along the line of the track.
        # A dark compression ring and an optical seal bridge the two lips.
        o.set(
            HANDRAIL,
            turn(
                0.0,
                [
                    (0.0, a + 0.002),
                    (0.019, a + 0.002),
                    (0.021, a + 0.004),
                    (0.021, b - 0.004),
                    (0.019, b - 0.002),
                    (0.0, b - 0.002),
                ],
                32,
            ),
        )
        o.set(
            BLACK, turn(a, [(0.018, -0.016), (0.02164, -0.014), (0.02164, 0.014), (0.018, 0.016)])
        )
        o.set(JOINT_LIGHT, turn(a, [(0.02193, -0.0017), (0.02193, 0.0017)]))
        for u in (-1.0, 1.0):
            lip = [
                (0.0209, 0.0022),
                (0.0223, 0.0022),
                (0.0234, 0.0034),
                (0.0234, 0.0093),
                (0.0226, 0.0107),
                (0.0226, 0.0127),
                (0.0223, 0.0131),
                (0.021, 0.0163),
            ]
            profile = [(r, x * u) for r, x in lip]
            o.set(FERRULE, turn(a, profile if u > 0.0 else profile[::-1]))
            band = u * 0.0207
            o.set(BLACK, turn(a, [(0.02109, band - 0.001), (0.02109, band + 0.001)]))
        o.set(INSET, pipe((a, 0.906, -0.447), (b, 0.906, -0.447), 0.009, 10))
        o.set(GOLD, pipe((a, 0.906, -0.438), (b, 0.906, -0.438), 0.0036, 7))
        o.set(ICE, pipe((a, 0.906, -0.456), (b, 0.906, -0.456), 0.0021, 7))
    if post:
        # A low fork puts the grip close to the left hand and leaves the heel
        # side of the footpath clear for the camera.
        o.set(BLACK, box((0.0, 0.024, -0.779), (0.145, 0.053, 0.161), 0.081))
        o.set(EDGE, gasket((0.0, 0.067, -0.773), 0.053, 0.104, 13))
        guide = [
            (0.0, 0.079, -0.77),
            (0.0, 0.41, -0.674),
            (0.0, 0.703, -0.563),
            (0.0, 0.88, -0.447),
        ]
        o.set(WHITE, ribbon(guide, [0.037, 0.032, 0.026, 0.019], 10))
        o.set(
            BRASS, ribbon([(x, y, z + 0.026) for x, y, z in guide], [0.011, 0.009, 0.007, 0.005], 7)
        )
        for sign in (-1.0, 1.0):
            o.set(NICKEL, pipe((0.0, 0.702, -0.566), (0.121 * sign, 0.91, -0.447), 0.013, 11))
            o.set(
                SLATE,
                pipe((0.081 * sign, 0.841, -0.487), (0.096 * sign, 0.867, -0.472), 0.0157, 11),
            )
            o.set(
                EDGE, pipe((0.087 * sign, 0.852, -0.481), (0.09 * sign, 0.857, -0.478), 0.0164, 11)
            )
        o.set(EDGE, gasket((0.0, 0.878, -0.447), 0.033, 0.056, 21))
        o.set(CARBON, gasket((0.0, 0.887, -0.447), 0.0341, 0.014, 21))
        o.set(HYDRAULIC, gasket((0.0, 0.887, -0.479), 0.011, 0.011, 16, X(pi * 0.5)))
        o.set(BLACK, gasket((0.0, 0.887, -0.485), 0.0067, 0.001, 6, X(pi * 0.5)))
        o.set(GOLD, gasket((0.0, 0.147, -0.749), 0.036, 0.034, 12))
    return o.freeze()


@lru_cache(None)
def weaver():
    """A free-flying riveting head. The four ceramic shrouds sit on compliant
    booms. The nested blue lens points along local +Z, the jaws angle down.
    """
    o = Parts()
    o.set(PIN, ball(12, 8).place(S(0.188, 0.116, 0.239)))
    o.set(ENAMEL, ball(14, 8).place(T(y=0.041) @ S(0.181, 0.116, 0.219)))
    o.set(WHITE, box((0.0, 0.151, -0.023), (0.091, 0.037, 0.184), 0.17))
    o.set(WAKE, box((0.0, 0.172, -0.027), (0.031, 0.011, 0.154)))
    o.set(PEWTER, gasket((0.0, 0.011, 0.184), 0.117, 0.123, 14, X(pi * 0.5)))
    o.set(BLACK, gasket((0.0, 0.011, 0.248), 0.101, 0.049, 14, X(pi * 0.5)))
    o.set(ICE, hoop_xy((0.0, 0.011, 0.276), 0.083, 0.013, 0.011, 14))
    o.set(GLAZE, ball(10, 5).place(T(0.0, 0.011, 0.277) @ S(0.064, 0.064, 0.031)))
    o.set(PLUME, gasket((0.0, 0.011, 0.302), 0.021, 0.021, 10, X(pi * 0.5)))
    o.set(CARBON, box((0.0, -0.057, -0.17), (0.218, 0.096, 0.184), 0.157))
    for k in (-1.0, 1.0):
        o.set(BEACON, box((k * 0.059, -0.063, -0.264), (0.074, 0.047, 0.011), 0.143))
        for fore in (-1.0, 1.0):
            a = (k * 0.081, 0.012, fore * 0.101)
            b = (k * 0.263, 0.061, fore * 0.196)
            o.set(NICKEL, stick(a, b, 0.053, 0.042))
            o.set(
                BRASS,
                pipe((k * 0.146, 0.041, fore * 0.11), (k * 0.234, 0.079, fore * 0.16), 0.0136, 6),
            )
            frame = T(b) @ Z(-k * 0.254) @ X(-fore * 0.143)
            o.set(CERAMIC, wheel(0.691, 12).place(frame @ S(0.113, 0.068, 0.113)))
            o.set(CARBON, wheel(0.767, 11).place(frame @ T(y=-0.019) @ S(0.092, 0.074, 0.092)))
            o.set(PLUME, wheel(0.71, 11).place(frame @ T(y=-0.061) @ S(0.077, 0.018, 0.077)))
            o.set(HYDRAULIC, stick((b[0] - 0.055, b[1], b[2]), (b[0] + 0.055, b[1], b[2]), 0.019))
        joint = (k * 0.189, -0.169, 0.156)
        o.set(PEWTER, stick((k * 0.127, -0.043, 0.049), joint, 0.037, 0.054))
        o.set(EDGE, gasket(joint, 0.043, 0.054, 11, Z(pi * 0.5)))
        o.set(CARBON, stick(joint, (k * 0.097, -0.243, 0.346), 0.031, 0.057))
        o.set(BRASS, pipe((k * 0.097, -0.243, 0.346), (k * 0.066, -0.232, 0.423), 0.017, 8))
        o.set(ICE, gasket((k * 0.066, -0.232, 0.423), 0.023, 0.017, 8, X(pi * 0.5)))
    return o.freeze()


@lru_cache(None)
def helper():
    o = Parts()
    o.set(WHITE, ball(9, 6).place(S(0.114, 0.089, 0.163)))
    o.set(BLACK, box((0.0, 0.0, 0.11), (0.181, 0.083, 0.121), 0.131))
    o.set(ICE, box((0.0, 0.011, 0.177), (0.117, 0.024, 0.023)))
    for k in (-1.0, 1.0):
        o.set(CARBON, stick((k * 0.036, 0.01, 0.0), (k * 0.206, 0.041, -0.047), 0.033))
        o.set(BRASS, gasket((k * 0.216, 0.038, -0.053), 0.052, 0.074, 7))
        o.set(WAKE, gasket((k * 0.216, -0.004, -0.053), 0.041, 0.029, 7))
    return o.freeze()


def drone(c, j):
    d = c.span
    t = c.t - 115.0
    side = -1.0 if j % 2 == 0 else 1.0
    arrival = smooth(-0.83, 0.91 + j * 0.173, t)
    retreat = 1.71 if side > 0.0 else 0.0
    scatter = smooth(10.49 + j * 0.197 - retreat, 12.789 + 0.21 * j - retreat, d)
    stun = 0.123 * sin(3.43 * t + 1.86 * j) + 0.037 * cos(7.617 * t + j)
    # Pair one watches the advancing seam. Pair two swap altitude at each
    # weld, then the third pair catches the two pieces arriving from the east.
    if j < 2:
        x = 1.369 + 0.137 * sin(6.7 * t + j * 0.614)
        y = (1.176 if j == 0 else -0.319) + stun + 0.223 * cos(3.61 * t + 1.266 * j)
        z = side * ((1.791 if j == 0 else 1.363) + 0.297 * sin(3.898 * t + 1.067 * j))
    elif j < 4:
        x = 2.667 + 0.86 * sin(1.476 * t + 0.671 * j)
        y = 0.483 + stun + 0.711 * cos(1.294 * t + 2.611 * j)
        z = side * (1.411 + 0.416 * sin(1.376 * t + j))
    else:
        x = 4.36 + 0.63 * sin(t * 1.813)
        y = 1.21 + 0.53 * sin(t * 2.613 + j * 0.916)
        z = side * (1.53 + 0.67 * cos(t * 1.616 + j * 0.747))
    x = min(KEYSTONE + (0.69 if j >= 2 else 0.0), d + x)
    y -= 3.13 * (1.0 - arrival)
    z = z - 5.31 * (1.0 - arrival)
    if side > 0.0:
        y -= scatter * 5.979
        z += 0.717 * scatter
    else:
        y += scatter * (1.241 + j * 0.846)
        z -= 22.83 * scatter
    x += scatter * (j * 1.981 - 4.913)
    focus = min(KEYSTONE, d + 0.976)
    aim = atan2(focus - x, -z)
    tilt = atan2(y - 0.046, max(0.61, sqrt((focus - x) ** 2 + z * z)))
    size = [0.824, 0.814, 0.873, 0.707, 0.586, 0.566][j]
    return (
        T(x, y, z)
        @ Y(aim)
        @ X(tilt + 0.046 * sin(8.0 * t + j))
        @ Z(0.213 * sin(t * 4.77 + j))
        @ S(size * smooth(-0.76, 0.23, arrival))
    )


def swarm(s):
    for j in range(6):
        with s.scope(lambda c, j=j: drone(c, j)):
            install(s, weaver(), palette={ENAMEL: [ENAMEL, WHITE, SLATE][j // 2]})
        if j < 2:
            # The clamp lights stay on the tips of the gimbal as it banks.
            # A pair of fine laser filaments converges on a real seam.
            for jaw in (-1.0, 1.0):

                def weld(c, j=j, jaw=jaw):
                    d = c.span
                    side = j * 2.0 - 1.0
                    i = max(0, min(JOINT, int((d + 0.303 - BEGIN) / PITCH) + 1))
                    pose = fold(c, i, side)
                    spot = (pose @ v([-0.171 * jaw, 0.008, 0.804, 1.0]))[:3]
                    tip = (drone(c, j) @ v([jaw * 0.066, -0.232, 0.424, 1.0]))[:3]
                    pulse = 0.497 + 0.503 * cos((address(i)[1] - d) * tau / PITCH)
                    strength = smooth(0.647, 1.213, d) * smooth(
                        9.06 if j else 10.926, 8.67 if j else 10.66, d
                    )
                    return bar(tip, spot, max(0.00001, 0.0031 * strength * (0.216 + 0.784 * pulse)))

                s.add(drum(5, 0.0), weld, ARC)
    rng = np.random.default_rng(81462)
    for j in range(7):
        n = 4 + j % 3
        points = rng.uniform((-1.4, -0.673, -1.8), (1.4, 0.571, 1.8), (n, 3))
        sizes = rng.uniform(0.541, 1.076, n)

        def flock(c, j=j):
            t = c.t - 115.0
            d = c.span
            a = (j / 7.0) * tau + 0.819 * t
            wake = 1.0 - smooth(-0.7, 1.63 + j * 0.49, t)
            breach = smooth(6.41 + j * 0.443, 11.36 + j * 0.116, d)
            x = 6.27 + 0.41 * d + 3.11 * cos(a) + wake * 3.1 * j
            z = -4.18 - 2.67 * sin(a) - wake * 16.81 - breach * 20.997
            y = 0.49 + 1.396 * sin(1.67 * t + 1.713 * j) - wake * 3.727 + breach * (j - 2.3) * 2.1
            # The crews peeling off toward camera-left curve down under
            # the deck. Other workers stay above the pilot's sightline.
            close = smooth(2.44, 0.1, abs(x - d))
            y += close * (2.91 if j >= 4 else -2.167)
            if j in (5, 6):
                y += 1.739 * smooth(3.11, 4.76, t) * smooth(8.91, 7.37, t)
            return T(x, y, z) @ Y(-a) @ Z(0.374 * sin(t * 3.61 + j))

        with s.scope(flock):
            install(s, helper(), series(points, sizes, points[:, 0] * 0.37))


@lru_cache(None)
def linkage():
    # Normalized along Y so the same die can be mounted between either pair
    # of pivots. The outer and inner plates surround a brass pressure cylinder.
    o = Parts()
    rail = [
        (-0.116, -0.03),
        (-0.183, 0.091),
        (-0.143, 0.39),
        (-0.111, 0.916),
        (-0.079, 1.0),
        (0.079, 1.0),
        (0.147, 0.774),
        (0.193, 0.067),
        (0.124, -0.03),
    ]
    for sign in (-1.0, 1.0):
        m = T(z=sign * 0.147)
        o.set(ENAMEL, solid(rail, 0.074).place(m))
        o.set(SLATE, box((0.0, 0.47, sign * 0.187), (0.107, 0.641, 0.027), 0.073))
        o.set(EDGE, box((0.0, 0.628, sign * 0.212), (0.027, 0.307, 0.044), 0.025))
        for j in range(4):
            o.set(
                PIN,
                box((0.0, 0.206 + 0.066 * j, sign * 0.214), (0.141, 0.021, 0.027), 0.0, Z(-0.31)),
            )
    o.set(NICKEL, gasket((0.0, 0.26, 0.0), 0.106, 0.42, 13))
    o.set(HYDRAULIC, gasket((0.0, 0.649, 0.0), 0.081, 0.561, 12))
    o.set(WHITE, gasket((0.0, 0.477, 0.0), 0.134, 0.071, 16))
    o.set(ICE, gasket((0.0, 0.519, 0.0), 0.117, 0.026, 14))
    o.set(
        WEAVE,
        ribbon(
            [
                (-0.157, 0.043, 0.0),
                (-0.217, 0.263, 0.0),
                (-0.234, 0.467, 0.0),
                (-0.191, 0.674, 0.0),
                (-0.139, 0.83, 0.0),
                (-0.123, 0.971, 0.0),
            ],
            0.039,
            7,
        ),
    )
    return o.freeze()


@lru_cache(None)
def pivot():
    o = Parts()
    o.set(SLATE, gasket((0.0, 0.0, 0.0), 0.214, 0.416, 18, X(pi * 0.5)))
    for side in (-1.0, 1.0):
        o.set(CERAMIC, gasket((0.0, 0.0, side * 0.217), 0.186, 0.041, 16, X(pi * 0.5)))
        o.set(BLACK, gasket((0.0, 0.0, side * 0.249), 0.134, 0.04, 16, X(pi * 0.5)))
        o.set(HONEY, hoop_xy((0.0, 0.0, side * 0.269), 0.097, 0.019, 0.01, 18))
        o.set(HYDRAULIC, gasket((0.0, 0.0, side * 0.273), 0.061, 0.041, 8, X(pi * 0.5)))
    return o.freeze()


def boom(c, side):
    """Fixed-link IK for a telescoping line of paired riveting arms. The
    carriers follow the soffit of the completed span below the rail."""
    slide = min(c.span, 10.317)
    phase = (c.span - 0.311) / PITCH + 0.18 * side
    drive = 0.5 + 0.5 * cos(tau * phase)
    withdrawal = 1.0 - smooth(-0.71, 1.134, c.span) + smooth(10.019, 11.611, c.span)
    base = v([slide - 0.33, -0.816 - 4.11 * withdrawal, side * 0.691])
    wrist = v(
        [
            slide + 1.334 + 0.22 * sin(tau * phase),
            -0.423 - 0.617 * drive - 4.39 * withdrawal,
            side * (1.231 + 0.237 * drive),
        ]
    )
    delta = wrist - base
    normal = unit(np.cross(delta, v([0.0, 0.24 * side, 1.0])))
    length = sqrt(max(0.01, 1.32**2 - 0.25 * np.dot(delta, delta)))
    elbow = 0.5 * (base + wrist) + normal * length
    return base, elbow, wrist


def riveter(c, sign):
    wrist = boom(c, sign)[-1]
    d = c.span
    station = (d + 0.303 - BEGIN) / PITCH
    phase = station - np.floor(station)
    i = int(np.floor(station)) + 1
    idle = wrist + v([0.0, 0.366, 0.0])
    if not 0 <= i <= JOINT:
        return wrist, idle
    # A null interval at each end lets the carriage change targets. The
    # polished piston reaches the underside of the actual moving casting.
    active = smooth(0.017, 0.239, phase) * smooth(0.981, 0.753, phase)
    active *= smooth(0.0, 0.941, d) * smooth(10.98, 10.063, d)
    aim = (fold(c, i, sign) @ v([0.036, -0.207, 0.706, 1.0]))[:3]
    return wrist, idle + (aim - idle) * active


def arm(s, sign):
    for j in range(3):

        def place(c, j=j):
            return T(boom(c, sign)[j]) @ S(0.84 if j == 2 else 1.0)

        with s.scope(place):
            install(s, pivot())
    with s.scope(lambda c: bar(*riveter(c, sign), 1.0) @ T(y=-0.5)):
        s.cyl((0.0, 0.234, 0.0), 0.091, 0.476, PEWTER, n=14)
        s.cyl((0.0, 0.463, 0.0), 0.106, 0.081, CERAMIC, n=14)
        s.cyl((0.0, 0.508, 0.0), 0.109, 0.033, GOLD, n=14)
        s.cyl((0.0, 0.726, 0.0), 0.067, 0.487, BRASS, n=12)
        s.cyl((0.0, 0.944, 0.0), 0.081, 0.094, PIN, n=11)
    with s.scope(lambda c: T(riveter(c, sign)[1])):
        s.add(ball(11, 7), S(0.087), PEWTER)
        s.cyl((0.0, 0.036, 0.0), 0.114, 0.037, BLACK, n=15)
        s.cyl((0.0, 0.059, 0.0), 0.119, 0.016, ICE, n=15)
    for j in range(2):

        def move(c, j=j):
            a = boom(c, sign)
            return bar(a[j], a[j + 1], 0.95 if j == 0 else 0.78) @ T(y=-0.5)

        with s.scope(move):
            install(s, linkage(), palette={ENAMEL: WHITE if j else ENAMEL})


def span(s):
    for i in range(BAYS):
        with s.scope(lambda c, i=i: keel(c, i)):
            install(s, spar())
        for sign in (-1.0, 1.0):
            with s.scope(lambda c, i=i, k=sign: fold(c, i, k)):
                install(s, leaf())
        with s.scope(lambda c, i=i: crown(c, i)):
            install(s, railing(False))
        if i % 2 == 0:
            with s.scope(lambda c, i=i: stanchion(c, i)):
                install(s, railing(True, False))
    swarm(s)
    arm(s, -1.0)
    arm(s, 1.0)
    with s.scope(lambda c: T(boom(c, 1.0)[0]) @ T(z=-0.691)):
        s.box((0.0, 0.068, 0.0), (0.556, 0.243, 1.276), WEAVE, 0.107)
        s.box((0.0, 0.211, 0.0), (0.647, 0.211, 0.647), PEWTER, 0.078)
        s.box((0.0, 0.317, 0.0), (0.719, 0.184, 0.427), INSET, 0.074)
        for sign in (-1.0, 1.0):
            s.cyl((0.0, 0.233, sign * 0.343), 0.119, 0.414, BRASS, X(pi * 0.5), 14, 0.037)
            s.cyl((0.0, 0.233, sign * 0.492), 0.134, 0.071, BLACK, X(pi * 0.5), 14, 0.037)
            s.cyl((0.0, 0.233, sign * 0.523), 0.138, 0.023, ICE, X(pi * 0.5), 14, 0.037)
    rng = np.random.default_rng(8671)
    count = 132
    s.add(ball(5, 3), np.tile(I, (count, 1, 1)), FILINGS, extra=rng.random((count, 4)))


def looking_glass(s):
    """A real opening behind the portico holds a second, mirrored performance.
    The glass is coated in the lens, after reflections and depth have resolved.
    The vertical jamb is wide enough to occlude the mirrored walker on exit.
    """
    # Each bronze-edged shutter rolls into the cast lintel. The mirrored
    # walker is already performing behind the closed gate before it opens.
    nacre = mat("386779", 0.413, 0.326, 0.0, 0.051, 357)
    for i in range(19):

        def slide(c, i=i):
            y = 0.126 + 0.168 * i + 3.29 * smooth(125.41, 126.49, c.t)
            return T(0.0, min(y, 3.396), -1.465)

        with s.scope(slide):
            s.box((0.0, 0.0, 0.0), (7.752, 0.17, 0.072), nacre, 0.018)
            s.box((0.0, -0.077, 0.041), (7.747, 0.008, 0.014), BRASS, 0.0)
            for x in (-3.472, -2.937, 2.937, 3.472):
                s.box((x, 0.0, 0.042), (0.019, 0.151, 0.02), EDGE, 0.0)
            if not i:
                s.box((0.0, 0.0, 0.039), (7.748, 0.068, 0.041), EDGE, 0.007)
                s.box((0.0, 0.0, 0.063), (7.747, 0.017, 0.021), ICE, 0.0)
    # Solid floor under the apparent reflection, in the same world as the
    # clone. A gilded reveal is the visible boundary of the glass.
    s.box((0.0, -0.223, -2.812), (8.691, 0.443, 3.147), ROAD, 0.006)
    s.box((0.0, 0.051, -1.591), (8.717, 0.103, 0.344), INSET, 0.031)
    s.box((0.0, 0.094, -1.417), (8.711, 0.017, 0.024), EDGE, 0.0)
    s.box((0.0, 0.034, -1.398), (8.714, 0.017, 0.039), LUMEN, 0.0)
    s.box((0.0, -0.081, -1.364), (8.761, 0.146, 0.153), WHITE, 0.011)
    s.box((0.0, 3.362, -1.67), (9.231, 0.417, 1.046), INSET, 0.073)
    s.box((0.0, 3.155, -1.207), (9.17, 0.086, 0.127), EDGE, 0.011)
    s.box((0.0, 3.231, -1.181), (9.14, 0.046, 0.148), ICE, 0.011)
    s.box((0.0, 3.718, -1.614), (9.641, 0.477, 2.343), WHITE, 0.046)
    s.box((0.0, 4.141, -1.737), (9.881, 0.397, 2.677), BRASS, 0.051)
    for k in (-1.0, 1.0):
        x = k * 4.289
        # The glass returns into a shadowed dado before the edge-lit column.
        s.box((x, 1.773, -1.978), (1.002, 3.569, 1.517), SLATE, 0.073)
        s.box((x, 1.81, -1.432), (0.793, 3.631, 0.651), INSET, 0.031)
        s.box((x - 0.433 * k, 1.703, -1.379), (0.047, 3.396, 0.213), BRASS, 0.019)
        # A stepped metal rebate holds the glass inside the jamb. It also
        # covers the last reflected heel for the full shutter at 129 s.
        s.box((x - 0.51 * k, 1.613, -1.388), (0.094, 3.171, 0.186), BLACK, 0.033)
        s.box((x - 0.549 * k, 1.613, -1.294), (0.016, 3.16, 0.023), EDGE, 0.039)
        s.box((x - 0.561 * k, 0.139, -1.391), (0.137, 0.279, 0.193), SLATE, 0.073)
        s.box((x - 0.561 * k, 0.273, -1.39), (0.141, 0.021, 0.201), BRASS, 0.067)
        s.box((x - 0.39 * k, 1.703, -1.302), (0.023, 3.392, 0.079), ICE, 0.019)
        s.box((x - 0.358 * k, 1.703, -1.193), (0.074, 3.414, 0.263), BLACK, 0.03)
        s.cyl((x + 0.094 * k, 1.683, -1.313), 0.276, 3.366, CINNABAR, n=24)
        for j in range(13):
            theta = (0.09 + 0.82 * j / 12.0) * pi
            u, w = x + 0.094 * k + 0.296 * cos(theta), -1.313 + 0.296 * sin(theta)
            s.cyl((u, 1.681, w), 0.026, 3.384, BRASS, n=9, b=0.0)
            if j in (3, 5, 6, 8, 10):
                s.cyl((u, 1.681, w + 0.021), 0.011, 3.013, LUMEN, n=7, b=0.0)
        for y in (0.139, 0.244, 2.867, 3.067, 3.19):
            s.cyl((x + 0.094 * k, y, -1.313), 0.363, 0.079, EDGE, n=24)
            s.cyl((x + 0.094 * k, y + 0.061, -1.313), 0.347, 0.027, BLACK, n=24)
        s.box((x + 0.411 * k, 1.73, -1.817), (0.337, 3.477, 0.943), WHITE, 0.143)
        for z_ in (-1.634, -1.78, -2.024):
            s.box((x + 0.574 * k, 1.73, z_), (0.071, 3.534, 0.077), BRASS, 0.084)
        # Clamps on the long plate of glass, including the two socket heads.
        for y in (0.247, 1.109, 2.19, 2.981):
            s.box((x - 0.59 * k, y, -1.497), (0.361, 0.064, 0.116), PEWTER, 0.086)
            for dx in (0.52, 0.693):
                s.cyl((x - k * dx, y, -1.438), 0.019, 0.026, EDGE, X(pi * 0.5), 9, 0.019)
        for j in range(12):
            s.box((x - k * (0.611 + 0.057 * j), 0.174, -1.507), (0.009, 0.067, 0.016), BRASS, 0.0)
    # Reflected floor flanges align across the gap. A very fine central
    # expansion joint tells the eye which plane carries the reflection.
    s.box((0.246, 1.611, -1.524), (0.024, 3.041, 0.027), NICKEL, 0.0)
    s.box((0.262, 1.611, -1.52), (0.004, 3.041, 0.038), EDGE, 0.0)
    for i in range(-5, 6):
        s.box((0.69 * i + 0.147, 0.002, -2.937), (0.009, 0.004, 2.76), SLATE, 0.0)
    for k in (-1.0, 1.0):
        s.box((0.0, 0.002, -3.04 + k * 0.811), (8.637, 0.004, 0.031), BRASS, 0.0)

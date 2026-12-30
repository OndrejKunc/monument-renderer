"""Cross section of the orbital scanner. Dimensions in metres.

The circular rails, copper windings, calibration teeth and scanner heads are
individually resolved in both the depth and light passes. The transfer plane
is yawed towards the incoming camera. Its equation in transfer_lens matches
the pose of this gantry including the forward offset from the landing heel.
"""

from functools import lru_cache
from math import cos, sin, pi, tau
import numpy as np

from monument.geometry import surface, cube, mat
from monument.space import T, S, X, Y, Z, smooth, v

GOLD = mat("cf9451", 0.86, 0.26, 0, 0.146, 481)
TUNGSTEN = mat("45596b", 0.819, 0.331, 0, 0.197, 481)
IVORY = mat("dae3db", 0.61, 0.268, 0, 0.151, 481)
CARBON = mat("171f28", 0.761, 0.39, 0, 0.261, 481)
AQUA = mat("91f5ff", 0.377, 0.19, 2.13, 0.027, 482)
HOT = mat("ffb860", 0.318, 0.227, 3.717, 0.024, 483)
COLD = mat("3869c3", 0.488, 0.23, 1.211, 0.045, 482)


@lru_cache(maxsize=256)
def rim(start, end, radius, w, depth, n=180):
    # A closed bevel profile around the X axis, theta=0 at the zenith.
    angle = np.linspace(start, end, n + 1)[:, None]
    profile = v(
        [
            [-0.837, -1.0],
            [0.817, -1.0],
            [1.0, -0.757],
            [1.0, 0.817],
            [0.726, 1.0],
            [-0.836, 1.0],
            [-1.0, 0.82],
            [-1.0, -0.781],
        ]
    )
    r = radius + 0.5 * w * profile[None, :, 1]
    return surface(
        0.5 * depth * profile[None, :, 0], r * np.cos(angle), r * np.sin(angle), closed=True
    )


def hoop(s, extent, r, w, d, x, finish, n=180):
    s.add(rim(*extent, r, w, d, n), T(x), finish)


def stator(s):
    # The near quarter is open to see the last step and the bowed head.
    arc = (-pi - 0.623, 0.654)
    hoop(s, arc, 1.538, 0.187, 0.219, 0, CARBON)
    for side in (-1, 1):
        for r, w, d, x, m in (
            (1.626, 0.016, 0.049, 0.107, GOLD),
            (1.596, 0.034, 0.031, 0.116, IVORY),
            (1.477, 0.051, 0.041, 0.108, TUNGSTEN),
            (1.455, 0.01, 0.058, 0.116, AQUA),
            (1.508, 0.009, 0.041, 0.109, GOLD),
            (1.562, 0.007, 0.063, 0.107, COLD),
            (1.419, 0.013, 0.087, 0.033, HOT),
            (1.431, 0.007, 0.087, 0.017, CARBON),
        ):
            hoop(s, arc, r, w, d, x * side, m)
        # One comb per side so the blades share their draw call.
        for i in range(24):
            a = arc[0] + (arc[1] - arc[0]) * i / 24
            lo, hi = a + 0.0032, a + (arc[1] - arc[0]) / 24 - 0.0032
            hoop(s, (lo, hi), 1.566, 0.113, 0.048, 0.141 * side, IVORY if i % 6 else GOLD, 11)
            hoop(s, (lo + 0.011, hi - 0.066), 1.539, 0.008, 0.031, 0.16 * side, CARBON, 6)
            hoop(s, (lo + 0.016, hi - 0.043), 1.584, 0.007, 0.031, 0.16 * side, AQUA, 6)
        for k, r, w in ((0, 1.412, 0.041), (1, 1.663, 0.079)):
            rows = []
            for j, a in enumerate(np.linspace(*arc, 321)):
                rows.append(
                    X(a)
                    @ T(0.044 * side, r, 0.0)
                    @ S(0.139, w * (0.91 + 0.387 * (j % 8 == 0)), 0.0068)
                )
            s.add(cube(0.054, 1), v(rows), GOLD if not k else TUNGSTEN)
    for a in arc:
        with s.scope(X(a) @ T(0, 1.554, 0)):
            s.box((0, 0, 0), (0.394, 0.271, 0.317), CARBON, 0.167)
            s.box((0, -0.077, 0), (0.419, 0.073, 0.278), GOLD, 0.136)
            s.box((0, -0.134, 0), (0.332, 0.121, 0.189), TUNGSTEN, 0.117)
            s.box((0, -0.193, 0), (0.271, 0.041, 0.097), AQUA, 0.086)
            for k in (-1, 1):
                for i, (r, x, m) in enumerate(
                    (
                        (0.121, 0.194, TUNGSTEN),
                        (0.094, 0.214, CARBON),
                        (0.077, 0.223, GOLD),
                        (0.066, 0.234, CARBON),
                        (0.033, 0.251, HOT),
                    )
                ):
                    s.cyl((k * x, 0.039, 0.0), r, 0.025, m, Z(pi / 2), 40)


def rotor(s, side):
    r = 1.414 if side == 1 else 1.318
    with s.scope(
        lambda c: (
            T(
                side
                * (
                    0.174
                    + 0.178 * (1.0 - smooth(154.7, 157.29, c.t))
                    + 0.264 * smooth(157.49, 159.26, c.t)
                )
            )
            @ X(side * (0.517 * (c.t - 157.0) + 1.57 * smooth(156.28, 158.17, c.t)))
        )
    ):
        hoop(s, (0, tau), r, 0.017, 0.043, 0, GOLD if side > 0 else TUNGSTEN, 252)
        hoop(s, (0, tau), r - 0.023, 0.004, 0.016, 0, AQUA if side < 0 else HOT, 252)
        for i in range(9):
            a = tau * i / 9.0
            hoop(s, (a, a + 0.47), r + 0.028, 0.056, 0.067, 0, CARBON, 32)
            hoop(s, (a + 0.009, a + 0.471), r + 0.041, 0.016, 0.084, 0, GOLD, 32)
            hoop(s, (a + 0.029, a + 0.267), r + 0.013, 0.008, 0.081, 0, AQUA, 16)
            for j in range(6):
                s.add(
                    cube(0.066, 1),
                    X(a + 0.51 + j * 0.028) @ T(0.0, r + 0.01, 0) @ S(0.096, 0.074, 0.009),
                    IVORY,
                )
        for i in range(3):
            with s.scope(X(tau * i / 3 + 0.418) @ T(0, r, 0)):
                s.box((0, 0.079, 0), (0.137, 0.121, 0.123), IVORY, 0.106)
                for k in (-1, 1):
                    s.box((k * 0.071, 0.081, 0), (0.019, 0.087, 0.105), CARBON, 0.142)
                    s.box((k * 0.079, 0.093, 0), (0.014, 0.019, 0.071), AQUA, 0.12)


def footing(phase, hit):
    """Lock the upper face to the same contact as the fitted heel and toe."""
    dt = phase - hit
    ready = smooth(-1.61, -0.108, dt)
    release = smooth(2.24, 4.27, dt)
    side = 1 if hit % 2 == 0 else -1
    if ready == 0 or release == 1:
        return T(0, -5103, 0)
    fold = 1.0 - ready
    rise = 1.0 - smooth(-1.47, -0.063, dt)
    return (
        T(
            0.389 - 0.68 * dt + 0.15 * fold,
            -0.653 * rise - 0.419 * release,
            side * (0.071 + 0.18 * fold + 0.16 * release),
        )
        @ Z(-0.71 * fold + 0.47 * release)
        @ Y(side * (0.46 * fold - 0.34 * release))
        @ S(max(0.001, ready * (1.0 - release)))
    )


def causeway(s, name):
    """Her feathers hold his weight until his sole reaches the steel deck.
    Contact 290 ends just before the first full-width tread of the scanner.
    """
    from monument.geometry import join
    from sibyl import feather

    quills = {k: join(*(feather(j, k) for j in range(12))) for k in (-1, 1)}
    pearl = mat("436faf", 0.57, 0.14, 0.127, 0.04, 494)
    spark = mat("71efff", 0.67, 0.24, 0.28, 0.043, 492)
    trim = mat("ebb159", 0.76, 0.21, 0, 0.041, 491)
    for hit in range(271, 291):
        if (name == "meadow" and hit > 274) or (name == "threshold" and hit < 289):
            continue
        with s.scope(lambda c, h=hit: footing(c.step, h), parent=0):
            # A single curved keel with an articulated fan of grip vanes.
            # The hinge carries the fluted feathers all the way to the sole.
            s.box((0, -0.026, 0), (0.39, 0.027, 0.043), trim, 0.2)
            for i in range(-5, 6):
                length = 0.086 + 0.141 * cos(0.233 * i)
                s.box(
                    (i * 0.034, -0.008, 0),
                    (0.031, 0.017, length),
                    IVORY if i % 2 else TUNGSTEN,
                    0.18,
                )
                s.box(
                    (i * 0.034, -0.023, 0),
                    (0.027, 0.013, length * 0.961),
                    trim if i % 3 == 0 else CARBON,
                    0.18,
                )
            for k in (-1, 1):
                for i in range(-5, 6):
                    z = k * (0.047 + 0.071 * cos(0.233 * i))
                    s.box((i * 0.034, -0.009, z), (0.031, 0.017, 0.01), spark, 0.19)
                for i in (-1, 1):
                    s.link((0.161 * i, -0.023, 0.036 * k), (0, -0.045, 0.102 * k), 0.009, trim)
                s.cyl((0, -0.042, 0.067 * k), 0.029, 0.113, CARBON, X(pi / 2), 28)
                s.cyl((0, -0.042, 0.121 * k), 0.026, 0.018, trim, X(pi / 2), 28)
                s.cyl((0, -0.042, 0.133 * k), 0.017, 0.009, spark, X(pi / 2), 20)

                def arch(c, h=hit, k=k):
                    age = c.step - h
                    loading = sin(pi * smooth(-0.21, 0.64, age))
                    bank = (
                        0.23
                        + 0.47 * loading
                        + 0.99 * smooth(-0.16, -1.49, age)
                        + 0.94 * smooth(1.48, 3.54, age)
                    )
                    return (
                        T(0.004, -0.046, k * 0.06)
                        @ X(k * bank)
                        @ Y(-pi / 2)
                        @ X(pi / 2)
                        @ S(1.37, 1.12, 0.86)
                    )

                with s.scope(arch):
                    s.add(quills[k], surf=pearl)
                    for j in range(5):
                        y = 0.023 - 0.014 * j
                        s.link(
                            (k * 0.019, 0.0, 0.0),
                            (k * 0.103, 2 * y + 0.012, -0.019 + 0.013 * j),
                            0.0064,
                            trim,
                        )


def instrument(s):
    def locate(c):
        if c.t < 148.7 or c.t > 165.0:
            return T(0, -5103, 0)
        open_ = smooth(149.16, 153.07, c.t)
        # As the traveller drifts away the empty shell stays on its seat.
        # Keep the entire instrument in the same frame as the shell until
        # it has gone behind both camera gates.
        return T(0.378 + 0.68 * (296.083 - c.step), 1.091 - 5.0 * (1.0 - open_), 0) @ Y(0.437)

    with s.scope(locate, parent=0):
        stator(s)
        rotor(s, 1)
        rotor(s, -1)
        # The steel bridge holding the inert body arrives from below.
        for j in range(14):

            def seat(c, j=j):
                active = smooth(152.44 + 0.257 * j, 153.65 + 0.257 * j, c.t)
                return (
                    Y(-0.437)
                    @ T(-3.77 + 0.289 * j, -1.137 - 4.3 * (1.0 - active), 0)
                    @ Z(-1.36 * (1.0 - active))
                )

            with s.scope(seat):
                s.box((0.0, -0.044, 0.0), (0.286, 0.148, 0.91), CARBON, 0.047)
                s.box((0.0, 0.026, 0.0), (0.282, 0.041, 0.846), TUNGSTEN, 0.062)
                for k in (-1, 1):
                    s.box(
                        (0.0, 0.018, k * 0.444),
                        (0.272, 0.034, 0.033),
                        HOT if j % 3 == 0 else GOLD,
                        0.116,
                    )
                    s.box((0.0, -0.079, k * 0.456), (0.217, 0.068, 0.018), IVORY, 0.084)
                    s.box((0.0, -0.075, k * 0.471), (0.103, 0.018, 0.011), AQUA, 0.103)
        with s.scope(Y(-0.437)):
            for k in (-1, 1):
                s.box((-1.891, -1.257, k * 0.317), (3.987, 0.111, 0.106), TUNGSTEN, 0.081)

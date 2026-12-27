"""Two robot arms weld the shoulder retainers. The optical head is seated in a
keyed gimbal before the clamps can open, then the line can start moving again.
"""

from edit import Shot, orbit, camera
from manipulator import *
from robots import lights


def arc_radiance(t, side):
    # The electrical discharge flickers faster than the shutter. Modulate
    # only the resolved envelope of each arc, in its own phase. Unfiltered
    # harmonics at 41 and 20 Hz used to beat across the frame at 60 fps.
    dt = t - WELD_START
    f = 1.617 * side
    pool = 0.058 * sin(dt * 15.709 + f) + 0.036 * sin(
        dt * 28.477 - 0.73 * f + 0.611 * sin(4.5 * dt + side)
    )
    tip = 0.011 * cos(dt * 65.67 + f) + 0.012 * sin(dt * 82.316 + 0.72 * cos(12.11 * dt - f))
    return open_arc(t) * (0.79 + pool + tip)


def furnace(c):
    t = c.t
    u = c.u
    tall = c.tall
    x = index(t)
    shine = (arc_radiance(t, -1), arc_radiance(t, 1))
    on = smooth(137.219, 137.381, t)
    hot = smooth(134.87, 135.067, t) * (1 - smooth(136.093, 136.787, t))
    macro = c.name == "plasma"
    reveal = c.name == "pair"
    lights(c, x, reveal)
    c.type = 389.0
    c.aux[1] = [0.99, on, 0.0, 0.68 + 0.32 * on]
    c.aux[2] = [*circle(t, -1), shine[0]]
    c.aux[3] = [*circle(t, 1), shine[1]]
    c.aux[4] = [x, smooth(WELD_START - 0.061, WELD_END + 0.053, t), hot, 0.0]
    c.key = (1.61, 3.126, 6.17)
    c.spots = []
    c.exposure = 0.613 + 0.136 * on
    c.ambient = 0.411
    c.probe = (3, 0.414, 0.161)
    c.bloom = 0.907
    c.rays = 0.02
    c.fog = (0.017, 0.041, 0.087)
    c.density = 0.013
    c.lamp(0, (-1.831 + x, 1.474, 2.117), (4.469, 6.377, 10.48), 0.716, 0.001)
    c.lamp(1, (2.27 + x, 0.64, -1.873), (15.13, 5.72, 2.79), 0.37, 0.003)
    c.shade(0, 0.676, (x, -0.811, 0.0), 3.7)
    if macro or reveal or c.name == "presshead":
        mag = 0.76 if macro else 1.274
        for i, k in enumerate((-1, 1)):
            at = circle(t, k)
            c.lamp(
                2 + i,
                at + v((k * 0.049, 0.013, 0.141)),
                v([0.194, 0.671, 1.94]) * mag * shine[i],
                0.109,
                0.002,
            )
        c.lamp(4, (-4.871, 1.861, -3.711), (19.461, 29.187, 43.72), 0.811, 0.003)
        c.lamp(5, (4.71, -1.676, 3.411), (13.177, 6.714, 3.268), 0.482, 0.001)
    if macro:
        tip = circle(t, -1)
        st = ((-1.119, -1.621, 2.716), tip, 36.31 if tall else 21.74, -11.0)
        en = ((-1.763, -2.171, 3.638), tip, 31.0 if tall else 22.31, 0.0)
        camera(
            c,
            st,
            en,
            u,
            shift=(0.0, 0.042 if tall else 0.134),
            near=0.008,
            far=127.0,
            aperture=0.031,
        )
        c.shadow = (*joint(-1), 1.481)
        c.exposure = 0.44
        c.bloom = 0.791
        c.shade(2, 0.611, tip, 0.671)
    elif reveal:
        # Open up to reveal both articulated welding cells.
        eye1 = (-2.731, -2.444, 14.18) if tall else (-6.22, -1.647, 11.418)
        eye2 = (1.513, 1.461, 20.511) if tall else (2.79, 1.671, 15.77)
        st = (eye1, (0.0, -2.171, 0.617), 69.0 if tall else 33.67, -4.0)
        en = (eye2, (0.0, -1.671, 0.511), 62.0 if tall else 37.11, 1.0)
        camera(c, st, en, u, aperture=0.116, near=0.044, far=177.0)
        c.shadow = (0, -1.847, 0, 9.117)
        c.lamp(0, (-3.331, 4.163, 4.116), (27.3, 36.31, 55.73), 1.171, 0.001)
        c.lamp(1, (1.714, 4.178, -3.411), (45.83, 24.31, 13.114), 0.98, 0.001)
        c.lamp(5, (6.784, 1.312, 4.617), (28.196, 14.83, 4.411), 0.821, 0.001)
        c.shade(1, 0.51, (0.0, -0.07, 0.0), 6.47)
    elif c.name == "presshead":
        st = ((3.317, 0.076, 4.266), (0.136, 0.04, -0.11), 63.0 if tall else 46.14, -4.0)
        en = ((3.861, -0.916, 4.271), (0.063, -0.614, -0.047), 58.0 if tall else 38.0, 2.1)
        camera(c, st, en, u, aperture=0.107, near=0.024, far=171.0)
        c.focus -= 0.611
        c.shadow = (0.0, -0.2, 0.0, 4.131)
        c.shade(1, 0.64, (0, 0.0, 0.0), 2.73)
    else:
        orbit(
            c,
            (0, -0.416, 0.172),
            (0, -0.621, 0.277),
            (-4.0, 36.0),
            (4.241, 7.77),
            (-0.229, -1.441),
            (56.1, 48.1) if tall else (26.77, 32.13),
            (0.0, -3.811),
            aperture=0.084,
            far=217.0,
        )
        c.eye[0] += x
        c.target[0] += x
        c.focus -= 0.676
        c.shadow = (x, 0.0, 0.0, 4.18)
        c.shade(1, 0.64, (x, 0.0, 0.0), 3.12)
        c.lamp(4, (x + 1.761, 2.116, 1.717), v((1.28, 1.61, 2.134)) * on, 0.513, 0.0)
        c.lamp(
            5,
            (x - 1.377, 0.871, -1.841),
            v((19.14, 9.31, 3.67)) * smooth(138.39, 139.176, t),
            0.37,
            0.014,
        )


cut_y = (
    [
        Shot(134.94, "plasma", workcell, furnace, 15, 0.381),
        Shot(135.543, "pair", workcell, furnace, 14, 0.418),
        Shot(136.218, "presshead", workcell, furnace, 13, 0.439),
        Shot(137.23, "alive", workcell, furnace, 13, 0.43),
    ],
    139.18,
)

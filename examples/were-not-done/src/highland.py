"""Across the viaduct. Rock, pine and a long trail of condensate in a glen at dawn."""

from pacific import *
from glenway import viaduct, hills, shoulder


def highland(small=False):
    s = train(small)
    viaduct(s)
    hills(s)
    return s


def driver_detail(small=False):
    s = train(small, True)
    viaduct(s)
    shoulder(s)
    return s


def glen(c):
    k = int(c.tall)
    u = c.u
    x = mile(c.t)
    evening(c, 0.117)
    c.key = (6.777, 4.797, 2.833)
    c.sun = (0.31, 0.282, -0.86)
    c.sky = (0.041, 0.093, 0.162)
    c.horizon = (0.937, 0.665, 0.436)
    c.ambient = 0.813
    c.env = 0.704
    c.type = 31.0
    track = train_pose(x, 1.497)

    def world(p):
        return track[:3, :3] @ v(p) + track[:3, 3]

    c.aux[0, :3] = world((5.822, 4.288, 0.0))
    c.aux[0, 3] = 1.76
    c.aux[1] = [track[0, 0], track[2, 0], x, 1 / R]
    c.probe = (4, 0.561, 0.271)
    c.yaw = 0.29
    c.contrast = 1.092
    c.reflections = 0.331
    c.cloud = 1.293
    c.fog = (0.321, 0.376, 0.49)
    c.density = 0.00133
    c.bloom = 0.746
    c.rays = 0.134
    c.exposure = 0.659
    c.shadow = (x + 1.91, 2.312, 0.0, 13.0)
    for j, side in enumerate((-1, 1)):
        c.lamp(j, world((7.428, 1.881, side * 1.051)), (5.367, 3.171, 1.447), 0.109, 0.073)
    if c.name == "driver":
        camera(
            c,
            ((0.631, 0.672, 2.931 + 1.835 * k), (-0.721, 1.085, 0.947), 43.0, 2.746),
            ((3.087, 1.026, 3.174 + 1.913 * k), (1.931, 1.169, 1.142), 37.41, -2.61),
            aperture=0.008,
            near=0.107,
        )
        c.aux[0, 3] = 0.483
        c.sun = (0.619, 0.43, 0.513)
        c.key = (5.034, 3.175, 1.83)
        c.shadow = (x + 1.47, 1.43, 0.0, 5.076)
        c.cloud = 0.914
    elif c.name == "piston":
        camera(
            c,
            ((8.36, 0.6, 3.547 + 2.71 * k), (4.862 - 0.026 * k, 1.51, 0.77), 34.31, 4.719),
            ((10.22, 0.987, 7.44 + 3.18 * k), (3.36 + 0.723 * k, 2.069, 0.18), 32.18, -0.54),
            aperture=0.03,
            near=0.124,
        )
        c.sun = (0.671, 0.384, 0.64)
        c.key = (5.481, 3.713, 2.372)
    elif c.name == "pacific":
        camera(
            c,
            (
                (15.341 + 6.6 * k, 1.334, 3.67 + 1 * k),
                (4.71 + 1.031 * k, 2.451, 0.031),
                35.47,
                -3.3,
            ),
            (
                (11.69 + 5.33 * k, 2.94, 9.777 + 6.72 * k),
                (2.746 + 1.781 * k, 2.38, 0.0),
                28.96 + 4.361 * k,
                2.75,
            ),
            aperture=0.062,
            near=0.23,
        )
    elif c.name == "railway":
        # The track reaches the far pier in the same screen direction as the
        # tracking shot. A lower axis opens daylight under the arch.
        camera(
            c,
            (
                (29.558 + 14 * k, -5.616 - 2 * k, 26.414 + 11 * k),
                (-1.738 + 3.46 * k, 1.396 - 0.416 * k, 0.13),
                24.321 + 6 * k,
                1.681,
            ),
            (
                (23.526 + 11 * k, -12.813, 43.876 + 16 * k),
                (-4.793 + 5.881 * k, -0.186, 0.746),
                27.731 + 4.4 * k,
                -1.301,
            ),
            aperture=0.071,
            near=0.427,
        )
        c.shadow = (x - 8.0, -6.64, 0.0, 83.0)
        c.sun = (-0.353, 0.297, -0.837)
        c.key = (7.11, 4.963, 2.911)
        c.fog = (0.389, 0.41, 0.476)
        c.cloud = 1.189
        c.density = 0.000847
    else:
        c.key = (7.66, 5.441, 3.019)
        c.sun = (-0.791, 0.254, -0.56)
        c.cloud = 1.224
        c.density = 0.000932
        c.fog = (0.414, 0.421, 0.487)
        c.shadow = (x - 16.0, -8.51, 0.0, 116.0)
        camera(
            c,
            (
                (79.0 + 22 * k, 17.1 + 9 * k, 41.0 + 5 * k),
                (-15.0 + 10 * k, 1.214, 0.0),
                23.14 + 7 * k,
                -2.27,
            ),
            (
                (94.0 + 21 * k, 36.27 + 7 * k, 68.0 + 12 * k),
                (-29.0 + 19 * k, -2.45, 6.8),
                26.3 + 2.72 * k,
                1.242,
            ),
            aperture=0.154,
            near=0.669,
        )
    c.eye = world(c.eye)
    c.target = world(c.target)
    sx, sy, sz, r = c.shadow
    c.shadow = (*world((sx - x, sy, sz)), r)
    c.far = 14350.0


cut_k = (
    [
        Shot(57.45, "driver", driver_detail, glen, 18, 0.312),
        Shot(58.074, "piston", highland, glen, 12),
        Shot(58.801, "pacific", highland, glen, 12),
        Shot(60.43, "railway", highland, glen, 11),
        Shot(61.193, "crossing", highland, glen, 10),
    ],
    62.555,
)

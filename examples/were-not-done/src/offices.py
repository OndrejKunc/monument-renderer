"""The metal package becomes an enamel plaque. First the individual windows, then entire floors."""

from city import *
from edit import *
from bureaux import *
from functools import partial


def rooms_close(small=False):
    return birdseye_court(True, small)


def rotunda(small=False):
    s = birdseye_court(False, small)
    from hemicycle import precinct

    precinct(s)
    return s


def die_to_facade(tall):
    # Rotate +Y to the plaque normal +Z. Camera up is defined relative to the world
    # vertical, so roll has to be transported along with the eye, not copied as a number.
    change = X(pi * 0.5)[:3, :3]
    eye = v((-0.4099132, 7.116187, 1.7429181) if tall else (-0.3249262, 5.6944895, 1.3815602))
    target = v((0.0, 0.25766683, 0.0))
    scale = 1.47 / 0.611
    pivot = v((0.0, level, panelDepth + 0.007))
    origin = v((0.0, 0.36076, 0.0))
    e = pivot + scale * (change @ (eye - origin))
    p = pivot + scale * (change @ (target - origin))
    ax = change @ axes(eye - target, -5.12894361922 * rad)[0]
    tx, ty, _ = axes(e - p)
    roll = atan2(np.dot(ty, ax), np.dot(tx, ax)) / rad
    return e, p, 36.902680533 if tall else 29.283730304, roll


# The roof plane and the radar display share one projection at the cut.
ROOF = 62.893
RIM = 63.439


def crown_eye(tall):
    return (
        v((-18.422 - 13.302 * tall, 244.914 + 127.736 * tall, 54.122 + 37.761 * tall)),
        v((0.0, ROOF, 0.0)),
        42.173,
        7.39,
    )


def code(c):
    k = int(c.tall)
    u = c.u
    cold = smooth(97.733, 101.67, c.t)
    evening(c, 0.689 + 0.214 * cold)
    c.sun = (-0.473, 0.427, 0.721)
    c.key = (1.288, 1.792, 2.77)
    c.shadow = (0.0, level, 53.0, 43.0)
    c.horizon = (0.217, 0.311, 0.471)
    c.fog = (0.034, 0.061, 0.113)
    c.exposure = 0.667
    c.env = 0.32
    c.cloud = 1.311
    c.density = 0.00419
    c.sunSize = 0.0
    c.aux[1, 0] = 1.217
    c.type = 290
    c.aux[3] = (radius + 0.717, tau / bays, level, width)
    c.probe = (8, 0.437, 0.149)
    c.yaw = -0.179
    c.bounce = 0.88
    c.reflections = 0.78
    c.contrast = 1.126
    c.lamp(0, (-4.3, 34.614, 68.117), (54.0, 34.0, 12.0), 1.291, 0.0031)
    c.lamp(1, (6.4, 28.0, 68.0), (17.39, 41.0, 98.67), 1.41, 0.0021)
    if c.name == "code":
        # First centre sample coincides with the die. Then travel to the first dark bay.
        motion = sat((u - 0.5 / 52.0) / (1.0 - 0.5 / 52.0))
        camera(
            c,
            die_to_facade(k),
            (
                (1.047, 29.194, 69.92 + 5.33 * k),
                (6.248, level + 0.026, 63.084),
                39.0 + 3 * k,
                -1.03,
            ),
            u=motion * (0.306 + 0.694 * motion),
            aperture=0.052,
            near=0.108,
        )
        c.shadow = (0.0, level, 63.514, 12.967)
        c.shade(0, 0.614, (0.0, level, 63.63), 5.31)
        c.shade(1, 0.572, (2.365, level, 63.62), 6.12)
    elif c.name == "window":
        # Float past three panes and let the blind wave overtake the lens
        # on "window". The move opens onto the other floors. At the old
        # relay-tracking speed a new dark mullion crossed every seven frames.
        x = 5.164 + 3.551 * u * (1.68 - 0.68 * u)
        m = span(x, level)
        rise = u * (0.417 + 0.583 * u)
        cam = m @ T(
            -2.967 - 1.446 * k + 0.69 * u - 1.296 * rise,
            -0.496 + 1.331 * u,
            4.347 + 3.927 * rise + (1.961 + 1.031 * rise) * k,
        )
        c.camera(
            cam[:3, 3],
            (m @ T(y=0.18 * u - 0.14, z=0.538))[:3, 3],
            38.641 + 5.2 * k + 3.19 * u,
            -2.16 - 6.963 * u,
            aperture=0.029,
            near=0.217,
        )
        c.shadow = (*m[:3, 3], 9.617 + 4.917 * rise)
        # Fixed floodlights on the opposite quay reflect in each pane.
        c.lamp(0, (6.49, 34.118, 69.669), (81.0, 53.0, 19.37), 1.249, 0.002)
        c.lamp(1, (22.824, 27.788, 68.217), (19.0, 44.0, 91.0), 1.188, 0.005)
        c.lamp(2, (34.741, 32.779, 60.111), (62.0, 71.0, 89.0), 1.293, 0.003)
        c.lamp(3, (41.771, 28.817, 48.532), (91.0, 37.0, 8.0), 0.677, 0.004)
        c.shade(1, 0.49, (20.22, 29.0, 59.919), 8.261)
        c.shade(2, 0.52, (29.3, 30.0, 55.08), 8.821)
    elif c.name == "floors":
        camera(
            c,
            ((-17.081, 4.81, 74.247 + 7 * k), (-9.43, 18.42, 61.07), 49.0 + 8 * k, -9.41),
            ((-26.697, 26.98, 92.18 + 13 * k), (-7.117, 42.279, 61.231), 53.0 + 5 * k, 3.167),
            aperture=0.049,
            near=0.342,
        )
        c.lamp(2, (-37.0, 5.63, 56.0), (187.0, 319.0, 553.0), 1.54, 0.002)
        c.lamp(3, (11.17, 4.75, 68.764), (83.0, 143.0, 241.0), 1.39, 0.003)
    else:
        start = (
            v((-39.0, 117.771 + 31.115 * k, 168.12 + 71.65 * k)),
            v((0.0, 36.0, 12.0)),
            39.37,
            -2.117,
        )
        finish = crown_eye(k)

        def position(q):
            x, y, z = q[0] - q[1]
            return v((atan2(x, z), atan2(y, hypot(x, z)), sqrt(x * x + y * y + z * z)))

        h = sat(u * (1.0 / (1.0 - 0.5 / 44.0)))
        az, el, reach = mix(position(start), position(finish), h)
        aim = mix(start[1], finish[1], h)
        eye = aim + reach * v((cos(el) * sin(az), sin(el), cos(el) * cos(az)))
        c.camera(
            eye,
            aim,
            mix(start[2], finish[2], h),
            mix(start[3], finish[3], h),
            aperture=0.139,
            near=0.911,
        )
        c.shadow = (0.0, 28.7, 0.0, 93.173)
        c.density = 0.001913
        c.env = 0.563
        c.bloom = 0.894
        c.lamp(2, (-33.9, 68.0, 39.82), (6.4, 8.7, 21.38), 2.1, 0.005)
        c.lamp(3, (19.0, 67.0, -41.0), (6.7, 12.0, 24.0), 1.36, 0.009)


cut_s = (
    [
        Shot(97.698, "code", rooms_close, code, 12, 0.472),
        Shot(98.572, "window", rooms_close, code, 15, 0.487),
        Shot(99.991, "floors", rotunda, code, 12, 0.391),
        Shot(100.949, "ministry", rotunda, code, 14, 0.316),
    ],
    101.68,
)

"""Westminster. The warm light in the dials fades before the air raid."""

from city import *
from edit import *


def london_light(c):
    k = 0.736 * smooth(39.147, 39.273, c.t) + 0.264 * smooth(39.263, 39.394, c.t)
    evening(c, 0.87 + 0.13 * k)
    c.key = v([0.891, 1.217, 2.152]) * (1.0 - 0.674 * k)
    c.sky = (0.0011, 0.005, 0.021)
    c.horizon = (0.061, 0.108, 0.186)
    c.sun = (-0.61, 0.39, 0.69)
    c.fog = (0.035, 0.059, 0.096)
    c.density = 0.00245
    c.cloud = 1.36
    c.stars = 0.12
    c.aux[1, 0] = 0.029
    c.aux[0, 0] = 1.0 - k
    c.shadow = (0.0, 60.0, 0.0, 12.0)
    c.ambient = 0.527 - 0.11 * k
    c.exposure = 0.803 - 0.124 * k
    c.env = 0.38
    c.rays = 0.0
    c.bloom = 0.747
    c.lamp(0, (-8.526, 56.54, 10.718), v([191.0, 121.0, 52.0]) * (1.0 - 0.91 * k), 1.69, 0.004)
    c.lamp(1, (6.037, 63.9, 6.76), v([92.3, 58.1, 17.4]) * max(0.17, 1.0 - k), 1.16, 0.004)
    c.lamp(2, (-0.84, 72.1, -0.31), (79.0, 43.0, 17.0), 1.341, 0.01)
    c.lamp(3, (-10.0, 39.0, 16.0), v([510.0, 240.0, 96.0]) * (1.0 - k), 2.46, 0.01)
    c.lamp(4, (3.0, 71.0, 13.4), v([121.0, 157.0, 227.0]) * (1.0 - 0.68 * k), 2.294)
    c.lamp(5, (-29.1, 52.4, -12.0), v([558.0, 719.0, 929.0]), 2.941)
    c.shade(0, 0.851, (0.0, 60.0, 5.459), 5.381)
    c.shade(1, 1.122, (0.0, 60.0, 5.429), 5.141)
    c.penumbra = 0.027
    c.type = 160.0
    c.probe = (9, 0.334, 0.116)
    c.surface_power = 0.884


def minute_camera(c):
    london_light(c)
    z = 1.0 if c.tall else 0.0
    # Match the rotor hub at the previous cut. The centre of the spindle
    # and apparent diameter of the gilded bezel agree in both camera gates.
    t = (c.u - 0.5 / 85.0) / (1.0 - 0.5 / 85.0)
    u = 0.534 * t + 0.466 * t * t
    theta = mix(0.139 - 0.076 * z, -0.783, t)
    d = mix(8.794 + 10.588 * z, 24.117 + 10.98 * z, u)
    high = mix(60.187, 54.529, u) + 0.663 * sin(pi * t)
    eye = (d * sin(theta), high, 5.46 + d * cos(theta))
    aim = (-0.469 * u, 60.0 - 0.251 * u, 5.814 - 0.878 * u)
    c.camera(
        eye,
        aim,
        mix(50.557, 42.84, t),
        mix(3.21, -3.693, t),
        aperture=0.066,
        near=0.162,
        far=4300.0,
    )


# Ordered far to near for aerial perspective. Split the hit and its sound
# into the two downbeats, with older fires already rising beyond the town.
WEST = (
    (-151.0, 17.0, -224.0, 35.781),
    (173.0, 18.0, -198.0, 36.735),
    (-52.0, 15.0, -128.0, 39.732),
    (89.0, 14.0, -104.0, 40.684),
)
EAST = (
    (-76.0, 15.0, -223.0, 38.23),
    (84.0, 21.0, -139.0, 41.843),
    (163.0, 16.0, -93.0, 39.71),
    (-71.0, 17.0, -44.0, 42.349),
)


def barrage(s, east=False):
    for j, (x, y, z, t) in enumerate(EAST if east else WEST):
        # Cinders shed by the old brush fires and fresh impacts.
        spray(
            s,
            667,
            pos=(x, y, z),
            spread=(12.0, 5.0, 8.0),
            vel=(7.1, 18.0, -1.812),
            variation=(5.871, 6.273, 6.37),
            g=(0.0, -6.69, 0.0),
            color=(13.21, 2.846, 0.23),
            r=0.077,
            life=3.849,
            mode=1,
            span=1.317,
            at=t,
            seed=521 + j,
        )
        spray(
            s,
            189,
            pos=(x, y, z),
            spread=(5.3, 1.7, 4.2),
            vel=(0.81, 31.0, 1.313),
            variation=(12.723, 12.919, 10.031),
            g=(0.0, -9.81, 0.0),
            color=(14.0, 5.27, 1.14),
            life=1.17,
            mode=1,
            span=0.091,
            at=t,
            seed=1621 + j,
            r=0.124,
        )
    # Sparse, short-lived flak rather than bright festival-like blooms.
    starts = [
        (-94.0, 147.0, -183.0, 39.661),
        (134.0, 126.0, -172.0, 39.861),
        (-39.0, 121.0, -174.0, 40.321),
        (-131.0, 108.0, -149.0, 40.429),
        (65.0, 139.0, -173.0, 41.279),
        (41.0, 134.0, -177.0, 41.369),
        (-126.0, 117.0, -219.0, 42.311),
        (17.0, 152.0, -168.0, 42.652),
        (125.0, 119.0, -196.0, 43.116),
        (136.0, 138.0, -181.0, 43.259),
        (-168.0, 137.0, -161.0, 43.644),
    ]
    for j, (x, y, z, t) in enumerate(starts):
        spray(
            s,
            91,
            at=t,
            pos=(x, y, z),
            spread=(0.178, 0.128, 0.141),
            vel=(1.03, -0.87, -0.92),
            variation=(5.91, 4.251, 5.193),
            g=(0.42, -9.81, -0.56),
            color=(6.0, 1.625, 0.627),
            r=0.137,
            life=0.397,
            mode=1,
            span=0.044,
            seed=1732 + j,
        )
    # Wind-blown specks, seen as a handful of glints near the camera.
    spray(
        s,
        931,
        pos=(0.0, 41.0, 31.0),
        spread=(113.0, 23.0, 98.0),
        vel=(6.1, 2.4, -1.33),
        variation=(1.211, 1.832, 0.617),
        r=0.021,
        life=3.1,
        color=(4.12, 1.37, 0.27),
        seed=25,
    )


def raidcity(c, east=False):
    evening(c, 1.0)
    c.type = 162.0 if east else 161.0
    c.key = (0.612, 0.973, 1.813) if east else (0.657, 1.037, 1.775)
    c.sun = (-0.198, 0.449, -0.88) if east else (-0.617, 0.589, -0.52)
    c.sunSize = 0.0
    c.cloud = 1.476
    c.sky = (0.0021, 0.0087, 0.0241)
    c.horizon = (0.043, 0.081, 0.163)
    c.fog = (0.019, 0.031, 0.064)
    c.density = 0.00274 if east else 0.00251
    c.exposure = 0.918 if east else 0.861
    c.probe = (8, 0.233, 0.081)
    c.ambient = 0.46
    c.rays = 0.0
    c.env = 0.353
    c.stars = 0.0
    c.bloom = 0.791
    c.aux[0, 0] = 0.0
    c.shadow = (0.0, 54.0, 17.0, 91.0) if east else (0.0, 54.0, 0.0, 77.0)
    c.penumbra = 0.026
    c.surface_power = 0.866
    c.contrast = 1.062
    shock = 0.0
    for i, (x, y, z, t) in enumerate(EAST if east else WEST):
        dt = c.t - t
        flash = exp(-max(0.0, dt) * 3.81) * smooth(-0.019, 0.057, dt)
        c.aux[1 + i] = [x, y, z, dt]
        strength = (
            (0.286 + 1.24 * flash)
            * (1.0 + 0.118 * cos(c.t * 16.0 + i * 5.26))
            * smooth(-0.021, 0.067, dt)
        )
        glow = v([14213.0, 3189.0, 661.0]) * strength
        c.lamp(i, (x * 0.79, y + 21.0 + 11.417 * flash, z * 0.779), glow, 10.47, 0.014)
        shock += flash
    c.aux[0, 1] = shock
    if east:
        # White-hot rim catches the lead ribs, left drum and tower pinnacles.
        reveal = smooth(42.26, 43.89, c.t)
        c.lamp(
            4,
            mix(v([-76.0, 97.0, 49.0]), v([-42.0, 63.0, 114.0]), reveal),
            mix(v([4327.0, 7097.0, 10824.0]), v([5921.0, 9436.0, 15217.0]), reveal),
            6.19,
            0.002,
        )
        c.lamp(5, (59.0, 58.0, 99.0), (4541.0, 2543.0, 1241.0), 5.18, 0.003)
        c.shade(4, 0.873, (0.0, 56.0, 22.0), 72.0)
        c.shade(5, 0.921, (0.0, 44.0, 54.0), 68.0)
    else:
        c.lamp(4, (-37.0, 73.0, 39.0), (1396.0, 2282.0, 3913.0), 4.48, 0.002)
        c.lamp(5, (33.0, 29.0, 51.0), (1941.0, 1111.0, 484.0), 4.61, 0.003)
        c.shade(4, 0.781, (0.0, 62.0, 4.0), 27.7)
        c.shade(5, 0.839, (0.0, 28.0, 2.0), 51.31)


def raid_camera(c):
    east = c.name == "cathedral"
    raidcity(c, east)
    k = float(c.tall)
    if c.name == "blackout":
        camera(
            c,
            ((-17.47, 50.419, 39.0 + k * 24.0), (-1.612, 73.131, -0.627), 51.541, -3.696),
            ((24.714, 23.561, 83.17 + k * 29.0), (-3.23, 63.271, 0.0), 48.924, 1.373),
            u=0.367 * c.u + 0.633 * ease(c.u),
            aperture=0.133,
            near=0.392,
            far=4300.0,
        )
    elif c.name == "london":
        camera(
            c,
            ((28.4, 22.58, 151.0 + k * 18.0), (-22.0 + 19.61 * k, 40.5, -2.631), 44.842, 1.714),
            ((-32.167, 8.376, 132.13 + k * 14.0), (-3.0 + 2.71 * k, 42.4, -1.713), 47.741, -1.167),
            u=0.59 * c.u + 0.41 * ease(c.u),
            aperture=0.163,
            near=0.61,
            far=4300.0,
        )
    else:
        # A continuous orbit. The left tower crosses the drum and then
        # clears it completely before the last word of the line.
        u = 0.474 * c.u + 0.526 * ease(c.u) + 0.126 * sin(pi * c.u)
        theta = mix(-0.734 + 0.127 * k, -0.0041, u)
        d = mix(143.37 + 52.33 * k, 139.61 + 43.26 * k, u)
        eye = (d * sin(theta), mix(41.193, 22.386, u) + 8.7 * sin(pi * u), 10.0 + d * cos(theta))
        aim = (0.0, mix(62.643, 54.071, u), mix(18.21, 13.93, u))
        c.camera(
            eye,
            aim,
            mix(42.697, 43.307, u),
            mix(1.724, -0.121, u),
            aperture=0.151,
            near=0.819,
            far=4300.0,
        )
    # Small damped impulse in the head on each pressure wave.
    impact = c.aux[0, 1]
    c.roll += 0.00261 * impact * cos(61.33 * c.t)
    c.target += v([0.293 * sin(43.7 * c.t), -0.389 * cos(48.4 * c.t), 0.077]) * impact

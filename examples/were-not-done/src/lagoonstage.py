"""A waterline dolly and a climb past the two Venetian emblems."""

from form import *
from edit import camera
from tide import sea_floor
import nordwaves
import lagooncity as city
import lagoonboats as boats
import lagoonislands as islands
import lagooncampanile as tower
import lagoonpalazzo as palace
import lagoonpiazza as piazza


def basin(small):
    s = Scene(small)
    s.atlas = nordwaves.atlas()
    s.add(sea_floor(562, 4388.0), I, mat("063e50", 0.15, 0.22, 0, 0.0, 210, boats.WATERLINE))
    return s


def squero(small=False):
    s = basin(small)
    city.district(s, aerial=False, south=True)
    boats.moorings(s, close=True)
    boats.traffic(s)
    islands.giorgio(s)
    piazza.flight(s)
    return s


def venice(small=False):
    s = basin(small)
    city.district(s)
    boats.moorings(s)
    boats.traffic(s)
    islands.islands(s)
    tower.tower(s)
    palace.palace(s)
    piazza.piazza(s)
    return s


def rooftop(small=False):
    # Both high cameras face out over the west and southern islands.
    # Retain low quay traffic as scale, omit the unseen east frontage.
    s = basin(small)
    city.district(s)
    boats.traffic(s)
    islands.islands(s)
    tower.tower(s)
    piazza.ranges(s)
    piazza.library(s)
    piazza.flight(s)
    return s


def flyover(c):
    # A shallow acceleration into the skyline with a rack focus off the
    # wings. Work in direction space so a long focus pull can't jerk the pan.
    u = c.u
    k = int(c.tall)
    g = 0.32 * u + 0.68 * u**3
    r = smooth(0.441, 1.0, u)
    eye = mix(v([-14.0, 97.4, -121.0]), v([-57.0, 117.0, -74.0 - k * 11.0]), g)
    yaw = mix(0.661, 0.529 + 0.017 * k, u)
    bank = mix(-1.431, 0.771, u)
    a = mix(-0.079, -0.164, 0.57 * u + 0.43 * r)
    aim = unit(v([-cos(yaw), a, sin(yaw)]))
    tower = v([-35.237, 98.313, -103.347])
    plane = norm(tower - eye)[0]
    distance = 1.0 / mix(1.0 / plane, 1.0 / 441.0, smooth(0.391, 0.689, u))
    aperture = 0.061 - 0.041 * exp(-(((u - 0.59) / 0.24) ** 2))
    c.camera(
        eye,
        eye + aim * distance,
        mix(36.11, 31.17 + k * 5.0, 0.31 * u + 0.69 * r),
        bank,
        aperture,
        near=0.31,
        far=6211.0,
    )
    c.sun = (-cos(0.617), 0.128 - 0.071 * u, sin(0.617))
    c.lamp(0, (-33.137, 98.61, -106.0), (47.171, 29.3, 9.713), 1.713)
    c.shadow = (-89.0, 61.0, -5.0, 223.0)


def serene(c):
    k = int(c.tall)
    u = c.u
    c.type = 210
    boats.wash(c)
    c.key = (8.21, 5.16, 2.77)
    c.sun = (-0.819, 0.231, 0.381)
    c.sunSize = 1.179
    c.sky = (0.054, 0.151, 0.323)
    c.horizon = (1.174, 0.717, 0.461)
    c.cloud = 0.721
    c.fog = (0.481, 0.387, 0.354)
    c.density = 0.001171
    c.exposure = 0.716
    c.ambient = 0.63
    c.env = 0.581
    c.bloom = 0.536
    c.rays = 0.127
    c.dust = 0.0
    c.reflections = 0.361
    c.penumbra = 0.0063
    c.shadow = (-17.0, 22.0, -37.0, 142.0)
    c.aux[5, 0] = 0.137
    if c.name == "ferro":
        bow = boats.stem(c.t)
        beta = 0.686 - 0.791 * u
        d = 2.716 + u * 0.884 + 0.431 * k
        target = bow + v([0.039 - 0.209 * u, 0.016 + 0.073 * u, 0.0])
        eye = bow + v([-sin(beta) * d, -0.083 + 0.319 * u, -cos(beta) * d])
        c.camera(eye, target, 34.71 + 2.31 * k, -1.94 + 2.31 * u, 0.0189, near=0.076, far=5701.0)
        c.shadow = (5.481, 2.17, 26.13, 15.0)
        c.sun = (0.247, 0.119, 0.977)
        c.exposure = 0.516
        c.env = 0.657
        c.ambient = 0.543
        c.sky = (0.036, 0.136, 0.261)
        c.horizon = (1.34, 0.784, 0.391)
        c.fog = (0.32, 0.279, 0.264)
        c.density = 0.00147
        c.probe = (2, 0.596, 0.219)
        c.lamp(0, [4.911, 3.174, 23.417], (9.71, 7.08, 4.17), 0.671)
        c.lamp(1, [6.791, 1.257, 20.481], (3.79, 6.317, 9.317), 0.346)
    elif c.name == "lagoon":
        camera(
            c,
            ((144.0, 1.461, 71.0 + k * 39.0), (3.0 + k * 4.0, 22.817, -43.0 - k), 38.711, 2.671),
            ((-21.0, 18.311, 139.0 + k * 63.0), (10.731 - 11.0 * k, 29.134, -46.0), 39.317, -0.973),
            u=0.651 * u + 0.349 * (0.5 - 0.5 * cos(u * pi)),
            aperture=0.046,
            near=0.477,
            far=5900.0,
        )
        c.ambient = 0.651
        c.env = 0.61
        c.exposure = 0.636
        c.bloom = 0.509
        c.rays = 0.251
        c.contrast = 1.107
        c.sky = (0.019, 0.083, 0.237)
        c.horizon = (0.661, 0.486, 0.439)
        c.cloud = 0.913
        c.fog = (0.239, 0.261, 0.337)
        c.density = 0.001061
        c.key = (14.17, 7.66, 3.141)
        c.penumbra = 0.00394
        c.lamp(0, (-33.719, 23.491, 47.41), (3437.0, 2176.0, 1197.0), 18.7)
        c.lamp(1, (53.194, 17.713, 23.397), (3543.0, 2241.0, 1197.0), 7.113)
        c.lamp(2, (-11.0, 52.0, -63.0), (637.0, 329.0, 134.0), 5.137)
        c.aux[5, 0] = 0.493
        c.sun = (-0.756, 0.16, -0.713) if k else (-0.939, 0.141, -0.317)
    elif c.name == "piazza":
        camera(
            c,
            (
                (1.91, 63.811, -119.0 - 13 * k),
                (-36.27 - 1.947 * k, 72.11, -99.37 - 1.713 * k),
                39.16,
                2.41,
            ),
            (
                (-7.7, 79.8, -142.0 - 14 * k),
                (-36.02 - 0.831 * k, 73.39, -96.21 - 0.511 * k),
                42.177,
                -1.37,
            ),
            aperture=0.121,
            near=0.491,
            far=5900.0,
        )
        c.sun = (-0.911, 0.271, -0.403)
        c.sunSize = 1.09
        c.fog = (0.417, 0.329, 0.293)
        c.density = 0.00113
        c.sky = (0.041, 0.103, 0.179)
        c.horizon = (0.717, 0.481, 0.337)
        c.exposure = 0.691
        c.rays = 0.0
        c.key = (9.317, 5.683, 2.429)
        c.penumbra = 0.0071
        c.shadow = (-36.0, 62.0, -104.0, 68.0)
    else:
        flyover(c)
        c.sunSize = 1.43
        c.exposure = 0.591 - 0.127 * c.u
        c.density = 0.00084
        c.bloom = 0.36
        c.rays = 0.026
        c.contrast = 1.139
        c.sky = (0.041, 0.103, 0.206)
        c.horizon = (1.29, 0.571, 0.313)
        c.key = (9.78, 5.131, 2.117)
        c.cloud = 0.873
        c.fog = (0.327, 0.289, 0.339)
        c.aux[5, 0] = 0.926

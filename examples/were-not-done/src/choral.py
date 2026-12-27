"""One light becomes a choir. Concert sequence at the second refrain."""

from functools import partial
from edit import Shot, camera, orbit
from choral_stage import *
from choral_stands import blocks
from choral_sparks import pyrotechnics, MATCH
from choral_standard import standard
from choral_mobile import raised, macro, poise, TORCH


def stadium(small=False, setting="wide"):
    s = Scene(small)
    bowl(s)
    roof(s)
    blocks(s, setting)
    if setting in ("macro", "lower"):
        raised(s)
    if setting != "macro":
        staging(s)
        pyrotechnics(s, setting)
        standard(s, 2 if setting == "canopy" else 1 if setting == "wide" else 0)
    return s


def night(c):
    t = c.t
    fade = smooth(121.81, 128.891, t)
    hold = smooth(129.061, 129.591, t)
    release = smooth(129.591, 129.731, t)
    flash = release * exp(-4.37 * max(0.0, t - 129.717))
    one = smooth(132.781, 133.371, t)
    light = (
        (0.051 + 0.241 * fade) * (1.0 - 0.817 * hold)
        + 0.917 * release
        + 0.491 * flash
        + 0.267 * one
    )
    c.key = v([0.217, 0.387, 0.771]) * light
    c.sun = (-0.71, 0.411, 0.527)
    c.sunSize = 0.0
    c.ambient = 0.077 + light * 0.217
    c.sky = v([0.0013, 0.0033, 0.0117]) * (0.591 + light)
    c.horizon = v([0.019, 0.041, 0.093]) * (0.713 + light)
    c.fog = v([0.023, 0.043, 0.081]) * (0.331 + 0.731 * light)
    c.env = 0.107 + 0.317 * light
    c.probe = (1, 0.093 + 0.141 * light, 0.037 + 0.071 * light)
    c.stars = 0.019 + 0.171 * light
    c.cloud = 0.337
    c.density = 0.002311
    c.bloom = 0.773 + 0.197 * flash
    c.contrast = 1.097
    c.exposure = 0.493
    c.rays = 0.047
    c.shadow = (0.0, 12.0, 0.0, 131.0)
    c.type = 352.0
    # Roof-mounted banks fill in the structure across the dark bowl.
    left = v([317.0, 573.0, 1117.0]) * light
    right = v([1117.0, 641.0, 227.0]) * light
    for i, (x, z) in enumerate(
        ((-61.0, 38.0), (51.0, 41.0), (-67.0, -37.0), (63.0, -34.0), (-13.0, -62.0), (11.0, 61.0))
    ):
        c.lamp(i, (x, 39.0, z), left if i % 2 else right, 4.117, 0.00037)


def answer(c):
    k = int(c.tall)
    u = c.u
    # Match distance, pose, roll and lens at the close-up cut, and then
    # leave the hand behind. A rack focus reveals the first block of seats.
    macro(c)
    eye0 = c.eye.copy()
    target0 = c.target.copy()
    roll0 = c.roll / rad
    c.spots.clear()
    night(c)
    c.type = 351.0
    c.aux[2, :3] = (poise(c.t) @ T(TORCH))[:3, 3]
    flight = 0.091 * u + 0.909 * u**1.653
    eye = mix(eye0, v([7.391, 10.713, 34.967 - 2.331 * k]), flight)
    target = mix(target0, v([13.417, 9.981 - 0.513 * k, 57.261]), flight)
    c.camera(
        eye,
        target,
        mix(35.47, 47.0 + 4.317 * k, u),
        mix(roll0, 2.77, u),
        aperture=0.0137 + 0.097 * u,
        near=0.073,
    )
    c.focus += smooth(0.271, 0.87, u) * 3.317
    c.aperture = min(c.aperture, 0.03946 * np.tan(0.5 * rad * c.fov) * c.focus)
    c.shadow = (12.369, 7.0, 54.267, 11.31)
    c.lamp(0, (11.97, 7.73, 54.91), (0.213, 0.373, 0.713), 0.117, 0.0)
    c.lamp(1, (11.53, 7.43, 54.113), (0.517, 0.273, 0.097), 0.227, 0.0)
    c.shade(0, 0.103, (12.37, 6.91, 54.31), 1.37)
    c.shade(1, 0.217, (12.37, 6.91, 54.31), 1.37)


def lightcrest(c, far=False):
    # Bounce from the moving crest of thousands of neighbouring torches.
    glow = smooth(123.641, 124.47, c.t) * (1.0 - smooth(128.977, 129.371, c.t))
    if glow <= 0.0:
        return
    for side in (-1, 1):
        for tier, (row, y, radius) in enumerate(((0.183, 11.917, 33.71), (0.731, 24.711, 53.113))):
            a = max(0.0, min(0.5, (c.t - 123.691 - 0.411 * row - 0.073) / 9.37))
            centre, _ = loop(0.026351 + side * a, radius, y)
            i = (0 if side > 0 else 2) + tier
            if far and tier == 0:
                continue
            index = 4 + int(side > 0) if far else i
            c.lamp(index, centre, v([477.0, 237.0, 53.0]) * glow, 6.771, 0.0037)


def concert(c):
    k = int(c.tall)
    u = c.u
    if c.name == "kindle":
        macro(c)
        return
    if c.name == "answer":
        answer(c)
        return
    night(c)
    if c.name == "along":
        dolly = 0.337 * u + 0.663 * u * u
        aim = smooth(0.0, 0.617, u)
        eye = mix(v([4.371, 7.917, 56.991]), v([19.761, 12.737, 62.871]), dolly)
        target = mix(v([9.731, 7.153, 55.437]), v([35.117, 8.317, 53.113]), dolly * aim)
        target += v([0.0, -0.071, -0.477]) * k * (1.0 - smooth(0.17, 0.61, u))
        eye[1] += 0.141 * (1.0 - smooth(0.0, 0.337, u))
        c.camera(
            eye,
            target,
            mix(37.317 + 7.0 * k, 46.673 + 5.0 * k, dolly),
            mix(-3.13, 3.713, dolly),
            focus=max(3.417, 5.117 - 17.73 * dolly + 34.71 * dolly * aim),
            aperture=0.0103 + 0.057 * dolly,
            near=0.091,
        )
        c.shadow = (12.731, 7.611, 54.61, 21.31)
        c.lamp(0, (12.37, 12.713, 51.713), (11.713, 7.137, 3.131), 1.173, 0.0)
        c.lamp(1, (18.731, 13.811, 54.531), (4.313, 7.137, 13.537), 1.311, 0.0)
        c.lamp(2, (7.917, 8.713, 55.731), (4.417, 7.731, 14.93), 0.677, 0.00003)
        c.lamp(3, (8.711, 8.417, 52.331), (7.411, 4.713, 1.411), 0.573, 0.00003)
        c.shade(0, 0.911)
        c.shade(1, 0.917)
    elif c.name == "answering":
        c.exposure = 0.731
        c.bloom = 0.973
        dolly = 0.717 * u + 0.283 * smooth(0.0, 1.0, u)
        camera(
            c,
            ((-19.71, 7.33, 1.31), (79.33, 15.913, 14.31), 33.73 + 12.0 * k, -7.31),
            ((-17.317, 14.917, -55.731), (9.731, 11.917, -62.731), 51.37 + 11.0 * k, 3.717),
            u=dolly,
            aperture=0.117,
            near=0.191,
        )
        lightcrest(c)
    elif c.name == "breath":
        release = smooth(0.153, 0.559, u)
        trace = 0.347 * u + 0.653 * release
        depart = smooth(0.267, 0.709, u)
        e = v(
            [
                7.317 - 1.771 * u - 1.917 * release,
                1.477 + 1.131 * release + 0.271 * u,
                27.917 + 3.717 * depart,
            ]
        )
        arc = smooth(0.183, 0.697, u)
        yaw = 0.629 - 1.947 * arc
        pitch = -0.352 + (0.267 + 0.057 * u) * smooth(0.151, 0.553, u)
        aim = e + v([-cos(yaw), np.tan(pitch), sin(yaw)]) * (1.021 + 11.73 * arc)
        c.camera(
            e,
            aim,
            29.73 + 9.0 * k + 9.0 * u + 7.0 * release,
            -4.711 + 8.411 * trace,
            aperture=0.0071 + 0.027 * release,
            near=0.057,
        )
        c.focus = 1.071 - 0.011 * u + 11.73 * arc * arc
        c.lamp(0, (6.531, 1.873, 28.121), (0.61, 0.87, 1.61), 0.173, 0.000037)
        shade = 1.0 - 0.81 * smooth(0.161, 0.33, u)
        c.lamp(1, (5.417, 1.317, 28.353), v([3.417, 1.971, 0.737]) * shade, 0.213, 0.00007)
        c.lamp(2, (7.037, 1.411, 28.913), (0.571, 0.973, 1.733), 0.127, 0.00017)
        c.lamp(3, (6.297, 1.833, 29.037), (1.731, 0.917, 0.331), 0.231, 0.00037)
        c.shade(0, 0.141, (6.337, 1.161, 28.571), 1.713)
        c.shade(1, 0.217, (5.737, 1.411, 28.317), 2.711)
        c.shadow = (5.31, 1.41, 28.691, 5.31)
        lightcrest(c, True)
    elif c.name == "beneath":
        slide = 1.0 - (1.0 - u) ** 1.237
        reveal = smooth(0.0, 0.217, u)
        e = v(
            [
                -1.913 + (6.717 - 1.771 * k) * slide,
                0.877 - 0.117 * reveal + 0.317 * slide,
                24.417 + 0.477 * k - (7.813 - 1.717 * k) * slide,
            ]
        )
        aim = mix(
            v([-0.17, 3.737, 18.717]),
            v([10.317 - 0.571 * k, 4.717 - 0.217 * k, 12.413 + 3.511 * k]),
            smooth(0.091, 0.931, u),
        )
        c.camera(
            e,
            aim,
            67.0 + 15.37 * k + slide,
            -5.17 + 8.77 * u,
            aperture=0.011 + 0.017 * u,
            near=0.045,
        )
        c.focus = 7.317 - 0.973 * slide
        c.lamp(2, (5.71, 2.41, 27.131), (1.731, 3.319, 7.731), 0.317, 0.00007)
        c.lamp(3, (6.31, 1.97, 29.471), (3.731, 2.131, 0.931), 0.31, 0.00013)
        c.lamp(4, (3.13, 3.917, 23.137), (4.33, 1.771, 0.631), 0.317, 0.00017)
        c.shadow = (0.0, 3.31, 17.31, 21.71)
    elif c.name == "ascend":
        release_crane(c)
    else:
        unified(c)
        c.density = 0.001779
        c.aux[4, :3] = MATCH
    if c.t >= 129.69:
        c.exposure = 0.531
        c.lamp(0, (-13.71, 34.917, 21.71), (617.0, 377.0, 137.0), 3.911, 0.00007)
        c.lamp(1, (23.41, 37.91, -13.7), (337.0, 541.0, 991.0), 3.717, 0.000071)
        c.shade(0, 2.17, (0.0, 4.31, 0.0), 57.31)
        c.shade(1, 1.91, (0.0, 4.31, 0.0), 57.31)


def release_crane(c):
    """Leave the line of hands. The second half of the climb picks up
    this exact position, perspective and incoming angular velocity."""
    k = int(c.tall)
    u = c.u
    e0 = (-19.317, 3.291, 35.713)
    d0 = (17.411, 4.71, -11.717)
    l0 = (0.131, 9.117, 4.713)
    r0 = -4.711

    def curve(a, b, p, q):
        t = smooth(0.0, 1.0, u)
        return a * (1.0 - t) + b * t + u * (1.0 - u) * (p * (1.0 - u) - q * u)

    e1 = v([-11.167092, 57.317 + 51.0 * k, 45.774532])
    d1 = v([12.481 - 1.897 * k, 50.0 + 8.0 * k, 9.273 + 9.857 * k]) * 108.0 / 121.0
    e = curve(v(e0), e1, v(d0), d1)
    target = curve(v(l0), v([0.0, 7.71, -0.371]), v([0.0, 6.11, -3.71]), v([0.0, -0.357, 0.331]))
    roll = curve(r0, 2.713, 6.71, -3.949)
    fov = curve(61.713 + 7.0 * k, 73.71 - 2.0 * k, 7.413, 3.588 - 7.141 * k)
    shift = -0.071 * (1.0 - k) * smooth(0.13, 1.0, u)
    c.camera(
        e, target, fov, roll, shift=(0.0, shift), aperture=0.057 + 0.06 * u, near=0.147 + 0.326 * u
    )
    c.density = mix(0.002311, 0.001779, u)


def unified(c):
    k = int(c.tall)
    orbit(
        c,
        (0.0, 7.71, -0.371),
        (0.0, 7.311, 0.0),
        (-13.71, 3.71 + 0.5927 * k),
        (47.117, 53.171 + 10.0254 * k),
        (57.317 + 51.0 * k, 107.317 + 59.0 * k),
        (73.71 - 2.0 * k, 77.73 - 10.0 * k),
        roll=(2.713, -1.711),
        aperture=0.117,
        near=0.473,
        shift=(0.0, -0.071 + 0.071 * k),
    )


kindle = partial(stadium, setting="macro")
lower = partial(stadium, setting="lower")
choir = partial(stadium, setting="choir")
canopy = partial(stadium, setting="canopy")
wide = partial(stadium, setting="wide")

cut_x = (
    [
        Shot(120.98, "kindle", kindle, concert, 13),
        Shot(122.38, "answer", lower, concert, 12),
        Shot(123.84, "along", lower, concert, 11),
        Shot(125.91, "answering", choir, concert, 10),
        Shot(127.931, "breath", canopy, concert, 11),
        Shot(129.69, "beneath", canopy, concert, 11),
        Shot(131.12, "ascend", wide, concert, 11),
        Shot(132.91, "unison", wide, concert, 11),
    ],
    134.94,
)

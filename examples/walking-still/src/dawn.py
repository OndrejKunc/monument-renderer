"""An echo in water, an uninterrupted day, the gift of fire, a procession on ice."""

from math import sin, cos, pi, tau
import numpy as np
from monument.geometry import Shape, ball, mat, ribbon, surface
from monument.space import I, T, S, X, Y, Z, v, unit, mix, smooth, series
from earthwork import landscape, land, stones, reeds, thorn, land_height
from score import travel
from tundra import herd

MASKED_TAGS = (423, 428)


def reservoir(s):
    # A true horizontal reservoir. Shoreline is the intersection with the bank.
    x, z = np.meshgrid(
        np.r_[np.linspace(-57.0, 6.0, 36), np.linspace(6.14, 10.61, 81)],
        np.linspace(-58.0, 49.0, 551),
    )
    edge = 0.067 * np.sin(7.31 * z) + 0.127 * np.sin(3.21 * z) + 1.08 * np.sin(0.717 * z)
    x += edge * np.clip((x - 6.0) / 3.0, 0.0, 1.0)
    y = 0.021 - 0.376 * np.maximum(0.0, x - 9.507 - edge) ** 2
    s.add(surface(x, y, z, flip=True), surf=mat("342718", 0.26, 0.137, 0, 0, 420))
    from springs import impact

    impact(s)


def storm_tree(s):
    # One branch twists clear of the trunk on the downbeat.
    from storm import witness, fracture
    from pyre import kiln

    wood = witness(s)
    fracture(s)
    seed = np.random.default_rng(1544)
    # Rising embers originate on the same rough bark as the hot gas.
    n = 1462
    s.atlas, roots = kiln(wood, seed, n)
    size = 0.0027 + 0.0117 * seed.random(n) ** 2.4
    vel = np.column_stack(
        (
            seed.normal(-0.54, 0.41, n),
            seed.uniform(0.66, 2.1, n),
            seed.normal(0.08, 0.38, n),
            seed.random(n),
        )
    )
    scale = np.column_stack((size, size * seed.uniform(1.33, 3.8, n), size * 0.74))
    s.add(
        ball(4, 2),
        series(roots + [3.69, -0.077, -1.49], scale),
        mat("fa7f23", 0.01, 0.37, 4.2, 0, 422),
        extra=vel,
    )
    n = 330
    p = seed.normal(0, 1, (n, 3)) * [0.21, 0.38, 0.187] * 0.109
    width = seed.uniform(0.0019, 0.0152, n) * 0.36
    extra = np.column_stack(
        (
            seed.normal(0.41, 0.21, n),
            seed.uniform(0.73, 2.1, n),
            seed.normal(0.0, 0.38, n),
            seed.uniform(0.0, 1.0, n),
        )
    )
    s.add(
        ball(4, 2),
        series(p, np.column_stack([width, width * 2.7, width])),
        mat("fa7f23", 0.01, 0.37, 4.2, 0, 422, 1),
        extra=extra,
    )


def snow(s):
    rng = np.random.default_rng(3453)
    n = 9131
    x = rng.uniform(-7.0, 14.0, n)
    z = rng.uniform(-11.0, 5.0, n)
    y = rng.uniform(0.0, 8.0, n)
    w = 0.0011 + 0.0073 * rng.random(n) ** 1.37
    s.add(
        ball(6, 4),
        series(np.stack((x, y, z), 1), np.stack((w * 1.41, w, w), 1)),
        mat("e1ecf5", 0, 0.59, 0.429, 0, 424),
        extra=rng.random((n, 4)),
    )


# Tree sites in the world frame of the ford, surveyed from relief layer
# 26. The herd crosses an open floodplain. On the outer banks a foreground
# crown frames each change of bearing. Keep the ridge open through the
# reverse angle too, or even a distant trunk appears to spear a tusker.
ACACIAS = (
    # x, root elevation, z, height scale, seed, heading
    (-30.4, -0.84, -7.3, 9.3, 105, 0.12),
    (-36.0, 1.77, -11.0, 5.3, 106, 0.77),
    (-41.0, 3.41, -8.4, 6.1, 107, 1.54),
    (54.0, -0.36, 4.2, 9.7, 108, 2.31),
    (64.0, 0.06, 7.8, 5.2, 109, 3.08),
)


def build(s, name):
    x1 = {"pond": 38.1, "savanna": 28.0, "fire": 17.0, "ice": 12.0, "summit": 17.0}[name]
    land(s, name, -5, x1)
    landscape(s, name, 26 if name in {"pond", "savanna", "fire"} else 47)
    stones(s, name, -3, x1, 3210 if name == "pond" else 1800)
    if name != "ice":
        reeds(s, name, -4.0, x1, 92600 if name == "pond" else 61000 if name == "savanna" else 37000)
    if name in {"pond", "savanna"}:
        origin = travel(7.9) - travel(0) if name == "savanna" else 0
        herd(s, name, origin)
        with s.scope(T(-origin)):
            for x, y, z, size, seed, angle in ACACIAS:
                thorn(s, (x, y, z), size, seed, angle=angle, rounded=True)
        if name == "pond":
            from springs_shelter import shelter

            shelter(s)
            reservoir(s)
    if name == "fire":
        storm_tree(s)
        thorn(s, (-3.0, -0.3, -13.1), 5.41, 138, True)
        thorn(s, (13.4, -0.54, -8.0), 6.2, 101, True)
    if name == "ice":
        herd(s, name, 0)
        snow(s)


def rig(c):
    t = c.t
    c.shadow = (0.1, 0.76, -1.4, 6.83)
    c.bloom = 0.95
    c.contrast = 1.09
    c.vignette = 0.951
    c.probe = (6, 0.286, 0.091)
    c.ambient = 0.64
    c.env = 0.53
    c.exposure = 0.77
    c.grit = 0.64
    if c.name in {"pond", "savanna"}:
        rise = smooth(1.75, 8.52, t)
        day = smooth(6.7, 12.41, t)
        lower = smooth(12.1, 22.94, t)
        after = smooth(21.54, 28.61, t)
        sun = rise * (1 - 0.936 * after)
        # Walk out from under the tusks. Let the disc clear the herd and
        # fall behind the saddle in the moment before the first full stride.
        crest = smooth(12.6, 18.42, t)
        late = smooth(18.14, 24.51, t)
        orient = (19.6 + 42.0 * crest + 22.0 * late) * 0.017453293
        height = 0.084 + 0.18 * day - 0.217 * lower + 0.065 * crest * (1.0 - late)
        height += 0.070 * smooth(18.0, 20.8, t) * (1.0 - smooth(20.8, 24.02, t))
        c.sun = (sin(orient), height, -cos(orient))
        c.sunSize = rise * (3.28 + 5.54 * lower) * (1.0 - after) * (1.0 + 0.16 * late)
        c.key = mix(v([0.258, 0.63, 1.41]), v([5.91, 2.68, 0.884]), sun) * v(
            [1.0, 1.0 - 0.165 * late, 1.0 - 0.436 * late]
        )
        c.sky = mix(v([0.002, 0.007, 0.026]), v([0.058, 0.173, 0.337]), sun)
        c.horizon = mix(v([0.14, 0.186, 0.31]), v([1.37, 0.64, 0.27]), rise) * (1.0 - 0.88 * after)
        c.fog = mix(v([0.026, 0.061, 0.118]), v([0.621, 0.357, 0.182]), sun)
        c.cloud = 0.38 + 0.21 * rise
        c.rays = 0.31
        c.density = 0.021 - 0.009 * day
        c.stars = 2.14 * (1.0 - rise) + after * 0.27
        c.aux[1] = (rise, lower, after, 1.397 if c.name == "pond" else day)
        c.probe = (5, 0.124 + 0.276 * sun, 0.042 + 0.12 * sun)
        c.bloom = (1.21 - 0.25 * rise) * (
            1.0 - 0.747 * smooth(15.85, 18.86, t) * smooth(24.72, 22.35, t)
        )
        c.exposure = 0.89
        c.shadow = (0.24, 0.78, -1.83, 6.72)
        c.lamp(2, (-0.29, 0.96, 0.53), v([0.066, 0.163, 0.354]) * (1.0 - rise), 0.41)
        c.lamp(3, (0.58, 0.44, -0.64), v([0.96, 0.417, 0.126]) * (1.0 - rise), 0.149)
        c.lamp(4, (0.03, 1.91, 0.54), v([0.041, 0.124, 0.211]) * (1.0 - day), 0.33)
        if c.name == "pond":
            # Cool skylight from the mouth, warm glancing light raking
            # over the paintings. Both sources stay put in the shelter.
            warm = 1.0 - smooth(3.84, 5.7, t)
            c.lamp(
                5,
                (4.94 - c.distance, 0.611, -0.358),
                v([1.947, 0.816, 0.319]) * warm * (0.46 + 0.54 * smooth(0.37, 2.1, t)),
                0.493,
            )
            c.lamp(1, (2.61 - c.distance, 0.643, -0.363), v([0.892, 0.395, 0.158]) * warm, 0.543)
    elif c.name == "fire":
        lightning = smooth(28.86, 28.98, t) * smooth(29.32, 29.026, t) + 0.161 * smooth(
            29.29, 29.37, t
        ) * smooth(29.58, 29.37, t)
        leader = smooth(28.63, 28.96, t) * smooth(29.47, 29.06, t)
        flame = smooth(29.04, 29.87, t) * (1.0 + 0.059 * sin(13.13 * t) + 0.036 * cos(22.7 * t))
        c.sun = (0.56, 0.36, -0.71)
        c.sunSize = 0.0
        c.key = v([0.184, 0.312, 0.652]) + lightning * v([1.37, 2.91, 5.61])
        c.sky = v([0.003, 0.009, 0.031]) + lightning * v([0.017, 0.031, 0.067])
        c.horizon = v([0.197, 0.076, 0.031]) + lightning * v([0.113, 0.267, 0.589])
        c.fog = v([0.043, 0.061, 0.083]) + lightning * v([0.039, 0.094, 0.224])
        c.rays = 0.32
        c.cloud = 1.206
        c.density = 0.047
        c.stars = 0.29
        c.ambient = 0.421
        c.env = 0.18
        c.probe = (8, 0.123, 0.032)
        c.bloom = 1.031
        # The flash passes, revealing real flames on the broken branch.
        # The camera, blackened wood and volume share one key.
        close = smooth(29.6, 30.96, t)
        c.aux[1] = (lightning, flame, leader, close)
        c.aux[5, :3] = c.torch
        c.lamp(2, (3.41 - c.distance, 2.89, -0.946), flame * v([27.34, 7.23, 1.14]), 0.626, 0.019)
        # Second, lower pool of light as the bark below the fracture catches.
        lower = smooth(29.67, 30.68, t) * (0.97 + 0.083 * sin(8.97 * t) + 0.061 * sin(15.33 * t))
        c.lamp(1, (4.32 - c.distance, 1.69, -0.759), lower * v([5.44, 1.63, 0.244]), 0.771, 0.013)
        c.lamp(
            3,
            (-1.37 + 0.49 * close, 2.4, 0.4 - 1.87 * close),
            v([0.16, 0.33, 1.17]) + close * v([1.51, 2.91, 4.87]),
            0.47,
        )
        c.key += v([0.094, 0.307, 0.616]) * close
        if close > 0.0:
            # The lightning channels are free again. Let the cold sky catch
            # his shoulder and keep a delicate highlight in the shadow eye.
            c.lamp(4, (-0.63, 2.03, -0.74), close * v([0.956, 1.66, 3.291]), 0.286)
            c.lamp(5, (0.247, 1.806, 1.516), close * v([0.137, 0.213, 0.416]), 0.713)
        else:
            c.lamp(
                4,
                (3.79 - c.distance, 3.21, -0.84),
                lightning * v([24.5, 35.0, 73.4]),
                0.233,
                0.0096,
            )
            c.lamp(5, (1.26 - c.distance, 5.11, -1.07), leader * v([2.51, 6.13, 13.4]), 0.57, 0.03)
        if c.light[0][3]:
            # Most of the glow now comes from air inside the moving plume.
            x, y, z, r, red, green, blue, _ = c.light[0]
            c.light[0] = (
                x,
                y,
                z,
                r,
                red,
                green * (1.0 + 0.274 * close),
                blue * (1.0 + 0.724 * close),
                1.22 - 0.892 * close,
            )
            c.shade(0, 0.27, (0, 1.0, 0), 1.31)
    elif c.name == "ice":
        c.sun = (0.61, 0.12, -0.84)
        c.key = (2.84, 2.33, 1.79)
        c.sunSize = 2.03
        c.sky = (0.034, 0.104, 0.213)
        c.horizon = (0.83, 0.739, 0.647)
        c.cloud = 1.217
        c.fog = (0.422, 0.589, 0.767)
        c.density = 0.0121
        c.rays = 0.28
        c.probe = (7, 0.416, 0.164)
        c.env = 0.62
        c.exposure = 0.632
        c.ambient = 0.621
        # Wind strips heat from the same practical as it crosses into snow.
        tip = c.torch
        if 40.49 < t < 42.0:
            from walker_pose import pose, xyz
            from walker_props import char_matrix

            tip = xyz(char_matrix(pose(t, c.step), t), v([0.0, 0.316, 0.0]))
        c.aux[1, 2:] = (1.0 - smooth(39.61, 41.94, t), 1.0)
        c.aux[5, :3] = tip
        if c.light[0][3]:
            c.light[0] = (*tip, *c.light[0][3:7], 0.97)
    else:
        dusk = smooth(47.1, 51.61, t)
        c.sun = (0.96, 0.143 - 0.114 * dusk, -0.492)
        c.sunSize = 3.14 * (1.0 - dusk)
        c.sky = mix(v([0.081, 0.213, 0.411]), v([0.009, 0.022, 0.053]), dusk)
        c.horizon = mix(v([1.27, 0.639, 0.271]), v([0.388, 0.136, 0.092]), dusk)

        c.key = mix(v([5.57, 3.31, 1.46]), v([0.56, 0.287, 0.164]), dusk)
        c.density = 0.00143
        c.rays = 0.19
        c.cloud = 0.633
        c.env = 0.673
        c.probe = (5, 0.32 - 0.19 * dusk, 0.16 - 0.09 * dusk)
        c.stars = 0.621 * dusk
        c.aux[1] = (dusk, 0, 0, 0)
        c.shadow = (1.0, 0.51, -0.47, 5.45)
        c.lamp(2, (-0.84, 2.19, 1.14), (0.116, 0.191, 0.37), 0.601)
        c.lamp(3, (0.98, 0.74, -0.617), v([0.743, 0.173, 0.046]) * (0.371 + 0.77 * dusk), 0.49)
        c.contrast = 1.164
        c.exposure = 0.731 + 0.14 * dusk
        c.fog = mix(v([0.344, 0.382, 0.51]), v([0.133, 0.176, 0.269]), dusk)
        c.ambient = 0.69 + 0.31 * dusk

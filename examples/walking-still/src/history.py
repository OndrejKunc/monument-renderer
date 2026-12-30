"""Nine moving sets between the fire on the hill and the first street crossing.

Every stage inherits the travelling ground transform. The camera, edit, pose
and colour pipeline are shared across the film. Lighting follows local time.
"""

from importlib import import_module

from monument.space import mix, smooth, v

MODULES = {
    "fields": "history_fields",
    "nile": "history_nile",
    "silk": "history_courts",
    "palms": "history_road",
    "marble": "history_road",
    "empire": "history_courts",
    "voyage": "history_flight",
    "flight": "history_flight",
    "moon": "history_mare",
}


def build(s, name):
    getattr(import_module(MODULES[name]), name)(s)
    if name in {"silk", "palms"}:
        passing_standard(s)


def passing_standard(s):
    """The last silk standard crosses the lens in both adjoining sets.

    The traveller walks past it in five tenths of a second. Size and
    distance are chosen for the current gate. Weave, shading and the
    blur circle are resolved in 3D by the usual cloth and lens paths.
    """
    from math import radians, tan

    from monument.space import I, S, T, Z, axes

    from history_craft import standard

    def close(c):
        elapsed = c.t - 68.80
        if abs(elapsed) > 0.60:
            return T(0, -90, 0)
        x, y, z = axes(c.eye - c.target, c.roll)
        lens = I.copy()
        lens[:3, :3] = v((x, y, z)).T
        lens[:3, 3] = c.eye
        distance = 1.131
        h = 2.0 * distance * tan(radians(0.5 * c.fov))
        w = h * c.ar
        return (
            lens
            @ T(-2.018 * w * elapsed, 0.871 * h, -distance)
            @ Z(0.046 * c.ar)
            @ S(w * 0.201, h * 1.564, min(h, w) * 0.619)
        )

    with s.scope(close, parent=0):
        standard(s, I, (1.0, 1.0), "9e1d10", 1, vertical=True, detail=2.375, phase=[1.11])
        standard(
            s,
            T(0.241, 0.04, -0.093) @ S(0.082, 1.07, 0.371),
            (1.0, 1.0),
            "8f170d",
            4,
            vertical=True,
            detail=0.771,
            phase=[1.536],
        )


def rig(c):
    c.shadow = (0.0, 1.1, -3.4, 12.5)
    c.cloud = 0.37
    c.key = (6.48, 4.12, 2.45)
    c.sky = (0.124, 0.279, 0.44)
    c.horizon = (0.94, 0.72, 0.46)
    c.sun = (0.69, 0.39, -0.78)
    c.fog = (0.76, 0.527, 0.293)
    c.density = 0.017
    c.rays = 0.36
    c.dust = 0.036
    c.probe = (2, 0.437, 0.181)
    c.env = 0.546
    c.ambient = 0.64
    c.exposure = 0.718
    c.reflections = 0.48
    c.contrast = 1.087
    c.bloom = 0.748
    c.glow = 0.837
    c.vignette = 0.872
    c.penumbra = 0.0098
    if c.name == "fields":
        a = smooth(0.13, 0.78, c.u)
        rise = smooth(0.04, 0.94, c.u)
        c.sun = mix(v((0.77, 0.077, -0.64)), v((0.218, 0.327, -0.967)), rise)
        c.sunSize = 0.26 + 2.14 * smooth(0.28, 0.65, c.u)
        c.key = mix(v((0.217, 0.309, 0.516)), v((6.39, 4.14, 2.01)), a * a)
        c.sky = mix(v((0.005, 0.014, 0.053)), v((0.119, 0.247, 0.457)), a)
        c.horizon = mix(v((0.092, 0.074, 0.144)), v((1.22, 0.697, 0.342)), rise)
        c.fog = mix(v((0.041, 0.059, 0.136)), v((0.875, 0.594, 0.353)), a)
        c.density = 0.0123
        c.cloud = 0.614
        c.stars = 1.27 * (1 - a)
        c.ambient = 0.53 + 0.18 * a
        c.exposure = 1.479 - 0.82 * a
        c.probe = (5, 0.144 + 0.248 * a, 0.031 + 0.16 * a)
        c.rays = 0.14 + 0.189 * a
        c.shadow = (1.3, 0.46, -3.56, 13.42)
        c.bloom = 0.964
        c.aux[1, 0] = a
        c.lamp(2, (1.97, 2.73, -1.34), v((2.46, 0.961, 0.318)) * (1.0 - a), 1.471)
        c.lamp(3, (-0.91, 2.71, 1.01), v((1.331, 1.473, 2.017)) * (1.0 - a), 1.224)
    if c.name == "nile":
        c.sun = (0.919, 0.517, 0.273)
        c.key = (7.32, 5.29, 3.24)
        c.sky = (0.094, 0.257, 0.465)
        c.horizon = (1.073, 0.805, 0.491)
        c.fog = (0.758, 0.507, 0.342)
        c.sunSize = 1.627
        c.cloud = 0.237
        c.density = 0.0094
        c.exposure = 0.657
        c.shadow = (0.7, 1.4, -3.79, 15.31)
        c.lamp(2, (9.1 - c.distance, 5.38, -5.171), (18.9, 12.76, 9.43), 1.137)
        c.rays = 0.287
        c.dust = 0.087
    if c.name == "silk":
        c.sun = (-0.831, 0.446, -0.462)
        c.key = (7.24, 4.29, 2.07)
        c.fog = (0.241, 0.303, 0.421)
        c.sky = (0.062, 0.169, 0.274)
        c.horizon = (0.878, 0.654, 0.418)
        c.probe = (4, 0.411, 0.113)
        c.shadow = (0.0, 1.4, -5.7, 15.41)
        c.cloud = 0.861
        c.rays = 0.326
        c.density = 0.0087
        c.exposure = 0.817
        c.contrast = 1.163
        for k, x in enumerate((-1.846, 7.811)):
            c.lamp(2 + k, (x - c.distance, 1.827, -2.622), (24.5, 7.128, 1.818), 0.787)
        c.lamp(4, (1.41, 2.57, 1.93), (13.79, 9.97, 6.873), 1.37)
        c.lamp(5, (0.917, 2.27, -1.23), (5.71, 4.83, 6.649), 1.18)
    if c.name == "palms":
        c.sun = (0.581, 0.751, -0.623)
        c.key = (7.139, 5.516, 3.529)
        c.cloud = 0.327
        c.fog = (0.807, 0.579, 0.347)
        c.rays = 0.397
        c.density = 0.0124
        c.probe = (5, 0.432, 0.141)
        c.ambient = 0.631
        c.contrast = 1.116
        c.exposure = 0.742
        c.shadow = (0.0, 2.1, -3.1, 11.23)
        c.dust = 0.082
        # A warm spill at the gate and the cooler return off the opposite
        # gallery. Keep the two pools on the paving fixed as the actor passes.
        c.lamp(2, (1.81, 3.47, 1.71), (8.81, 6.97, 4.77), 1.517)
        c.lamp(3, (-1.67 - c.distance, 3.41, -0.96), (12.57, 8.717, 5.481), 1.59)
        c.lamp(4, (-1.19, 2.17, 1.63), (4.11, 5.45, 7.07), 1.25)
        c.lamp(5, (3.17 - c.distance, 3.65, -4.37), (25.46, 16.97, 8.18), 1.437)
    if c.name == "marble":
        c.sun = (-0.57, 0.82, -0.63)
        c.key = (6.84, 5.63, 4.32)
        c.sky = (0.027, 0.054, 0.107)
        c.horizon = (0.174, 0.235, 0.329)
        c.fog = (0.097, 0.114, 0.177)
        c.probe = (8, 0.243, 0.073)
        c.density = 0.0187
        c.rays = 0.219
        c.penumbra = 0.0069
        c.ambient = 0.563
        c.shadow = (0.0, 2.89, -4.73, 12.85)
        c.lamp(2, (3.4 - c.distance, 5.4, -3.26), (24.0, 16.8, 11.0), 1.47)
        from history_masons import LAMP

        c.lamp(3, LAMP + v([-c.distance, 0.192, 0.041]), (5.71, 2.23, 0.614), 0.493)
        c.lamp(4, (2.921 - c.distance, 1.22, -2.986), (2.53, 0.81, 0.24), 0.47)
        c.lamp(5, (6.641 - c.distance, 1.31, -3.38), (3.41, 1.16, 0.33), 0.43)
    if c.name == "empire":
        from history_courts import muzzle

        snow = smooth(0.634, 0.991, c.u)
        c.sun = (-0.238, 0.243, -0.971)
        c.key = (4.51, 3.636, 2.917)
        c.sky = (0.071, 0.134, 0.247)
        c.horizon = (0.924, 0.579, 0.368)
        c.fog = (0.341, 0.438, 0.613)
        c.density = 0.0113 + snow * 0.087
        c.cloud = 1.071
        c.stars = 0.0
        c.probe = (7, 0.467, 0.156)
        c.ambient = 0.671
        c.rays = 0.227
        c.dust = 0.04
        c.exposure = 0.821
        c.contrast = 1.166
        c.shadow = (0.7, 0.0, -3.73, 13.2)
        c.aux[1, 0] = snow
        c.aux[1, 1:] = muzzle(c, 0)
        c.aux[5, :3] = muzzle(c, 1)
        c.lamp(2, (2.31, 2.79, 1.417), (3.26, 2.741, 2.379), 1.64)
    if c.name == "voyage":
        from math import sin

        from history_flight import liner_position

        c.aux[1, :3] = liner_position(c.local)[:3, 3] - v((c.distance, 0.0, 0.0))
        c.aux[1, 3] = 0.021 * sin(c.local * 1.64)
        c.sun = (0.54, 0.857, -0.9)
        c.key = (5.23, 4.213, 3.329)
        c.sky = (0.047, 0.169, 0.359)
        c.horizon = (0.712, 0.671, 0.592)
        c.fog = (0.192, 0.292, 0.369)
        c.density = 0.00339
        c.cloud = 0.967
        c.probe = (5, 0.463, 0.187)
        c.env = 0.617
        c.rays = 0.168
        c.exposure = 0.701
        c.contrast = 1.137
        c.lamp(2, (2.31, 2.77, 1.53), (4.11, 3.16, 2.419), 1.537)
        c.shadow = (0.7, 3.54, -2.14, 16.91)
    if c.name == "flight":
        night = smooth(0.67, 1.0, c.u)
        c.sun = (-0.38, 0.29, -0.88)
        c.key = mix(v((6.41, 4.381, 2.761)), v((4.61, 4.31, 4.47)), night)
        c.sky = mix(v((0.071, 0.198, 0.421)), v((0.003, 0.014, 0.043)), night)
        c.horizon = mix(v((0.973, 0.703, 0.495)), v((0.116, 0.28, 0.541)), night)
        c.fog = (0.671, 0.749, 0.839)
        c.density = 0.0046
        c.cloud = 0.32
        c.probe = (5, 0.372, 0.197)
        c.env = 0.78
        c.exposure = 0.696
        c.rays = 0.16
        c.contrast = 1.117
        c.lamp(2, (2.67, 2.96, 1.17), (4.91, 3.87, 2.64), 1.72)
        c.aux[1, 0] = night
    if c.name == "moon":
        from history_mare import LAST

        c.aux[1] = LAST
        c.sun = (0.934, 0.213, -0.371)
        c.sky = (0.0, 0.0, 0.0)
        c.horizon = (0.0, 0.0, 0.0)
        c.key = (8.57, 8.16, 7.92)
        c.probe = (9, 0.09, 0.024)
        c.ambient = 0.436
        c.env = 0.142
        c.cloud = c.rays = c.dust = c.stars = c.density = 0.0
        c.sunSize = 0.0
        c.exposure = 0.822
        c.shadow = (0.0, 0.1, -2.8, 10.43)
        c.contrast = 1.147
        c.penumbra = 0.0028
        c.lamp(2, (-4.2, 4.2, 1.2), (1.31, 2.67, 4.58), 2.41)
        # Floor bounce through the shadow side of the thermal gaiters.
        c.lamp(3, (-0.371, -0.32, 1.44), (0.37, 0.393, 0.416), 0.991)

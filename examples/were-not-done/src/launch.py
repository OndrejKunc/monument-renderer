"""The return. Upright match across the sun, arming and lifting off.

Slow movement on the launch equipment gives way to 3 progressively
faster viewpoints. Motion and all release latches use the song clock.
"""

from functools import partial
from edit import Shot, camera, orbit
from cosmodrome import *
import ignition, shore


def build(small=False, site=True):
    s = Scene(small)
    ignition.install(s)
    loadout(s, True)
    if site:
        install(s)
        shore.install(s)
    else:
        flash(s)
        trench(s)
        table(s)
        tower(s)
    return s


def site_light(c):
    t = c.t
    c.type = 445
    c.key = (5.31, 3.51, 2.29)
    c.sun = ignition.SUN
    c.sky = (0.103, 0.241, 0.439)
    c.fog = (0.481, 0.434, 0.371)
    c.horizon = (0.552, 0.477, 0.364)
    c.rays = 0.0
    c.dust = 0.0
    c.density = 0.000397
    c.cloud = 0.437
    c.probe = (4, 0.44, 0.17)
    c.ambient = 0.611
    c.env = 0.883
    c.bloom = 0.743
    c.glow = 0.933
    c.grit = 0.889
    c.contrast = 1.036
    c.warm = 0.049
    c.exposure = 1.0
    c.shadow = (0.0, 41.0, 0.0, 68.0)
    c.penumbra = 0.0076
    power = 1.0
    vapour = 1.0
    if c.name == "pilotlight":
        power = 0.957
        vapour = 0.873
        c.exposure = 0.871
        c.shadow = (0.0, 15.711, 0.0, 7.347)
        c.lamp(4, (3.89, 12.681, 2.741), (5.62, 10.36, 17.114), 1.133)
        c.lamp(5, (-5.41, 12.61, 0.64), (13.641, 6.761, 2.339), 1.15)
    if c.name == "deflect":
        power = 0.901 - 0.231 * smooth(LIGHT + 0.073, LIFT, t)
        vapour = 0.617
        c.exposure = 0.86 - 0.129 * smooth(LIGHT + 0.041, LIFT, t)
        c.shadow = (0.0, 14.427, 0.0, 11.347)
    if c.name in ("pilotlight", "deflect"):
        c.cloud = 0.181
        c.bloom = 0.549
        c.glow = 0.831
        c.env = 0.743
        c.ambient = 0.461
        c.vignette = 1.129
        c.rays = 0.0
    if c.name == "clear":
        c.bloom = 0.68
        c.shadow = (0.0, 43.0, 0.0, 59.0)
        c.lamp(4, (16.241, 36.211, 10.43), (137.0, 204.0, 299.0), 2.74)
    if c.name == "unhook":
        c.shadow = (-4.73, 57.11, 0.0, 11.731)
        vapour = 0.323
        c.lamp(4, (-7.317, 59.441, 3.841), (22.0, 31.0, 46.0), 0.991)
        c.lamp(5, (-5.167, 58.471, -3.487), (27.3, 18.112, 6.961), 0.436)
        c.exposure = 0.947
    if c.name == "salute":
        c.shadow = (0.0, 51.631, 0.0, 19.917)
        c.lamp(4, (5.117, 51.771, 6.331), (32.4, 41.127, 53.42), 1.311)
        c.lamp(5, (-5.486, 47.618, 0.711), (32.0, 15.067, 5.437), 1.141)
        c.contrast = 1.072
    if c.name == "ascentcam":
        c.shadow = (0.0, DECK + climb(c.t) + 7.0, 0.0, 48.0)
        c.bloom = 0.541
    if c.name == "highfire":
        c.shadow = (0.0, DECK + climb(c.t) + 31.0, 0.0, 43.0)
        c.bloom = 0.533
        c.cloud = 0.318
        c.contrast = 1.093
        c.density = 0.000264
        c.sky = (0.073, 0.161, 0.357)
        c.fog = (0.397, 0.394, 0.387)
        c.exposure = 0.87
    ignition.light(prime_fx(c), power=power, vapour=vapour)


def launch(c):
    k = int(c.tall)
    u = c.u
    t = c.t
    site_light(c)
    if c.name == "upend":
        # The end of the runway in 'ahead' is in the upper-right field.
        a = (51.241 - 2.117 * k - (20.613 + 0.117 * k) * u) * rad
        r = 6.941 + 1.176 * k + (6.117 + 1.73 * k) * u
        xo = v((sin(a) * r, 81.49 - 7.617 * u, cos(a) * r))
        aim = mix(v((0.0, 80.921, 0.0)), v((0.016, 79.393, 0.0)), u)
        c.camera(
            xo,
            aim,
            41.341 + 15.761 * k + 4.617 * u,
            -4.731 + 6.887 * u,
            shift=(-0.049 * (1.0 - u), 0.0),
            aperture=0.041,
            near=0.061,
            far=22031.0,
        )
        c.focus = mix(31.247, 5.119 + 5.161 * u + 1.261 * k, smooth(0.0, 0.377, u))
        c.shadow = (0.0, 78.91, 0.0, 12.37)
        c.warm = 0.391 - 0.174 * u
        c.glow = 1.13
        c.bloom = 1.267 - 0.414 * u
        c.exposure = 1.267 - 0.313 * u
    elif c.name == "guiana":
        # Descending parallax across the river and water tower.
        p = 0.873 * u + 0.127 * u * u
        orbit(
            c,
            (-1.0, 46.0, -1.0),
            (0.0, 44.0, -0.761),
            (35.733, 24.517),
            (188.121 + 11.0 * k, 107.1 + 9.81 * k),
            (125.313, 34.87),
            (33.714 + 13.841 * k, 46.36 + 9.431 * k),
            (-3.23, 1.53),
            u=p,
            aperture=0.116,
            near=0.44,
            far=19262.0,
        )
        c.shadow = (0.0, 23.0, 0.0, 121.47)
        c.density = 0.000249
        c.fog = (0.394, 0.398, 0.421)
        c.contrast = 1.069
        c.ambient = 0.735
        c.glow = 1.136
        c.exposure = 1.041
        c.key = (6.1, 3.737, 2.13)
    elif c.name == "unhook":
        # Nose forward along the umbilical to the vent.
        eye = mix(v((-9.739, 58.571, 4.381)), v((-6.147, 55.916, 3.791)), u)
        aim = mix(v((-5.641, 57.437, 0.16)), v((-3.271, 57.494, -0.137)), u)
        if k:
            eye += v((-1.376, 0.07, 1.331))
        c.camera(
            eye,
            aim,
            29.41 + 17.48 * k + 2.271 * u,
            7.061 - 11.711 * u,
            aperture=0.041,
            near=0.071,
            far=7117.0,
        )
    elif c.name == "salute":
        # Clear the conical noses before folding both arms into profile.
        q = 0.71 * u + 0.29 * u * u
        a = (-3.357 + 18.761 * q) * rad
        r = 11.341 + 1.641 * k + 15.347 * q
        h = 46.147 - 5.637 * q
        eye = v([sin(a) * r, h, cos(a) * r])
        aim = v([0.0, 46.247 + 5.33 * q, 0.674])
        c.camera(
            eye,
            aim,
            32.163 + 11.467 * k + q * (13.33 + 1.871 * k),
            -2.937 + 4.37 * u,
            aperture=0.062,
            near=0.183,
            far=12931.0,
        )
        c.focus = float(norm(eye - aim)[0]) - 1.731
    elif c.name == "pilotlight":
        v0 = (0.641, 13.414, 5.637)
        v1 = (-0.54, 12.761, 5.321)
        n = smooth(BURN + 0.141, BURN + 0.438, t)
        wiggle = sin((t - BURN) * 46.121) * n
        camera(
            c,
            (v0, (0.0, 15.03, 0.0), 35.313 + 18.817 * k, 1.821),
            (v1, (0.0, 14.451, 0.0), 37.71 + 19.731 * k, -0.831),
            near=0.124,
            far=517.0,
            aperture=0.024,
        )
        c.eye += v([0.0031, 0.0071, 0.0021]) * wiggle
        c.roll += 0.001 * wiggle
    elif c.name == "deflect":
        camera(
            c,
            ((-6.4, 8.65, 4.6), (0.0, 10.92, 0.0), 62.617 + 9.471 * k, 4.38),
            ((-9.73, 7.79, 5.71), (0.0, 11.29, 0.0), 51.77 + 9.711 * k, -1.471),
            near=0.13,
            far=677.0,
            aperture=0.033,
        )
        w = 0.003 + 0.051 * smooth(LIGHT - 0.06, LIGHT + 0.23, t)
        c.eye += w * v([sin(t * 57.17), cos(t * 51.41), sin(t * 69.0)])
        c.roll += w * 0.117 * sin(t * 53.0)
    elif c.name == "clear":
        if k:
            camera(
                c,
                ((113.0, 13.0, 57.0), (0.0, 38.0, 0.0), 52.0, 0.0),
                ((104.0, 15.0, 66.0), (0.0, 41.5, 0.0), 54.0, 0.0),
                near=0.391,
                far=20961.0,
                aperture=0.11,
            )
        else:
            camera(
                c,
                ((61.0, 19.0, 99.0), (0.0, 41.0, 0.0), 44.0, -0.31),
                ((53.0, 12.0, 94.0), (0.0, 44.7, 0.0), 47.3, 0.11),
                near=0.39,
                far=20961.0,
                aperture=0.113,
            )
        c.eye += v((0.017, 0.037, 0.021)) * sin(t * 52.4)
    elif c.name == "ascentcam":
        p = 0.89 * u + 0.11 * u * u
        eye = (-9.0 + 0.137 * k, DECK + climb(t) + 38.0, 6.57 + 2.69 * p)
        c.camera(
            eye,
            (0.0, 9.0 + 3.0 * p, 0.0),
            81.0 + 15.0 * k - 7.81 * p,
            -11.0 + 19.9 * p,
            near=0.217,
            far=9071.0,
            aperture=0.061,
        )
        c.roll += 0.00141 * sin(t * 60.0)
    elif c.name == "highfire":
        aim = (0.0, mix(103.0, 151.0, u), 0.0)
        eye = (28.0, 3.0, 44.0)
        c.camera(
            eye,
            aim,
            35.0 + 7.31 * k - (12.71 + 1.11 * k) * u,
            -5.117 + 7.13 * u,
            near=0.447,
            far=21031.0,
            aperture=0.117,
        )
    else:
        raise KeyError(c.name)


chute = partial(build, site=False)
cut_za = (
    [
        Shot(141.47, "upend", build, launch, 14, 0.373),
        Shot(142.19, "guiana", build, launch, 13, 0.449),
        Shot(143.414, "unhook", build, launch, 14, 0.389),
        Shot(144.43, "salute", build, launch, 14, 0.413),
        Shot(146.35, "pilotlight", chute, launch, 15, 0.381),
        Shot(147.75, "deflect", chute, launch, 15, 0.421),
        Shot(149.24, "clear", build, launch, 14, 0.469),
        Shot(150.99, "ascentcam", build, launch, 13, 0.386),
        Shot(152.15, "highfire", build, launch, 14, 0.431),
    ],
    AIR_SHOT,
)

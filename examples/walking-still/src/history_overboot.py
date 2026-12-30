"""An insulating boot over the articulated inner shoe of the lunar suit.

The toe bellows, sole, last and soil impression share the measured foot
scale. The lower edge remains on the original rubber tread blocks.
"""

from math import pi

import numpy as np
from monument.geometry import Shape, cube, drum, gridcols, join, ribbon
from monument.space import S, T, X, Y, Z

from walker_cloth import weights
from walker_form import FOOT, OTHER, SHIN, TOE, ramp, side
from walker_mesh import rings


def vamp(x, t, lift=0.0):
    # Thick insulating liner. It is pulled up inside the gaiter at the
    # ankle, but a concertina fold is free over the ball of the foot.
    x, t = np.broadcast_arrays(x, t)
    c = np.clip(np.cos(t), 0.0, 1.0)
    s = np.sin(t)
    h = np.interp(
        x,
        [0.016, 0.031, 0.055, 0.086, 0.117, 0.141, 0.174, 0.198, 0.215, 0.222],
        [0.154, 0.157, 0.143, 0.117, 0.101, 0.092, 0.087, 0.078, 0.063, 0.042],
    )
    w = np.interp(
        x,
        [0.016, 0.029, 0.064, 0.091, 0.139, 0.174, 0.192, 0.211, 0.218, 0.222],
        [0.056, 0.059, 0.059, 0.058, 0.062, 0.059, 0.052, 0.037, 0.026, 0.008],
    )
    snug = 0.0019 * np.sin(213.0 * x + 1.84 * s + 0.14) * np.cos(t * 2.7)
    pleat = np.exp(-(((x - 0.118) / 0.038) ** 2)) * (0.00231 * np.sin(x * 271.0 - 2.17 * c))
    roll = 0.028 + 0.011 * ramp(0.174, 0.216, x)
    y = roll + (h - roll + snug + pleat + lift) * c**0.679
    z = (w + pleat * 0.4 + lift) * np.sign(s) * abs(s) ** 0.807
    return np.stack((x, y, z), axis=-1)


def overshoes(actor):
    a = actor.form
    silica = actor.material(105, "d6d4c9", 0.08, 0.713, wear=0.214)
    dusty = actor.material(105, "a6a6a1", 0.05, 0.764, wear=0.316)
    web = actor.material(105, "d7d4be", 0.09, 0.698, wear=0.23)
    seat = actor.material(116, "393d46", 0.038, 0.691, wear=0.313)
    pad = actor.material(116, "696b70", 0.054, 0.763, wear=0.253)
    bead = actor.material(116, "8c9092", 0.06, 0.674, wear=0.174)
    stay = actor.material(109, "a2aab2", 0.843, 0.336, wear=0.117)
    clasp = actor.material(109, "bd683e", 0.573, 0.462, wear=0.104)

    for k, j in ((1, 0), (-1, OTHER)):
        local = T(side(a.ankle, k) * [1.0, 0.0, 1.0]) @ Y(-a.foot_angle * k) @ S(1.072, 1.0, 1.072)

        def sew(mesh, m, flex=True, j=j, local=local):
            x, y, _ = mesh.data[:, :3].T
            toe = ramp(0.099, 0.156, x)
            calf = ramp(0.067, 0.129, y) if flex else np.zeros(len(x))
            b = weights(
                len(x),
                {FOOT + j: (1.0 - toe) * (1.0 - calf), TOE + j: toe * (1.0 - calf), SHIN + j: calf},
            )
            actor.sew(mesh.place(local), m, b)

        # The bottom ply turns into a flexible bumper above the toes.
        # It is interrupted by the grooves between individual lugs.
        def wall(h, r, k=k):
            angle = np.arange(172)[None, :] * (2 * pi / 172)
            co, si = np.cos(angle), np.sin(angle)
            x = 0.076 + 0.1415 * np.sign(co) * abs(co) ** 0.821 * r
            z = (0.051 + 0.007 * co + 0.006 * np.sin(3.0 * co)) * np.sign(si) * abs(si) ** 0.731 * r
            z += 0.0013 * k * ramp(0.107, 0.217, x)
            y = h + 0.012 * ramp(0.165, 0.23, x) ** 2
            return np.stack((x, y, z), axis=-1)

        for m, profile in (
            (seat, [(0.003, 0.98), (0.006, 1.022), (0.011, 1.055), (0.017, 1.054), (0.019, 1.031)]),
            (
                pad,
                [
                    (0.016, 1.031),
                    (0.019, 1.053),
                    (0.026, 1.049),
                    (0.029, 1.043),
                    (0.033, 1.023),
                    (0.035, 0.897),
                ],
            ),
            (bead, [(0.024, 1.043), (0.026, 1.064), (0.028, 1.062), (0.03, 1.039)]),
        ):
            h, r = np.asarray(profile).T[:, :, None]
            sew(rings(wall(h, r)), m)
        lugs = []
        for d in (-1, 1):
            for x in np.linspace(-0.047, 0.195, 13):
                co = np.sign(x - 0.076) * abs((x - 0.076) / 0.1415) ** (1.0 / 0.821)
                w = (0.051 + 0.007 * co + 0.006 * np.sin(3.0 * co)) * abs(1.0 - co * co) ** 0.365
                z = 1.006 * d * w + 0.0013 * k * ramp(0.107, 0.217, x)
                grip = T(x, 0.011 + 0.011 * ramp(0.165, 0.224, x), z) @ Y(d * 0.199)
                lugs.append(cube(0.127, 1).place(grip @ S(0.012, 0.017, 0.012)))
        sew(join(*lugs), seat)

        def cover(x0, x1, amount, m, steps=23, lift=0.0):
            t = np.linspace(-pi / 2, pi / 2, 47)[None, :]
            v = np.linspace(0.0, 1.0, steps)[:, None]
            x = x0 + (x1 - x0) * v + amount * np.cos(t)
            p = vamp(x, t, lift)
            sew(Shape(p, gridcols(47, steps)), m)
            return p

        cover(0.018, 0.222, 0.0, silica, 97)
        # Scuff cloth is wrapped from one side over the front of the
        # foot. The two raised rolls keep regolith out of its seams.
        cap = cover(0.168, 0.222, 0.0, dusty, 27, 0.0021)
        sew(ribbon(cap[0], 0.00172, 7), bead)
        for i in range(3):
            x = 0.115 + 0.0143 * i
            baffle = cover(x, x + 0.008, 0.0053, silica, 6, 0.00291)
            sew(ribbon(baffle[0], 0.00136, 6), dusty)
        # A woven pull crosses the instep. A flat steel lever outside the
        # foot clamps it down. Both rails follow the calf / foot blend.
        under = cover(0.056, 0.097, 0.0077, seat, 13, 0.0021)
        strap = cover(0.059, 0.094, 0.0077, web, 11, 0.00387)
        sew(ribbon(under[0], 0.00153, 6), bead)
        for i in (1, 9):
            sew(ribbon(strap[i], 0.00107, 5), silica)
        top = T(0.079, 0.067, k * 0.06) @ X(-0.207 * k) @ Z(-0.083)
        sew(cube(0.184, 2).place(top @ S(0.041, 0.032, 0.006)), stay)
        sew(cube(0.097, 2).place(top @ T(z=0.004 * k) @ S(0.032, 0.024, 0.004)), seat)
        sew(cube(0.191, 2).place(top @ T(-0.002, 0.003, 0.006 * k) @ S(0.026, 0.013, 0.004)), bead)
        sew(cube(0.161, 2).place(top @ T(-0.009, 0.003, 0.009 * k) @ S(0.009, 0.013, 0.003)), clasp)
        for x in (-0.016, 0.016):
            sew(
                drum(10, 0.103).place(
                    top @ T(x, -0.004, 0.004 * k) @ X(pi / 2) @ S(0.0023, 0.003, 0.0023)
                ),
                stay,
            )

        # Outer boot heel counter, behind the flexing instep.
        t = np.linspace(0.931, 2.0 * pi - 0.931, 81)[None, :]
        v = np.linspace(0.0, 1.0, 19)[:, None]
        height = 0.023 + (0.067 + 0.013 * np.cos(t)) * v
        x = 0.006 + (0.071 + 0.004 * v) * np.cos(t)
        z = (0.056 + 0.004 * v) * np.sin(t)
        shield = np.stack((x, height, z), axis=-1)
        sew(Shape(shield, gridcols(81, 19)), dusty)
        sew(ribbon(shield[-1], 0.00217, 7), seat)
        for i in (6, 9, 12):
            sew(ribbon(shield[i], 0.00171, 7), bead)

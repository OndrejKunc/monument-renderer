"""Walking Still • articulated lasts and fitted uppers, ball to ankle."""

from math import pi

import numpy as np

from monument.geometry import Shape, ball, cube, drum, gridcols, join, ribbon
from monument.space import T, S, X, Y, Z, v
from walker_cloth import weights, loop
from walker_form import FOOT, SHIN, TOE, OTHER, side, ramp
from walker_mesh import rings


def boots(actor, style="field"):
    a = actor.form
    eva = style == "moon"
    trainer = style == "street"
    mech = style == "mech"
    wool = style == "pelt"
    tall = style in {"officer", "pelt", "flight"}
    outsole = actor.material(116, "262a32" if not trainer else "525059", 0.12, 0.64, wear=0.16)
    welt = actor.material(116, "e1dccc" if trainer or eva else "64503c", 0.13, 0.53, wear=0.21)
    leather = actor.material(
        106, "cdd0c9" if trainer else "634127" if wool else "322e2d", 0.017, 0.47, wear=0.21
    )
    stripe = actor.material(109, "b77343", 0.73, 0.34, wear=0.067)
    thread = actor.material(105, "ebe5cd" if trainer or eva else "8e7452", rough=0.71)
    trim = actor.material(106, "223448", 0.21, 0.427)
    shell = actor.material(117, "c0c6c1" if eva else "485564", 0.69, 0.363, wear=0.131)
    if trainer:
        welt = actor.material(116, "b4a389", 0.07, 0.59, wear=0.185)
        leather = actor.material(106, "3e332e", 0.046, 0.461, wear=0.216)
        thread = actor.material(105, "87705b", rough=0.676, wear=0.26)
        trim = actor.material(106, "241c19", 0.15, 0.42)
        stripe = actor.material(109, "93694c", 0.27, 0.484, wear=0.175)
    if eva:
        leather = actor.material(105, "e6e5de", 0.09, 0.61, wear=0.133)
        stripe = actor.material(106, "253d56", 0.22, 0.44)
    if mech:
        leather = actor.material(117, "1b222e", 0.721, 0.321, wear=0.148)
        stripe = actor.material(118, "9ff5fc", 0.52, 0.194, 1.71, wear=0.04)
        welt = actor.material(117, "5f7487", 0.843, 0.314, wear=0.13)
    for k, j in [(1, 0), (-1, OTHER)]:
        anchor = side(a.ankle, k) * [1, 0, 1]
        orientation = T(anchor) @ Y(-a.foot_angle * k)
        factor = 1.072 if eva else 1.027 if wool else 1.0

        def sew(mesh, material, cuff=False):
            p = mesh.data[:, :3]
            toe = ramp(0.099, 0.156, p[:, 0])
            shin = ramp(0.067, 0.129, p[:, 1]) if cuff else np.zeros(len(p))
            w = weights(
                len(toe),
                {FOOT + j: (1 - toe) * (1 - shin), TOE + j: toe * (1 - shin), SHIN + j: shin},
            )
            actor.sew(mesh.place(orientation @ S(factor, 1.0, factor)), material, w)

        def sole(profile, material):
            theta = np.linspace(0, 2 * pi, 81)[:-1][None, :]
            co, si = np.cos(theta), np.sin(theta)
            h, r = v(profile).T[:, :, None]
            x = 0.076 + 0.1415 * np.sign(co) * abs(co) ** 0.821 * r
            y = h + 0.012 * ramp(0.165, 0.23, x) ** 2
            z = (0.051 + 0.007 * co + 0.006 * np.sin(3 * co)) * np.sign(si) * abs(si) ** 0.731 * r
            z += 0.0013 * k * ramp(0.107, 0.217, x)
            sew(rings(np.stack([x, y, z], axis=2)), material)

        h = 0.033 if eva else 0.019 if trainer else 0.023
        sole(
            [(0.002, 0.001), (0.002, 0.976), (0.004, 1.01), (0.009, 1.024), (0.011, 1.014)], outsole
        )
        sole([(0.009, 1.009), (0.012, 1.031), (h - 0.004, 1.02), (h, 1.004), (h, 0.79)], welt)
        # Repeated chevron blocks on the negative side read on the regolith.
        blocks = []
        for x in np.linspace(-0.047, 0.195, 13):
            for d in (-1, 1):
                y = 0.001 + 0.011 * ramp(0.165, 0.224, x)
                w = np.interp(x, [-0.047, 0.021, 0.132, 0.195], [0.032, 0.04, 0.055, 0.041])
                blocks.append(
                    cube(0.065, 1).place(T(x, y, d * w * 0.5) @ Y(d * 0.213) @ S(0.012, 0.006, w))
                )
        sew(join(*blocks), outsole)
        # The toe dome, instep and foxing are one continuous piece of leather.
        t = np.linspace(-pi / 2, pi / 2, 36)[None, :]
        x = np.linspace(-0.064, 0.218, 48)[:, None]
        height = np.interp(
            x,
            [-0.064, -0.048, -0.025, 0.016, 0.055, 0.089, 0.129, 0.19, 0.218],
            [0.034, 0.111, 0.145, 0.145, 0.117, 0.092, 0.078, 0.068, 0.035],
        )
        z = np.interp(
            x,
            [-0.064, -0.046, -0.016, 0.031, 0.075, 0.142, 0.19, 0.215, 0.218],
            [0.009, 0.036, 0.044, 0.049, 0.048, 0.057, 0.044, 0.02, 0.004],
        )
        arch = (height - h) * np.power(np.maximum(0, np.cos(t)), 0.673)
        y = h - 0.004 + arch + 0.0026 * np.cos(113 * x + np.sin(t * 5)) * np.sin(t * 2)
        upper = np.stack(np.broadcast_arrays(x, y, z * np.sin(t)), axis=2)
        sew(Shape(upper, gridcols(len(t[0]), len(x))), leather, True)
        top = 0.292 if eva else 0.39 if tall else 0.132 if trainer else 0.224
        u = np.linspace(0, 1, 29)[:, None]
        t = np.linspace(0, 2 * pi, 65)[:-1][None, :]
        y = 0.061 + (top - 0.061) * u
        pinch = np.sin(u * 19 + 0.65 * np.sin(5 * t))
        radius = 0.049 + 0.009 * np.sin(np.pi * u * 0.5) + 0.003 * pinch
        if eva or tall:
            radius += 0.019 * ramp(0.073, 0.22, y)
        # Account for the 20° toe-out already present in the leg survey.
        dx = np.interp(
            y, [0.061, 0.124, 0.198, 0.274, 0.388], [0.002, -0.002, -0.009, -0.008, 0.014]
        )
        dz = k * np.interp(
            y, [0.061, 0.124, 0.198, 0.274, 0.388], [0.001, -0.004, -0.009, -0.017, -0.028]
        )
        if eva:
            centre = (y - a.ankle[1]) / (a.knee[1] - a.ankle[1])
            dx = centre * (a.knee[0] - a.ankle[0])
            dz = centre * (a.knee[2] - a.ankle[2]) * k
        theta = a.foot_angle * k
        zz = radius * np.sin(t) + (dz * np.cos(theta) - dx * np.sin(theta)) / factor
        x = (0.003 + radius) * np.cos(t) + (dx * np.cos(theta) + dz * np.sin(theta)) / factor
        gaiter = np.stack(np.broadcast_arrays(x, y, zz), axis=2)
        hem = gaiter[-1:].copy()
        hem[:, :, 0] *= 0.63
        hem[:, :, 2] *= 0.63
        hem[:, :, 1] -= 0.004
        sew(rings(np.concatenate((gaiter, hem))), leather, True)
        for level, width, mat in [(0, 0.003, trim), (27, 0.005, trim), (28, 0.0037, welt)]:
            sew(loop(gaiter[level], width), mat, True)
        if eva or mech or tall:
            for i in [6, 12, 17, 22]:
                panel = gaiter[i : i + 3].copy()
                panel[:, :, [0, 2]] *= 1.042
                sew(rings(panel), shell if (eva or mech) else leather, True)
                sew(loop(panel[0], 0.0032), stripe, True)
            for i in [13, 20]:
                clamp = T(0.005, gaiter[i, 0, 1], ((0.054 if eva else 0.06) * k))
                sew(cube(0.083).place(clamp @ S(0.036, 0.024, 0.009)), shell, True)
                sew(
                    cube(0.065).place(clamp @ T(0, 0, 0.005 * k) @ S(0.021, 0.012, 0.003)),
                    stripe,
                    True,
                )
        if trainer or eva or mech:
            # Raised crossed laces with eyelet stays, not a painted line.
            laces, eyes = [], []
            for i in range(7):
                x = 0.041 + 0.012 * i
                for d in (-1, 1):
                    t = np.linspace(0.0, 1.0, 9)
                    z = (0.026 - 0.052 * t) * d
                    px = x + 0.011 * t
                    y = np.interp(px, [0.041, 0.055, 0.089, 0.129], [0.133, 0.118, 0.089, 0.079])
                    y = y - 0.0165 * (z / 0.039) ** 2
                    strand = np.stack((px, y + 0.0025 * d, z), axis=-1)
                    laces.append(ribbon(strand, 0.0018 if trainer else 0.0027, 6))
                    eyes.append(
                        drum(10, 0.06).place(T(strand[0]) @ X(0.37 * d) @ S(0.0034, 0.002, 0.0034))
                    )
            if not mech:
                sew(join(*laces), thread, True)
                sew(join(*eyes), trim, True)
            else:
                # The toe stays flexible beneath six ceramic flex plates.
                for i in range(6):
                    a0 = 0.028 + 0.029 * i
                    t = np.linspace(-1.38, 1.38, 24)[None, :]
                    u = np.linspace(0, 1, 7)[:, None]
                    x = a0 + 0.033 * u + 0.008 * np.cos(t) * np.sin(u * 2.7)
                    z = np.interp(
                        x,
                        [0.016, 0.031, 0.075, 0.142, 0.19, 0.218],
                        [0.055, 0.056, 0.055, 0.064, 0.05, 0.009],
                    )
                    hh = np.interp(
                        x,
                        [0.016, 0.055, 0.089, 0.129, 0.19, 0.218],
                        [0.159, 0.132, 0.107, 0.099, 0.085, 0.044],
                    )
                    off = -0.007 * np.abs(2 * u - 1.0) ** 4
                    y = h + (hh - h + off) * np.cos(t) ** 0.67
                    q = np.stack((x, y, (z + off) * np.sin(t)), axis=2)
                    sew(Shape(q, gridcols(24, 7)), shell, True)
                    sew(ribbon(q[1], 0.0017, 6), stripe if i == 3 else welt, True)
            for d in (-1, 1):
                u = np.linspace(0.0, 1.0, 39)
                x = -0.019 + 0.187 * u
                hline = np.interp(x, [-0.019, 0.037, 0.128, 0.168], [0.091, 0.045, 0.042, 0.048])
                for dy, rad, coat in [(0.0, 0.0047, trim), (0.006, 0.0021, stripe)]:
                    y = hline + dy
                    width = np.interp(
                        x, [-0.016, 0.031, 0.075, 0.142, 0.19], [0.044, 0.049, 0.048, 0.057, 0.044]
                    )
                    height = np.interp(
                        x, [0.016, 0.055, 0.089, 0.129, 0.19], [0.145, 0.117, 0.092, 0.078, 0.068]
                    )
                    z = width * np.sqrt(
                        np.maximum(0.001, 1.0 - ((y - h + 0.004) / (height - h)) ** (2.0 / 0.673))
                    )
                    path = np.stack((x, y, d * z), axis=1)
                    sew(ribbon(path, rad, 8), coat, True)

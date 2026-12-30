"""The return. Two separate woven legs and a tunic fitted over both.

All sections are in metres. Only the free panels, piping and embroidery use
the moving envelope in tailoring_geo. The knee, side seam and turned cuffs
share the exact weight field of each trouser leg.
"""

from math import tau, pi

import numpy as np
from scipy.interpolate import PchipInterpolator

from monument.geometry import ribbon
from monument.space import unit
from walker_cloth import weights, loop
from walker_form import THIGH, SHIN, OTHER, PELVIS, ramp, side
from walker_mesh import rings, strands


def trousers(actor, tint, trim):
    a = actor.form
    woman = a.woman
    cloth = actor.material(105, tint, rough=0.724, wear=0.214, opt=-74)
    seam = actor.material(105, "42747c" if woman else "535768", rough=0.657, wear=0.143, opt=-74)
    binding = actor.material(105, "889ea0" if woman else "aa9875", rough=0.68, wear=0.16)
    cord = actor.material(106, trim, rough=0.584, wear=0.17)
    # Back and front outlines are independent. In particular there is no
    # radial inflation around the knee or a change of width at the tunic.
    levels = np.array(
        [
            0.177,
            0.202,
            0.232,
            0.264,
            0.321,
            0.375,
            0.417,
            0.454,
            0.486,
            0.528,
            0.585,
            0.646,
            0.719,
            0.799,
            0.887,
            0.944,
        ]
    )
    profile = PchipInterpolator(
        levels,
        np.array(
            [
                [
                    -0.018,
                    -0.019,
                    -0.020,
                    -0.020,
                    -0.020,
                    -0.017,
                    -0.011,
                    -0.003,
                    0.003,
                    0.009,
                    0.012,
                    0.014,
                    0.012,
                    0.006,
                    0.003,
                    0.001,
                ],
                [
                    0.052,
                    0.054,
                    0.057,
                    0.065,
                    0.069,
                    0.069,
                    0.067,
                    0.066,
                    0.067,
                    0.070,
                    0.076,
                    0.083,
                    0.086,
                    0.086,
                    0.077,
                    0.066,
                ],
                [
                    0.046,
                    0.047,
                    0.051,
                    0.056,
                    0.061,
                    0.061,
                    0.057,
                    0.055,
                    0.058,
                    0.061,
                    0.068,
                    0.074,
                    0.081,
                    0.083,
                    0.075,
                    0.067,
                ],
            ]
        ).T,
    )
    t = np.arange(128)[None, :] * tau / 128
    h = np.linspace(0.18, 0.93, 219)[:, None]
    co, si = np.cos(t), np.sin(t)
    for k, j in ((1, 0), (-1, OTHER)):
        hip, knee, ankle = (side(p, k) for p in (a.hip, a.knee, a.ankle))
        leg = ankle + (knee - ankle) * (h - ankle[1]) / (knee[1] - ankle[1])
        upper = knee + (hip - knee) * (h - knee[1]) / (hip[1] - knee[1])
        centre = leg + (upper - leg) * ramp(knee[1] - 0.041, knee[1] + 0.05, h)
        bias, rx, rz = (q[:, None] for q in profile(h[:, 0]).T)
        if woman:
            rx *= 0.91
            rz *= 0.941
            bias *= 0.87
        centre[:, 0] += bias[:, 0]
        centre[:, 2] += k * 0.0031 * np.cos(6.6 * h[:, 0]) ** 2
        # The long outer seam pulls the diagonal folds into the back of
        # the knee. Smaller compressions converge on the top of the cuff.
        phase = (
            h
            + (0.031 * si - 0.021 * co) * np.cos(8.0 * h)
            + 0.009 * np.sin(3 * t + k)
            + 0.017 * np.sin(16 * h - 2 * t)
        )
        pleat = np.sin(97 * phase + 2 * k) + 0.43 * np.sin(167 * phase + k * 3 + 0.73 * si)
        back = np.exp(-(((h - knee[1] + 0.016) / 0.091) ** 2)) * (0.61 - 0.37 * co)
        anklefold = np.exp(-(((h - 0.259) / 0.067) ** 2))
        taut = np.sin(5 * t + 0.97 * np.sin(12 * h)) + 0.59 * np.cos(9 * t + 2.03 * h + k * 0.66)
        crimp = 0.00174 * taut + (0.00062 + 0.0042 * back + 0.00310 * anklefold) * pleat
        r = crimp + 0.00069 * np.cos(16 * t + 7.13 * h + 0.78 * np.cos(21 * h + 2 * t))
        # Keep the seam smooth and nearly flush at the top and bottom.
        r *= ramp(0.19, 0.254, h) * ramp(0.946, 0.747, h)
        coords = centre[:, None] + np.stack(
            ((rx + r) * co, 0.00263 * np.sin(4 * t + 17 * h), (rz + r) * si * k), axis=2
        )

        def fasten(shape, mat):
            y = shape.data[:, 1]
            switch = ramp(knee[1] - 0.066, knee[1] + 0.074, y)
            hip_weight = ramp(0.761, 0.932, y)
            w = weights(
                len(y),
                {
                    SHIN + j: 1.0 - switch,
                    THIGH + j: switch * (1.0 - hip_weight),
                    PELVIS: hip_weight,
                },
            )
            actor.sew(shape, mat, w)

        fasten(rings(coords, flip=k > 0), cloth)
        # Narrow raised seam, a second line of spaced knots on its return.
        seamline = coords[9:170, 35]
        fasten(ribbon(seamline, 0.00138, 7), seam)
        path = coords[10:169, 34].reshape(-1, 3, 3).copy()
        path[:, :, 2] += k * np.array([0.0, 0.0016, 0.0])
        fasten(strands(path, np.full(path.shape[:2], 0.00056), 4), seam)
        # Wrap rather than a rigid cylinder. Pinch the lower edge back
        # under the cloth just above each exposed ankle.
        cut = coords[:16].copy()
        c = centre[:16, None]
        u = np.linspace(0, 1, len(c))[:, None, None]
        scale = 1.054 + 0.024 * np.sin(14.0 * u + 1.6 * si[:, :, None])
        scale -= 0.389 * (1.0 - ramp(0.0, 0.13, u) * ramp(1.0, 0.876, u))
        cut = c + (cut - c) * scale
        cut[:, :, 1] = coords[:16, :, 1] + 0.0028 * np.sin(3 * t + u[:, :, 0] + k) + 0.003 * si
        fasten(rings(cut, flip=k > 0), binding)
        for i, width in ((2, 0.00167), (5, 0.00081), (13, 0.00176)):
            fasten(loop(cut[i], width), cord if i != 5 else cloth)
        fasten(rings(cut[7:11] + (cut[7:11] - c[7:11]) * 0.015, flip=k > 0), cloth)


def lower_coat(actor, tint, trim):
    woman = actor.woman

    def woven(color, rough=0.68, wear=0.177):
        return actor.material(105, color, rough=rough, wear=wear, opt=-75)

    canvas = woven(tint)
    inside = woven("9d9071" if not woman else "779392")
    accent = woven("38596c" if not woman else "135666", 0.621)
    edge = woven(trim)
    light = woven("d2a864" if not woman else "eacb8c", 0.52, 0.113)
    n = 256
    t = np.arange(n)[None, :] * tau / n
    u = np.linspace(0, 1, 79)[:, None]
    co, si = np.cos(t), np.sin(t)
    length = 0.259 + 0.048 * np.maximum(-co, 0.0) - 0.029 * si**6 + 0.007 * np.cos(3 * t + 0.47)
    if woman:
        length += 0.063 - 0.027 * co + 0.033 * si + 0.017 * np.sin(2 * t + 0.67)
    y = 0.941 - length * u + 0.0045 * np.sin(4 * t + 2.83 * u) * u
    # Folds remain in rest space so needlework can follow their valleys.
    long = np.sin(12 * t - 1.42 * u + 0.51 * si) + 0.53 * np.sin(19 * t + 2.47 * u + 0.21 * co)
    long += 0.36 * np.sin(27 * t - 1.78 * u + 0.71 * si)
    rip = 0.00518 * long + 0.00156 * np.sin(37.0 * u + 3.1 * si + long)
    rad = 0.16 + rip * (0.37 + 0.63 * u)
    p = np.stack((rad * co, y, rad * si), axis=2)
    normal = np.stack((co, 0.0 * co, si), axis=2)

    def sew(garment, material):
        actor.sew(garment, material, PELVIS)

    sew(rings(p, flip=False), canvas)
    # Two layers close the underside. A dark inner fold remains visible
    # from below, and there is no naked strip above the trouser legs.
    lining = p[-17:].copy() - 0.0043 * normal
    lining[:, :, 1] += 0.0006
    sew(rings(lining), inside)
    lip = np.concatenate([p[-1:], 0.5 * (lining[-1:] + p[-1:]) - [0.0, 0.0012, 0.0], lining[-1:]])
    sew(rings(lip, flip=False), edge)
    band = p[-8:-3] + 0.00164 * normal
    sew(rings(band, flip=False), accent)
    for i, depth, width, finish in [
        (-1, 0.00052, 0.00173, edge),
        (-4, 0.00174, 0.00092, light),
        (-8, 0.00171, 0.00093, light),
        (-10, 0.00085, 0.00073, edge),
    ]:
        sew(loop(p[i] + depth * normal[0], width), finish)
    # Staggered backstitches. The diagonal wrap falls to the opposite
    # side on the second traveller.
    q = band[2] + 0.00029 * normal[0]
    slant = band[3] - band[1]
    thread = q + 0.58 * slant * np.where((np.arange(n) % 2 == 0)[:, None], 1.0, -1.0)
    sew(loop(thread, 0.00071, 6), edge if not woman else light)
    shift = 11 if woman else 2
    ix = (np.arange(len(u)), shift + np.rint((7 if woman else -3) * u[:, 0] ** 2).astype(int))
    # A continuous extension of the double placket on the linen shirt.
    for i, finish, width in ((0, edge, 0.00168), (1, edge, 0.00112)):
        ii = (ix[0], ix[1] + i)
        path = p[ii] + 0.00094 * normal[0, ii[1]]
        sew(ribbon(path[:-7], width, 7), finish)


def girdle(actor):
    """Two differently cut sashes. The clasp, fastening loop and tails
    share the waist's blend of pelvis and spine, including during kneeling.
    """
    from monument.geometry import ball, rim
    from monument.space import T, S, Z, Y
    from walker_cloth import trunk

    f = actor.woman
    leather = actor.material(106, "79432c" if f else "553928", rough=0.543, wear=0.253)
    lighter = actor.material(106, "986545" if f else "946541", rough=0.604, wear=0.146)
    welt = actor.material(108, "e7ba73" if f else "c59b64", 0.328, 0.463, wear=0.19)
    amber = actor.material(109, "c38a43" if not f else "dfae5f", 0.737, 0.376, wear=0.113)
    jewel = actor.material(109, "086271" if f else "a73717", 0.339, 0.265, wear=0.137)
    n = 216
    t = np.arange(n)[None, :] * tau / n
    u = np.linspace(0, 1, 23)[:, None]
    co, si = np.cos(t), np.sin(t)
    width = 0.072 if f else 0.067
    # Return both lips into the belt so that it reads as a leather strip.
    fold = 0.0034 * np.cos(8.7 * u + 0.31 * np.sin(t * 7)) + 0.0034 * np.sin(pi * u)
    fold -= 0.014 * (1.0 - ramp(0.0, 0.106, u) * ramp(1.0, 0.894, u))
    y = 0.934 + width * (u - 0.5) + 0.0045 * np.cos(3 * t - 0.63) + (0.009 if f else -0.006) * si
    x = 0.021 + ((0.148 if f else 0.169) + fold) * np.sign(co) * abs(co) ** 0.791
    z = ((0.179 if f else 0.218) + fold) * np.sign(si) * abs(si) ** 0.798
    p = np.stack((x, y, z), axis=-1)
    trunk(actor, rings(p), leather)
    # Turn the leather in to make a proper top edge. Its darker inner
    # facing sits inside the shirt when the waist tilts on the rising step.
    w = np.linspace(0.0, 1.0, 15)[:, None, None]
    inside = p[-1] * np.array([0.694, 1.0, 0.673]) + np.array([0.0061, -0.027, 0.0])
    binding = (1.0 - w) * p[-1] + w * inside
    binding[:, :, 1] += 0.0082 * np.sin(w[:, :, 0] * pi)
    trunk(actor, rings(binding, ao=1.0 - 0.53 * w[:, :, 0]), leather)
    normal = unit(p[11] * np.array([1.0, 0.0, 1.0]) - [0.021, 0.0, 0.0])
    for i, depth, color in (
        (2, 0.00172, welt),
        (6, 0.00196, lighter),
        (16, 0.00196, lighter),
        (20, 0.00172, welt),
    ):
        trunk(actor, loop(p[i] + 0.00054 * normal, depth), color)
    # A small hand-twisted plait follows the sloping belt line, never
    # projecting from the stomach where the shirt bends.
    guide = p[11] + 0.004 * normal
    for i in range(3):
        angle = i * tau / 3 + 57 * t.T
        wire = guide + 0.0027 * np.sin(angle) * normal + 0.0038 * np.cos(angle) * [0.0, 1.0, 0.0]
        trunk(actor, loop(wire, 0.00218, 6), welt if i == 0 else lighter)
    j = 17 if f else 12
    centre = guide[j]
    rot = Y(-np.arctan2(normal[j, 2], normal[j, 0])) @ Z(-pi * 0.5)
    frame = T(centre) @ rot
    trunk(actor, rim(0.116, 55, 10).place(frame @ S(0.023)), amber)
    trunk(actor, rim(0.104, 47, 9).place(frame @ S(0.017)), welt)
    trunk(actor, ball(27, 14).place(frame @ S(0.014, 0.007, 0.014)), jewel)
    for i in range(2):
        v = np.linspace(0.0, 1.0, 39)
        length = 0.084 + 0.043 * i + (0.037 if f else 0.0)
        loose = centre + np.stack(
            (
                0.004 + 0.028 * v - 0.011 * v**2 + 0.005 * i,
                -0.012 - length * v,
                0.003 + 0.024 * v - 0.059 * v * i + 0.005 * np.sin(4.0 * v),
            ),
            axis=1,
        )
        trunk(actor, ribbon(loose, 0.0047, 9), lighter)
        tip = loose[-1]
        trunk(actor, ball(13, 9).place(T(tip) @ S(0.0068, 0.012, 0.0068)), amber)


def layers(actor, hose, cloth, trim):
    trousers(actor, hose, trim)
    lower_coat(actor, cloth, trim)
    girdle(actor)

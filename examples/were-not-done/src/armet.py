"""A Milanese close helmet. Dimensions are in metres.
The visor breathes through cut-through highlights. A faceted bellows and
a roped fluted comb are lofted separately from the skull and neck guard.
"""

from form import *
from scipy.interpolate import PchipInterpolator
from seal import star

body = mat("8f98a6", 0.941, 0.328, 0.0, 0.117, 95, 0.0)
ridge = mat("717e91", 0.94, 0.298, 0.0, 0.13, 95, 1.0)
border = mat("bc9357", 0.96, 0.292, 0.0, 0.21, 95, 2.0)
trim = mat("acb1b1", 0.94, 0.26, 0.0, 0.133, 95, 3.0)
blued = mat("434e5d", 0.87, 0.342, 0.0, 0.186, 95, 4.0)
inside = mat("090b11", 0.026, 0.931, 0.0, 0.093)
leather = mat("433326", 0.12, 0.716, 0.0, 0.727)


def pipe(s, q, r, skin, ns=9):
    s.add(ribbon(q, r, ns), I, skin)


def cable(s, line, r, skin):
    x = unit(np.gradient(line, axis=0))
    y = unit(np.cross(x, unit(line)))
    z = unit(np.cross(x, y))
    t = norm(np.diff(line, axis=0))[:, 0].cumsum()
    a = np.r_[0.0, t][:, None] * tau / (8.7 * r)
    for k in (-1, 1):
        p = line + k * r * 0.464 * (np.cos(a) * y + np.sin(a) * z)
        pipe(s, p, r * 0.623, skin if k == 1 else trim, 8)


def bands(s, p, top, bottom, r, skin, extra=False):
    for j in (top, bottom):
        pipe(s, p[j], r, skin)
    if extra:
        for j in np.linspace(2, len(p[0]) - 3, 19).astype("i"):
            s.add(ball(10, 6), T(p[top, j]) @ S(r * 1.41), border)


def caps(s, pts, sz=0.0029, skin=trim):
    s.add(ball(12, 7), series(v(pts), sz), skin)


def dome(s, close):
    # Parallel flutes run from nape to brow, with a higher forged centre comb.
    t = np.linspace(-2.01, 1.533, 111 if close else 51)[:, None]
    u = np.linspace(-1.567, 1.567, 369 if close else 145)[None, :]
    upper = np.exp(-(((u - 0.0) / 0.078) ** 2))
    b = 0.5 + 0.5 * np.cos(23.41 * u)
    rise = (
        (0.006 * b**2.11 - 0.0021 * b + 0.0129 * upper)
        * np.exp(-((u / 1.36) ** 6))
        * np.exp(-((t / 1.84) ** 10))
    )
    r = 0.1294 + rise
    x = r * np.sin(u)
    y = 0.0241 + (0.1331 + rise) * np.cos(u) * np.cos(t)
    z = -0.025 + (0.1477 + rise) * np.cos(u) * np.sin(t) - 0.017 * np.maximum(0.0, np.sin(t)) ** 4
    atlas = np.stack(np.broadcast_arrays(u, t), axis=-1)
    s.add(surface(x, y, z, uv=atlas), I, mat("9ba4b1", 0.94, 0.32, 0.0, 0.087, 95, 5.0))
    if close:
        t = np.linspace(-1.931, 1.346, 612)
        comb = np.stack([t * 0, 0.0241 + 0.1507 * np.cos(t), -0.025 + 0.1711 * np.sin(t)], axis=1)
        cable(s, comb, 0.00386, border)
    # Ear and nape are overlapped by the visor by a full finger's width.
    w = np.linspace(0, 1.0, 39 if close else 12)[:, None]
    a = np.linspace(-pi, pi, 194 if close else 84, endpoint=False)[None, :]
    q = 0.101 + 0.022 * w + 0.009 * np.sin(w * 2.7)
    x = q * np.sin(a) * (1.0 - 0.136 * np.maximum(0.0, np.cos(a)))
    y = -0.119 + 0.16 * w + 0.041 * np.sin(0.5 * a) ** 2 * (1.0 - w)
    z = -0.024 + (0.114 + 0.026 * w + 0.011 * np.sin(2.72 * w)) * np.cos(a)
    s.add(surface(x, y, z, closed=True), I, ridge)
    # The collar widens at the base, with polished wire gathered into a roll.
    a = np.linspace(-pi, pi, 241 if close else 81, endpoint=False)[None, :]
    y0 = np.linspace(0.0, 1.0, 38 if close else 12)[:, None]
    r = 0.109 + 0.023 * (1.0 - y0) ** 1.39 - 0.007 * np.sin(4.7 * y0)
    x = r * np.sin(a)
    y = -0.171 + 0.043 * (1.0 - np.cos(a)) * 0.5 + 0.066 * y0
    z = 0.145 * np.cos(a) * r / 0.112 - 0.008
    pp = np.stack((x, y, z), axis=-1)
    s.add(surface(x, y, z, closed=True), I, mat("797d86", 0.94, 0.39, 0.0, 0.147, 95, 6.0))
    for j in (1, 5, 21 if close else 7, -1):
        pipe(s, pp[j], 0.00177, border if j in (1, 5) else trim)
    if close:
        a = np.linspace(-pi, pi, 812)
        p = np.stack(
            [
                0.132 * np.sin(a),
                -0.171 + 0.043 * (1.0 - np.cos(a)) * 0.5,
                0.171 * np.cos(a) - 0.008,
            ],
            axis=-1,
        )
        cable(s, p, 0.004, border)
    # The chin cup and under-bevor converge to a soft heel at the throat.
    w = np.linspace(0.0, 1.0, 37 if close else 12)[:, None]
    a = np.linspace(-1.768, 1.768, 189 if close else 71)[None, :]
    lower = -0.125 + 0.069 * (abs(a) / 1.768) ** 1.48
    upper = 0.012 + 0.084 * (abs(a) / 1.768) ** 1.38
    y = lower + (upper - lower) * w
    x = (0.092 + 0.021 * np.sqrt(w) + 0.009 * np.sin(pi * w)) * np.sin(a)
    z = -0.02 + (0.124 + 0.013 * np.sin(2.88 * w) - 0.006 * w) * np.cos(a)
    k = 1.0 - 0.046 * abs(np.sin(a))
    pp = np.stack([x, y, z * k], axis=-1)
    s.add(surface(x, y, z * k), I, body)
    pipe(s, pp[0], 0.00192, trim)
    pipe(s, pp[2], 0.00119, border)
    for side in (-1, 1):
        t = np.linspace(0.0, 1.0, 15)
        line = np.c_[
            side * (0.1284 - 0.021 * t**2), 0.036 - 0.129 * t, -0.029 - 0.008 * np.sin(3.21 * t)
        ]
        pipe(s, line, 0.00186, trim)
        if close:
            caps(s, line[[2, 6, 9, 13]], 0.0048, border)


def visor(s, close):
    # Bellows fold maxima alternate with the pierced bands, cut into the same
    # surface. A dark inner skin gives the ocular slit real occlusion.
    folds = v(
        [
            [-0.109, 0.117],
            [-0.103, 0.125],
            [-0.099, 0.14],
            [-0.095, 0.148],
            [-0.091, 0.143],
            [-0.083, 0.137],
            [-0.073, 0.143],
            [-0.065, 0.16],
            [-0.062, 0.172],
            [-0.059, 0.176],
            [-0.056, 0.174],
            [-0.052, 0.168],
            [-0.038, 0.155],
            [-0.034, 0.154],
            [-0.023, 0.166],
            [-0.017, 0.182],
            [-0.014, 0.186],
            [-0.011, 0.185],
            [-0.007, 0.172],
            [0.0, 0.158],
            [0.009, 0.154],
            [0.014, 0.16],
            [0.019, 0.175],
            [0.022, 0.18],
            [0.024, 0.179],
            [0.027, 0.158],
            [0.034, 0.146],
            [0.044, 0.139],
            [0.055, 0.133],
            [0.069, 0.125],
            [0.083, 0.114],
        ]
    )
    zones = [
        (-0.082, -0.074, 0.12, 0.348),
        (-0.082, -0.074, 0.423, 0.617),
        (-0.046, -0.0368, 0.094, 0.355),
        (-0.046, -0.0368, 0.436, 0.647),
        (-0.005, 0.004, 0.094, 0.307),
        (-0.005, 0.004, 0.372, 0.577),
        (0.01584, 0.0356, 0.031, 0.684),
    ]
    levels = np.unique(
        np.round(
            np.r_[
                np.linspace(-0.109, 0.083, 118 if close else 48),
                folds[:, 0],
                [p for cut in zones for p in cut[:2]],
            ],
            6,
        )
    )
    apertures = [i for cut in zones for i in cut[2:]]
    q0 = np.unique(np.round(np.r_[np.linspace(0.0, 1.0, 127 if close else 52), apertures], 6))
    u = np.r_[-q0[:0:-1], q0]
    dx = u[None, :]
    row = levels[:, None]
    phi = dx * 1.559
    t = np.abs(dx)
    # Projecting, tapered visor with one rolled ridge above the sightline.
    spread = PchipInterpolator(folds[:, 0], folds[:, 1], extrapolate=True)(row)
    x = (
        0.1342
        + 0.0033 * np.sin(26.0 * (row + 0.062))
        - 0.006 * np.exp(-(((row + 0.113) * 22.0) ** 2))
    ) * np.sin(phi)
    y = row + (0.032 - row) * t ** (2.29 + 1.24 * np.clip((row + 0.108) / 0.18, 0.0, 1.0))
    y += 0.0052 * np.sin(t * pi) * (1.0 - np.cos(row * 27.4))
    z = -0.032 + (spread + 0.032) * np.cos(phi) * (1.0 - 0.115 * abs(np.sin(phi))) + 0.009 * t * t
    xyz = np.stack([x, y, z], axis=-1)
    mesh = surface(x, y, z)
    qmid = np.abs(u[:-1] + np.diff(u) * 0.5)[None, :]
    ymid = (levels[:-1] + np.diff(levels) * 0.5)[:, None]
    blink = np.zeros((len(levels) - 1, len(u) - 1), bool)
    # Plate thickness on every pierced edge. Black velvet is recessed by 9mm.
    inset = xyz.copy()
    inset[:, :, 2] -= 0.0093
    inset[:, :, 0] *= 0.953
    insideMesh = surface(inset[:, :, 0], inset[:, :, 1], inset[:, :, 2])
    s.add(insideMesh, I, inside)
    for y0, y1, u0, u1 in zones:
        blink |= (ymid >= y0) & (ymid <= y1) & (qmid >= u0) & (qmid <= u1)
        if close:
            j0 = np.argmin(abs(levels - y0))
            j1 = np.argmin(abs(levels - y1))
            for side in (1, -1):
                i0, i1 = sorted([np.argmin(abs(u - side * t)) for t in (u0, u1)])
                line = np.concatenate(
                    [
                        xyz[j0, i0:i1],
                        xyz[j0:j1, i1],
                        xyz[j1, i0 + 1 : i1 + 1][::-1],
                        xyz[j0 + 1 : j1 + 1, i0][::-1],
                        xyz[j0, i0][None, :],
                    ]
                )
                pipe(s, line, 0.001141 if y0 > 0 else 0.00071, border if y0 > 0 else trim, 6)
    mesh.indices = mesh.indices.reshape(-1, 2, 3)[~blink.ravel()].reshape(-1, 3)
    s.add(mesh, I, mat("aeb4b6", 0.932, 0.311, 0.0, 0.116, 95, 7.0))
    for y0, w, skin in [
        (-0.109, 0.00213, border),
        (-0.095, 0.00103, trim),
        (-0.059, 0.0013, trim),
        (-0.014, 0.00136, trim),
        (0.012, 0.00124, border),
        (0.083, 0.00177, border),
    ]:
        path = xyz[np.argmin(abs(levels - y0))]
        pipe(s, path, w, skin)
    if close:
        a = xyz[:, len(u) // 2]
        pipe(s, a, 0.00146, trim)
        for k in (-1.0, 1.0):
            p = xyz[:, np.argmin(abs(u - k * 0.86))]
            caps(s, p[::31], 0.00262, border)
    # Struck rosettes retain the hinge pins at the temple.
    for sign in (-1.0, 1.0):
        p = T(sign * 0.1354, 0.0331, -0.0237) @ Y(sign * pi / 2.0)
        for r, z, d, skin in [
            (0.016, 0.000, 0.004, ridge),
            (0.014, 0.003, 0.003, trim),
            (0.012, 0.006, 0.003, border),
            (0.007, 0.009, 0.006, trim),
        ]:
            s.add(drum(28, 0.086), p @ T(z=z) @ X(pi / 2) @ S(r, d, r), skin)
        for i in range(8):
            t = tau * i / 8
            s.add(ball(10, 7), p @ Z(t) @ T(0.0117, 0.0, 0.007) @ S(0.0054, 0.0049, 0.0026), border)
            if close:
                s.add(
                    ribbon([[0.006, 0.0, 0.0097], [0.0146, 0.0, 0.0101]], 0.00049, 7),
                    p @ Z(t),
                    trim,
                )
        s.add(star(), p @ T(z=0.012) @ S(0.008, 0.008, 0.0028), border)
        # A small lifting post just below the top row of vents.
        if sign > 0:
            anchor = xyz[np.argmin(abs(levels + 0.023)), np.argmin(abs(u - 0.69))]
            peg = T(anchor) @ Y(0.86)
            for r, z, d, skin in [
                (0.007, 0.001, 0.005, trim),
                (0.003, 0.011, 0.021, border),
                (0.004, 0.019, 0.005, trim),
            ]:
                s.add(drum(17, 0.06), peg @ T(z=z) @ X(pi / 2) @ S(r, d, r), skin)


def helmet(s, close):
    dome(s, close)
    visor(s, close)

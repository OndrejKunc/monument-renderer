"""On the palms road. Undyed flax, a woven border and a madder wool mantle."""

import numpy as np
from monument.geometry import Shape, gridcols
from walker_drape import cloth, COLS, ROWS, LINEN, DAMASK


def lower(actor, pattern=LINEN):
    actor.scene.weave = cloth(pattern)
    court = pattern == DAMASK
    # Parametric sheet and its turned lower seam. The cut is expressed
    # in units of bolt width, length and metres above the material.
    t = np.linspace(0.0, 1.0, COLS * 4 + 1)[None, :]
    u = np.linspace(0.0, 1.0, (ROWS - 1) * 4 + 1)[:, None]
    x, y = np.broadcast_arrays(t, u)

    def send(q, n, shade, tag):
        rows, cols = q.shape[:2]
        mesh = Shape(q, gridcols(cols, rows), n=n)
        # Carry the sample origin with the spline coordinates, leaving
        # params.z free for the transition shared with the upper robe.
        mesh.data[:, 6] = pattern.start
        material = actor.material(tag, shade, 0.076 if court else 0.021, 0.49 if court else 0.735)
        actor.sew(
            mesh,
            (*material[:8], float(COLS), float(ROWS), material[10], float(pattern.records - 1)),
        )

    wave = np.sin(18.0 * np.pi * x + 2.7 * y + 1.53 * np.sin(18.849556 * x + 5.0 * y))
    crimp = 0.0023 * wave + 0.00147 * np.sin(56.0 * np.pi * x + 7.13 * y + 3.8 * wave)
    q = np.stack((x, y, crimp), axis=-1)
    n = np.stack(
        (
            -np.gradient(crimp, axis=1) * x.shape[1] / 2.1,
            -np.gradient(crimp, axis=0) * x.shape[0] / 0.781,
            np.ones_like(x),
        ),
        axis=-1,
    )
    send(q, n, "73202a" if court else "e3cdab", 543 if court else 541)
    # The return is visible from below when the sole lifts off the step.
    a = np.linspace(0, 1, 14)[:, None]
    edge = 0.0029 * np.sin(np.pi * a)
    lip = np.stack(
        np.broadcast_arrays(
            t, 1.0 - 0.0061 * a + 0.0006 * edge, crimp[-1] + 0.0007 + edge - 0.0082 * a**3
        ),
        axis=-1,
    )
    facing = np.stack(np.broadcast_arrays(t * 0.0, np.sin(np.pi * a), np.cos(np.pi * a)), axis=-1)
    send(lip, facing, "d2a655" if court else "ba834e", 542)


def waistcoat(actor):
    """The upper and lower pieces meet inside the twisted wool sash."""
    from math import tau
    from scipy.interpolate import PchipInterpolator
    from walker_cloth import edge, trunk
    from walker_mesh import rings
    from walker_form import ramp
    from monument.space import unit
    from walker_linen import stitch

    u = np.linspace(0, 1, 93)[:, None]
    t = np.linspace(0, tau, 246, endpoint=False)[None, :]
    co, si = np.cos(t), np.sin(t)
    rr = PchipInterpolator(
        [0.87, 0.925, 0.986, 1.076, 1.188, 1.29, 1.34, 1.38, 1.415],
        np.array(
            [
                [0.15, 0.152, 0.162, 0.151, 0.163, 0.157, 0.142, 0.094, 0.069],
                [0.181, 0.19, 0.198, 0.187, 0.198, 0.211, 0.207, 0.147, 0.079],
            ]
        ).T,
    )
    y = 0.917 + 0.483 * u + 0.007 * np.sin(3 * t - 0.58) + 0.0041 * np.cos(8 * t + 0.44 * u)
    rx, rz = np.moveaxis(rr(y), 2, 0)
    # Tucks held under the belt open, then die away at the chest.
    crease = np.cos(17 * t + 2.17 * u + 1.9 * np.sin(t * 5 + u * 0.631))
    grain = np.cos(32 * t - 0.716 * u + crease * 1.6) + 0.42 * np.sin(46 * t + 9 * u)
    tuck = 0.0073 * crease + 0.00191 * grain
    wrinkle = tuck * (0.113 + 0.887 * ramp(0.68, 0.09, u)) * ramp(0.01, 0.14, u)
    wrinkle += 0.0041 * np.sin(21 * u - 2.7 * np.sin(t + 0.62) + 0.93 * crease)
    wrinkle += 0.00181 * np.cos(67 * u + 4.0 * si + 3.0 * np.sin(t * 2 + 0.6) + 0.16 * grain)
    wrinkle += 0.0097 * np.exp(-(((u - 0.114) / 0.036) ** 2)) - 0.0037 * np.exp(
        -(((u - 0.143) / 0.017) ** 2)
    )
    tuck = ramp(0.174, 0.078, u)
    cap = ramp(1.274, 1.378, y)
    wrinkle -= 0.023 * tuck + 0.019 * cap
    x = 0.016 + (rx + wrinkle) * np.sign(co) * abs(co) ** 0.749
    z = (rz + wrinkle) * np.sign(si) * abs(si) ** 0.766
    q = np.stack((x, y, z), axis=-1)
    trunk(
        actor,
        rings(q, 0.69 + 0.304 * ramp(0.0, 0.162, u)),
        actor.material(143, "e5cda9", rough=0.748, wear=0.118, arg=1),
    )
    gold = actor.material(108, "c29357", 0.274, 0.51, wear=0.162)
    brown = actor.material(105, "804827", rough=0.674, wear=0.21)
    # Pulled over and under, following the diagonal of the loose end.
    v = np.linspace(-1.0, 1.0, 44)[:, None]
    level = (
        0.933
        + 0.013 * np.sin(t + 0.83)
        - 0.006 * np.cos(2.0 * t - 0.862)
        + 0.003 * np.cos(4.0 * t + 0.46)
    )
    knot = np.cos(t - 0.26)
    depth = 0.007 * np.sin(6.11 * v + 2.1 * si + 1.3 * np.cos(t * 2 - 0.91)) + 0.0017 * np.sin(
        23 * v + 0.93 * co
    )
    depth += 0.0023 * np.sin(13 * t + 1.5 * v)
    sx = 0.017 + (0.177 + depth) * np.sign(co) * abs(co) ** 0.742
    sy = level + v * (0.033 - 0.006 * knot**3) + 0.003 * np.sin(5.41 * t + 4.1 * v)
    sz = (0.212 + depth) * np.sign(si) * abs(si) ** 0.772
    band = np.stack((sx, sy, sz), axis=-1)
    trunk(actor, rings(band), brown)
    for i in [3, -4]:
        edge(actor, band[i], 0.00169, gold, True)
    yarn = actor.material(105, "d6a86a", rough=0.73, wear=0.172)
    stitch(actor, band[-7], yarn, 0.00086)
    for i, tilt in [(9, 1), (24, -1)]:
        row = band[i].copy()
        normal = unit(row * [1.0, 0.0, 1.0])
        row += 0.0073 * normal
        row[:, 1] += 0.011 * np.sin(t[0] + 0.412) * tilt
        for j in range(3):
            bend = np.arange(len(row)) * tau * 37 / len(row) + tau * j / 3
            cord = row + 0.00238 * normal * np.cos(bend[:, None])
            cord[:, 1] += 0.00238 * np.sin(bend)
            edge(actor, cord, 0.00246, yarn if j else gold, True)


def cloak(actor):
    """One shoulder carries most of the weight of the cross-body fold."""
    from math import pi, tau
    from walker_linen import stitch, brooch
    from walker_cloth import trunk, edge
    from walker_mesh import rings, strands
    from walker_form import ramp
    from monument.space import unit
    from monument.geometry import ribbon

    u = np.linspace(0.0, 1.0, 92)[:, None]
    t = np.linspace(0.0, tau, 255, endpoint=False)[None, :]
    c, s = np.cos(t), np.sin(t)
    high = 1.425 - 0.042 * np.maximum(0.0, c) ** 2 - 0.013 * s + 0.004 * np.cos(3 * t + 0.57)
    low = (
        1.201
        + 0.087 * s
        + 0.027 * c
        - 0.143 * np.maximum(c, 0.0) ** 2
        - 0.034 * np.sin(2 * t + 0.464)
    )
    low += 0.0053 * np.cos(4 * t + 0.216)
    y = low + u * (high - low)
    pin = np.cos(t - 0.893)
    # Folds radiate from a clasp near the collarbone. The rolled edge
    # falls lower on the free side, curling under before the long tail.
    tension = ramp(0.48, 0.998, pin)
    shift = np.sin(t * 2 - 0.9) + 0.5 * np.cos(4 * t + 0.84)
    a = 16.78 * u + 0.739 * shift - 1.6 * np.sin(t + u - 1.73) + 0.888 * np.cos(2 * t - 0.37)
    b = a * 0.52 + 0.81 * c + 2.34 * u
    fold = 0.0113 * np.sin(a) + 0.00432 * np.cos(a * 2.15 + 0.93 * s) + 0.0065 * np.sin(b)
    fold *= 1.0 - 0.73 * tension
    fold += 0.0031 * np.sin(37.0 * u + 3.1 * shift) + 0.0017 * np.cos(
        47 * u - 4.1 * t + 0.74 * shift
    )
    fold += 0.0098 * np.exp(-(((u - 0.059) / 0.034) ** 2))
    # More material gathers forward along the upper edge of the chest.
    chest = ramp(1.432, 1.299, y)
    turn = ramp(0.952, 0.427, u)
    over = ramp(0.064, 0.895, s) * ramp(1.414, 1.286, y)
    radius = 0.087 + 0.096 * chest + 0.012 * turn + 0.025 * over
    extent = 0.104 + 0.124 * chest + 0.023 * turn + 0.023 * over
    # Let the shoulder wrap rise over the sleeve cap. The thicker
    # inside curve rolls back at the opening.
    arch = ramp(0.42, 0.93, s)
    y += arch * 0.018 + 0.005 * chest
    radius += 0.009 - 0.012 * ramp(0.918, 1.0, u)
    extent += arch * 0.018 - 0.022 * ramp(0.902, 1.0, u)
    x = 0.02 + (radius + fold) * np.sign(c) * abs(c) ** 0.744 - 0.011 * u
    z = (extent + fold) * np.sign(s) * abs(s) ** 0.799
    y += 0.0059 * np.sin(3 * t + 9.34 * u) * np.sin(pi * u) + 0.0031 * np.cos(t * 9.0 - 6.0 * u)
    q = np.stack((x, y, z), axis=-1)
    wool = actor.material(105, "a13223", rough=0.74, wear=0.263, arg=1.31)
    shade = actor.material(105, "6d241e", rough=0.752, wear=0.213)
    braid = actor.material(108, "dca459", 0.276, 0.472, wear=0.117)
    flax = actor.material(108, "ebcc98", 0.121, 0.495, wear=0.113)
    trunk(actor, rings(q, 0.9 + 0.07 * np.sin(a)), wool)
    # Reverse side has real depth, and a narrow, darker selvage.
    for i in (0, -1):
        outside = q[i]
        inside = outside * [0.872, 1.0, 0.876] + [0.0, 0.011 if i == 0 else -0.029, 0.0]
        k = np.linspace(0.0, 1.0, 8)[:, None, None]
        facing = outside + (inside - outside) * k
        trunk(actor, rings(facing, ao=1.0 - 0.256 * k[:, :, 0], flip=i != 0), shade)
        edge(actor, outside, 0.00236, braid, True)
    edge(actor, q[10], 0.00146, braid, True)
    edge(actor, q[-5], 0.00225, shade, True)
    stitch(actor, q[4], flax, 0.00116)
    stitch(actor, q[8], braid, 0.00086)
    j = 37
    mark = q[41, j]
    outward = unit(np.array([mark[0] - 0.01, 0.076, mark[2] * 0.94]))
    brooch(actor, mark, outward, 0.853)

    # A single broad wool panel leaves the far turn of that shoulder.
    # Tangential braids are integrated in the moving vertices.
    u = np.linspace(0.0, 1.0, 129)[:, None]
    t = np.linspace(-1.0, 1.0, 119)[None, :]
    fold = np.sin(18.0 * t + 2.34 * u + 0.936 * np.sin(7.0 * t + 0.64 * u))
    fold += 0.45 * np.cos(22.78 * t + 3.15 * np.sin(4.0 * u + 0.83 * t))
    width = 0.163 + 0.139 * u - 0.026 * np.sin(u * pi)
    x = -0.13 - 0.089 * (1.0 - t * t) - 0.597 * u**1.122 + 0.036 * fold
    x -= 0.051 * np.sin(pi * u) * t * t
    x += 0.073 * (1.0 - ramp(0.0, 0.194, u))
    y = 1.363 - 0.031 * t - 0.914 * u + 0.084 * t * t * u - 0.014 * fold
    y += 0.034 * u**3 * np.sin(6.0 * t - 0.54) + 0.012 * u**4 * np.cos(21.0 * t)
    z = width * t + 0.049 * np.cos(5.41 * u + t * 4.6) + 0.021 + 0.009 * fold
    p = np.stack((x, y, z), axis=2)
    cloth = actor.material(142, "932c21", rough=0.676, wear=0.208, arg=0.914)
    trim = actor.material(142, "bc7b45", 0.19, 0.535, wear=0.21, arg=0.914)
    mesh = Shape(p, gridcols(p.shape[1], p.shape[0]), ambient=0.898 + 0.087 * fold)
    trunk(actor, mesh, cloth)
    for line in (p[-1], p[-4], p[:, 0], p[:, -1], p[:, -5]):
        trunk(actor, ribbon(line, 0.00271, 7), trim)
    rng = np.random.default_rng(76391)
    roots = p[-1, rng.integers(0, p.shape[1], 216)]
    v = np.linspace(0.0, 1.0, 7)[None, :, None]
    offsets = rng.uniform(0.016, 0.052, (len(roots), 1, 1))
    path = roots[:, None] + v * offsets * np.array([-0.62, -0.812, -0.035])
    path[:, :, 2] += 0.0026 * np.sin(np.arange(len(roots))[:, None] * 3.0 + 0.81 * v[:, :, 0])
    strandwidth = rng.uniform(0.00052, 0.00123, (len(roots), 1)) * (1.022 - v[:, :, 0])
    trunk(actor, strands(path, strandwidth, 3), trim)

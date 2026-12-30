"""A three-panel deerskin mantle under the windward fur.

The lacing and fringe follow the same material points as the folds.
"""

import numpy as np
from monument.geometry import Shape, gridcols, ribbon, join
from monument.space import v, unit
from walker_cloth import weights
from walker_form import ramp, PELVIS, SPINE, CHEST
from walker_mesh import strands


def pattern():
    t = np.linspace(-1.0, 1.0, 235)[None, :]
    u = np.linspace(0.0, 1.0, 253)[:, None]
    gather = np.sin(12.57 * t + 0.97 * np.sin(5.3 * t - 1.6 * u) + 1.938 * u)
    lift = np.cos(22.8 * t - 0.876 * gather + 3.2 * u - 0.678)
    loose = np.sin(37.0 * t + 1.317 * lift - 1.713 * u + 1.87 * np.sin(4.63 * u + 2.67 * t))
    twist = np.sin(21.3 * u + 3.14 * t + 1.57 * gather)
    creases = 0.022 * gather + 0.011 * lift + 0.0043 * loose
    sags = 0.0066 * twist + 0.0041 * np.sin(43.0 * u + 8.7 * t + 0.673 * loose)
    edge = ramp(0.64, 1.0, abs(t))
    # Cut the shoulder yoke narrower than the pelt. Gravity sets the
    # tangent there. The lower hide opens on the bias past the belt.
    pleat = ramp(0.193, 0.674, u)
    loosen = np.maximum(0.0, u - 0.104)
    x = -0.154 + 0.064 * t * t - (0.414 + 0.016 * t - 0.011 * lift) * loosen**1.63
    x += creases * (0.158 + 1.04 * pleat) + sags * pleat * (0.24 + 0.56 * edge + 0.223 * lift)
    x += 0.02 * (1.0 - ramp(0.0, 0.21, u)) - 0.076 * np.sin(np.pi * u) * t * t * pleat
    x += 0.015 * np.sin(8.7 * u - 0.84 + 0.216 * t) * pleat
    y = 1.313 - u * 0.861 - 0.046 * t * t + 0.117 * t * t * u - 0.014 * gather
    lower = 0.023 * np.cos(8.7 * t + 0.228) + 0.031 * np.sin(5.3 * t - 0.13)
    lower = lower + 0.009 * np.cos(21.4 * t + 0.417 * lift) + 0.003 * np.cos(117.0 * t)
    y += 0.34 * sags + lower * u**4 - 0.007 * twist * edge
    z = (0.171 + 0.154 * u + 0.011 * np.sin(4.16 * u)) * t + 0.008 * np.cos(5.5 * u + t * 4.31)
    z += 0.0097 * gather + 0.009 * twist * edge - 0.027 * ramp(0.68, 1.0, u)
    # The central hide panel has fewer pleats than its two gussets.
    yoke = ramp(0.57, 0.214, abs(t)) * ramp(0.156, 0.371, u) * ramp(0.891, 0.619, u)
    x += yoke * (-0.21 * creases - 0.0031 * lift - 0.0019 * gather)
    y += yoke * 0.0147 * gather
    z += yoke * (-0.0051 * gather + 0.018 * t)
    return np.stack((x, y, z), axis=-1)


def attachment(y):
    # The pelt and the upper hide hang on the same pair of shoulders.
    # A coat pinned to the lower back instead can cut through a long
    # tuft as the shoulders counter-rotate against the pelvis.
    c = ramp(0.601, 0.937, y)
    s = ramp(0.397, 0.893, y)
    return 1.0 - s, s * (1.0 - c), s * c


def suspend(actor, mesh, material):
    a, b, c = attachment(mesh.data[:, 1])
    w = weights(len(a), {PELVIS: a, SPINE: b, CHEST: c})
    actor.sew(mesh, material, w)


def hide(actor):
    """A turned cut edge, sinew repairs and fine rawhide strips in the hem."""
    p = pattern()
    cloth = actor.material(142, "7c432e", rough=0.735, wear=0.214, arg=0.861, opt=-47)
    umber = actor.material(142, "5c3728", rough=0.793, wear=0.167, arg=0.861, opt=-48)
    buff = actor.material(142, "bb9269", rough=0.643, wear=0.171, arg=0.861, opt=-48)
    n, m = p.shape[:2]
    mesh = Shape(p, gridcols(m, n))
    suspend(actor, mesh, cloth)
    outward = unit(np.cross(np.gradient(p, axis=1), np.gradient(p, axis=0)))
    outward *= np.sign(-outward[:, :, 0].mean())
    bound = p + 0.00273 * outward
    suspend(actor, join(*(ribbon(line, 0.0041, 6) for line in [p[:, 0], p[:, -1], p[-1]])), umber)
    suspend(
        actor,
        join(*(ribbon(line, 0.00194, 7) for line in [bound[:, 4], bound[:, -5], bound[-5]])),
        buff,
    )
    # A shallow dart drawing the two narrow side panels into the back.
    rng = np.random.default_rng(411)
    for side in (-1, 1):
        col = m // 2 + side * (71 + np.rint(3.0 * np.sin(np.arange(n) * 0.0145))).astype("i")
        seam = bound[np.arange(n), col]
        suspend(actor, ribbon(seam, 0.00242, 6), umber)
        at = np.arange(53, n - 7, 5)
        first = bound[at, col[at] - 3]
        end = bound[at + 2, col[at] + 3]
        s = np.linspace(0.0, 1.0, 6)[None, :, None]
        arc = (np.sin(np.pi * s) - 0.43) * outward[at, col[at]][:, None]
        path = first[:, None] + (end - first)[:, None] * s + 0.0027 * arc
        r = rng.uniform(0.00142, 0.00213, (len(at), 1))
        suspend(actor, strands(path, np.broadcast_to(r, path.shape[:2]), 5), buff)

    edge = p[-1]
    roots = edge[rng.integers(1, m - 1, 211)]
    u = np.linspace(0.0, 1.0, 8)[None, :]
    size = rng.uniform(0.019, 0.087, (len(roots), 1))
    path = roots[:, None] + v([-0.532, -0.936, -0.19]) * (u * size)[:, :, None]
    phase = rng.uniform(-np.pi, np.pi, (len(roots), 1))
    path[:, :, 2] += u * 0.0091 * np.sin(4.73 * u + phase)
    path[:, :, 0] += u * 0.011 * np.cos(5.61 * u + phase)
    r = rng.uniform(0.00094, 0.00287, (len(roots), 1)) * (1.008 - u) ** 0.477
    suspend(actor, strands(path, r, 4), umber)


def guards(actor, shell):
    """Bundles of wind-blown hair with a common fall, soft roots and
    a pale tip. Distribute by surface area, not by elevation rows.
    """
    rng = np.random.default_rng(5764)
    xyz = shell.data[:, :3]
    tri = xyz[shell.indices]
    area = np.linalg.norm(np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0]), axis=1)
    for count, hue, radius, scale in (
        (1290, "aa8565", 0.00117, 0.944),
        (796, "d3b88c", 0.000831, 0.883),
        (440, "ded2bc", 0.000617, 0.74),
    ):
        idx = shell.indices[rng.choice(len(tri), count, p=area / area.sum())]
        bundle = 5
        w = rng.dirichlet([1.0, 1.0, 1.0], count)
        w0 = rng.dirichlet([0.88, 0.88, 0.88], count * bundle)
        w = (w.repeat(bundle, axis=0) * 0.47 + w0 * 0.53)[:, :, None]
        roots = shell.data[idx.repeat(bundle, axis=0)]
        p = (roots[:, :, :3] * w).sum(axis=1)
        n = unit((roots[:, :, 3:6] * w).sum(axis=1))
        x, y, z = p.T
        k = len(p)
        sweep = -0.49 + 0.41 * np.sin(21.0 * z - 5.86 * y) + 0.267 * n[:, 0]
        roll = -0.28 + 0.47 * z + 0.14 * np.sin(47.0 * x + 11.0 * y) + 0.098 * n[:, 2]
        flow = np.column_stack((sweep, -1.0 + 0.267 * n[:, 1], roll))
        flow = unit(flow - (flow * n).sum(axis=1, keepdims=True) * n)
        turn = np.cross(flow, n)
        length = 0.036 + 0.063 * ramp(0.043, -0.194, x) + 0.018 * np.sin(47 * z + 13.0 * y)
        length *= (
            scale * rng.uniform(0.841, 1.33, count).repeat(bundle) * rng.uniform(0.73, 1.23, k)
        )
        angle = rng.uniform(-np.pi, np.pi, count).repeat(bundle) + rng.standard_normal(k) * 0.23
        u = np.linspace(0.0, 1.0, 8)[None, :]
        s = u * length[:, None]
        curling = 0.097 * np.sin(7.86 * u + angle[:, None]) + 0.067 * np.sin(
            12.16 * u - 3.0 * angle[:, None]
        )
        loft = (0.163 + 0.056 * np.cos(7.37 * u + angle[:, None])) * (1.71 - u)
        guide = p[:, None] + s[:, :, None] * (flow[:, None] + n[:, None] * loft[:, :, None])
        guide += turn[:, None] * (s * curling)[:, :, None]
        guide -= n[:, None] * (0.00034 * np.exp(-13.1 * u))[:, :, None]
        guide[:, :, 1] -= 0.311 * s * u
        width = radius * rng.uniform(0.52, 1.274, (k, 1)) * (1.001 - u) ** 0.69
        hair = strands(guide, width, 3, 0.743, u)
        material = actor.material(104, hue, rough=0.672, wear=0.118, opt=-47)
        actor.sew(hair, material, CHEST)

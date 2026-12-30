"""An old wind-split tree. The incoming branch starts at its fractured crotch."""

from math import pi, tau, sin, cos
import numpy as np
from scipy.interpolate import CubicSpline, PchipInterpolator
from monument.geometry import Shape, gridcols, mat, ribbon, join, ball
from monument.space import T, v, unit, series


def trunk(points, widths, seed, rings, sides, flutes=9, weather=0.141):
    """Transport a ridged bark profile along the wood without spinning at bends."""
    line = v(points)
    knots = np.r_[0.0, np.cumsum(np.linalg.norm(np.diff(line, axis=0), axis=1))]
    a = np.linspace(0, knots[-1], rings)
    spline = CubicSpline(knots, line, axis=0, bc_type="natural")
    centers = spline(a)
    normal = unit(spline(a, 1))
    held = unit(np.cross(normal[0], v([0.39, -0.07, 1.0])))
    axes = []
    for n in normal:
        held = unit(held - n * np.dot(n, held))
        axes.append(held)
    x = v(axes)[:, None, :]
    z = np.cross(normal[:, None, :], x)
    u = a[:, None] / knots[-1]
    theta = np.arange(sides)[None, :] * tau / sides
    r = PchipInterpolator(knots, widths)(a)[:, None]
    phase = theta + 0.3 * u + 0.063 * np.cos(6.7 * u + seed)
    t = phase * flutes
    lamella = (
        0.54 * np.sin(t + seed)
        + 0.49 * np.sin(t * 2.0 + 7.41 * u)
        + 0.37 * np.sin(t * 3.0 - 10.7 * u)
    )
    sinus = np.sin(5.31 * u + 3.46 * np.cos(t + 7.13))
    r = r * (1.0 + weather * (lamella + 0.39 * sinus))
    place = centers[:, None, :] + r[:, :, None] * (
        x * np.cos(theta)[:, :, None] + z * np.sin(theta)[:, :, None]
    )
    tex = np.stack(np.broadcast_arrays(theta / tau, a[:, None]), axis=2)
    ao = np.clip(0.76 + 0.18 * lamella + 0.074 * sinus, 0.33, 1.12)
    return Shape(place, gridcols(sides, rings, True), uv=tex, ambient=ao)


def witness(s):
    """Meter scale fluting and root buttresses, centimetre-scale winter twigs."""
    rng = np.random.default_rng(11641)
    wood = []
    wood.append(
        trunk(
            [
                [-0.123, -0.53, 0.1],
                [-0.074, -0.04, 0.05],
                [-0.11, 0.29, 0.07],
                [-0.17, 0.71, 0.13],
                [0.06, 1.31, 0.0],
                [0.21, 1.98, 0.02],
                [0.066, 2.411, -0.06],
                [0.093, 3.027, 0.023],
                [0.331, 3.42, 0.09],
                [0.426, 3.57, 0.14],
                [0.797, 3.87, 0.17],
                [1.41, 4.27, 0.13],
                [1.73, 4.63, 0.37],
            ],
            [
                0.737,
                0.714,
                0.517,
                0.433,
                0.413,
                0.321,
                0.337,
                0.314,
                0.248,
                0.197,
                0.176,
                0.107,
                0.041,
            ],
            0.47,
            149,
            91,
            9,
            0.164,
        )
    )
    for j in range(13):
        phi = j * 2.399 + rng.uniform(-0.13, 0.14)
        q = v([cos(phi), 0.0, sin(phi)])
        tangent = v([-sin(phi), 0, cos(phi)])
        amp = rng.uniform(0.71, 1.41)
        high = rng.uniform(0.42, 1.23)
        length = amp * q
        path = v(
            [
                [-0.106, high, 0.09],
                [-0.134, 0.416, 0.08],
                [-0.13, 0.169, 0.04],
                [-0.092, 0.043, 0.0],
                [0.0, -0.041, -0.027],
                [0.0, -0.081, -0.031],
                [0.0, -0.213, -0.026],
            ]
        )
        path += v([0.14, 0.33, 0.514, 0.73, 0.96, 1.278, 1.47])[:, None] * length
        path += v([0.0, 0.03, 0.127, 0.046, -0.117, 0.04, 0.16])[:, None] * tangent
        wood.append(
            trunk(
                path,
                amp * v([0.076, 0.206, 0.167, 0.118, 0.079, 0.062, 0.007]),
                phi,
                49,
                22,
                4,
                0.176,
            )
        )

    def branch(a, delta, r, d):
        span = np.linalg.norm(delta)
        sideways = unit(np.cross(unit(delta), v([0.21, 0.97, 0.061])))
        mid = a + delta * 0.37 + sideways * span * rng.normal(0.0, 0.109)
        heel = a + delta * 0.76 + sideways * span * rng.normal(0.0, 0.076)
        heel[1] -= span * 0.097
        end = a + delta
        taper = [r, r * 0.881, r * 0.656, r * 0.41 if d else 0.0012]
        if d >= 2:
            wood.append(
                trunk([a, mid, heel, end], taper, rng.random(), 16 + 4 * d, 9 + 4 * d, 4, 0.091)
            )
        else:
            wood.append(ribbon([a, mid, heel, end], taper, 5))
        if not d:
            return
        phase = rng.uniform(-pi, pi)
        for i, k in enumerate([0.33, 0.68, 0.99]):
            direction = phase + tau * i / 3
            base = [mid, heel, end][i]
            b = v([cos(direction), rng.uniform(-0.128, 0.573), sin(direction)])
            center = unit(delta) + b * rng.uniform(0.83, 1.72) + v([0.0, 0.119, 0.0])
            next_delta = span * unit(center) * rng.uniform(0.427, 0.647)
            branch(base - 0.029 * delta, next_delta, r * ([0.384, 0.471, 0.526][i]), d - 1)

    for start, delta, r, d in (
        ((0.04, 1.72, 0.0), (-1.813, 0.647, -0.118), 0.184, 4),
        ((-0.03, 2.01, -0.02), (-0.376, 0.457, -1.621), 0.141, 4),
        ((0.079, 2.31, 0.0), (1.916, 0.34, 0.573), 0.144, 4),
        ((0.086, 2.69, 0.06), (-1.04, 1.094, -0.331), 0.211, 4),
        ((0.093, 2.48, 0.06), (0.17, 0.55, 0.978), 0.118, 3),
        ((0.086, 2.76, 0.05), (-0.42, 0.919, 1.418), 0.114, 4),
        ((0.19, 3.08, 0.14), (0.327, 1.94, -0.648), 0.185, 4),
        ((0.37, 3.49, 0.117), (1.38, 0.211, -0.64), 0.122, 3),
        ((0.594, 3.67, 0.147), (-0.18, 1.417, 0.387), 0.097, 3),
        ((1.317, 4.14, 0.156), (0.917, 0.13, -0.39), 0.087, 3),
        ((1.67, 4.47, 0.36), (0.44, 0.881, 0.28), 0.061, 4),
    ):
        branch(v(start), v(delta), r, d)
    # A thin split following the grain stays incandescent after the initial
    # discharge. Carry this same diagonal across to the tip of the branch.
    with s.scope(T(3.69, -0.077, -1.49)):
        timber = join(*wood)
        s.add(timber, surf=mat("34231f", 0.017, 0.943, 0, 0.273, 426))
        # A few delaminated ridges must stay embedded in the bending
        # wood. Read the actual swept bark, including fluting, and taper
        # both buried ends along a single line of grain.
        bark = wood[0].data[:, :3].reshape(149, 91, 3)
        spine = bark.mean(axis=1)
        scales = []
        for _ in range(19):
            y = rng.uniform(0.49, 2.86)
            row = int(np.argmin(abs(spine[:, 1] - y)))
            col = int(rng.integers(bark.shape[1]))
            span = int(rng.integers(3, 8))
            ids = np.arange(row - span, row + span + 1)
            line = bark[ids, col]
            radial = unit(line - spine[ids])
            phase = np.linspace(0.0, 1.0, len(ids))
            tear = np.sin(phase * pi) ** 0.81
            height = rng.uniform(0.026, 0.057)
            off = -0.042 + height * tear + 0.012 * np.sin(phase * tau)
            width = 0.003 + rng.uniform(0.013, 0.031) * tear
            scales.append(trunk(line + radial * off[:, None], width, col, 27, 13, 4, 0.247))
        s.add(join(*scales), surf=mat("35201b", 0, 0.914, 0, 0.296, 426))
    return timber


def fracture(s):
    """A fixed branching leader, then ionization runs back along it."""
    rng = np.random.default_rng(8621)
    lines = [[], [], []]

    def path(knots, radius, depth, sub):
        q = v(knots)
        for _ in range(sub):
            r = np.empty((2 * len(q) - 1, 3), "f")
            r[::2] = q
            width = np.linalg.norm(q[1:] - q[:-1], axis=1)
            r[1::2] = (q[:-1] + q[1:]) * 0.5 + width[:, None] * rng.normal(size=(len(width), 3)) * [
                0.141,
                0.089,
                0.056,
            ]
            q = r
        energy = np.linspace(1.0, 0.19 if depth else 0.94, len(q))
        lines[depth].append(ribbon(q, energy * radius, 5))
        if depth < 2:
            count = 15 if not depth else 4
            for i in rng.integers(1, len(q) - 2, count):
                p = q[i]
                length = rng.uniform(0.69, 2.783) * (0.46 if depth else 1.0)
                a = unit(rng.normal(size=3) * [0.72, 0.43, 0.236] + [0.0, -0.386, 0.0])
                middle = p + length * 0.39 * a
                end = middle + length * 0.61 * unit(a + rng.normal(size=3) * 0.517)
                path([p, middle, end], radius * rng.uniform(0.291, 0.481), depth + 1, 4 - depth)

    path(
        [
            [3.91, 3.39, -1.23],
            [3.17, 4.33, -0.91],
            [2.77, 4.71, -0.913],
            [1.53, 4.96, -0.836],
            [1.02, 6.11, -0.68],
            [-0.83, 6.92, -0.817],
            [-1.28, 7.53, -1.03],
            [-2.81, 10.43, -1.12],
            [-6.19, 14.57, -1.26],
        ],
        0.027,
        0,
        4,
    )
    for i, parts in enumerate(lines):
        s.add(join(*parts), surf=mat("bcdafa", 0, 0.81, 26.0, 0, 423, float(i)))
    # Short-lived splinters from the crotch catch first the silver light
    # and then the orange core. Velocity is in metres per second.
    n = 373
    u = rng.uniform(0.0, 1.0, n)
    p = rng.normal(size=(n, 3)) * [0.123, 0.133, 0.16] + [3.91, 3.37, -1.31]
    w = rng.uniform(0.003, 0.021, n)
    vel = rng.normal(size=(n, 3)) * [1.87, 1.43, 1.27] + [-0.37, 1.21, 0.364]
    s.add(
        ball(5, 3),
        series(p, np.stack((w, 2.2 * w, w * 0.61), axis=1)),
        mat("b35423", 0.0, 0.64, 0.0, 0.13, 427),
        extra=np.column_stack([vel, u]),
    )

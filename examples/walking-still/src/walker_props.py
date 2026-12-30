"""Walking Still • the same hand holding a flame, a tool or a tiny sunset."""

from math import pi

import numpy as np
from monument.geometry import Shape, ball, cube, drum, gridcols, join, ribbon
from monument.space import S, T, X, Z, smooth, v

from walker_mesh import rings


def height_slab(w, h, depth, radius, steps=9):
    """Rounded glass and milled case with a narrow polished edge."""
    corners = np.arange(4) * pi / 2.0
    theta = (corners[:, None] + np.linspace(0, pi / 2, steps)).ravel()
    dx = np.sign(np.cos(corners + pi / 4)).repeat(steps) * (w * 0.5 - radius)
    dy = np.sign(np.sin(corners + pi / 4)).repeat(steps) * (h * 0.5 - radius)
    ring = np.stack((dx + radius * np.cos(theta), dy + radius * np.sin(theta)), axis=-1)
    z = v([-0.5, -0.5, -0.421, 0.414, 0.5, 0.5])[:, None]
    scale = v([0.0001, 0.993, 1.0, 1.0, 0.992, 0.0001])[:, None, None]
    qa = ring * scale
    xyz = np.concatenate([qa, np.broadcast_to(z * depth, qa.shape[:2])[:, :, None]], axis=-1)
    return rings(xyz, flip=False)


def handset(actor):
    def carry(p, c):
        gain = 1.0 - smooth(105.68, 106.24, c.t)
        return p.phone_matrix @ S(max(0.00001, gain))

    def part(mesh, material):
        actor.rigid(mesh, material, carry)

    dark = actor.material(114, "11212e", 0.76, 0.24, wear=0.035)
    metal = actor.material(114, "c9b797", 0.92, 0.17, wear=0.049)
    black = actor.material(114, "090f14", 0.46, 0.163, wear=0.014)
    glass = actor.material(115, "ffeacc", 0.022, 0.23, wear=0.0)
    part(height_slab(0.077, 0.16, 0.0088, 0.0121), metal)
    part(height_slab(0.0766, 0.1596, 0.00945, 0.012), dark)
    part(height_slab(0.076, 0.1589, 0.00975, 0.012), black)
    part(height_slab(0.072, 0.153, 0.00057, 0.01).place(T(0, 0, 0.00501)), glass)
    lens = actor.material(114, "254965", 0.72, 0.099, 0.14, wear=0.01)
    part(height_slab(0.019, 0.0047, 0.00046, 0.002).place(T(0, 0.0714, 0.00531)), black)
    part(ball(18, 9).place(T(0.005, 0.0714, 0.00553) @ S(0.00164, 0.00164, 0.00042)), lens)
    part(height_slab(0.033, 0.035, 0.0026, 0.007).place(T(0.0179, 0.0573, -0.0052)), metal)
    for x, y in [(0.010, 0.049), (0.026, 0.050), (0.018, 0.064)]:
        m = T(x, y, -0.0077) @ X(pi / 2)
        part(drum(28, 0.077).place(m @ S(0.0075, 0.0029, 0.0075)), black)
        part(drum(28, 0.11).place(m @ T(0, -0.00142, 0) @ S(0.00576, 0.001, 0.00576)), lens)
    for x, y, h in [(-0.03865, 0.037, 0.018), (-0.03865, 0.013, 0.018), (0.03865, 0.029, 0.026)]:
        part(cube(0.119).place(T(x, y, 0) @ S(0.0016, h, 0.0038)), metal)


def split_branch(knots, seed, rows=100, sides=32):
    """Split birch. Bark flutes turn with the grain, right through the fork."""
    from scipy.interpolate import CubicHermiteSpline

    rng = np.random.default_rng(seed)
    q = np.asarray(knots, dtype=float)
    y = q[:, 1]
    slope = np.gradient(q, y, axis=0)
    if y[0] < 0.0:
        # Keep a straight seat for the bound grip, including first derivatives.
        slope[np.abs(y) < 0.075] = [-np.tan(0.34), 1.0, 0.0, 0.0]
    sample = np.linspace(y[0], y[-1], rows)
    curve = CubicHermiteSpline(y, q, slope)
    axis = curve(sample)
    tangent = curve(sample, 1)[:, :3]
    tangent /= np.linalg.norm(tangent, axis=1, keepdims=True)
    s = np.cross(tangent, [0.0, 0.0, 1.0])
    s /= np.linalg.norm(s, axis=1, keepdims=True)
    t = np.cross(s, tangent)
    u = sample[:, None]
    a = np.linspace(0.0, 2 * pi, sides, endpoint=False)[None, :]
    phase = a + 0.23 * np.sin(9.0 * u) + 0.07 * np.sin(31.0 * u)
    flute = np.zeros((rows, sides))
    for k in (3, 5, 7, 9, 13):
        flute += (0.105 / k) * np.cos(k * phase + rng.uniform(-pi, pi) + rng.uniform(-5.0, 5.0) * u)
    r = axis[:, 3:4] * (1.0 + flute + 0.012 * np.sin(47.0 * u + phase * 3.0))
    section = s[:, None, :] * np.cos(a)[:, :, None] + t[:, None, :] * np.sin(a)[:, :, None]
    xyz = axis[:, None, :3] + section * r[:, :, None]
    # The grain shears at different heights on either side of the break.
    for j in (0, -1):
        slip = 0.39 * np.cos(2.0 * a) + 0.15 * np.sin(5.0 * a) + rng.normal(0.0, 0.09, a.shape)
        xyz[j] += axis[j, 3] * slip.T * tangent[j]
    end = [0.63, 0.18, 0.001]

    def cap(j):
        return np.stack([axis[j, :3] + (xyz[j] - axis[j, :3]) * k for k in end])

    return rings(np.concatenate([cap(0)[::-1], xyz, cap(-1)]))


def char_matrix(p, t):
    """Squeeze the branch into the haft, lifting the last ember on its tip.

    The ash has the same transform in the mesh, the flame volume, and
    the little light source on the wrist. Its pivot stays above the fist.
    """
    if t <= 40.49:
        return p.torch_matrix
    width = max(0.001, 1.0 - smooth(40.49, 41.84, t))
    collapse = smooth(40.747, 41.823, t)
    lift = 0.126 * smooth(41.541, 41.97, t)
    frame = p.shaft @ T(0, 0.2979 * collapse + lift, 0)
    return frame @ S(width, max(0.001, 1.0 - collapse), width) @ Z(-0.34)


def firebrand(actor):
    def carry(p, c):
        if c.t < 28.99 or c.t > 42.42:
            return T(0, -27, 0)
        return char_matrix(p, c.t)

    def part(mesh, material):
        actor.rigid(mesh, material, carry)

    wood = actor.material(110, "6d4424", rough=0.73, wear=0.24)
    coal = actor.material(111, "321e13", rough=0.81, wear=0.38)
    # A sinewy branch with a straight grip and an off-axis splinter.
    reach = np.tan(0.34) * 0.072
    stem = [
        [0.071, -0.317, 0.026, 0.0085],
        [0.060, -0.245, 0.022, 0.0107],
        [0.049, -0.176, 0.016, 0.012],
        [0.035, -0.106, 0.004, 0.0134],
        [reach, -0.072, 0.0, 0.0136],
        [-reach, 0.072, 0.0, 0.0136],
        [-0.033, 0.114, -0.002, 0.0159],
        [-0.029, 0.146, 0.002, 0.021],
        [-0.021, 0.18, 0.006, 0.019],
        [0.002, 0.248, 0.007, 0.026],
        [0.006, 0.313, 0.001, 0.022],
    ]
    part(split_branch(stem, 417), wood)
    fork = [
        [-0.03, 0.134, 0.003, 0.0088],
        [-0.014, 0.159, 0.007, 0.012],
        [0.012, 0.177, 0.015, 0.0105],
        [0.030, 0.194, 0.018, 0.009],
        [0.045, 0.233, 0.021, 0.0058],
        [0.051, 0.246, 0.024, 0.0039],
    ]
    part(split_branch(fork, 220, 32, 24), coal)
    # Scorched ribbons of bark curl away just below the coals.
    shreds = []
    for i in range(7):
        a = 2 * pi * i / 7
        u = np.linspace(0.0, 1.0, 14)
        r = 0.014 + 0.01 * u + 0.0035 * np.sin(4.3 * u + i) * u
        path = np.stack(
            (
                -0.027 + 0.031 * u + r * np.cos(a + 0.18 * u),
                0.161 + 0.1 * u + 0.0045 * np.sin(i),
                0.006 + r * np.sin(a + 0.18 * u),
            ),
            axis=1,
        )
        shreds.append(ribbon(path, 0.0029 * (1.0 - u * 0.75), 7))
    part(join(*shreds), actor.material(110, "493021", rough=0.78, wear=0.37))

    # The tightly bound centre survives the change from branch to shaft.
    # The smaller burning end and the lengthening pole nest inside it.
    def handle(p, c):
        if c.t < 29.67 or c.t > 42.82:
            return T(0, -27, 0)
        length = smooth(29.67, 29.97, c.t) * (1.0 - smooth(42.59, 42.82, c.t))
        return p.shaft @ S(max(0.001, length))

    binding = actor.material(106, "633c26", rough=0.73, wear=0.31)
    loop = np.linspace(0.0, 2.0 * pi * 24, 401)
    lace = np.stack(
        [0.0135 * np.cos(loop), -0.066 + 0.132 * loop / loop[-1], 0.0135 * np.sin(loop)], axis=1
    )
    actor.rigid(ribbon(lace, 0.00297, 8), binding, handle)
    rng = np.random.default_rng(216)
    charred = []
    for i in range(19):
        t = i * np.pi * 2 / 19
        u = np.linspace(0, 1, 7)
        r = 0.02 + 0.009 * u
        path = np.stack(
            (
                r * np.cos(t) + 0.01 * u,
                0.206 + (0.093 + 0.048 * rng.random()) * u,
                r * np.sin(t) + 0.009 * (1 - u),
            ),
            axis=1,
        )
        charred.append(ribbon(path, 0.005 * (1.65 - 0.82 * u + 0.44 * rng.random(len(path))), 7))
    part(join(*charred), coal)

    # Real tapered solids. The heated outer sheet sheds separate bright
    # shreds upwind. Only the hottest two centimetres saturate to white.
    for i in range(7):
        u = np.linspace(0.0, 1.0, 28)[:, None]
        t = np.linspace(0.0, 2 * pi, 18, endpoint=False)[None, :]
        phase = i * 2.39
        f = 0.057 if not i else 0.019 + rng.random() * 0.014
        h = 0.219 if not i else 0.089 + rng.random() * 0.133
        r = f * (0.075 + 0.98 * np.sin(np.pi * u**0.676)) * (1 - u) ** 0.49
        r *= 1 + 0.08 * np.sin(u * 11 + phase)
        radius = 0.035 if i else 0.0
        x = r * np.cos(t) + np.cos(phase) * radius + u * 0.013
        z = r * np.sin(t) + np.sin(phase) * radius
        y = 0.245 + h * u + 0.007 * i + 0.0 * x
        part(
            rings(np.stack((x, y, z), axis=-1)),
            actor.material(112, "ff842f", glow=1.0, wear=0, arg=i, opt=h),
        )
    sparks = []
    for i in range(59):
        p = rng.random(3)
        spark = ball(6, 4).place(
            T((p[0] - 0.5) * 0.084, 0.318, (p[1] - 0.5) * 0.083)
            @ S(0.0013, 0.0035 + p[2] * 0.005, 0.0013)
        )
        spark.data[:, 6:] = [i, p[2], 1.0]
        sparks.append(spark)
    part(join(*sparks), actor.material(113, "ff983f", glow=4.0, wear=0))


def lance_scale(t):
    """The char cools around a solid haft. Fill the fist before extending."""
    wrap = smooth(40.61, 41.19, t)
    length = 0.208 * wrap + 0.792 * smooth(41.12, 42.71, t)
    return max(0.001, wrap), max(0.001, length)


def leaf(height):
    """Flaked chert. Two rows of independent chips meet the median ridge."""
    u = np.linspace(0.0, 1.0, 93)[:, None]
    a = np.linspace(0.0, 2.0 * pi, 48, endpoint=False)[None, :]
    # The shoulders of the flake extend just beyond the split in the wood.
    width = np.interp(
        u,
        [0.0, 0.11, 0.21, 0.27, 0.39, 0.61, 0.82, 0.96, 1.0],
        [0.0061, 0.0093, 0.0121, 0.024, 0.0271, 0.0232, 0.0127, 0.0038, 0.00019],
    )
    flank = np.cos(a)
    cut = (
        u * 13.0
        + 0.52 * abs(flank)
        + 0.25 * np.sin(31.0 * u + flank * 0.87)
        + 0.27 * np.cos(a * 2.7)
    )
    flakes = abs(np.sin(np.pi * cut))
    edge = 0.94 + 0.016 * np.sin(137.0 * u) + 0.051 * flakes
    flow = 0.89 + 0.079 * np.sin(u * 19.0 + 0.38) + 0.042 * np.cos(u * 32.0)
    x = width * flank * edge + 0.0023 * np.sin(u * 5.0) - 0.0021 * u
    y = height - 0.046 + 0.272 * u + 0.0 * flank
    z = 0.56 * width * np.sin(a) * (1.0 - 0.67 * abs(flank) ** 1.11) * flow
    z *= 1.0 - 0.197 * flakes * abs(flank) ** 0.5
    # The hand carries it obliquely to the light, showing both faces.
    return rings(np.stack((0.724 * x + 0.69 * z, y, 0.724 * z - 0.69 * x), axis=-1))


def staff(actor, hoe=False):
    """The carried lance becomes an agricultural adze on the same axis."""
    wood = actor.material(110, "78482b", rough=0.67, wear=0.27)
    binding = actor.material(106, "b58a54", rough=0.76, wear=0.39)
    stone = actor.material(114, "454345", 0.16, 0.341, wear=0.27)

    def carry(p, c):
        if c.t < 40.61:
            return T(0, -27, 0)
        width, length = lance_scale(c.t)
        return p.shaft @ S(width, length, width)

    def part(mesh, material):
        actor.rigid(mesh, material, carry)

    if hoe:
        from history_tool import hoe as farmer_tool

        farmer_tool(actor, part)
        return
    height = 0.683
    rod = np.sort(np.r_[np.linspace(-1.043, height, 131), -0.074, 0.074])
    bow = np.clip((abs(rod) - 0.074) / 0.27, 0.0, 1.0)
    path = np.column_stack((bow * 0.003 * np.sin(rod * 8.0), rod, bow * 0.004 * np.sin(rod * 6.0)))
    radius = 0.014 + 0.0018 * bow * np.cos(rod * 5)
    radius += bow * (0.00049 * np.cos(rod * 17.0) + 0.00039 * np.sin(rod * 73.0))
    radius += 0.0067 * np.exp(-(((rod - height + 0.018) / 0.091) ** 2))
    part(ribbon(path, radius, 32), wood)
    t = np.linspace(0.0, 2.0 * pi * 16, 463)
    R = 0.0185 + 0.0027 * np.sin(t / 45.0) + 0.00051 * np.cos(t * 2.03)
    binding_line = np.stack(
        [R * np.cos(t), height - 0.075 + 0.0055 * t / (2.0 * pi), R * np.sin(t)], axis=1
    )
    part(ribbon(binding_line, 0.0028, 7), binding)
    for turn in (-1, 1):
        a = np.linspace(0.0, 4.23 * pi, 128)
        h = height - 0.054 + a * 0.00491
        path = np.stack((0.023 * np.cos(a), h, 0.0227 * np.sin(a) * turn), axis=1)
        part(ribbon(path, 0.00128, 7), wood)
    part(leaf(height), stone)

"""The same traveller after another winter.

The hair at the crown always starts in the same part and his brow, sideburns,
moustache, jaw and cheek line survive each next cut. Guide curves are tied
to the existing sculpt. Short whiskers inherit its angular normal and use
the same anisotropic strands as the crown.
"""

from functools import lru_cache

import numpy as np

from monument.geometry import Shape, join
from monument.space import unit
from walker_form import HEAD, ramp
from walker_groom import _modern, fibres, filaments, hair


# Maximum length on the chin and upper lip in millimetres. Let the cheeks
# grow more sparsely and keep the philtrum and vermilion border visible.
_LENGTH = {
    "pond": (13, 7),
    "savanna": (13, 7),
    "fire": (14, 7),
    "ice": (25, 11),
    "summit": (25, 11),
    "fields": (11, 7),
    "nile": (1.3, 1.3),
    "silk": (23, 15),
    "palms": (21, 10),
    "marble": (27, 11),
    "empire": (2.1, 2.1),
    "voyage": (6, 11),
    "flight": (3, 5),
}


def _draw(actor, mesh, tint, layer=5):
    actor.sew(
        mesh,
        actor.material(103, tint, rough=0.64, wear=0.118, arg=layer),
        HEAD if layer == 1 else None,
    )


def _roots(mesh, weight, n, rng):
    """Choose real surface points. Two neighbouring patches have the same
    number of hairs per unit area even across a change in triangle density.
    """
    f = mesh.indices
    p = mesh.data[:, :3]
    face = f[(weight[f] > 0.0).sum(1) >= 2]
    tri = p[face]
    area = np.linalg.norm(np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0]), axis=1)
    pdf = area * weight[face].mean(1)
    ids = face[rng.choice(len(pdf), n, p=pdf / pdf.sum())]
    u = rng.exponential(size=(n, 3))
    uv = (u / u.sum(1, keepdims=True))[:, :, None]
    root = (p[ids] * uv).sum(1)
    normal = unit((mesh.data[ids, 3:6] * uv).sum(1))
    return root, normal


def _whiskers(mesh, n, rng, length, upper, style):
    # Measurements in the head's own frame. Keep the taper broken with
    # a broad change in growth direction, finer clumps and a sparse edge.
    x, y, z = mesh.data[:, :3].T * 1000.0
    a = abs(z)
    fringe = np.interp(
        a, [0, 13, 22, 32, 49, 61, 72, 81], [1488, 1485, 1497, 1510, 1521, 1538, 1572, 1572]
    )
    grain = (
        1.0
        + 0.204 * np.sin(0.511 * z + 0.141 * y)
        + 0.223 * np.sin(0.311 * x - 0.417 * y + 0.371 * z)
    )
    if upper:
        # Shorter over the philtrum, flowing out over the sides. Keep an
        # irregular rather than abruptly bald centre below the septum.
        lip = 1511.47 + 0.919 * np.exp(-(((a - 5.0) / 5.6) ** 2)) - 0.241 * a
        crown = 1523.43 - 0.418 * a
        shift = 0.631 * np.sin(0.39 * z + 0.14 * y)
        above = ramp(lip - 2.03, lip + 2.74, y + shift) * ramp(
            crown + 1.23, crown - 4.18, y - shift
        )
        nasal = (0.591 + 0.413 * ramp(-1.0, 8.7, a)) * ramp(34.0, 19.0, a)
        weight = nasal * above * ramp(126.0, 143.0, x) * grain
    else:
        under = np.interp(y, [1435, 1456, 1480, 1519, 1577], [112, 74, 60, 55, 61])
        beard = ramp(fringe + 4.0, fringe - 10.0, y + np.sin(0.234 * z + 0.18 * x) * 2.1)
        beard *= ramp(1439.0, 1454.0, y) * ramp(under - 3.0, under + 11.0, x) * ramp(81.0, 71.0, a)
        beard *= 0.93 - 0.58 * np.exp(-(((y - 1521.0) / 23.0) ** 2) - ((x - 108.0) / 26.0) ** 2)
        beard *= ramp(138.0, 151.0, x) + ramp(13.0, 31.0, a)
        tuft = ramp(1497.3, 1491.7, y) * ramp(1478.7, 1489.0, y)
        tuft *= ramp(18.0, 4.0, a) * ramp(136.0, 149.0, x)
        beard = np.maximum(beard, 0.769 * tuft)
        if style == "silk":
            beard *= ramp(42.0, 18.0, a) + 0.071
        weight = beard * grain
    p, norm = _roots(mesh, weight, n, rng)
    x, y, z = p.T
    side = np.sign(z)
    a = abs(z)
    if upper:
        rise = ramp(0.01, 0.025, a)
        raw = np.stack(
            [0.09 - 0.46 * side * z, -0.561 - 0.496 * rise, side * (0.83 - 0.276 * rise)], axis=1
        )
        L = length * (0.61 + 0.26 * np.sin(a * 96.0) + 0.492 * rise + 0.196 * ramp(0.002, 0.012, a))
        thick = 0.463
    else:
        rise = ramp(1.493, 1.555, y)
        cheek = ramp(0.015, 0.052, a)
        chin = ramp(1.505, 1.456, y)
        raw = np.stack(
            [
                0.193 - 0.476 * rise,
                -0.998 + 0.104 * rise,
                side * (0.04 + rise * 0.083 - 0.46 * cheek),
            ],
            axis=1,
        )
        L = length * (0.344 + 0.721 * chin - 0.177 * cheek + 0.146 * rise)
        L += (5.0 if style == "empire" else 1.17) * rise
        thick = 0.443
    cropped = style == "modern"
    rng_dirs = rng.normal(0.0, 0.236 if cropped or upper else 0.166, (n, 3))
    along = unit(raw - norm * (norm * raw).sum(1, keepdims=True) + rng_dirs)
    axis = unit(0.69 * along + 0.31 * unit(raw) + thick * norm)
    cross = unit(np.cross(axis, norm))
    span = L * rng.uniform(0.419 if cropped else 0.513, 1.31, n) * 0.001
    if length > 10.0:
        span *= 0.976 + 0.116 * np.sin(0.61 + 429.0 * z + 0.982 * np.cos(623.0 * x))
    s = np.linspace(0.0, 1.0, 9 if length >= 9 else 7)[None, :]
    phase = rng.uniform(0.0, 6.283, (n, 1))
    lift = s * span[:, None]
    curl = 0.061 * np.sin(phase + 9.13 * s) + 0.033 * np.sin(phase * 0.319 + 13.81 * s)
    shaft = p[:, None] + axis[:, None] * lift[..., None] + cross[:, None] * (lift * curl)[..., None]
    shaft += norm[:, None] * (lift * (0.126 - 0.214 * s) - 0.000135 * np.exp(-11.0 * s))[..., None]
    shaft[:, :, 1] -= 0.082 * lift * s
    base = 0.000094 if cropped else 0.000082 + 0.0000031 * min(length, 23.0)
    r = base * rng.uniform(0.583, 1.396, (n, 1)) * (1.021 - s**1.49) ** 0.753
    ambient = (0.58 + 0.422 * s) * rng.uniform(0.751, 1.227, (n, 1))
    if cropped:
        from walker_mesh import strands

        return strands(shaft, r, 3, 0.83, ao=ambient)
    batch = fibres(shaft, r, 3, 0.85, ambient)
    # A millimetre of breeze at the ends of the longest hairs. Keep the
    # close-cropped ones rooted even when the head turns.
    code = batch.data[:, 7].astype(np.uint32)
    tips = np.rint((code & 255) * min(0.44, length * 0.018)).astype(np.uint32)
    batch.data[:, 7] = code - (code & 255) + tips
    return batch


@lru_cache(maxsize=3)
def _beard(style):
    from walker_portrait import traveller

    mesh = traveller()
    cropped = style == "modern"
    length, lip = (2.12, 1.81) if cropped else _LENGTH[style]
    count = 10576 if cropped else (9317 if length > 5.0 else 5148)
    above = 1073 if cropped else 1167
    tones = ("5a3c2a", "71543f", "a1805f") if cropped else ("855c3b", "af8251", "d0aa71")
    if style in {"ice", "summit", "marble"}:
        tones = ("73533a", "ad8767", "dbbb90")
    rng = np.random.default_rng(12846)
    batches = []
    for tint, portion in zip(tones, (0.51, 0.35, 0.14)):
        chin = _whiskers(mesh, int(count * portion), rng, length, False, style)
        upper = _whiskers(mesh, int(above * portion), rng, lip, True, style)
        batches.append((join(chin, upper), tint))
    return batches


def _fitted(mesh, style):
    """Compress the long sweep into the space beneath a cap. Fit the wave
    behind the brim without moving the lower sideburn or the hair at the neck.
    """
    copy = Shape.__new__(Shape)
    copy.indices = mesh.indices
    copy.data = mesh.data.copy()
    x, y, z = copy.data[:, :3].T
    fit = ramp(1.565, 1.641, y)
    x -= 0.201 * fit * (x - 0.027)
    y -= 0.237 * fit * (y - 1.566)
    z *= 1.0 - 0.138 * fit
    if style == "silk":
        # The lower rim of this cap narrows towards the ears.
        reach = np.hypot((x - 0.022) / 0.108, z / 0.089)
        edge = ramp(1.567, 1.586, y)
        factor = 1.0 - edge * np.maximum(0.0, 1.0 - 0.94 / np.maximum(0.1, reach))
        x[:] = 0.022 + (x - 0.022) * factor
        z *= factor
    return copy


@lru_cache(maxsize=3)
def _fall(style):
    """Loose lengths wave behind the ear, falling down the nape in groups.
    Coarser hairs occupy the middle of a lock. Guard fibres fly farthest.
    """
    rng = np.random.default_rng(815)
    t = np.linspace(0.0, 1.0, 25)[None, :]
    length = {"pond": 0.128, "fire": 0.153, "summit": 0.152, "palms": 0.203, "marble": 0.131}[style]
    count = 93
    bunch = rng.uniform(-1.759, 1.759, (count, 1))
    fall = length * rng.uniform(0.813, 1.253, (count, 1))
    broad = rng.uniform(0.0028, 0.0092, (count, 1))
    roll = rng.uniform(-0.26, 0.21, (count, 1))
    start = rng.uniform(1.58, 1.644, (count, 1))
    seed = rng.uniform(0.0, 6.28, (count, 1))
    tilt = rng.uniform(1.32, 2.4, (count, 1))

    def locks(n, width, shade):
        pick = rng.integers(0, count, n)
        yaw = bunch[pick]
        offset = broad[pick] * rng.uniform(-1.0, 1.0, (n, 1))
        phase = seed[pick] + rng.uniform(-0.361, 0.361, (n, 1))
        swing = tilt[pick]
        lean = roll[pick] + rng.normal(0.0, 0.047, (n, 1))
        run = (
            t
            * fall[pick]
            * rng.uniform(0.918, 1.081, (n, 1))
            * (1.0 - 0.219 * ramp(0.923, 1.81, abs(yaw)))
        )
        bend = np.cos(7.21 * swing * t + phase) + 0.411 * np.sin(11.9 * swing * t + phase)
        twist = np.sin(4.38 * swing * t + phase) + 0.54 * np.cos(8.7 * swing * t + phase)
        angle = yaw + 0.044 * twist + 0.042 * bend * t + lean * t + offset * 11.0
        # Temple locks follow behind the ear and open into the wind lower down.
        radius = 0.084 - 0.0078 * yaw**2
        radius = (
            radius + 0.016 * ramp(0.0, 0.262, t) + 0.0074 * bend * t + 0.006 * twist + offset * 0.67
        )
        z = radius * np.sin(angle) + 0.004 * twist * t
        x = 0.037 - radius * np.cos(angle) - 0.009 * t
        x -= 0.028 * t**2 * (1.46 if style == "pond" else 0.74)
        y = start[pick] + offset - 0.021 * t - run
        if style == "fire":
            x -= 0.011 * t**2
            z *= 1.0 - 0.121 * ramp(1.519, 1.436, y)
        if style == "summit":
            tie = ramp(1.556, 1.478, y)
            z *= 1.0 - 0.851 * tie
            x += (-0.089 - x) * tie * 0.895
        path = np.stack((x, y, z), axis=-1)
        radius = (
            rng.uniform(0.527, 1.182, (n, 1))
            * width
            * (0.43 + 0.64 * ramp(0.0, 0.32, t))
            * (1.011 - t**1.61) ** 0.603
        )
        ao = rng.uniform(0.72, 1.094, (n, 1)) * (0.67 + 0.33 * t)
        return filaments(path, radius, 4 if width > 0.001 else 3, 0.671, ao), shade

    return (
        locks(440, 0.00146, "614532"),
        locks(613, 0.000713, "75513b"),
        locks(492, 0.000231, "886045"),
        locks(317, 0.000121, "563828"),
    )


def _tendrils(actor, style):
    """A wind parting with individual locks over the temples and brow."""
    from scipy.interpolate import CubicSpline

    seed = np.random.default_rng(62715)
    passes = []
    # Knots in millimetres. Each line starts inside the existing scalp.
    for k in (-1, 1):
        passes.extend(
            [
                [
                    [84, 1662, 33 * k],
                    [117, 1654, 48 * k],
                    [119, 1629, 64 * k],
                    [94, 1617, 75 * k],
                    [83, 1596, 75 * k],
                    [72, 1581, 79 * k],
                    [61, 1571, 79 * k],
                ],
                [
                    [44, 1631, 65 * k],
                    [76, 1601, 81 * k],
                    [64, 1576, 86 * k],
                    [56, 1558, 79 * k],
                    [58, 1534, 85 * k],
                    [51, 1517, 84 * k],
                ],
                [
                    [13, 1617, 69 * k],
                    [22, 1601, 85 * k],
                    [38, 1572, 91 * k],
                    [31, 1558, 89 * k],
                    [16, 1537, 84 * k],
                    [19, 1511, 79 * k],
                    [22, 1498, 84 * k],
                ],
            ]
        )
    passes.extend(
        [
            [
                [87, 1676, 12],
                [131, 1664, 16],
                [149, 1642, 32],
                [140, 1626, 33],
                [134, 1614, 42],
                [122, 1603, 56],
                [112, 1596, 63],
            ],
            [
                [81, 1673, -9],
                [124, 1663, -13],
                [146, 1641, -23],
                [139, 1623, -38],
                [123, 1619, -54],
                [101, 1601, -66],
                [99, 1581, -74],
            ],
            [[61, 1681, 8], [103, 1676, -6], [138, 1654, 4], [147, 1638, 24], [139, 1628, 39]],
        ]
    )
    if style in {"fire", "pond", "palms"}:
        for k in (-1, 1):
            passes.extend(
                [
                    [
                        [66, 1644, 59 * k],
                        [96, 1626, 73 * k],
                        [84, 1601, 81 * k],
                        [47, 1580, 93 * k],
                        [42, 1557, 94 * k],
                        [26, 1541, 93 * k],
                        [11, 1526, 88 * k],
                        [12, 1496, 89 * k],
                    ],
                    [
                        [41, 1645, 62 * k],
                        [39, 1610, 91 * k],
                        [20, 1590, 92 * k],
                        [7, 1567, 87 * k],
                        [-14, 1541, 89 * k],
                        [-18, 1516, 77 * k],
                        [-35, 1490, 71 * k],
                        [-19, 1467, 67 * k],
                    ],
                    [
                        [92, 1638, 52 * k],
                        [113, 1617, 62 * k],
                        [96, 1603, 77 * k],
                        [88, 1571, 79 * k],
                        [67, 1548, 91 * k],
                        [72, 1526, 84 * k],
                    ],
                ]
            )
    if style == "pond":
        passes.append(
            [
                [85, 1676, 10],
                [131, 1664, 15],
                [146, 1640, 21],
                [143, 1620, 19],
                [140, 1606, 14],
                [132, 1597, 17],
                [128, 1588, 26],
            ]
        )
    if style == "palms":
        passes.append(
            [
                [87, 1656, 36],
                [94, 1614, 73],
                [67, 1573, 84],
                [77, 1536, 81],
                [59, 1506, 93],
                [48, 1471, 83],
                [26, 1422, 91],
            ]
        )
    t = np.linspace(0.0, 1.0, 24)
    curves = []
    for path in passes:
        knots = np.array(path) * 0.001
        spline = CubicSpline(np.linspace(0.0, 1.0, len(knots)), knots)
        curves.append(spline)
    for count, width, tint in [
        (51, 0.000391, "523626"),
        (34, 0.000174, "765038"),
        (23, 0.000092, "91684b"),
    ]:
        strands = []
        for i, spline in enumerate(curves):
            u = t[None, :] * seed.uniform(0.767, 1.038, (count, 1))
            p = spline(u)
            phase = seed.uniform(0.0, 6.28, (count, 1))
            coil = np.sin(7.0 * u + phase)
            scatter = seed.normal(0.0, 0.00248, (count, 1, 3))
            p += (
                scatter * (0.73 + 0.61 * u[..., None])
                + seed.normal(0.0, 0.0033, (count, 1, 3)) * u[..., None] ** 2
            )
            p[:, :, 1] += 0.0031 * coil * u
            p[:, :, 0] += 0.00173 * np.cos(14.0 * u + phase)
            p[:, :, 2] -= 0.00221 * coil * u
            if style == "fire" and i >= 6:
                p[:, :, 1] += 0.007 * t
            strands.append(p)
        paths = np.concatenate(strands)
        thick = width * seed.uniform(0.41, 1.43, (len(paths), 1)) * (1.013 - t) ** 0.516
        shape = filaments(paths, thick, 3, 0.72, 0.69 + 0.26 * t)
        _draw(actor, shape, tint, 6)


def styling(actor):
    """Choose a practical cut for a shelter, cap, headdress or open sky."""
    from walker_closeups import _trim

    name = "pond" if actor.name == "savanna" else actor.name
    covered = name in {"ice", "fields", "nile", "silk", "marble", "empire", "voyage", "flight"}
    if covered:
        for mesh, tint, group in hair():
            _draw(actor, _fitted(_trim(mesh, group), name), tint, group)
    else:
        for mesh, tint, group in _modern(loose=True):
            material = actor.material(103, tint, rough=0.64, wear=0.118, arg=group)
            actor.sew(mesh, material, HEAD if group < 2 else None)
    if name in {"pond", "fire", "summit", "palms", "marble"}:
        for mesh, tint in _fall(name):
            _draw(actor, mesh, tint, 6)
    if not covered:
        _tendrils(actor, name)
    for mesh, tint in _beard(name):
        _draw(actor, mesh, tint, 2)

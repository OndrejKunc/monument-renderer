"""One continuous 3:2 standard, hand held along all four seams.

The border, stitched rope, jointed arms and mittens use the very same
boundary value in choral_geo.wgsl. Dimensions are in metres.
"""

from choral_bowl import *
from abbey_vigil import torso, helmet_hair
from etoile_people import ROLES

WIDTH = 85.2
LENGTH_FLAG = 56.8
HALF = WIDTH * 0.5
HDEPTH = LENGTH_FLAG * 0.5
HAND = 0.413
CANVAS = mat("103e8f", 0.061, 0.511, 0.0, 0.013, 360)
HEM = mat("193c86", 0.061, 0.539, 0.0, 0.031, 360, 1.0)
ROPE = mat("9a774e", 0.071, 0.547, 0.0, 0.047, 360, 2.0)
TWIST = mat("b19863", 0.031, 0.561, 0.0, 0.047, 360, 4.0)
TAB = mat("295696", 0.013, 0.663, 0.0, 0.051, 360, 3.0)
TEAM = mat("193966", 0.041, 0.633, 0.0, 0.091, 361)


def stitch(flag, group):
    # Stiffer folded linen on both edges. Store UVs as the dimensional
    # coordinates of the material, including for the raised binding.
    def place(mesh):
        mesh.data[:, 6] = mesh.data[:, 0] / WIDTH + 0.5
        mesh.data[:, 7] = 0.5 - mesh.data[:, 2] / LENGTH_FLAG
        flag.add(mesh, group, HEM)

    for k in (-1, 1):
        for axis in (0, 2):
            u = np.linspace(-1.0, 1.0, 777 if axis == 0 else 519)
            r = HDEPTH if axis == 0 else HALF
            d = HALF if axis == 0 else HDEPTH
            line = np.zeros((len(u), 3))
            line[:, axis] = d * u
            line[:, 2 - axis] = k * r
            place(ribbon(line, 0.0231, 7))
            line[:, 2 - axis] = k * (r - 0.097)
            place(ribbon(line, 0.011, 5))


@lru_cache(None)
def lash():
    """A doubled sling wrapped around both the hem and the cable."""
    z = np.r_[np.linspace(-0.061, 0.0, 8, endpoint=False), np.linspace(0.0, 0.096, 14)]
    y = 0.0031 + 0.0227 * np.exp(-((z / 0.0271) ** 2))
    y += 0.0191 * np.clip((z - 0.017) / 0.079, 0.0, 1.0) ** 1.37
    a = np.linspace(0.0, pi, 15)[1:-1]
    loop_y = np.r_[y, y[-1] * np.cos(a), -y[::-1]]
    loop_z = np.r_[z, 0.096 + y[-1] * np.sin(a), z[::-1]]
    x = np.array([-0.056, -0.053, -0.051, -0.041, 0.0, 0.041, 0.051, 0.053, 0.056])[None, :]
    puff = 0.0013 * np.exp(-(((np.abs(x) - 0.053) / 0.0019) ** 2))
    outer = surface(x, loop_y[:, None] * (1.0 + puff / 0.017), loop_z[:, None], flip=True)
    top = outer.data[:, :3].reshape(len(loop_y), -1, 3)
    sides = []
    for j in (0, -1):
        edge = top[:, j]
        sides.append(ribbon(edge, 0.00121, 5))
    return join(outer, *sides)


def twists(s):
    # Three helices physically meet at their tangencies. At five to six
    # turns per metre even a narrow grazing-angle silhouette has detail.
    x = np.linspace(-13.0, 13.0, 3719)
    thread = []
    for j in range(3):
        a = tau * (j - 17.717 * x) / 3.0
        y = 0.0103 * np.sin(a)
        z = 0.0103 * np.cos(a)
        line = np.c_[x, y, HDEPTH + 0.096 + z]
        thread.append(ribbon(line, 0.0097, 11))
        for angle in (0.09, 2.77):
            fibre = angle + 0.41 * np.sin(0.717 * x) + tau * 23.731 * x
            line = np.c_[x, y + 0.0091 * np.sin(fibre), HDEPTH + 0.096 + z + 0.0091 * np.cos(fibre)]
            thread.append(ribbon(line, 0.00087, 4))
    bundle = join(*thread)
    bundle.data[:, 6] = bundle.data[:, 0] / WIDTH + 0.5
    bundle.data[:, 7] = 0.0
    s.add(bundle, I, TWIST)


def bridle(s, lod):
    # A continuous reinforced rope outside the canvas. Straps run to the
    # edge between each pair of hands, so a curved finger never has to
    # pass through the sheet.
    for sign in (-1, 1):
        for axis in (0, 2):
            limit = HDEPTH if axis == 0 else HALF
            reach = HALF if axis == 0 else HDEPTH
            line = np.zeros((527, 3))
            line[:, axis] = np.linspace(-reach - 0.097, reach + 0.097, len(line))
            line[:, 2 - axis] = sign * (limit + 0.096)
            if lod == 2 and axis == 0 and sign > 0:
                inner = np.clip((13.31 - np.abs(line[:, 0])) / 0.33, 0.0, 1.0)
                rope = ribbon(line, 0.0197 - 0.0067 * inner, 13)
                twists(s)
            else:
                rope = ribbon(line, 0.0197, 9)
            bars = []
            n = 107 if axis == 0 else 71
            for u in np.linspace(-reach + 0.517, reach - 0.517, n):
                local = (
                    T(u, 0.0, sign * limit) if axis == 0 else T(sign * limit, 0.0, u) @ Y(pi / 2.0)
                )
                local = local @ Y(0.0 if sign == 1 else pi)
                if lod == 2 and axis == 0 and sign > 0 and abs(u) < 14.71:
                    bars.append(lash().place(local))
                    continue
                bars.append(
                    cube(0.0).place(
                        local @ T(0.0, 0.009, 0.027) @ X(-0.091) @ S(0.11, 0.017, 0.181)
                    )
                )
                bars.append(
                    cube(0.0).place(
                        local @ T(0.0, -0.009, 0.027) @ X(0.091) @ S(0.11, 0.017, 0.181)
                    )
                )
                bars.append(
                    drum(9, 0.0).place(
                        local @ T(0.0, 0.0, 0.096) @ Z(pi * 0.5) @ S(0.0231, 0.111, 0.0231)
                    )
                )
            for mesh, coat in ((rope, ROPE), (join(*bars), TAB)):
                mesh.data[:, 6] = np.clip(mesh.data[:, 0] / WIDTH + 0.5, 0.0, 1.0)
                mesh.data[:, 7] = np.clip(0.5 - mesh.data[:, 2] / LENGTH_FLAG, 0.0, 1.0)
                s.add(mesh, I, coat)


@lru_cache(None)
def textile(lod):
    w = (237, 491, 839)[lod]
    v0, u = np.mgrid[0.0 : 1.0 : complex(0, round(w * 2.0 / 3.0)), 0.0 : 1.0 : complex(0, w)]
    return surface((u - 0.5) * WIDTH, 0.0, (0.5 - v0) * LENGTH_FLAG)


def cloth(s, lod):
    s.add(textile(lod), I, CANVAS)
    if lod:
        stitch(s, I)
    bridle(s, lod)


@lru_cache(None)
def upper_limb(part, lod):
    # The long axis is Y in the canonical pose. The two bones are solved
    # by the vertex shader and turn about a shared elbow, not the wrist.
    if part == 2:
        rows = [
            (0.071, -0.077),
            (0.099, -0.041),
            (0.109, 0.011),
            (0.107, 0.047),
            (0.093, 0.14),
            (0.097, 0.211),
            (0.104, 0.257),
            (0.097, 0.319),
            (0.061, 0.337),
        ]
    else:
        rows = [
            (0.067, -0.031),
            (0.093, 0.0),
            (0.101, 0.043),
            (0.091, 0.081),
            (0.097, 0.114),
            (0.081, 0.177),
            (0.079, 0.217),
            (0.071, 0.271),
            (0.063, 0.31),
            (0.051, 0.349),
        ]
    if not lod:
        rows = rows[:-1:2] + rows[-1:]
    return lathe(rows, 13 if lod else 7)


def sewn_sleeve(parts, side, seed):
    """Quilted continuous sleeve. Y is the distance from the armpit in
    the cutting pattern. The shader wraps the elbow around its joint."""
    from seam_cut import PchipInterpolator

    t = np.linspace(-0.037, 0.677, 113)[:, None]
    a = np.linspace(0.0, tau, 41, endpoint=False)[None, :]
    phase = 0.83 * seed + 0.73 * side

    def bell(x):
        return np.exp(-x * x)

    radius = PchipInterpolator(
        [
            -0.037,
            0.0,
            0.051,
            0.097,
            0.171,
            0.217,
            0.279,
            0.321,
            0.354,
            0.393,
            0.47,
            0.588,
            0.613,
            0.637,
            0.649,
            0.677,
        ],
        [
            0.109,
            0.117,
            0.121,
            0.113,
            0.107,
            0.099,
            0.094,
            0.093,
            0.099,
            0.104,
            0.091,
            0.077,
            0.072,
            0.064,
            0.057,
            0.051,
        ],
    )(t)
    warp = 0.0037 * np.sin(a * 7.0 + t * 9.1 + phase) + 0.0017 * np.sin(a * 13.0 - t * 11.7 + phase)
    warp += 0.0013 * np.sin(a * 23.0 + t * 21.1 + phase + 0.7 * np.cos(7.0 * a))
    run = t + 0.013 * np.cos(a * 2.0 - phase * 0.47) + 0.009 * np.sin(a + 12.0 * t + phase)
    for i, peak in enumerate((0.107, 0.203, 0.299, 0.399, 0.507, 0.607)):
        offset = (run - peak + 0.007 * np.sin(3.0 * a - 0.41 * i)) / 0.011
        warp += 0.0041 - 0.0093 * bell(offset) + 0.0031 * bell((offset - 0.8) / 0.71)
    pinch = np.sin(57.0 * t - 2.0 * a + 0.53 * np.cos(3.0 * a + 15.0 * t))
    draw = np.sin(119.0 * t + 3.0 * a + phase + 0.891 * np.cos(7.0 * a - 13.0 * t))
    warp += (0.0091 * pinch + 0.0039 * draw) * bell((t - 0.337) / 0.113)
    warp -= 0.0073 * bell((t - 0.641) / 0.011)
    volume = radius + warp * np.clip((0.663 - t) / 0.043, 0.0, 1.0)
    x = volume * np.sin(a)
    z = volume * np.cos(a)
    shape = surface(x, t, z, closed=True)
    parts("coat", shape, arm=side * 5.0)
    pts = shape.data[:, :3].reshape(len(t), -1, 3)
    # Piping down the outer seam and a bound rib at the cuff.
    path = np.arange(13, 103)
    seam = np.rint(
        (0.5 - 0.25 * side) * pts.shape[1] + 1.7 * np.sin(0.081 * path + 0.17 * seed)
    ).astype(int)
    trim = pts[path, seam].copy()
    trim[:, 0] += 0.0013 * side
    parts("edge", ribbon(trim, 0.0016, 5), arm=side * 5.0)
    for j in (103, 107):
        trim = np.r_[pts[j], pts[j, :1]]
        parts("edge", ribbon(trim, 0.0017, 5), arm=side * 5.0)


def grip(lod):
    pieces = [
        ball(11 if lod else 6, 7 if lod else 4).place(
            T(0.0, -0.023, 0.019) @ S(0.059, 0.047, 0.061)
        )
    ]
    for j in range(4):
        x = (j - 1.5) * 0.021
        p = v(
            [
                [x, 0.0, 0.059],
                [x, 0.037, 0.033],
                [x, 0.047, -0.009],
                [x, 0.031, -0.043],
                [x, 0.011, -0.049],
            ]
        )
        pieces.append(ribbon(p, [0.017, 0.015, 0.013, 0.011, 0.009], 6 if lod else 3))
    pieces.append(
        ribbon(
            [[-0.041, -0.027, 0.017], [-0.053, -0.031, -0.017], [-0.031, -0.031, -0.051]],
            [0.021, 0.014, 0.011],
            5,
        )
    )
    return join(*pieces)


def parka(parts, panels, seed):
    """The zip, storm flap and two diagonal welt pockets follow the
    quilting through every fold on the front half of the jacket."""
    from seam_cut import Cloth

    chest = panels.data[: len(panels.data) // 2, :3].reshape(-1, 57, 3)
    front = Cloth(chest, np.zeros((*chest.shape[:2], 2)), closed=False)
    v0 = np.linspace(0.029, 0.933, 83)
    for side in (-1, 1):
        for u, w in ((0.495, 0.0023), (0.471, 0.0013)):
            trim = front.sample(0.5 + side * (u - 0.5), v0, 0.0027)
            parts("edge", ribbon(trim, w, 5))
        v1 = np.linspace(0.153, 0.437, 27)
        u1 = 0.5 + side * (0.291 - 0.237 * v1)
        welt = front.sample(u1, v1, 0.0043)
        parts("edge", ribbon(welt, 0.0043, 6))
        trim = front.sample(u1 - 0.007 * side, v1, 0.0047)
        parts("coat", ribbon(trim, 0.0017, 5))
        parts("scarf", cube(0.091, 1), T(welt[-1]) @ Z(0.37 * side) @ S(0.009, 0.031, 0.011))
    lap = 0.533 + 0.0027 * np.sin(v0 * 23.71 + seed)
    placket = front.sample(lap, v0, 0.0023)
    parts("coat", ribbon(placket, 0.0031, 6))
    slider = front.sample(0.5, 0.819, 0.011)
    parts("scarf", cube(0.117, 1), T(slider) @ S(0.013, 0.029, 0.009))


def features(parts, head, face, seed):
    # A few volunteers appear in profile for the brief instant between
    # pulling focus off the rope and turning to the floodlights.
    form = head(3).place(I)
    x, y, z = form.data[:, :3].T

    def hill(a, b, w, h):
        return np.exp(-(((np.abs(x) - a) / w) ** 2) - ((y - b) / h) ** 2)

    s = 0.91 + 0.119 * np.cos(1.71 * seed)
    arch = 0.021 * hill(0.0, -0.013, 0.011, 0.036) + 0.011 * hill(0.0, -0.031, 0.014, 0.011)
    arch += 0.0081 * hill(0.012, -0.033, 0.008, 0.007)
    cheek = 0.0073 * hill(0.041, -0.027, 0.023, 0.017) - 0.0097 * hill(0.033, 0.003, 0.026, 0.014)
    brow = 0.0071 * hill(0.037, 0.017, 0.024, 0.011)
    lip = 0.0071 * hill(0.0, -0.061, 0.026, 0.009) - 0.0039 * hill(0.0, -0.067, 0.029, 0.0031)
    z -= np.clip((-z - 0.05) / 0.027, 0.0, 1.0) * (s * arch + cheek + brow + lip)
    form.data[:, 3:6] = normals(form.data[:, :3], form.indices)
    parts("skin", form, face)
    for sign in (-1, 1):
        path = np.array(
            [
                (0.011, 0.013, -0.106),
                (0.023, 0.017, -0.107),
                (0.037, 0.019, -0.102),
                (0.051, 0.017, -0.093),
                (0.063, 0.013, -0.081),
            ]
        )
        path[:, 0] *= sign
        parts("hair", ribbon(path, [0.001, 0.0041, 0.0043, 0.0033, 0.0009], 6), face)
        parts(
            "hair",
            ball(12, 6),
            face @ T(0.033 * sign, 0.001, -0.092) @ Y(-0.33 * sign) @ S(0.013, 0.0037, 0.0027),
        )


@lru_cache(None)
def carrier(lod, seed):
    meshes = []

    def parts(role, shape, m=I, arm=0.0):
        piece = shape.place(m)
        piece.data[:, 6] = arm
        piece.data[:, 7] = ROLES[role]
        meshes.append(piece)

    if lod == 2:

        def base(role, shape, m=I):
            if role in ("skin", "jeans") or (role == "edge" and m[1, 3] < 0.127):
                parts(role, shape, m)

        torso(base, 1, seed)
    else:
        torso(parts, lod, seed)
    face = T(0.0, 1.658, -0.033) @ Y(0.347 * sin(seed * 1.711)) @ X(0.11 + 0.13 * cos(seed * 1.137))
    if lod == 2:
        from seam import shell, hood
        from seam_knits import collar
        from supporters import head, wool_cap, hair, ear

        model = 1 if seed % 3 else 2
        for key, mesh in shell(1, model, 2):
            parts("coat" if key == "body" else "edge", mesh)
            if key == "body":
                parka(parts, mesh, seed)
        if model == 1:
            for key, mesh in hood(0, model):
                parts("coat", mesh)
        for key, mesh in collar(0, model):
            parts("scarf", mesh)
        features(parts, head, face, seed)
        if seed % 4 == 0:
            parts("hair", hair(0, True), face @ S(0.917, 0.951, 0.943))
        for mesh in wool_cap(0, seed % 2):
            parts("hat", mesh, face)
        for side in (-1, 1):
            parts("skin", ear(0), face @ T(0.087 * side, -0.013, -0.009) @ S(side, 1.0, 1.0))
    else:
        helmet_hair(parts, lod, face, seed % 8)
    for side in (-1, 1):
        if lod == 2:
            sewn_sleeve(parts, side, seed)
            from seam_glove import glove

            colours = {"hide": 11, "point": 12, "welt": 13, "cord": 14, "rib": 15}
            for key, mesh in glove(1, "scarf"):
                part = mesh.place(T(0.0, -0.091, 0.013) @ S(side, 1.0, 1.0))
                part.data[:, 6] = side * 4.0
                part.data[:, 7] = colours[key]
                meshes.append(part)
        else:
            parts("coat", upper_limb(2, lod), arm=side * 2.0)
            parts("coat", upper_limb(3, lod), arm=side * 3.0)
            parts("hat", grip(lod), arm=side * 4.0)
    return join(*meshes)


def carriers(s, lod):
    rng = np.random.default_rng(128047)
    positions = []
    for side in (-1, 1):
        for x in np.linspace(-HALF + 0.517, HALF - 0.517, 107):
            positions.append([x, 0.0, side * (HDEPTH + HAND), 0.0 if side > 0 else pi])
        for z in np.linspace(-HDEPTH + 0.517, HDEPTH - 0.517, 71):
            positions.append([side * (HALF + HAND), 0.0, z, side * pi * 0.5])
    x, y, z, yaw = v(positions).T
    jitter = rng.uniform(-0.067, 0.067, len(x))
    x += np.cos(yaw) * jitter
    z -= np.sin(yaw) * jitter
    frames = series(np.c_[x, y, z], 1.0, yaw)
    seed = rng.integers(8, size=len(x))
    paint = v([TEAM]).repeat(len(x), axis=0)
    paint[:, 8:12] = rng.random((len(x), 4))
    hue = v(
        [
            mat(color)[:3]
            for color in (
                "172952",
                "19335f",
                "234576",
                "324771",
                "464247",
                "91764e",
                "802d29",
                "68443b",
                "3b5271",
                "5c5663",
                "141f46",
                "1f4081",
                "998a7d",
                "323342",
                "465751",
            )
        ]
    )
    paint[:, :3] = hue[rng.integers(len(hue), size=len(x))] * rng.uniform(0.817, 1.211, (len(x), 1))
    near = np.zeros(len(x), dtype=int)
    if lod == 1:
        near[(np.abs(x) < 43.0) & (z > 13.0)] = 1
        near[(np.abs(x + 19.3) < 8.7) & (z > 13.0)] = 2
    if lod == 2:
        near[(np.abs(x) < 18.0) & (z > 13.0)] = 1
        near[(np.abs(x) < 9.73) & (z > 13.0)] = 2
    for j in np.unique(seed):
        for level in np.unique(near):
            ids = (seed == j) & (near == level)
            if ids.any():
                s.add(carrier(level, j), frames[ids], paint[ids])


def standard(s, lod):
    cloth(s, lod)
    carriers(s, lod)

"""Two files lean into a loaded sledge. Dimensions are in local metres."""

from functools import lru_cache
from math import cos, pi, sin, tau

import numpy as np
from monument.geometry import (
    Shape,
    gridcols,
    join,
    ribbon,
    rim,
)
from monument.space import I, S, T, X, Y, Z, bar, unit, v

from history_cast import Wardrobe, bare, hem, shell, wrap
from history_craft import ebony, oak, stone, timber, wood
from history_motion import (
    CHEST,
    GRIP_HEIGHT,
    HEAD,
    OTHER,
    PELVIS,
    PLANE,
    ROPE,
    SCARF,
    SPINE,
    TRACK,
    Company,
    F,
    Performer,
    slide,
)
from walker_form import FOREARM, skin
from walker_mesh import select


class Dresser(Wardrobe):
    def kilt(self):
        seed = self.seed
        start = 0.537 + 0.092 * (0.5 + 0.5 * sin(seed * 1.333))
        n = (66, 31, 16, 10)[self.lod]
        pleats = (0.0162, 0.014, 0.011, 0.007)[self.lod]
        folds = [
            (start, 0.209, 0.162, 0.241),
            (start + 0.049, 0.201, 0.168, 0.237),
            (0.737, 0.189, 0.163, 0.223),
            (0.852, 0.17, 0.148, 0.207),
            (0.913, 0.166, 0.133, 0.188),
            (0.999, 0.164, 0.123, 0.179),
        ]
        if self.lod >= 2:
            folds = folds[::2] + folds[-1:]
        cloth = shell(folds, n, pleats, seed, 0.021)
        main = "pale" if seed % 5 != 1 else "sand"
        self.put(main, hem(cloth), None)
        if self.lod <= 1:
            # One side of the wrap falls over the other in an oblique panel.
            a = np.linspace(-0.71, 0.56, n // 3)[None, :]
            u = np.linspace(0.0, 1.0, 8)[:, None]
            w = a - 0.44 * u
            b = np.sin(a * 21.0 + 5.37 * u + 0.371 * seed)
            rad = 0.188 + 0.061 * u + 0.011 * b
            x = rad * np.cos(w)
            z = (rad + 0.026) * np.sin(w)
            y = 0.956 - u * (0.966 - start + 0.031 - 0.119 * a) + 0.014 * np.cos(5.71 * a) * u**2
            apron = Shape(
                np.stack((x, y, z), axis=-1),
                gridcols(w.shape[1], len(u)),
                ambient=0.824 + 0.164 * b,
            )
            self.put("cream", hem(apron), None)
            if seed % 3 != 0:
                braid = ribbon(np.stack((x[-1] + 0.002, y[-1] + 0.004, z[-1]), -1), 0.005, 5)
                self.put("ochre", hem(braid), None)
        # A gathered sash with rolled edges and a real knot on the hip.
        colour = ("madder", "indigo", "sand", "band")[seed % 4]
        belt = shell(
            [
                (0.93, 0.18, 0.148, 0.207),
                (0.964, 0.178, 0.139, 0.199),
                (1.003, 0.176, 0.129, 0.19),
                (1.016, 0.163, 0.121, 0.181),
            ],
            self.n,
            0.006,
            seed,
            0.007,
        )
        self.put(colour, wrap(belt, 0.902, 1.027, PELVIS, SPINE), None)
        if self.lod >= 2:
            return
        for row in (0, 2):
            stations = belt.data.reshape(4, self.n, 9)[row, :, :3]
            path = np.vstack((stations, stations[0]))
            trim = ribbon(path, 0.0049, 5)
            self.put("lacing", wrap(trim, 0.902, 1.027, PELVIS, SPINE), None)
        self.bead(colour, (0.109, 0.961, 0.161), (0.039, 0.032, 0.027), PELVIS, Y(0.327))
        w = v([0.137, 0.174, 0.201, 0.218, 0.221, 0.214])
        u = v([0.971, 0.93, 0.874, 0.807, 0.71, 0.67])
        path = np.c_[0.128 + 0.042 * np.sin(1.71 + 7.13 * u), u, w]
        offset = v([[0.031, 0.0, -0.013], [0.004, 0.003, 0.008], [-0.031, 0.0, 0.013]])
        ends = Shape(path[:, None] + offset, gridcols(3, len(path)))
        self.put(colour, hem(ends), None)

    def cloth(self):
        # A long single folded strip protects the shoulder under a load.
        if self.seed % 4 not in (0, 1):
            return
        n = 8 if self.lod == 0 else 5
        a = np.linspace(-1.0, 1.0, n)[None, :]
        stations = v(
            [
                [0.179, 0.99, 0.049],
                [0.182, 1.063, 0.01],
                [0.184, 1.164, -0.044],
                [0.163, 1.277, -0.093],
                [0.111, 1.359, -0.121],
                [0.044, 1.413, -0.118],
                [-0.054, 1.416, -0.116],
                [-0.101, 1.347, -0.103],
                [-0.136, 1.264, -0.079],
                [-0.146, 1.147, -0.058],
                [-0.139, 1.029, -0.014],
                [-0.134, 0.973, 0.024],
            ]
        )
        t = np.linspace(0.0, 1.0, len(stations))[:, None]
        x = stations[:, 0, None] + np.sign(0.5 - t) * (
            0.0041 * np.cos(8.11 * a + 4.77 * t) + 0.0023 * np.sin(13.0 * a + 9.0 * t)
        )
        y = stations[:, 1, None] + 0.017 * a - 0.005 * a * a
        z = stations[:, 2, None] + 0.046 * a
        ao = 0.887 + 0.077 * np.cos(8.11 * a + 4.77 * t)
        sash = Shape(np.stack([x, y, z], -1), gridcols(n, len(t)), ambient=ao)
        self.put("pale", sash, skin(sash.data[:, :3], F))
        if self.lod == 0:
            trim = ribbon(np.stack((x[:, 0], y[:, 0], z[:, 0]), -1), 0.004, 4)
            self.put("sand", trim, skin(trim.data[:, :3], F))
        if self.seed % 4 == 0:
            self.bead("bronze", (0.169, 1.294, -0.103), (0.015, 0.023, 0.024), CHEST)

    def jewels(self):
        if self.lod >= 2:
            return
        seed = self.seed
        # A few agate beads along the edge of one man's carrying strap.
        if self.lod == 0 and seed % 4 == 0:
            for i in range(5):
                p = (0.183 - 0.006 * i, 1.214 + 0.016 * i, -0.063 - 0.008 * i)
                self.bead("bead" if i % 2 else "bronze", p, (0.009, 0.008, 0.009), CHEST, n=8)
        for k, j in ((1, 0), (-1, OTHER)):
            if (seed + int(k > 0)) % 3 == 0:
                continue
            a = F.wrist * v([1.0, 1.0, k])
            b = F.elbow * v([1.0, 1.0, k])
            p = a + 0.219 * (b - a)
            angle = unit(a - b)
            for i in range(1 + int(self.lod == 0)):
                pos = p + i * 0.013 * angle
                ring = rim(0.149, 18, 5).place(
                    bar(pos - 0.043 * angle, pos + 0.043 * angle, 0.039, 0.036)
                )
                self.put("bronze" if seed % 3 == 0 else "clay", ring, FOREARM + j)

    def hair(self):
        seed = self.seed
        style = seed % 6
        if style:
            mesh = bare(self.actor, self.lod)
            x, y, z = mesh.data[:, :3].T
            face = x > 0.064
            temples = 0.071 * z * z + 0.017 * np.sin(38.0 * z + seed)
            hairline = 1.575 + 0.067 * np.tanh((x - 0.035) * 21.0) + temples * face
            hairline += 0.013 * np.sin(1.7 * seed)
            mask = (y > hairline) & (np.abs(z) < 0.079)
            mask &= (y > 1.536) | (x < 0.045)
            if style >= 4:
                mask &= y < 1.639
            radius = 0.008 + 0.006 * np.sin(76.0 * x + 41.0 * y) * np.cos(87.0 * z)
            radius *= np.clip((y - hairline + 0.009) * 51.0, 0.14, 1.0)
            points = mesh.data[:, :3] + mesh.data[:, 3:6] * radius[:, None]
            hair = select(mesh, mask[mesh.indices].all(axis=1), pos=points)
            self.put("pitch" if seed % 7 else "elder", hair)
            if style == 2 and self.lod <= 1:
                for i in range(19):
                    a = i * 0.981 + seed
                    self.bead(
                        "pitch",
                        (0.041 + 0.069 * cos(a), 1.655 + 0.013 * sin(2.1 * i), 0.057 * sin(a)),
                        (0.018, 0.016, 0.018),
                        n=7,
                    )
        if style in (0, 2):
            return
        dye = ("sand", "cream", "madder", "indigo", "pale", "pale")[style]
        if style in (4, 5):
            n = self.n
            top = shell(
                [
                    (1.602, 0.156, 0.061, 0.092),
                    (1.631, 0.151, 0.062, 0.1),
                    (1.66, 0.136, 0.047, 0.093),
                    (1.694, 0.109, 0.021, 0.063),
                    (1.702, 0.061, -0.026, 0.018),
                    (1.704, 0.043, -0.043, 0.001),
                ],
                n,
                0.0053,
                seed,
                0.009,
            )
            self.put("cream", top)
        for i in range(2 if style > 3 else 1):
            t = np.linspace(0.0, tau, self.n)
            slope = 0.011 + 0.017 * cos(seed + i)
            path = np.c_[
                0.041 + 0.104 * np.cos(t),
                1.601 + 0.016 * i + slope * np.cos(t) + 0.008 * np.sin(2.0 * t + seed),
                0.089 * np.sin(t),
            ]
            self.line(dye, path, 0.014 + 0.004 * (i == 0))
        self.bead(dye, (-0.062, 1.582, 0.009), (0.032, 0.026, 0.037), angle=Y(0.43))
        if self.lod >= 2:
            return
        for k in (-1, 1):
            # Two tapering tails catch the air behind the knotted headband.
            u = np.linspace(0.0, 1.0, 9)[:, None]
            w = np.linspace(-1.0, 1.0, 5)[None, :]
            dist = 0.186 + 0.066 * cos(seed + k)
            x = -0.067 - 0.109 * u - 0.016 * np.sin(4.723 * u) + 0.009 * np.cos(w * 4.97 + u * 5.79)
            y = 1.593 - u * dist + 0.027 * np.sin(u * 4.233) + 0.012 * w * u
            z = 0.019 * k + 0.029 * w * (1.0 - 0.41 * u) + 0.029 * np.sin(u * 4.221) * k
            tail = Shape(np.stack((x, y, z), -1), gridcols(w.shape[1], len(u)))
            self.put(dye, wrap(tail, 1.581, 1.402, HEAD, SCARF), None)

    def dress(self):
        self.put("copper", bare(self.actor, self.lod), None)
        self.face()
        self.kilt()
        self.hair()
        self.cloth()
        self.jewels()
        return self.materialize(4 if self.actor.role == "haul" else 5)


@lru_cache(maxsize=51)
def labourer(actor, lod):
    return Dresser(actor, lod).dress()


def hewn_block():
    """Rounded corners and a handful of chips reveal the way the block was cut."""
    a = np.r_[
        np.linspace(-0.5, -0.455, 5), np.linspace(-0.43, 0.43, 33), np.linspace(0.455, 0.5, 5)
    ]
    u, w = np.meshgrid(a, a)
    sheets = []
    for rot in (I, Y(pi), Y(pi / 2), Y(-pi / 2), X(pi / 2), X(-pi / 2)):
        p = np.stack((u, w, u * 0.0 + 0.5), axis=-1) @ rot[:3, :3].T
        x, y, z = p.transpose(2, 0, 1)
        core = np.clip(p, -0.462, 0.462)
        normal = unit(p - core)
        vein = np.sin(24.0 * x + 51.0 * y + 29.0 * z) * np.sin(73.0 * x + 39.0 * y - 13.0 * z)
        chisel = 0.00091 * np.sin(134.0 * x + 98.0 * y + 23.0 * z) + 0.0027 * vein
        dist = np.zeros_like(u)
        for corner, r in [
            ((0.476, 0.217, 0.472), 0.063),
            ((0.326, -0.477, 0.474), 0.097),
            ((-0.483, 0.458, 0.391), 0.077),
            ((0.014, 0.476, 0.485), 0.074),
            ((-0.466, -0.352, 0.478), 0.049),
        ]:
            gap = np.linalg.norm(p - v(corner), axis=-1)
            dist += np.maximum(0.0, r - gap) * (0.47 + 0.21 * vein)
        shape = core + normal * (0.038 + chisel - dist)[:, :, None]
        sheets.append(
            Shape(shape, gridcols(len(a), len(a)), ambient=0.943 + 0.031 * vein - dist * 4.0)
        )
    return join(*sheets)


def hawser(s, line, r):
    line = v(line)
    length = np.r_[0.0, np.cumsum(np.linalg.norm(np.diff(line, axis=0), axis=1))]
    stations = np.linspace(0.0, length[-1], int(123 * length[-1]))
    p = np.column_stack([np.interp(stations, length, values) for values in line.T])
    # Three helices and a core along the same tangent frame. The first short
    # section kinks around the hauling eye. The upper length stays taut.
    tangent = unit(np.gradient(p, axis=0))
    u = unit(np.cross(tangent, v([0.0, 0.0, 1.0])))
    w = unit(np.cross(u, tangent))
    s.add(ribbon(p, r * 0.761, 7), I, timber("705236"))
    for j, dye in enumerate(("926741", "aa8151", "875b35")):
        a = stations * tau / (5.31 * r) + j * tau / 3.0
        offset = (np.cos(a)[:, None] * u + np.sin(a)[:, None] * w) * r * 0.534
        s.add(ribbon(p + offset, r * 0.502, 5), I, timber(dye))


def sled(s):
    first = len(s.items)
    for k in (-1, 1):
        z = 0.468 * k
        s.box((0.0, 0.089, z), (2.387, 0.196, 0.21), wood, 0.047)
        s.beam((1.051, 0.083, z), (1.468, 0.319, z), 0.182, 0.187, oak)
        s.box((-0.113, 0.051, z + k * 0.101), (1.977, 0.034, 0.023), ebony, 0.017)
        s.cyl((1.372, 0.288, z), 0.061, 0.308, ebony, X(pi / 2), n=18, b=0.041)
        for x in (-1.072, 0.0, 0.998):
            s.cyl((x, 0.114, z + 0.087), 0.033, 0.079, oak, X(pi / 2), n=12, b=0.029)
    for x in (-0.973, -0.573, -0.041, 0.51, 0.971):
        s.box((x, 0.209, 0.0), (0.198, 0.088, 1.661), oak, 0.027)
    s.add(hewn_block(), T(0.0, 0.933, 0.0) @ S(1.945, 1.379, 1.494), stone("ddba83", 0.771, 0.947))
    for k in (-1, 1):
        for j in (-1, 1):
            x = k * 0.573 + j * 0.026
            p = []
            for z in (-0.759, 0.759):
                u = v(
                    [
                        [x, 0.087, z],
                        [x, 0.247, z * 1.011],
                        [x, 0.623, z],
                        [x, 1.437, z],
                        [x, 1.591, z * 0.979],
                        [x, 1.63, z * 0.916],
                        [x, 1.636, z * 0.744],
                    ]
                )
                p.extend(u if z < 0 else u[::-1])
            s.pipe(p, 0.0219, timber("926237" if j == -1 else "623e25"), n=8)
        for z in (-0.762, 0.762):
            s.box((k * 0.572, 0.81, z), (0.101, 0.099, 0.037), wood, 0.041)
            s.link((k * 0.592, 0.716, z), (k * 0.538, 0.898, z), 0.023, wood, n=6)
    for x in (-0.981, 0.981):
        s.box((x, 0.301, 0.0), (0.082, 0.107, 1.416), wood, 0.062)
    for i, (lateral, first_x, last_x) in enumerate(((0.412, 2.24, 5.811), (-0.593, 2.686, 6.238))):
        z = lateral + ROPE
        eye = 0.468 * (1 if i == 0 else -1)
        end = first_x - 0.206
        p = [
            (1.349, 0.272, eye),
            (1.416, 0.324, eye + 0.014),
            (end - 0.111, GRIP_HEIGHT - 0.083, z - 0.028),
            (end, GRIP_HEIGHT, z),
            (last_x + 0.523, GRIP_HEIGHT, z),
            (last_x + 0.641, GRIP_HEIGHT - 0.028, z),
            (last_x + 0.688, GRIP_HEIGHT - 0.111, z + 0.013),
        ]
        hawser(s, p, 0.0146)
        for k in range(4):
            s.add(
                rim(0.16, 22, 6),
                T(1.366, 0.293, eye + 0.082 - 0.043 * k) @ X(pi / 2) @ S(0.118),
                timber("a07b4e"),
            )
            s.add(
                rim(0.22, 16, 5),
                T(last_x + 0.489 + k * 0.009, GRIP_HEIGHT, z) @ Z(pi / 2) @ S(0.0174),
                ebony,
            )
        for j in range(5):
            tip = v(p[-1]) + v([0.014 * cos(j), -0.046 - 0.017 * sin(j), 0.014 * sin(j)])
            s.pipe([p[-1], tip], 0.0037, oak, n=4)
    for i in range(first, len(s.items)):
        mesh, local, surface, parent, _extra = s.items[i]
        s.items[i] = mesh, local, surface, parent, (0.0, 0.0, 0.0, -76.0)


def caravan(s, slope, ramp=None):
    company = Company(False)
    with s.scope(lambda c: T(0.078 + slide(c.local), PLANE, TRACK)):
        sled(s)
        for i, (seed, x, z, size, phase, reach, roll) in enumerate(
            [
                (16, 2.24, 0.412, 1.014, 0.16, 0.303, -1.22),
                (6, 3.409, 0.412, 1.061, 0.894, 0.385, -1.28),
                (27, 4.563, 0.412, 0.989, 0.423, 0.352, -1.28),
                (37, 5.811, 0.412, 1.092, 1.514, 0.385, -1.105),
                (26, 2.686, -0.593, 1.061, 0.771, 0.385, -1.28),
                (39, 3.871, -0.593, 0.983, 1.221, 0.385, -1.39),
                (13, 5.023, -0.593, 1.033, 0.34, 0.385, -1.335),
                (41, 6.238, -0.593, 1.074, 0.939, 0.303, -1.105),
            ]
        ):
            man = Performer(
                "haul", seed, size, phase, attitude=int(i == 3), front_grip=(reach, roll)
            )
            lod = 0 if i < 4 and not s.small else 1
            company.add(s, man, T(x, 0.0, z) @ S(size), labourer(man, lod), True)
    # Smaller groups at work beside the stones. Their feet sit just in the
    # sand, with differently oriented glances and gestures in each pair.
    rng = np.random.default_rng(1168)
    for i, (x, z, turn, act) in enumerate(
        [
            (-4.2, -7.39, -0.63, 2),
            (-3.1, -7.83, -2.61, 1),
            (-1.8, -8.22, -0.74, 0),
            (-0.91, -8.13, -2.27, 3),
            (0.22, -8.47, -2.016, 2),
            (2.31, -8.14, -1.47, 1),
            (3.36, -8.437, -2.73, 2),
            (5.69, -8.37, -0.13, 3),
            (6.38, -8.19, -2.837, 2),
            (8.143, -7.73, -1.341, 0),
            (8.64, -8.11, -2.95, 1),
            (11.24, -7.42, -0.8, 2),
            (12.47, -7.77, -2.31, 1),
            (-4.1, -12.1, -1.76, 1),
            (-2.41, -11.64, -2.27, 3),
            (1.8, -11.91, -0.16, 2),
            (2.64, -11.8, -2.876, 1),
            (5.171, -12.1, -2.78, 2),
            (7.94, -12.4, -1.97, 1),
        ]
    ):
        size = rng.uniform(0.953, 1.079)
        actor = Performer("rest", 53 + i, size, float(rng.uniform(0.0, 2.0)), x, act)
        anchor = T(x, slope(x, z) - 0.019, z) @ Y(turn) @ S(size)
        lod = 2 if z > -9.0 else 3
        company.add(s, actor, anchor, labourer(actor, lod))
    if ramp is not None:
        # The distant team works uphill. The rail height applies only to
        # the cargo, the men walk on the two lanes outside the rails.
        with s.scope(ramp), s.scope(lambda c: T(0.67 * c.local, 0.0, 0.0)):
            for lane in (-0.857, 0.863):
                cord = lane + ROPE
                s.link((5.79, GRIP_HEIGHT, cord), (22.06, GRIP_HEIGHT, cord), 0.024, ebony)
                for i, x in enumerate(np.arange(6.91, 22.0, 1.02)):
                    k = (i + int(lane > 0.0)) % 5
                    h = 0.982 + 0.023 * np.cos(1.63 * k)
                    man = Performer("ramp", 72 + k, h, k * 0.309)
                    company.add(s, man, T(x, 0.0, lane) @ S(h), labourer(man, 3))
    company.bind(s)

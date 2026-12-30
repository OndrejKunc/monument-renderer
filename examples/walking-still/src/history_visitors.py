"""Individual heads and hands for the procession.

The two adult bases share an eye line. Curves on the jaw follow the
individual surface and a headdress falls from the skull to the shoulders.
"""

from functools import lru_cache
from math import cos, pi, sin, tau

import numpy as np
from monument.geometry import Shape, lathe, ribbon
from monument.space import Y, Z, v

from history_cast import bare, body_model, wrap
from history_loom import Drape, cloth, cord, fold, shade
from history_motion import CHEST, HEAD, NECK, WEAPON
from walker_form import ramp
from walker_mesh import select


@lru_cache(None)
def visage(lod, woman):
    p, n, a, i = body_model(lod, woman)
    keep = (p[:, 1] > 1.363) & (np.abs(p[:, 2]) < 0.112)
    return select(Shape(p, i, n, ambient=a), keep[i].all(axis=1))


class Visitor(Drape):
    def __init__(self, a, lod):
        from history_gate import KNEEL

        super().__init__(a, lod, KNEEL)
        self.old = a.seed in (28, 88, 120, 128, 151, 179, 210) or a.seed % 11 == 8
        self.hair = "greybeard" if self.old else ("hair" if self.s % 5 in (0, 1) else "pitch")
        self.tail = 0.058 + 0.029 * sin(0.869 * self.s)
        self.headgear = (
            ("braid" if self.s in (81, 121, 129) or self.s % 5 == 1 else "veil")
            if self.female
            else (
                "wrap"
                if self.s in (88, 124)
                else ("bare", "wrap", "bare", "bare", "veil", "wrap", "bare")[self.s % 7]
            )
        )
        if self.s in (123, 127):
            self.headgear = "bare"

    def head(self):
        # Personalise the model prior to skinning, preserving the eye sockets.
        mesh = visage(min(2, self.lod), self.female)
        p = mesh.data[:, :3].copy()
        x, y, z = p.T
        s = self.s
        jaw = ramp(1.432, 1.485, y) * ramp(1.559, 1.506, y)
        cheek = ramp(1.488, 1.552, y) * ramp(1.568, 1.553, y)
        tip = ramp(0.133, 0.158, x) * np.exp(-(((y - 1.534) / 0.023) ** 2))
        arch = ramp(0.12, 0.144, x) * np.exp(-(((y - 1.594) / 0.013) ** 2))
        chin = np.exp(-(((y - 1.471) / 0.017) ** 2)) * ramp(0.071, 0.117, x)
        z *= 1.0 + 0.126 * jaw * sin(4.17 * s) + 0.068 * cheek * cos(0.473 * s)
        x += 0.0053 * tip * sin(0.59 * s) + 0.0057 * chin * cos(0.867 * s) + 0.003 * arch * sin(s)
        y -= 0.0061 * chin * sin(0.81 * s)
        if self.old:
            y -= 0.003 * jaw
            x += 0.004 * tip
        head = Shape(p, mesh.indices, mesh.data[:, 3:6], ambient=mesh.data[:, 8])
        self.put("skin", wrap(head, 1.427, 1.477, NECK, HEAD), None)
        if self.lod < 3 or self.actor.x > -2.0:
            # Warm whites sit in the sockets, with the iris just off centre.
            for k in (-1, 1):
                iris = 0.0329 * k + 0.0011 * sin(0.71 * s)
                self.bead(
                    "ivory",
                    (0.12182, 1.57371, 0.03292 * k),
                    (0.012, 0.012, 0.012),
                    n=11 if self.near else 7,
                )
                self.bead(
                    "kohl", (0.1328, 1.573, iris), (0.0023, 0.005, 0.0051), n=9 if self.near else 6
                )
                if self.near:
                    self.bead("pale", (0.1351, 1.575, iris - 0.0013), (0.0006, 0.001, 0.0008), n=5)
                    upper = v(
                        [
                            [0.133, 1.573, 0.022],
                            [0.134, 1.577, 0.032],
                            [0.133, 1.576, 0.04],
                            [0.129, 1.573, 0.046],
                        ]
                    )
                    self.line(
                        "pitch", upper * v([1.0, 1.0, k]), [0.00081, 0.00143, 0.0016, 0.00071], n=5
                    )
                    if self.old:
                        self.line(
                            "skin",
                            upper * v([1.0, 1.0, k]) + v([0.001, -0.012, 0.0]),
                            [0.0008, 0.0018, 0.0018, 0.0006],
                            n=4,
                        )
                arc = 0.0036 * cos(1.35 * s)
                brow = v(
                    [
                        [0.144, 1.587 + arc, 0.015],
                        [0.142, 1.593, 0.032],
                        [0.131, 1.594 - arc, 0.048],
                        [0.113, 1.586 - arc, 0.064],
                    ]
                )
                self.line(self.hair, brow * v([1.0, 1.0, k]), [0.0018, 0.0041, 0.004, 0.00057], n=4)
            lift = 0.0027 * sin(1.61 * s) + 0.001
            self.line(
                "lip",
                [
                    (0.146, 1.506 + lift, -0.023),
                    (0.154, 1.506, -0.011),
                    (0.157, 1.506, 0.0),
                    (0.154, 1.506, 0.011),
                    (0.146, 1.506 + lift, 0.023),
                ],
                [0.001, 0.0037, 0.0034, 0.0037, 0.001],
                n=4,
            )
        if not self.female and (self.old or s % 5 != 1):
            self.beard(head)

    def beard(self, mesh):
        s = self.s
        salt = self.old or (s % 3 == 0)
        grey = "elder" if self.old else "hair"
        n = [27, 19, 10, 7][self.lod]
        drape = 0.119 if s == 88 else (0.077 if self.old else 0.048 + 0.031 * cos(0.612 * s))
        x, y, z = mesh.data[:, :3].T
        edge = 1.496 + 0.036 * ramp(0.139, 0.061, x) + 0.008 * np.cos(z * 51.0 + 0.18 * s)
        beard = (y < edge) & (x > 0.051) & (y > 1.426)
        lower = ramp(1.497, 1.456, y)
        gain = (0.0046 + lower * 0.0081) * (1.0 + 0.37 * np.sin(z * 243.0 + y * 103.0))
        p = mesh.data[:, :3] + mesh.data[:, 3:6] * gain[:, None]
        p[:, 1] -= lower * 0.017 * ramp(0.07, 0.101, x)
        self.put(self.hair, select(mesh, beard[mesh.indices].all(axis=1), pos=p))
        if self.near:
            for k in (-1, 1):
                for i in range(8):
                    u = i / 7.0
                    y0 = 1.536 - 0.049 * u**1.36
                    x0 = 0.059 + 0.069 * u
                    z0 = 0.067 - 0.017 * u
                    strip = v(
                        [
                            [x0, y0, z0],
                            [x0 + 0.011, y0 - 0.011, z0 + 0.003],
                            [x0 + 0.008, y0 - 0.022, z0 + 0.007],
                            [x0 + 0.027, y0 - 0.041, z0 - 0.007],
                        ]
                    )
                    self.line(
                        grey if salt and i % 3 == 0 else self.hair,
                        strip * v([1.0, 1.0, k]),
                        [0.002, 0.007, 0.011, 0.003],
                        n=5,
                    )
        # Layered wavy locks thicken under the jaw and taper into the chin.
        steps = 8 if self.near else 4
        t = np.linspace(0.0, 1.0, steps)
        w0 = 0.009 if self.near else 0.015
        for i in range(-n // 2, n // 2 + 1):
            u = i * 2.0 / n
            start = 1.491 + 0.029 * u * u
            depth = drape * (1.042 - 0.479 * u * u) * self.rng.uniform(0.803, 1.171)
            x = 0.153 - 0.071 * u * u + 0.005 * np.sin(11.71 * t + s + u * 7.0) - 0.017 * t
            z = u * (0.061 - 0.006 * t) + 0.0023 * np.sin(15.0 * t + 0.76 * i)
            y = start - (depth + 0.031) * t
            radius = w0 * (0.071 + 0.941 * abs(np.sin(pi * (t + 0.153) / 1.146)) ** 0.61)
            self.line(
                grey if salt and i % 3 == 0 else self.hair, np.column_stack((x, y, z)), radius, n=4
            )
        if self.lod < 3:
            for k in (-1, 1):
                path = v(
                    [
                        [0.154, 1.522, 0.001],
                        [0.156, 1.519, 0.011],
                        [0.152, 1.517, 0.024],
                        [0.146, 1.507, 0.033],
                        [0.13, 1.488, 0.041],
                    ]
                )
                self.line(
                    self.hair,
                    path * v([1.0, 1.0, k]),
                    [0.0031, 0.0067, 0.0079, 0.0057, 0.0011],
                    n=5,
                )

    def locks(self):
        """A continuous hairline and individual, tapered locks in profile."""
        thick = self.headgear in ("bare", "braid")
        curly = not self.female and self.s % 4 == 3
        long = self.tail + (0.071 if self.female else 0.0)
        n = (47, 39, 22, 14)[self.lod]
        rows = (15, 11, 9, 6)[self.lod]
        phase = self.offset

        def scalp(t, u):
            front = np.maximum(0.0, np.cos(u))
            hairline = 2.061 - 0.934 * ramp(0.244, 0.789, front) - 0.046 * np.sin(u * 3.1)
            hairline += 0.087 * np.sin(6.0 * u + phase) * front
            temple = 1.0 - ramp(0.0, 1.0, front)
            theta = hairline * t
            bulge = (0.009 + 0.004 * np.cos(11.0 * u + 4.223 * t + phase)) if thick else 0.004
            x = 0.037 + (0.107 + bulge) * np.sin(theta) * np.cos(u)
            z = (0.081 + bulge) * np.sin(theta) * np.sin(u)
            y = 1.568 + (0.125 + bulge) * np.cos(theta) - temple * 0.023 * t**3
            return np.stack((x, y, z), -1)

        u = tau * np.arange(n) / n
        t = np.linspace(0.001, 1.0, rows)[:, None]
        crown = scalp(t, u)
        self.put(self.hair, cloth(crown, True))
        if self.lod >= 2 and not thick:
            return
        total = (39, 30, 18, 11)[self.lod] if thick else 11
        for j in range(total):
            theta = tau * (j + 0.5) / total
            c = cos(theta)
            if not thick and c > 0.517:
                continue
            u0 = theta + self.rng.uniform(-0.041, 0.039)
            depth = (long + 0.027 * sin(j)) * max(0.0, 0.59 - c) ** 0.67
            if self.headgear == "wrap":
                depth *= 0.37
            if self.headgear == "veil":
                depth *= 0.24
            q = np.linspace(0.0, 1.0, (10 if self.near else 6))
            t0 = 0.223 + 0.119 * cos(j)
            t = t0 + (1.0 - t0) * q
            yaw = u0 + 0.18 * (1.0 - t) * self.slope + 0.031 * np.sin(9.0 * q + j)
            p = scalp(t, yaw)
            drop = ramp(0.59, 0.99, t)
            p[:, 1] -= depth * drop
            p[:, 0] -= 0.032 * drop * (1.0 - ramp(0.3, 0.761, c))
            w = 0.0071 if not curly else 0.013
            if thick:
                wobble = 0.0071 * np.sin(q * (17.2 if curly else 7.61) + j)
                p[:, 0] += wobble * c
                p[:, 2] += wobble * sin(theta)
            r = (w * 1.41 if self.lod > 1 else w) * (0.21 + 0.827 * np.sin(pi * q) ** 0.413)
            if c > 0.612:
                r *= 0.719
            light = "elder" if self.old else "hair"
            self.line(light if j % 5 == 0 else self.hair, p, r, n=5 if self.near else 3)
        if self.female and self.headgear == "braid":
            self.bead(self.hair, (-0.072, 1.617, 0.0), (0.059, 0.069, 0.079), n=12)
            u = np.linspace(0.0, tau, 71)
            for i in range(3 if self.near else 1):
                j = i * 2.0 * pi / 3.0
                p = np.column_stack(
                    (
                        0.029 + 0.13 * np.cos(u),
                        1.616 + 0.026 * np.cos(u) + 0.0057 * np.sin(19.0 * u + j),
                        0.106 * np.sin(u),
                    )
                )
                p[:, 0] += 0.005 * np.cos(19.0 * u + j) * np.cos(u)
                p[:, 2] += 0.005 * np.cos(19.0 * u + j) * np.sin(u)
                self.line("brass" if i == 1 else self.hair, p, 0.0031 if i == 1 else 0.0074, n=4)
            if self.near:
                for k in (-1, 1):
                    centre = v([0.075, 1.511, 0.089 * k])
                    hoop = centre + np.column_stack(
                        (0.016 * np.cos(u), 0.022 * np.sin(u), 0.004 * np.cos(u))
                    )
                    self.line("carved", hoop, 0.0028, n=4)
                    self.bead("bead", centre - v([0.0, 0.025, 0.0]), (0.006, 0.009, 0.006), n=7)

    def turban(self):
        # The underfold closes the crown. Each turn is wound tightly against
        # the previous layer, with the overlap travelling across the temple.
        n = (53, 37, 22, 17)[self.lod]
        y0 = 1.617 + 0.006 * sin(self.s)
        u = -tau * np.arange(n) / n
        t = np.linspace(0.0, 1.0, (25, 18, 14, 9)[self.lod])[:, None]
        cx = 0.028 - 0.009 * t
        rim = 0.026 * np.cos(u) + 0.008 * np.sin(2.0 * u + self.offset)
        y = (
            y0
            - 0.022
            + 0.146 * t
            + rim * (1.0 - t)
            + 0.017 * np.sin(u + self.offset) * t * (1.0 - t)
        )
        w = 1.061 - 0.073 * (0.5 - t) ** 2 - 0.289 * ramp(0.644, 0.964, t)
        w = (
            w
            * (1.0 - ramp(0.867, 1.0, t))
            * (1.0 + 0.037 * fold(24.61 * t + 1.717 * np.sin(u + self.s)))
        )
        x = cx + 0.121 * np.cos(u) * w
        z = 0.102 * np.sin(u) * w
        p = np.stack((x, y, z), -1)
        self.put(self.cover, cloth(p, True))
        for j in range(3 if self.near else 2):
            h = np.linspace(0.0, 1.0, 8 if self.near else 5)[:, None]
            a = -tau * np.arange(n) / n
            stripe = np.sin(a + self.offset)
            curve = (0.011 * stripe + 0.004 * np.cos(2.0 * a + 0.27 * self.s)) * (1.0 - j)
            y = y0 - 0.022 + 0.029 * j + 0.043 * h + 0.027 * np.cos(a) + curve
            r = (
                0.014 * np.sin(pi * h)
                + 0.003
                - 0.012 * ramp(0.751, 1.0, h)
                - 0.019 * ramp(1.671, 1.727, y)
            )
            q = np.stack((0.028 + (0.128 + r) * np.cos(a), y, (0.109 + r) * np.sin(a)), -1)
            self.put(self.cover, cloth(q, True))
            if self.near:
                self.line("twine" if j == 1 else self.mantle, cord(q[-3]), 0.0037, n=4)
        if self.s % 2 == 0:
            t = np.linspace(0.0, 1.0, 12)
            line = np.column_stack(
                (-0.089 - 0.079 * t, 1.626 - 0.277 * t, 0.051 + 0.033 * np.sin(5.2 * t))
            )
            self.put(self.cover, wrap(ribbon(line, 0.033, 6), 1.36, 1.552, CHEST, HEAD), None)

    def veil(self):
        """One uninterrupted hood, open around the eyes, with a folded edge.

        The angle around the face grows toward the cheek. The woven panel
        lies over both sides of the chest and settles on the upper back.
        """
        n = (54, 36, 24, 16)[self.lod]
        top = 1.732 + 0.009 * cos(self.s)
        base = 1.139 + 0.058 * sin(0.643 * self.s)
        y0 = np.linspace(top, base, (39, 29, 18, 13)[self.lod])[:, None]
        d = top - y0
        shoulder = ramp(0.191, 0.417, d)
        skirt = ramp(0.32, 0.54, d)
        turn = (
            0.938 * ramp(0.032, 0.123, d)
            + 0.047 * np.sin(16.0 * d + self.offset)
            - 0.312 * shoulder
        )
        turn *= ramp(0.027, 0.047, d)
        angle = np.linspace(0.0, 1.0, n)[None, :]
        u = turn + (tau - 2.0 * turn) * angle
        head = [0.0, 0.017, 0.041, 0.067, 0.117, 0.18, 0.251, 0.302, 0.385, 0.487, 0.671]
        x0 = np.interp(
            d, head, [0.0, 0.078, 0.115, 0.134, 0.137, 0.129, 0.137, 0.172, 0.191, 0.221, 0.209]
        )
        z0 = np.interp(
            d, head, [0.0, 0.052, 0.084, 0.104, 0.116, 0.112, 0.119, 0.16, 0.213, 0.237, 0.226]
        )
        cx = np.interp(
            d, head, [0.023, 0.024, 0.021, 0.027, 0.039, 0.037, 0.036, 0.027, 0.019, 0.019, 0.019]
        )
        gathers = fold(12.0 * u + 1.26 * np.sin(3.0 * u + self.offset + 4.17 * d) + 0.56 * d)
        ripple = (0.0031 + 0.0127 * shoulder) * gathers * ramp(0.0, 0.034, d)
        x = cx + (x0 + ripple) * np.cos(u)
        z = (z0 + ripple) * np.sin(u)
        y = (
            y0
            + 0.016 * shoulder * np.sin(3.0 * u + self.offset)
            + 0.056 * skirt * np.cos(4.0 * u + 0.373 * self.s)
        )
        y -= 0.038 * skirt * np.cos(u)
        x += 0.071 * shoulder * np.maximum(0.0, np.cos(u))
        q = np.stack((x, y, z), -1)
        shape = cloth(q, False, shade(gathers))
        self.put(self.cover, wrap(shape, 1.324, 1.563, CHEST, HEAD), None)
        if self.lod == 3:
            return
        for sign in (-1, 1):
            ix = 0 if sign == 1 else -1
            hem = q[:, ix]
            self.put("tablet", wrap(ribbon(hem, 0.0097, 6), 1.324, 1.563, CHEST, HEAD), None)
            if self.near:
                second = q[:, ix + sign]
                self.put("twine", wrap(ribbon(second, 0.0034, 5), 1.324, 1.563, CHEST, HEAD), None)
                if self.seed % 3:
                    for p in hem[7:15:2]:
                        self.bead("carved", p, (0.004, 0.0067, 0.004), n=6)
        if self.near:
            self.put("twine", ribbon(q[-1], 0.0053, 5), CHEST)
        if not self.female or self.s % 3 == 1:
            t = np.linspace(0.0, tau, n + 1)
            p = np.column_stack(
                (
                    0.031 + 0.138 * np.cos(t),
                    1.628 + 0.013 * np.cos(t) + 0.01 * np.sin(t + self.s),
                    0.118 * np.sin(t),
                )
            )
            self.line(self.mantle, p, 0.0087, n=5)
            if self.near:
                self.line("twine", p + v([0.0, 0.012, 0.0]), 0.0041, n=4)

    def offering(self):
        from history_gate import HANDLE

        # A bowl of dates and figs with a weighted foot and real side loops.
        n = (41, 26, 18, 12)[self.lod]
        bowl = lathe(
            [
                (0.0, -0.076),
                (0.056, -0.076),
                (0.058, -0.064),
                (0.041, -0.059),
                (0.081, -0.051),
                (0.103, -0.041),
                (0.123, -0.021),
                (0.127, 0.003),
                (0.131, 0.011),
                (0.131, 0.019),
                (0.123, 0.023),
                (0.118, 0.018),
                (0.112, -0.004),
                (0.082, -0.024),
                (0.0, -0.029),
            ],
            n,
        )
        self.put("carved", bowl, WEAPON)
        for k in (-1, 1):
            loop = v(
                [
                    [0.0, -0.032, 0.108],
                    [0.0, -0.074, HANDLE - 0.037],
                    [0.0, -0.063, HANDLE],
                    [0.0, -0.049, HANDLE],
                    [0.0, 0.049, HANDLE],
                    [0.0, 0.063, HANDLE],
                    [0.0, 0.057, HANDLE - 0.041],
                    [0.0, 0.012, 0.123],
                ]
            )
            self.line(
                "brass",
                loop * v([1.0, 1.0, k]),
                [0.007, 0.008, 0.01, 0.013, 0.013, 0.01, 0.008, 0.007],
                WEAPON,
            )
        for i in range(27 if self.near else 15):
            theta = i * 2.399
            r = 0.101 * (i / (27 if self.near else 15)) ** 0.5
            z = r * sin(theta)
            x = r * cos(theta)
            y = 0.052 - 0.038 * (r / 0.101) ** 2
            size = self.rng.uniform(0.016, 0.022)
            dye = ("fig", "grape", "petals", "grape", "fig")[i % 5]
            self.bead(
                dye,
                (x, y, z),
                (size, size * 1.316, size),
                WEAPON,
                Y(theta) @ Z(theta * 0.74),
                n=8 if self.near else 5,
            )

    def outfit(self):
        from history_gate import bough_mesh

        a = self.actor
        if a.role == "bough":
            grip = (a.attitude == 1, a.attitude == -1)
        elif a.role == "cast":
            grip = "release"
        else:
            grip = a.role == "offer"
        body = bare(a, self.lod, covered=True, grip=grip)
        arms = body.data[:, 1] < 1.11
        self.put("skin", select(body, arms[body.indices].all(axis=1)), None)
        self.head()
        self.locks()
        if self.headgear == "wrap":
            self.turban()
        elif self.headgear == "veil":
            self.veil()
        self.tunic()
        self.mantle_panel()
        self.sleeves()
        self.sandals()
        if a.role in ("cast", "bough"):
            for dye, mesh in zip(("cord", "leaves", "leaf_tip"), bough_mesh(a.seed, self.lod < 2)):
                self.put(dye, mesh, WEAPON)
        if a.role == "offer":
            self.offering()
        result = []
        for (mesh, material), dye in zip(self.materialize(1), self.parts):
            # Second parameter is a local cloth treatment, independent of
            # the eight existing pigment families and their reflectance.
            material[9] = {
                "tablet": 1,
                "twine": 2,
                "carved": 3,
                "petals": 4,
                "fig": 4,
                "grape": 4,
            }.get(dye, 0)
            result.append((mesh, material))
        return result

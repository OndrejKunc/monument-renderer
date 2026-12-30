"""Cut linen, close-fitting shoes and a working apron.

These clothes share the silhouettes of the visitor's garments. Each
layer follows the moving bones instead of a single torso pivot.
"""

from math import cos, sin, tau

import numpy as np
from monument.geometry import Shape, cube, gridcols, ribbon
from monument.space import S, T, Y, unit, v

from history_cast import Wardrobe, blend, hem, shell, wrap
from history_motion import (
    ARM,
    CHEST,
    COLLAR,
    FOOT,
    FOREARM,
    HEAD,
    NECK,
    OTHER,
    PELVIS,
    SCARF,
    SHIN,
    SPINE,
    THIGH,
    F,
)
from history_silk import shoe, sweep, trim
from walker_form import ramp, side


class Clothes(Wardrobe):
    def legs(self, trousers="cloak", boot="hide", puttee=False):
        lod = self.lod
        fine = lod < 2
        n = (24, 16, 10, 7)[lod]
        for k, j in ((1, 0), (-1, OTHER)):
            hip, knee, ankle = (side(q, k) for q in (F.hip, F.knee, F.ankle))
            cloth = [
                (-0.091, 0.054),
                (0.103, 0.064),
                (0.541, 0.106),
                (0.74, 0.087),
                (0.809, 0.098),
                (0.863, 0.092),
                (0.937, 0.086),
                (1.003, 0.075),
                (1.101, 0.073),
            ]
            if not fine:
                cloth = cloth[::2]
            breech = sweep(hip, knee, cloth, n, 0.0059, self.seed + k)
            self.put(
                trousers, breech, blend(THIGH + j, SHIN + j, ramp(0.537, 0.398, breech.data[:, 1]))
            )
            hose = [
                (-0.1, 0.063),
                (0.15, 0.077),
                (0.23, 0.079),
                (0.361, 0.076),
                (0.651, 0.058),
                (0.722, 0.055),
                (0.861, 0.054),
                (0.91, 0.061),
                (1.035, 0.053),
            ]
            if not fine:
                hose = hose[::2]
            self.put("felt" if puttee else trousers, sweep(knee, ankle, hose, n, 0.0031), SHIN + j)
            cuff = 0.21 if puttee else 0.713
            radius = 0.081 if puttee else 0.067
            straps = [
                (cuff - 0.047, radius - 0.009),
                (cuff, radius),
                (cuff + 0.057, radius + 0.003),
                (cuff + 0.091, radius - 0.002),
                (0.918, 0.061),
                (1.057, 0.05),
            ]
            self.put(boot, sweep(knee, ankle, straps, n, 0.0027), SHIN + j)
            sole, upper = shoe(k, lod, j)
            self.put("pitch", sole, None)
            self.put(boot, upper, None)
            if fine:
                edge = sweep(
                    knee, ankle, [(cuff, radius + 0.003), (cuff + 0.035, radius + 0.005)], n, 0.0027
                )
                self.put("band", edge, SHIN + j)
                if puttee:
                    for h, r in ((0.42, 0.079), (0.694, 0.071), (0.829, 0.068)):
                        tie = sweep(
                            knee,
                            ankle,
                            [
                                (h - 0.061, r + 0.003),
                                (h - 0.041, r + 0.004),
                                (h + 0.041, r - 0.004),
                                (h + 0.051, r - 0.006),
                            ],
                            n,
                            0.0011,
                        )
                        self.put("band", tie, SHIN + j)
                        angle = -0.819 * k
                        at = knee + (ankle - knee) * h
                        at += r * v([cos(angle), 0.0, -sin(angle)])
                        self.bead("bronze", at, (0.007, 0.008, 0.006), SHIN + j, n=7)
                else:
                    # Three eyelets and a crossed lace over the instep.
                    for row in range(3):
                        x = 0.006 + 0.019 * row
                        y = 0.125 - 0.013 * row
                        wire = (
                            ankle * v([1.0, 0.0, 1.0])
                            + v(
                                [
                                    [x, y, -0.022],
                                    [x + 0.009, y + 0.009, 0.0],
                                    [x + 0.019, y - 0.012, 0.028],
                                ]
                            )
                            @ Y(-k * F.foot_angle)[:3, :3].T
                        )
                        self.line("lacing", wire, 0.0027, FOOT + j, 4)

    def coat(self, color="linen", collar="cream", length=0.785, width=1.0):
        n = self.n
        seed = self.seed
        torso = shell(
            [
                (length, 0.196, 0.163, 0.227 * width),
                (length + 0.031, 0.194, 0.164, 0.223 * width),
                (0.893, 0.174, 0.144, 0.205 * width),
                (0.946, 0.154, 0.139, 0.191 * width),
                (0.99, 0.157, 0.137, 0.199 * width),
                (1.091, 0.155, 0.132, 0.197 * width),
                (1.221, 0.17, 0.142, 0.209 * width),
                (1.298, 0.162, 0.13, 0.217 * width),
                (1.354, 0.136, 0.111, 0.202 * width),
                (1.395, 0.102, 0.079, 0.128 * width),
                (1.41, 0.084, 0.061, 0.092 * width),
            ],
            n,
            0.0067,
            seed,
            0.031,
        )
        self.put(color, hem(torso), None)
        # Refit the top half around the chest, without a hinge at the belt.
        from history_cast import attach

        m = torso.data
        w = blend(SPINE, CHEST, ramp(1.013, 1.219, m[:, 1]))
        select = m[:, 1] > 1.0
        self.parts[color][-1].data[select, 6:8] = attach(torso, w).data[select, 6:8]
        if self.lod < 2:
            self.put(collar, hem(trim(torso, n, 0, 0.0054)), None)
        neck = shell(
            [
                (1.341, 0.143, 0.122, 0.151),
                (1.369, 0.134, 0.118, 0.142),
                (1.397, 0.107, 0.079, 0.118),
                (1.431, 0.094, 0.069, 0.098),
            ],
            n,
            0.0067,
            seed,
            0.011,
        )
        self.put(collar, wrap(neck, 1.361, 1.451, CHEST, NECK), None)
        if self.lod == 0:
            self.put(color, wrap(trim(neck, n, 3, 0.0043), 1.361, 1.451, CHEST, NECK), None)

    def shoulders(self, color="linen", trimcolor="cream", rolled=False):
        n = (26, 16, 10, 7)[self.lod]
        fine = self.lod < 2
        for k, j in ((1, 0), (-1, OTHER)):
            base, elbow, wrist = (side(q, k) for q in (F.shoulder, F.elbow, F.wrist))
            upper = [
                (-0.263, 0.043),
                (-0.231, 0.07),
                (-0.134, 0.089),
                (0.029, 0.095),
                (0.176, 0.099),
                (0.344, 0.093),
                (0.431, 0.083),
                (0.507, 0.093),
                (0.537, 0.087),
                (0.704, 0.081),
                (0.76, 0.086),
                (0.782, 0.079),
                (0.913, 0.076),
                (0.937, 0.079),
                (1.011, 0.067),
                (1.111, 0.055),
                (1.178, 0.037),
            ]
            if not fine:
                upper = upper[::3] + upper[-1:]
            low = [(-0.221, 0.049), (-0.133, 0.063), (0.026, 0.069), (0.113, 0.071)]
            if rolled:
                low += [(0.177, 0.065), (0.211, 0.064), (0.323, 0.057), (0.349, 0.037)]
            else:
                low += [
                    (0.264, 0.07),
                    (0.317, 0.063),
                    (0.393, 0.068),
                    (0.579, 0.061),
                    (0.651, 0.061),
                    (0.736, 0.054),
                    (0.829, 0.058),
                    (0.889, 0.045),
                    (0.954, 0.037),
                    (0.977, 0.019),
                ]
            if not fine:
                low = low[::3] + low[-1:]
            shoulder = sweep(base, elbow, upper, n, 0.0055, self.seed * 0.431)
            cuff = sweep(elbow, wrist, low, n, 0.0049, self.seed * 0.917)
            for layer in (shoulder, cuff):
                p = layer.data[:, :3]
                d = (p - elbow) @ unit(wrist - base)
                w = blend(ARM + j, FOREARM + j, ramp(-0.077, 0.063, d))
                high = ramp(0.043, -0.063, (p - base) @ unit(elbow - base))
                w[:, ARM + j] -= high * 0.551
                w[:, COLLAR + j] += high * 0.551
                self.put(color, layer, w)
            a = 0.319 if rolled else 0.912
            r = 0.073 if rolled else 0.053
            band = [
                (a - 0.146, r - 0.009),
                (a - 0.119, r + 0.004),
                (a - 0.068, r + 0.003),
                (a - 0.021, r - 0.001),
                (a + 0.011, r + 0.001),
                (a + 0.047, r - 0.004),
                (a + 0.057, r - 0.03),
            ]
            if not fine:
                band = band[::2]
            ring = sweep(elbow, wrist, band, n, 0.0029, k)
            self.put(trimcolor, ring, FOREARM + j)
            if fine:
                for i in (1, 4):
                    self.put(color, trim(ring, n, i, 0.0034), FOREARM + j)

    def belt(self, material="band", metal="bronze", width=0.053):
        n = self.n
        a = 0.953 - width * 0.5
        b = 0.953 + width * 0.5
        strap = shell(
            [
                (a, 0.189, 0.146, 0.223),
                (a + 0.009, 0.191, 0.153, 0.226),
                (b - 0.011, 0.181, 0.15, 0.217),
                (b, 0.175, 0.149, 0.213),
            ],
            n,
            0.0017,
            self.seed,
        )
        self.put(material, strap, PELVIS)
        self.put(
            metal,
            cube(0.081, 1).place(T(0.194, 0.953, 0.0) @ S(0.018, 0.83 * width, 0.061)),
            PELVIS,
        )
        if self.lod < 2:
            self.put(
                "pitch",
                cube(0.02, 1).place(T(0.204, 0.953, 0.0) @ S(0.006, 0.536 * width, 0.042)),
                PELVIS,
            )
            self.put(
                metal, cube(0.046, 1).place(T(0.207, 0.953, 0.009) @ S(0.009, 0.011, 0.036)), PELVIS
            )
            for k in (-1, 1):
                for i in range(3):
                    self.bead(
                        "brass",
                        (0.191 - 0.007 * i, 0.951, (0.046 + 0.019 * i) * k),
                        (0.004, 0.004, 0.004),
                        PELVIS,
                        n=6,
                    )

    def apron(self, leather):
        u = np.linspace(0.0, 1.0, 19 if self.lod == 0 else 8)[:, None]
        t = np.linspace(-1.0, 1.0, 29 if self.lod == 0 else 11)[None, :]
        x = 0.214 - 0.037 * u - 0.059 * t * t + 0.0043 * np.sin(16.0 * t + 6.11 * u)
        y = (
            0.572
            + 0.741 * u
            + 0.034 * t * t * (1.0 - u)
            - 0.019 * u * t * t
            + 0.006 * np.sin(t * 7.0 - u * 3.0)
        )
        z = (0.229 - 0.091 * u) * t + 0.012 * np.sin(5.1 * u + 1.23 * t)
        p = np.stack([x, y, z], -1)
        skirt = Shape(p, gridcols(t.size, u.size))

        def fit(mesh):
            from history_cast import attach

            cloth = hem(mesh)
            w = blend(SPINE, CHEST, ramp(0.931, 1.116, mesh.data[:, 1]))
            high = mesh.data[:, 1] > 0.99
            cloth.data[high, 6:8] = attach(mesh, w).data[high, 6:8]
            return cloth

        self.put(leather, fit(skirt), None)
        if self.lod < 2:
            for path in (p[0], p[-1], p[:, 0], p[:, -1]):
                self.put("lacing", fit(ribbon(path, 0.0041, 5)), None)
        for k in (-1, 1):
            bound = p[-1, 0 if k == -1 else -1]
            strap = v(
                [
                    bound,
                    [0.113, 1.341, 0.128 * k],
                    [0.032, 1.394, 0.131 * k],
                    [-0.061, 1.379, 0.129 * k],
                    [-0.117, 1.311, 0.121 * k],
                    [-0.142, 1.224, 0.073 * k],
                    [-0.148, 1.133, 0.0],
                    [-0.136, 0.962, -0.099 * k],
                ]
            )
            self.put("band", wrap(ribbon(strap, 0.011, 7), 0.962, 1.206, SPINE, CHEST), None)
            self.bead("bronze", bound, (0.011, 0.01, 0.012), CHEST)
        if self.lod == 0:
            # Fine chalky stitch line on the lower facing.
            for i in range(0, t.size - 1, 2):
                path = p[1, i : i + 2] + v([0.002, 0.0, 0.0])
                self.put("cord", fit(ribbon(path, 0.0017, 4)), None)

    def bonnet(self, shade, trimcolor, cap=False):
        n = self.n
        seed = self.seed
        self.bead("hair", (0.009, 1.57, 0.0), (0.106, 0.133, 0.093), n=n)
        if self.lod < 2:
            # Uneven waves from the edge of the cap and clustered locks.
            for i in range(17):
                theta = 1.14 + i / 16 * (tau - 2.28)
                x = 0.031 + 0.093 * cos(theta)
                z = 0.093 * sin(theta)
                drop = 0.027 * self.rng.random()
                p = v(
                    [
                        [x, 1.625, z],
                        [x + 0.013 * cos(theta + 0.31), 1.574, z * 1.14],
                        [x - 0.016, 1.517, z * 1.146],
                        [x - 0.024, 1.466 - drop, z * 0.954],
                    ]
                )
                if i < 2 or i > 14:
                    p[2:, 1] += 0.061
                self.line("hair", p, [0.011, 0.024, 0.021, 0.003], HEAD, n=6)
        profile = (
            [
                (1.587, 0.148, 0.086, 0.102),
                (1.636, 0.174, 0.111, 0.127),
                (1.656, 0.17, 0.142, 0.126),
                (1.692, 0.137, 0.159, 0.119),
                (1.723, 0.107, 0.144, 0.091),
                (1.737, 0.024, 0.089, 0.031),
                (1.743, -0.04, 0.04, 0.001),
            ]
            if cap
            else [
                (1.582, 0.146, 0.077, 0.101),
                (1.62, 0.159, 0.09, 0.121),
                (1.66, 0.137, 0.103, 0.119),
                (1.694, 0.091, 0.102, 0.084),
                (1.718, 0.053, 0.069, 0.051),
                (1.723, 0.0, 0.0, 0.0),
            ]
        )
        h = shell(profile, n, 0.0067, seed, 0.012)
        h.data[:, 1] += 0.094 * h.data[:, 0] - 0.133 * h.data[:, 2]
        self.put(shade, h)
        self.put(trimcolor, trim(h, n, 0, 0.0093))
        if self.lod < 2:
            self.put(trimcolor, trim(h, n, 1, 0.0051))
            if not cap:
                a = v(
                    [
                        [-0.064, 1.614, -0.059],
                        [-0.108, 1.571, -0.064],
                        [-0.126, 1.487, -0.041],
                        [-0.137, 1.405, -0.013],
                        [-0.146, 1.381, 0.05],
                    ]
                )
                self.line(shade, a, [0.013, 0.026, 0.027, 0.014, 0.003], SCARF, n=6)

"""An honour guard and marching companies for the palace approach.

Their armour is fitted over the same moving shoulders, knees, hands and feet
as the quarry crew. Closer men have overlapping lames, bindings, embossed
shields and plumes made of individual locks. The rear columns share strides,
without changing their contact with the paving.
"""

from functools import lru_cache
from math import atan, cos, pi, sin, tau

import numpy as np
from monument.geometry import (
    Shape,
    ball,
    cube,
    drum,
    gridcols,
    join,
    lathe,
    ribbon,
    rim,
)
from monument.space import S, T, Y, Z, unit, v

from history_cast import Wardrobe, attach, bare, blend, hem, shell, wrap
from history_craft import standard
from history_motion import (
    CHEST,
    HEAD,
    NECK,
    OTHER,
    PELVIS,
    PENNANT,
    SPINE,
    TASSEL,
    WEAPON,
    Company,
    F,
    Performer,
    advance,
    tip_height,
)
from walker_form import ARM, FOOT, FOREARM, SHIN, THIGH, TOE, ramp, side


def sweep(a, b, profile, n, ripple=0.0, angle=0.0):
    """Elliptical cross-sections, including rolled selvedges at the cuffs."""
    along = unit(b - a)
    lateral = unit(np.cross(along, v([1.0, 0.0, 0.0])))
    front = np.cross(lateral, along)
    q = v(profile)
    h = q[:, 0, None]
    x = q[:, 1, None]
    z = x if q.shape[1] < 3 else q[:, 2, None]
    u = tau * np.arange(n) / n
    bulge = ripple * (np.sin(5.0 * u + 4.71 * h + angle) + 0.59 * np.sin(9.0 * u - 6.37 * h))
    centre = a + h * (b - a)
    p = (
        centre[:, None]
        + ((x + bulge) * np.cos(u))[:, :, None] * front
        + ((z + bulge) * np.sin(u))[:, :, None] * lateral
    )
    return Shape(
        p, gridcols(n, len(q), True), ambient=0.896 + 0.071 * np.sin(5.0 * u + 4.71 * h + angle)
    )


def pad(a, b, rows, n, offset):
    """The plate turns around the deltoid. Each row overlaps the next."""
    start, stop, r, w = rows
    half = pi * 0.754
    angle = np.linspace(-half, half, n)
    depth = v([start, start + 0.027, stop - 0.014, stop, stop + 0.011])[:, None]
    radius = v([r - 0.009, r - 0.004, r + 0.009, r + 0.011, r + 0.004])[:, None]
    axis = unit(b - a)
    out = unit(np.cross(axis, v([1.0, 0.0, 0.0]))) * offset
    fore = np.cross(out, axis) * offset
    u = depth - 0.103 * np.cos(angle) ** 2
    p = a + (b - a) * u[:, :, None]
    p += (radius * np.cos(angle))[:, :, None] * out + (radius * w * np.sin(angle))[
        :, :, None
    ] * fore
    return Shape(p, gridcols(n, len(depth)), ambient=np.repeat(v([0.57, 0.82, 1.0, 0.9, 0.65]), n))


def shoe(k, lod, j):
    # The long sole and toe cap are cut together. The ankle has its own pitch
    # while the last third rolls about the ball of the foot on push-off.
    a = side(F.ankle, k)
    ratio = F.foot_angle * k
    n = (27, 18, 11, 10)[lod]
    u = np.arange(n) * tau / n
    x = np.sign(np.cos(u)) * np.abs(np.cos(u)) ** 0.772
    z = np.sign(np.sin(u)) * np.abs(np.sin(u)) ** 0.767
    y = v([-0.013, -0.009, 0.008, 0.016, 0.037, 0.054, 0.083, 0.117, 0.146])[:, None]
    depth = v([0.128, 0.134, 0.135, 0.131, 0.126, 0.112, 0.082, 0.062, 0.054])[:, None]
    fore = v([0.077, 0.077, 0.077, 0.077, 0.077, 0.066, 0.029, 0.007, 0.002])[:, None]
    width = v([0.051, 0.056, 0.055, 0.053, 0.052, 0.054, 0.051, 0.056, 0.054])[:, None]
    toe = np.clip(x - 0.59, 0.0, 1.0)[None, :]
    p = np.stack(
        np.broadcast_arrays(
            fore + x * depth,
            y + toe**2 * 0.113,
            z * width * (1.0 + 0.103 * x + 0.063 * np.cos(3.0 * u)),
        ),
        -1,
    )
    p = p @ Y(-ratio)[:3, :3].T + v([a[0], 0.0, a[2]])

    def cut(rows):
        strip = p[rows]
        pts = strip.reshape(-1, 3)
        f = gridcols(n, len(strip), True)
        if rows.start == 0:
            # Close the leather sole across the width of the moving boot.
            # Pairs from opposite sides follow the same ball/toe blend.
            idx = np.arange((n + 1) // 2, dtype=np.int32)
            a0, a1 = idx, idx + 1
            a2, a3 = (-a1) % n, (-a0) % n
            sole = np.vstack((np.c_[a0, a1, a2][a1 != a2], np.c_[a0, a2, a3][a0 != a3]))
            f = np.vstack((f, sole))
        mesh = Shape(pts, f)
        along = (pts - a) @ unit(side(F.toe - F.ankle, k) * v([1.0, 0.0, 1.0]))
        return attach(mesh, blend(FOOT + j, TOE + j, ramp(0.084, 0.153, along)))

    return cut(slice(0, 4)), cut(slice(3, None))


def armour_row(y, height, fore, back, width, count, close):
    """Individual punched metal lames set outside a darker leather foundation."""
    rings = 3 if close else 2
    n = 4 if close else 3
    az = (
        (np.arange(count)[:, None, None] + np.linspace(0.027, 0.973, n)[None, None, :])
        * tau
        / count
    )
    t = np.linspace(0.0, 1.0, rings)[None, :, None]
    fold = 0.011 * np.sin(np.linspace(0.0, pi, n))[None, None, :] if close else 0.0
    radius = (fore + back) * 0.5
    bulge = 0.009 * (1.0 - t) + fold
    x = (fore - back) * 0.5 + (radius + bulge) * np.cos(az)
    z = (width + bulge) * np.sin(az)
    h = y + height * t - 0.006 * np.sin(np.linspace(0.0, pi, n))[None, None, :] * (1.0 - t)
    p = np.stack(np.broadcast_arrays(x, h, z), -1)
    idx = gridcols(n, rings)[None] + (np.arange(count) * n * rings)[:, None, None]
    light = np.broadcast_to(
        0.729 + 0.164 * np.sin(pi * t) + 0.06 * np.cos(11.0 * az), (count, rings, n)
    )
    return Shape(p, idx, ambient=light)


def trim(shape, n, row, d):
    ring = shape.data.reshape(-1, n, 9)[row, :, :3]
    return ribbon(np.vstack((ring, ring[0])), d, 5)


class Guard(Wardrobe):
    def __init__(self, actor, lod):
        super().__init__(actor, lod)
        self.close = lod <= 1
        self.officer = actor.role == "guard" and actor.attitude in (1, 2)
        self.metal = "brass" if self.officer else "bronze"
        self.jacket = ("scarlet", "madder", "wine", "madder", "scarlet")[self.seed % 5]
        self.iron = "gunmetal" if self.seed % 4 else "iron"

    def legs(self):
        lod = self.lod
        n = (21, 13, 9, 6)[lod]
        for k, j in ((1, 0), (-1, OTHER)):
            hip, knee, ankle = (side(q, k) for q in (F.hip, F.knee, F.ankle))
            cloth = [
                (0.21, 0.089),
                (0.567, 0.108),
                (0.796, 0.094),
                (0.843, 0.098),
                (0.911, 0.079),
                (0.937, 0.086),
                (1.013, 0.071),
                (1.071, 0.068),
            ]
            if not self.close:
                cloth = [cloth[i] for i in (0, 2, 6, 7)]
            trouser = sweep(hip, knee, cloth, n, 0.0051, self.seed)
            w = blend(THIGH + j, SHIN + j, ramp(0.536, 0.397, trouser.data[:, 1]))
            self.put("felt", trouser, w)
            sock = [
                (-0.131, 0.064, 0.067),
                (0.012, 0.068, 0.071),
                (0.174, 0.071, 0.074),
                (0.34, 0.077, 0.072),
                (0.627, 0.059, 0.058),
                (0.818, 0.053, 0.058),
                (0.932, 0.064, 0.061),
                (1.027, 0.049, 0.048),
            ]
            if not self.close:
                sock = sock[::2] + sock[-1:]
            self.put("hide", sweep(knee, ankle, sock, n, 0.0029), SHIN + j)
            sole, boot = shoe(k, lod, j)
            self.put("pitch", sole, None)
            self.put("hide", boot, None)
            if self.close:
                for t, r in ((0.09, 0.076), (0.739, 0.062), (0.819, 0.066)):
                    stripe = sweep(
                        knee,
                        ankle,
                        [
                            (t - 0.041, r - 0.004),
                            (t - 0.033, r),
                            (t + 0.038, r),
                            (t + 0.041, r - 0.004),
                        ],
                        n,
                    )
                    self.put("band", stripe, SHIN + j)
                # A shallow front piece, with two narrow embossed ridges.
                u = np.linspace(-1.07, 1.07, n)
                t = v([0.121, 0.173, 0.319, 0.536, 0.711])[:, None]
                r = v([0.077, 0.08, 0.08, 0.074, 0.064])[:, None]
                p = knee[None] + (ankle - knee) * t
                shield = p[:, None] + np.stack(
                    [r * np.cos(u), -0.011 * r * np.cos(u), r * np.sin(u)], -1
                )
                self.put(self.iron, Shape(shield, gridcols(n, len(t))), SHIN + j)
                for i in (1, n - 2):
                    self.line(self.metal, shield[:, i], 0.0034, SHIN + j, 4)

    def coat(self):
        lod = self.lod
        n = self.n
        seed = self.seed
        start = 0.471 + 0.047 * cos(seed)
        linen = shell(
            [
                (start, 0.197, 0.167, 0.251),
                (start + 0.058, 0.191, 0.161, 0.247),
                (0.744, 0.181, 0.154, 0.229),
                (0.896, 0.163, 0.149, 0.21),
                (0.974, 0.159, 0.137, 0.198),
            ],
            n,
            0.012,
            seed,
            0.024,
        )
        self.put(self.jacket, hem(linen), None)
        if self.close:
            self.put("lacing", hem(trim(linen, n, 0, 0.006)), None)
        armour = shell(
            [
                (start + 0.091, 0.217, 0.177, 0.263),
                (0.716, 0.209, 0.179, 0.256),
                (0.891, 0.184, 0.153, 0.226),
                (0.967, 0.173, 0.144, 0.208),
            ],
            n,
            0.0041,
            seed,
            0.014,
        )
        self.put("lacquer", hem(armour), None)
        if self.close:
            for i, (y, fore, width) in enumerate(
                (
                    (0.634, 0.213, 0.265),
                    (0.719, 0.206, 0.255),
                    (0.806, 0.197, 0.247),
                    (0.89, 0.186, 0.235),
                )
            ):
                row = armour_row(y, 0.078, fore + 0.011, 0.193, width + 0.008, 21, lod == 0)
                self.put(self.iron if i % 2 == 0 else "tempered", hem(row), None)
            self.put(self.metal, hem(trim(armour, n, 0, 0.0057)), None)
        torso = shell(
            [
                (0.931, 0.167, 0.139, 0.191),
                (1.016, 0.161, 0.141, 0.201),
                (1.157, 0.183, 0.148, 0.221),
                (1.282, 0.171, 0.151, 0.221),
                (1.359, 0.128, 0.116, 0.193),
                (1.408, 0.087, 0.082, 0.097),
            ],
            n,
            0.0046,
            seed,
            0.007,
        )
        self.put("hide", wrap(torso, 0.971, 1.21, SPINE, CHEST), None)
        breast = shell(
            [
                (0.979, 0.177, 0.152, 0.213),
                (1.067, 0.181, 0.156, 0.223),
                (1.182, 0.19, 0.156, 0.226),
                (1.302, 0.18, 0.159, 0.226),
                (1.348, 0.147, 0.129, 0.207),
            ],
            n,
            0.0021,
            seed,
            0.003,
        )
        self.put(self.iron, wrap(breast, 0.971, 1.21, SPINE, CHEST), None)
        if self.close:
            for i, (y, fore, width) in enumerate(
                (
                    (1.021, 0.192, 0.226),
                    (1.092, 0.193, 0.231),
                    (1.161, 0.199, 0.236),
                    (1.231, 0.196, 0.234),
                    (1.302, 0.187, 0.227),
                )
            ):
                row = armour_row(y, 0.067, fore, 0.166, width, 19, lod == 0)
                self.put(
                    self.iron if i % 3 else "tempered", wrap(row, 0.98, 1.21, SPINE, CHEST), None
                )
                if lod == 0:
                    rivets = []
                    for u in tau * (np.arange(19) + 0.5) / 19:
                        x = 0.5 * (fore - 0.166) + (0.5 * (fore + 0.166) + 0.017) * cos(u)
                        z = (width + 0.017) * sin(u)
                        rivets.append(ball(5, 3).place(T(x, y + 0.031, z) @ S(0.0057)))
                    self.put(self.metal, wrap(join(*rivets), 0.98, 1.21, SPINE, CHEST), None)
        belt = shell(
            [
                (0.941, 0.201, 0.167, 0.24),
                (0.966, 0.201, 0.161, 0.237),
                (1.016, 0.197, 0.161, 0.231),
                (1.031, 0.19, 0.158, 0.219),
            ],
            n,
            0.0014,
            seed,
            0.004,
        )
        self.put("band", wrap(belt, 0.941, 1.072, PELVIS, SPINE), None)
        self.put(
            self.metal, cube(0.057, 1).place(T(0.212, 0.983, 0.0) @ S(0.029, 0.071, 0.096)), SPINE
        )
        if lod == 0:
            self.put(
                "oxblood",
                cube(0.063, 1).place(T(0.226, 0.983, 0.0) @ S(0.012, 0.056, 0.084)),
                SPINE,
            )
            self.put(
                self.metal,
                rim(0.119, 21, 5).place(T(0.236, 0.983, 0.0) @ Z(pi / 2) @ S(0.022)),
                SPINE,
            )
            self.bead("brass", (0.234, 0.983, 0.0), (0.009, 0.011, 0.011), SPINE)
            for k in (-1, 1):
                for sign in (-1, 1):
                    self.bead(
                        self.metal,
                        (0.23, 0.983 + 0.018 * sign, 0.032 * k),
                        (0.006, 0.004, 0.004),
                        SPINE,
                        n=7,
                    )
            if self.officer:
                # The loose ends of the narrow sash sit on the moving
                # tassets, sharing their weights rather than the chest's.
                for k in (-1, 1):
                    t = np.linspace(0.0, 1.0, 19)[:, None]
                    u = np.linspace(-1.0, 1.0, 7)[None, :]
                    x = 0.223 + 0.028 * np.sin(0.25 + 1.231 * t) + 0.004 * np.cos(t * 7.0 + u)
                    y = 0.975 - t * (0.193 + 0.013 * k) + 0.005 * u * t
                    z = k * (0.029 + 0.021 * t + 0.018 * np.sin(3.21 * t) + 0.019 * u)
                    p = np.stack([x, y, z], axis=2)
                    self.put("madder", hem(Shape(p, gridcols(7, len(t)))), None)
                    for i in (0, -1):
                        self.put("lacing", hem(ribbon(p[:, i], 0.0021, 4)), None)
        if lod == 2:
            # Narrow closures are enough to break up the larger plates
            # beyond the first two ranks.
            for k in (-1, 1):
                edge = v(
                    [
                        [0.17, 1.008, 0.079 * k],
                        [0.186, 1.169, 0.091 * k],
                        [0.169, 1.294, 0.096 * k],
                        [0.11, 1.368, 0.122 * k],
                    ]
                )
                self.put("lacing", wrap(ribbon(edge, 0.012, 4), 0.978, 1.203, SPINE, CHEST), None)
            for i in (1, 3):
                self.put(
                    "tempered", wrap(trim(breast, n, i, 0.008), 0.971, 1.21, SPINE, CHEST), None
                )
        if self.close:
            for row in (0, 2):
                self.put(
                    self.metal, wrap(trim(belt, n, row, 0.005), 0.941, 1.072, PELVIS, SPINE), None
                )
            for k in (-1, 1):
                mid = v(
                    [
                        [0.188, 1.008, 0.087 * k],
                        [0.201, 1.047, 0.088 * k],
                        [0.209, 1.172, 0.092 * k],
                        [0.202, 1.284, 0.097 * k],
                        [0.192, 1.330, 0.104 * k],
                        [0.187, 1.372, 0.111 * k],
                        [0.113, 1.396, 0.124 * k],
                        [0.019, 1.413, 0.137 * k],
                        [-0.103, 1.372, 0.143 * k],
                        [-0.147, 1.261, 0.107 * k],
                        [-0.159, 1.147, 0.093 * k],
                        [-0.149, 1.01, 0.087 * k],
                    ]
                )
                spread = v([-0.017, 0.017])[None, :, None] * v([-0.323, 0.0, k])
                panel = mid[:, None] + spread
                self.put(
                    "band",
                    wrap(Shape(panel, gridcols(2, len(mid))), 0.981, 1.203, SPINE, CHEST),
                    None,
                )
                for edge in panel.transpose(1, 0, 2):
                    cord = ribbon(edge, 0.0068 if lod == 0 else 0.008, 5)
                    self.put("lacing", wrap(cord, 0.981, 1.203, SPINE, CHEST), None)
                for y, x, z in [
                    (1.121, 0.216, 0.093),
                    (1.247, 0.214, 0.096),
                    (1.333, 0.201, 0.104),
                ]:
                    buckle = cube(0.041, 1).place(
                        T(x, y, z * k) @ Y(-0.307 * k) @ S(0.016, 0.029, 0.063)
                    )
                    self.put(self.metal, wrap(buckle, 0.981, 1.203, SPINE, CHEST), None)
                    if lod == 0:
                        self.put(
                            "brass",
                            wrap(
                                ball(7, 4).place(T(x + 0.008, y, z * k) @ S(0.006)),
                                0.981,
                                1.203,
                                SPINE,
                                CHEST,
                            ),
                            None,
                        )
        collar = shell(
            [
                (1.358, 0.134, 0.129, 0.146),
                (1.41, 0.117, 0.11, 0.119),
                (1.438, 0.107, 0.079, 0.107),
                (1.452, 0.097, 0.063, 0.097),
            ],
            n,
            0.007,
            seed,
            0.011,
        )
        self.put(self.jacket, wrap(collar, 1.361, 1.482, CHEST, NECK), None)
        if self.close:
            self.put("ochre", wrap(trim(collar, n, 2, 0.0057), 1.361, 1.482, CHEST, NECK), None)

    def arms(self):
        lod = self.lod
        n = (24, 14, 9, 6)[lod]
        for k, j in ((1, 0), (-1, OTHER)):
            arm, elbow, wrist = (side(q, k) for q in (F.shoulder, F.elbow, F.wrist))
            upper = [
                (-0.274, 0.036),
                (-0.176, 0.081),
                (0.047, 0.096),
                (0.189, 0.098),
                (0.513, 0.09),
                (0.67, 0.087),
                (0.724, 0.093),
                (0.823, 0.076),
                (0.899, 0.087),
                (1.034, 0.077),
                (1.102, 0.058),
            ]
            cuff = [
                (-0.11, 0.079),
                (0.06, 0.069),
                (0.103, 0.078),
                (0.171, 0.068),
                (0.247, 0.074),
                (0.314, 0.055),
                (0.431, 0.049),
                (0.649, 0.046),
                (0.913, 0.039),
                (0.986, 0.034),
                (0.983, 0.018),
            ]
            if not self.close:
                upper = [upper[i] for i in (0, 2, 5, 9, 10)]
                cuff = [cuff[i] for i in (0, 3, 7, 9, 10)]
            jacket = sweep(arm, elbow, upper, n, 0.0057, self.seed)
            sleeve = sweep(elbow, wrist, cuff, n, 0.0036, self.seed + 3.1)
            for layer in (jacket, sleeve):
                delta = (layer.data[:, :3] - elbow) @ unit(wrist - arm)
                w = blend(ARM + j, FOREARM + j, ramp(-0.061, 0.052, delta))
                self.put(self.jacket, layer, w)
            bracer = sweep(
                elbow,
                wrist,
                [(0.326, 0.054), (0.351, 0.073), (0.579, 0.064), (0.884, 0.05), (0.913, 0.043)],
                n,
            )
            self.put("hide", bracer, FOREARM + j)
            if self.close:
                for h, r in ((0.377, 0.075), (0.449, 0.071), (0.852, 0.056)):
                    band = sweep(elbow, wrist, [(h - 0.027, r), (h + 0.024, r - 0.002)], n)
                    self.put(self.metal if h > 0.721 else "lacing", band, FOREARM + j)
            rows = [
                (-0.179, 0.044, 0.091, 0.97),
                (-0.006, 0.189, 0.101, 0.96),
                (0.143, 0.331, 0.101, 0.987),
                (0.307, 0.447, 0.098, 0.966),
                (0.419, 0.583, 0.096, 0.97),
            ]
            if not self.close:
                rows = [(-0.144, 0.173, 0.102, 0.987), (0.121, 0.511, 0.106, 0.977)]
            for i, row in enumerate(rows):
                plate = pad(arm, elbow, row, n, k)
                self.put(self.iron if i % 2 == 0 else "tempered", plate, ARM + j)
                if self.close:
                    edge = plate.data.reshape(-1, n, 9)[-2, :, :3]
                    self.line(self.metal if i in (0, 4) else "band", edge, 0.0048, ARM + j, 4)

    def helm(self):
        lod = self.lod
        n = self.n
        seed = self.seed
        # The arched lower rim of the skull cap keeps the face open. Behind
        # the ears nested strips of lacquer guard the neck down to the collar.
        cap = shell(
            [
                (1.589, 0.159, 0.079, 0.114),
                (1.618, 0.163, 0.077, 0.113),
                (1.696, 0.133, 0.05, 0.101),
                (1.733, 0.092, 0.008, 0.066),
                (1.747, 0.054, -0.031, 0.016),
            ],
            n,
            0.002,
            seed,
            0.0,
        )
        self.put(self.iron, cap)
        brim = shell(
            [
                (1.589, 0.163, 0.081, 0.116),
                (1.602, 0.171, 0.087, 0.122),
                (1.615, 0.162, 0.083, 0.118),
            ],
            n,
        )
        self.put(self.metal, brim)
        u = np.linspace(0.96, tau - 0.96, n)
        t = v([0.0, 0.141, 0.491, 0.817, 1.0])[:, None]
        radius = 0.121 + 0.027 * t - 0.009 * np.cos(t * 7.0)
        x = 0.043 + radius * np.cos(u)
        y = 1.617 - t * (0.19 - 0.037 * np.cos(2.0 * u))
        z = radius * 0.946 * np.sin(u)
        nape = Shape(np.stack((x, y, z), -1), gridcols(n, len(t)))
        self.put("lacquer", nape)
        if self.close:
            for i in range(1, len(t)):
                path = np.stack((x[i], y[i], z[i]), -1)
                self.line(self.metal if i == len(t) - 1 else "iron", path, 0.007, HEAD, 5)
            for k in (-1, 1):
                u = v(
                    [
                        [0.086, 1.606, 0.099 * k],
                        [0.119, 1.561, 0.089 * k],
                        [0.107, 1.521, 0.084 * k],
                        [0.086, 1.478, 0.073 * k],
                        [0.072, 1.449, 0.067 * k],
                    ]
                )
                w = v([0.031, 0.027, 0.022, 0.021, 0.007])[:, None] * v([1.0, 0.0, -0.309 * k])
                crest = np.stack((u - w, u + v([0.0, 0.0, 0.013 * k]), u + w), axis=1)
                self.put(self.iron, Shape(crest, gridcols(3, len(u))))
                self.line(self.metal, u + w, 0.0047, n=4)
                self.bead("brass", (0.109, 1.568, k * 0.103), (0.014, 0.014, 0.006))
            # Narrow embossed ribs lead the eye up from the brim.
            for angle in tau * np.arange(6) / 6:
                paths = []
                for idx in range(5):
                    p = cap.data[idx * n + round(angle * n / tau) % n, :3]
                    paths.append(p)
                self.line(self.metal if self.officer else "tempered", paths, 0.0047, n=5)
            self.bead(self.metal, (0.156, 1.627, 0.0), (0.011, 0.026, 0.027))
            self.bead("madder", (0.164, 1.626, 0.0), (0.007, 0.014, 0.014))
        self.put(
            self.metal,
            lathe(
                [(0.024, 1.715), (0.037, 1.743), (0.031, 1.767), (0.021, 1.772), (0.024, 1.809)],
                max(6, n // 2),
            ).place(T(0.05, 0.0, 0.0)),
        )
        self.bead("brass", (0.05, 1.814, 0.0), (0.022, 0.021, 0.022))
        # Long horsehair for officers, a close crimson knot in the files.
        length = 0.28 if self.officer else (0.149 if seed % 3 == 0 else 0.094)
        count = (17, 9, 4, 2)[lod]
        dye = "pitch" if seed % 5 == 1 and not self.officer else "scarlet"
        for i in range(count):
            angle = tau * i / count
            s = np.linspace(0.0, 1.0, 7 if self.close else 4)
            end = length * self.rng.uniform(0.73, 1.12)
            h = (0.116 if self.officer else 0.079) * self.rng.uniform(0.73, 1.05)
            drop = 0.09 if self.officer else 0.042
            pts = np.c_[
                0.051 - end * s**1.67 + 0.026 * s * cos(angle),
                1.811 + h * np.sin(2.81 * s) - drop * s**3 + 0.021 * s * cos(angle),
                0.044 * np.sin(s * 1.793) * sin(angle),
            ]
            rad = np.interp(s, [0.0, 0.34, 0.93, 1.0], [0.008, 0.014, 0.005, 0.0007])
            self.line(dye, pts, rad, PENNANT, 5 if self.close else 3)

    def scabbard(self):
        # The captain's left hand closes directly beneath a bronze ring pommel.
        # The sword stays sheathed, with the tip swung clear of the lead boot.
        joint = WEAPON + OTHER
        self.put("shaft", drum(19, 0.091).place(T(y=0.014) @ S(0.015, 0.237, 0.015)), joint)
        self.put("brass", rim(0.217, 29, 6).place(T(y=0.159) @ Z(pi / 2) @ S(0.032)), joint)
        for y in (0.127, 0.098, -0.091, -0.127):
            self.put("brass", drum(17, 0.14).place(T(y=y) @ S(0.023, 0.011, 0.023)), joint)
        self.line(
            "brass",
            [
                (0.0, -0.074, -0.103),
                (0.0, -0.09, -0.071),
                (0.0, -0.113, 0.0),
                (0.0, -0.09, 0.071),
                (0.0, -0.074, 0.103),
            ],
            [0.006, 0.013, 0.024, 0.013, 0.006],
            joint,
            11,
        )
        case = lathe(
            [(0.0, -0.959), (0.016, -0.953), (0.023, -0.876), (0.033, -0.131), (0.0, -0.13)], 16
        )
        self.put("oxblood", case.place(S(0.761, 1.0, 1.0)), joint)
        for y, r, h in (
            (-0.931, 0.021, 0.068),
            (-0.873, 0.024, 0.013),
            (-0.423, 0.032, 0.019),
            (-0.271, 0.034, 0.023),
            (-0.156, 0.039, 0.037),
        ):
            self.put("brass", drum(14, 0.067).place(T(y=y) @ S(0.82 * r, h, r)), joint)
        a = np.linspace(0.0, tau, 22)
        pts = np.c_[0.041 * np.cos(a), -0.346 + 0.081 * np.sin(a), 0.019 + 0.061 * np.sin(a)]
        self.line("scarlet", pts, 0.0062, joint)
        for k in (-1, 1):
            self.line(
                "scarlet",
                [
                    (0.026, -0.283, 0.066),
                    (0.011, -0.341, 0.074),
                    (0.0, -0.387, 0.093),
                    (0.019 * k, -0.516, 0.109),
                ],
                [0.003, 0.003, 0.011, 0.007],
                joint,
                7,
            )

    def shield(self):
        # The vertical grip sits a little above the centre of gravity.
        # A guard can acknowledge the traveller without hiding his face.
        joint = WEAPON + OTHER
        lod = self.lod
        n = (52, 31, 18, 11)[lod]
        tall = self.seed % 5 in (0, 3) and not self.officer
        extent = (0.242 if tall else 0.236) + 0.017 * cos(2.71 * self.seed)
        height = 0.315 if tall else (0.238 + 0.013 * sin(1.47 * self.seed))
        drop = 0.154 if tall else (0.123 if self.actor.role == "guard" else 0.081)
        power = 0.601 if tall else 1.0
        u = np.arange(n) * tau / n
        y = np.sign(np.cos(u)) * np.abs(np.cos(u)) ** power
        z = np.sign(np.sin(u)) * np.abs(np.sin(u)) ** power
        r = v([0.0, 0.301, 0.71, 0.963, 1.0, 1.0, 0.714, 0.287, 0.0])[:, None]
        profile = v([0.119, 0.116, 0.094, 0.069, 0.061, 0.084, 0.116, 0.139, 0.147])[:, None]
        p = np.stack(np.broadcast_arrays(profile, r * y * height - drop, r * z * extent), -1)
        self.put(
            "lacquer" if self.seed % 2 else "oxblood", Shape(p, gridcols(n, len(r), True)), joint
        )
        path = v(
            [
                [0.119, -0.104, 0.0],
                [0.016, -0.091, 0.0],
                [0.0, -0.071, 0.0],
                [0.0, 0.064, 0.0],
                [0.016, 0.081, 0.0],
                [0.097, 0.081, 0.0],
            ]
        )
        self.line("band", path, 0.015, joint)
        for circle in (5, 6) if self.close else (5,):
            path = p[circle]
            self.line(
                self.metal,
                np.vstack([path, path[0]]),
                0.008 if circle == 5 else 0.0031,
                joint,
                5 if self.close else 3,
            )
        self.bead(
            self.metal, (0.142, -drop, 0.0), (0.053, 0.056, 0.056), joint, n=17 if self.close else 8
        )
        if not self.close:
            return
        self.put(
            "brass", rim(0.067, 28, 5).place(T(0.143, -drop, 0.0) @ Z(-pi / 2) @ S(0.069)), joint
        )
        # Embossed, paired scrolls spiral into the boss. The raised sun,
        # brass binding and the lower rivets all catch the travelling key.
        count = 4 if tall else (7 if self.officer else 5)
        for i in range(count):
            angle = i * tau / count + 0.211
            t = np.linspace(0.0, 1.0, 24)
            radius = 0.263 + 0.417 * t
            phase = angle + 0.67 * t**1.161
            for sign in (-1, 1):
                az = phase + sign * 0.136 * np.sin(pi * t) ** 0.62
                x = 0.158 - 0.053 * radius
                cy = height * radius * np.cos(az) - drop
                cz = extent * radius * np.sin(az)
                thick = 0.0016 + 0.0036 * np.sin(t * pi)
                self.line("brass", np.c_[x, cy, cz], thick, joint, 4)
        rivets = []
        for i in range(16):
            angle = tau * i / 16.0
            y = np.sign(cos(angle)) * abs(cos(angle)) ** power
            z = np.sign(sin(angle)) * abs(sin(angle)) ** power
            rivets.append(
                ball(7, 3).place(
                    T(0.103, height * 0.864 * y - drop, extent * 0.864 * z) @ S(0.01, 0.007, 0.007)
                )
            )
        self.put(self.metal, join(*rivets), joint)

    def spear(self):
        h = tip_height(self.actor)
        lod = self.lod
        n = (19, 12, 8, 6)[lod]
        shaft = lathe(
            [
                (0.0, 0.0),
                (0.021, 0.0),
                (0.019, 0.081),
                (0.0153, 0.967),
                (0.0146, 1.38),
                (0.018, h - 0.37),
                (0.021, h + 0.027),
                (0.0, h + 0.029),
            ],
            n,
            smoothness=True,
        )
        self.put("shaft", shaft, WEAPON)
        for y in (0.034, h - 0.062, h - 0.034, h + 0.017) if self.close else (0.031, h - 0.033):
            self.put(self.metal, drum(n, 0.038).place(T(y=y) @ S(0.023, 0.037, 0.023)), WEAPON)
        if self.close:
            t = np.linspace(0.0, 1.0, 131)
            a = t * tau * 13.48
            pts = np.c_[0.0151 * np.cos(a), 0.943 + 0.324 * t, 0.0151 * np.sin(a)]
            self.line("band", pts, 0.0019, WEAPON, 4)
        # A leaf-shaped double bevel terminating in a pierced-looking keel.
        y = v([-0.03, 0.021, 0.083, 0.129, 0.207, 0.324])[:, None]
        width = v([0.021, 0.031, 0.064, 0.059, 0.034, 0.001])[:, None]
        r = v([0.018, 0.021, 0.018, 0.019, 0.013, 0.001])[:, None]
        u = v([0.0, 1.0, 0.0, -1.0])
        z = v([1.0, 0.0, -1.0, 0.0])
        p = np.stack(np.broadcast_arrays(r * u, h + y, z * width), -1)
        blade = Shape(p, gridcols(4, len(y), True))
        self.put("bright", blade, WEAPON)
        if self.close:
            self.line("brass", p[:, 1], [0.004, 0.005, 0.005, 0.004, 0.003, 0.001], WEAPON, 5)
            if self.officer:
                hook = v(
                    [
                        [0.0, h + 0.076, 0.0],
                        [0.0, h + 0.102, -0.087],
                        [0.0, h + 0.106, -0.153],
                        [0.0, h + 0.14, -0.193],
                    ]
                )
                self.line("bright", hook, [0.021, 0.031, 0.021, 0.001], WEAPON, 6)
        for i in range((13, 7, 4, 2)[lod]):
            angle = tau * i / (13, 7, 4, 2)[lod]
            t = np.linspace(0.0, 1.0, 6 if self.close else 4)
            long = self.rng.uniform(0.163, 0.237)
            r = 0.017 + 0.031 * t + 0.014 * np.sin(3.43 * t)
            q = np.c_[
                r * np.cos(angle) + 0.027 * t * t,
                h - 0.011 - long * t,
                r * np.sin(angle) + 0.044 * t * t,
            ]
            rad = np.interp(t, [0.0, 0.19, 0.68, 1.0], [0.007, 0.014, 0.017, 0.0021])
            self.line("scarlet", q, rad, TASSEL, 5 if self.close else 3)

    def outfit(self):
        self.put("court", bare(self.actor, self.lod, covered=True), None)
        self.face(True)
        self.coat()
        self.legs()
        self.arms()
        self.helm()
        self.spear()
        if self.actor.attitude == 2:
            self.scabbard()
        else:
            self.shield()
        return self.materialize(2)


@lru_cache(maxsize=40)
def suit(role, seed, attitude, lod):
    return Guard(Performer(role, seed, attitude=attitude), lod).outfit()


def ensign(s, company, actor):
    # The unparented transform is local to the ferrule. Company.bind places
    # it in the bearing man's hand after all the geometry has been batched.
    az = pi / 2 + 0.146 + 0.12 * sin(2.07 * actor.seed)
    anchor = T(0.0, tip_height(actor) - 0.066, 0.0) @ Y(az)
    standard(
        s,
        anchor,
        (1.714, 1.116),
        "ab1c10",
        4,
        detail=0.491,
        phase=np.array([actor.phase + actor.seed]),
    )
    mesh, m, dye, _, motion = s.items[-1]
    motion[:, 1] = company.members[actor]
    motion[:, 3] = -77.0
    s.items[-1] = mesh, m, dye, 0, motion


def legion(s):
    company = Company(True)
    rng = np.random.default_rng(1161)
    # A staggered front, open before the braziers. Officers stand half a pace
    # forward, so both feet, the shield edge and the planted shaft read.
    for seed, x, z, turn, scale, chief in (
        (53, -4.27, -3.78, 0.297, 0.992, 0),
        (44, -3.04, -3.39, 0.257, 1.047, 0),
        (48, -0.77, -3.51, 0.237, 1.029, 0),
        (59, 0.731, -3.247, 0.317, 1.094, 1),
        (47, 6.297, -3.171, -0.373, 1.082, 2),
        (57, 8.989, -3.621, -0.247, 1.013, 0),
        (51, 10.497, -3.421, -0.323, 1.053, 0),
    ):
        actor = Performer("guard", seed, scale, float(rng.uniform(0.0, 2.0)), x, chief)
        anchor = T(x, -0.004, z) @ Y(turn - pi / 2) @ S(scale)
        lod = int(s.small)
        company.add(s, actor, anchor, suit(actor.role, seed, chief, lod), True)

    direction = -pi / 2 - atan(0.156)

    def march(c):
        d = advance(c.local)
        return T(d * cos(direction), 0.0, -d * sin(direction))

    with s.scope(march):
        for row in range(1, 21):
            z = -3.387 - row * 1.183
            extent = int(7 + row * 0.43)
            for col in range(-extent, extent + 1):
                if col in (-1, 0):
                    continue
                x = 3.293 + col * 1.047 - 0.156 * z + rng.uniform(-0.041, 0.041)
                if abs(col) > 4:
                    x += np.sign(col) * 0.631
                # A pole gets a lane for the entire forward travel of the
                # column, including the exposed half step of the shield.
                if any(abs(x - 3.78 - (4.967 - 0.231 * z) * k) < 0.489 for k in (-1, 1)):
                    continue
                flag = row % 3 == 2 and col % 4 == 0
                height = float(rng.uniform(0.972, 1.068))
                near = row <= 2 and -4.7 < x < 11.57
                lod = 1 if row == 1 and near else 2 if row <= 7 else 3
                if s.small and row > 1:
                    lod = 3
                seed = (
                    71 + col % 7
                    if near
                    else (82 + (col + row * 3) % 6 if lod == 2 else 92 + (col * 3 + row) % 5)
                )
                if flag:
                    seed = 101 + row % 5
                if near or flag:
                    phase = 0.151 * row + 0.104 * sin(1.919 * col) + rng.uniform(-0.057, 0.057)
                    a = Performer("march", seed, height, phase, x, 3 if flag else 0)
                else:
                    # Share only across identical physical strides. Height and
                    # leg phase agree, preserving a planted sole within a file.
                    phase = 0.239 * (seed % 4) + 0.036 * sin(seed)
                    height = 1.011 + 0.047 * sin(seed * 1.461)
                    a = Performer("march", seed, height, phase, 0.427 * col if row == 3 else 3.0)
                root = T(x, -0.004, z + rng.uniform(-0.066, 0.069)) @ Y(direction) @ S(height)
                company.add(s, a, root, suit(a.role, seed, a.attitude, lod), near)
                if flag:
                    ensign(s, company, a)
    company.bind(s)

"""Cross-belts, winter wraps and campaign dress for the snowy column."""

from functools import lru_cache
from math import cos, pi, sin, tau

import numpy as np
from monument.geometry import Shape, ball, cube, drum, gridcols, lathe, ribbon, rim
from monument.space import S, T, X, Y, Z, unit, v

from history_cast import bare, hem, shell, wrap
from history_garb import Clothes
from history_motion import (
    CHEST,
    COLLAR,
    HEAD,
    OTHER,
    PELVIS,
    PENNANT,
    SPINE,
    WEAPON,
    point,
    ramp,
)
from history_silk import trim
from history_winter import DRUM, TAP, Trooper


class Regiment(Clothes):
    def cap(self, duty):
        # The visor sits at the eyebrows. A leather peak, black wool and
        # a corded plate are separate surfaces, catching different light.
        n = self.n
        seed = self.seed
        officer = duty in ("flag", "drum", "salute")
        bare_head = duty == "shelter" or not officer and seed % 7 in (1, 5)
        tall = officer or seed % 3 == 0
        wool = "navy" if tall else "felt"
        braid = "brass" if officer else "bronze"
        hair = "pitch" if seed % 7 else "elder"
        self.bead(hair, (0.008, 1.562, 0.0), (0.108, 0.131, 0.094), n=(23, 14, 9, 7)[self.lod])
        if self.lod < 2:
            for u in np.linspace(1.11, tau - 1.11, 15 if self.lod == 0 else 8):
                x, z = 0.027 + 0.086 * cos(u), 0.083 * sin(u)
                fall = 0.067 * (1.5 + cos(u)) + 0.017 * sin(17.76 * u + seed)
                lock = v(
                    [
                        [x, 1.603, z],
                        [x + 0.009 * cos(u), 1.558, z * 1.14],
                        [x - 0.006, 1.514, z * 1.093],
                        [x - 0.021, 1.441 + fall * 0.71, z],
                    ]
                )
                self.line(hair, lock, [0.016, 0.031, 0.023, 0.004], n=5)
        crown = 1.806 + 0.025 * sin(seed * 0.663) if tall else 1.761 + 0.023 * sin(seed * 1.837)
        if bare_head:
            cap = shell(
                [
                    (1.563, 0.119, 0.086, 0.093),
                    (1.593, 0.141, 0.113, 0.113),
                    (1.636, 0.149, 0.124, 0.121),
                    (1.697, 0.112, 0.129, 0.116),
                    (1.723, 0.076, 0.121, 0.092),
                    (1.742, 0.044, 0.086, 0.063),
                    (1.751, -0.032, 0.034, 0.002),
                ],
                n,
                0.0093,
                seed,
                0.0137,
            )
            x, y, z = cap.data[:, :3].T
            y += 0.199 * x - 0.197 * z
            self.put("cloak", cap)
            self.put("felt", trim(cap, n, 1, 0.0197))
            if self.lod < 2:
                self.put("wine", trim(cap, n, 2, 0.0057))
                self.bead("scarlet", (-0.049, 1.749, 0.021), (0.036, 0.024, 0.031))
            return
        r = 0.146 if tall else 0.127
        if not tall and seed % 2:
            r = 0.141
            wool = "fur"
        sides = lathe(
            [
                (0.0, 1.589),
                (0.114, 1.593),
                (0.121, 1.619),
                (r, crown - 0.016),
                (r - 0.011, crown),
                (0.0, crown + 0.003),
            ],
            n,
        )
        hat = T(0.026, 0.0, 0.0) @ Z(-0.051 - 0.046 * cos(seed)) @ T(0.0, -1.621, 0.0)
        hat = T(0.0, 1.65, 0.0) @ hat
        self.put(wool, sides.place(hat))
        for y, rad, h in ((1.613, 0.122, 0.021), (crown - 0.013, r + 0.002, 0.011)):
            self.put("pitch", drum(n, 0).place(hat @ T(0.0, y, 0.0) @ S(rad, h, rad)), HEAD)
        theta = np.linspace(-1.43, 1.43, n)[None, :]
        d = np.linspace(0.0, 1.0, 4 if self.lod < 2 else 2)[:, None]
        x = (0.104 + 0.059 * d) * np.cos(theta) + 0.013
        z = (0.109 + 0.018 * d) * np.sin(theta)
        y = 1.609 - 0.021 * d * np.cos(theta) ** 2 - 0.006 * np.cos(theta)
        visor = Shape(np.stack((x, y, z), -1), gridcols(n, len(d)))
        self.put("hide", visor.place(hat))
        if self.lod < 3:
            end = visor.data[-n:, :3]
            self.line("pitch", point(hat, end), 0.0037, HEAD, n=4)
        front = hat @ T((r + 0.121) * 0.5, 1.684, 0.0)
        self.put(braid, cube(0.0).place(front @ X(pi * 0.25) @ S(0.012, 0.036, 0.036)))
        feather = duty in ("flag", "drum") or seed % 3 == 0
        if self.lod < 2:
            # Braided lanyard clipped on the sides, falling below the plate.
            for k in (-1, 1):
                u = np.linspace(0.0, 1.479, 13)
                h = 1.629 + 0.081 * (1.0 - np.cos(u) ** 0.871)
                cord = 0.125 + (r - 0.121) * (h - 1.619) / (crown - 1.635)
                q = np.column_stack(
                    (
                        cord * np.cos(u),
                        h,
                        k * cord * np.sin(u),
                    )
                )
                self.line(braid, point(hat, q), 0.0048, n=5)
                self.bead(braid, point(hat, q[-1]), (0.012, 0.013, 0.012), n=8)
                q = v(
                    [
                        [0.039, 1.621, k * 0.124],
                        [0.059, 1.587, k * 0.108],
                        [0.066, 1.548, k * 0.096],
                        [0.086, 1.484, k * 0.067],
                        [0.119, 1.454, 0.0],
                    ]
                )
                self.line("band", q, 0.0064, n=4)
            self.bead(
                "scarlet", point(hat, v([r - 0.005, 1.721, 0.0])), (0.009, 0.021, 0.022), n=10
            )
            self.bead("cream", point(hat, v([r + 0.001, 1.721, 0.0])), (0.007, 0.013, 0.013), n=9)
            if duty in ("flag", "drum", "salute"):
                self.put(
                    "brass", rim(0.027, n, 4).place(hat @ T(0.0, crown - 0.029, 0.0) @ S(r + 0.003))
                )
        if feather:
            at = point(hat, v([r - 0.012, crown - 0.039, -0.019]))
            self.line("pitch", [at, at + v([0.011, 0.111, 0.0])], 0.011)
            self.bead("wine", at + v([0.006, 0.079, 0.0]), (0.027, 0.043, 0.027))
            self.bead("scarlet", at + v([-0.007, 0.116, 0.0]), (0.031, 0.053, 0.027), PENNANT)
            if self.lod < 2:
                for i in range(18):
                    u = i * tau / 18.0
                    height = 0.134 + 0.041 * cos(4.21 * i) + 0.013 * sin(i)
                    path = [
                        at + v([0.0, 0.079, 0.0]),
                        at + v([0.027 * cos(u), 0.113, 0.029 * sin(u)]),
                        at + v([-0.044 + 0.031 * cos(u), height, 0.027 * sin(u)]),
                    ]
                    self.line("scarlet", path, [0.009, 0.013, 0.003], PENNANT, n=4)

    def greatcoat(self, duty):
        n = self.n
        officer = duty in ("flag", "drum", "salute", "ready")
        color = (
            "navy" if officer or self.seed % 4 == 0 else ("slate" if self.seed % 4 != 3 else "felt")
        )
        trimcolor = "scarlet" if officer else ("wine" if self.seed % 3 else "band")
        self.legs("sand" if duty in ("drum", "flag") else "cloak", "hide", True)
        self.coat(color, color, 0.777)
        self.shoulders(color, trimcolor)
        # Split, double-breasted tails flutter about the lead leg.
        h = (0.624 if officer else 0.469) + 0.031 * sin(self.seed)
        flaps = shell(
            [
                (h, 0.239, 0.233, 0.264),
                (h + 0.037, 0.234, 0.231, 0.256),
                (0.736, 0.222, 0.193, 0.233),
                (0.832, 0.197, 0.173, 0.227),
                (0.891, 0.184, 0.174, 0.222),
                (0.933, 0.188, 0.169, 0.219),
            ],
            n,
            0.0093,
            self.seed,
            0.047,
        )
        p = flaps.data[:, :3]
        p[:, 1] += 0.083 * ramp(0.174, 0.236, p[:, 0]) * ramp(0.071, 0.011, np.abs(p[:, 2]))
        self.put(color, hem(flaps), None)
        if self.lod < 2:
            self.put("felt", hem(trim(flaps, n, 0, 0.0063)), None)
        self.belt("hide", "brass" if officer else "bronze", 0.061)
        if self.lod < 2:
            # Gilt buttons either side of the folded placket.
            for k in (-1, 1):
                for i in range(7):
                    y = 0.767 + 0.087 * i
                    x = np.interp(
                        y, [0.767, 0.872, 1.078, 1.21, 1.31], [0.218, 0.183, 0.156, 0.17, 0.161]
                    )
                    button = ball(8, 4).place(T(x, y, 0.067 * k) @ S(0.007, 0.011, 0.011))
                    if y < 0.93:
                        self.put("brass", hem(button), None)
                    else:
                        self.put("brass", wrap(button, 0.989, 1.231, SPINE, CHEST), None)
        # High collar and a scarf occasionally wound past the mouth.
        high = duty == "shelter" or (self.actor.role == "column" and self.seed % 4 == 2)
        height = 1.529 if high else 1.421
        collar = shell(
            [
                (1.348, 0.161, 0.11, 0.149),
                (1.367, 0.157, 0.114, 0.139),
                (1.394, 0.136, 0.096, 0.117),
                (height - 0.011, 0.173 if high else 0.124, 0.089, 0.111),
                (height, 0.167 if high else 0.11, 0.087, 0.113),
            ],
            n,
            0.0087,
            self.seed,
        )
        scarf = "cloak" if high else ("wine" if self.seed % 3 else "felt")
        self.put(scarf, wrap(collar, 1.363, 1.511, CHEST, HEAD), None)
        if self.lod < 2:
            self.put(scarf, wrap(trim(collar, n, -1, 0.0087), 1.363, 1.511, CHEST, HEAD), None)
        for k, j in ((1, 0), (-1, OTHER)):
            # An epaulette follows the shoulder girdle under a raised arm.
            tab = ball(9, 4).place(
                T(-0.007, 1.391, 0.177 * k) @ X(-0.193 * k) @ S(0.083, 0.027, 0.093)
            )
            self.put(trimcolor, tab, COLLAR + j)
            if self.lod < 2:
                self.bead(
                    "brass", (0.001, 1.411, 0.126 * k), (0.014, 0.007, 0.013), COLLAR + j, n=7
                )
            if officer and self.lod == 0:
                for i in range(16):
                    u = -1.24 + 2.48 * i / 15.0
                    p = v([0.083 * sin(u), 1.393, (0.181 + 0.082 * cos(u)) * k])
                    self.line(
                        "brass" if i % 2 else "scarlet",
                        [
                            p,
                            p + [0.004, -0.027, 0.007 * k],
                            p + [0.007, -0.048 - 0.016 * cos(u), 0.014 * k],
                        ],
                        [0.004, 0.006, 0.003],
                        COLLAR + j,
                        4,
                    )
        self.harness(duty)

    def harness(self, duty):
        pale = self.seed % 5 != 1 or duty in ("drum", "flag")
        for k in (1, -1):
            if k < 0 and self.seed % 3 == 2 and duty != "drum":
                continue
            path = v(
                [
                    [-0.129, 0.944, k * 0.121],
                    [-0.139, 1.196, k * 0.119],
                    [-0.094, 1.334, k * 0.141],
                    [-0.051, 1.381, k * 0.143],
                    [0.046, 1.397, k * 0.132],
                    [0.113, 1.361, k * 0.119],
                    [0.151, 1.303, k * 0.091],
                    [0.171, 1.236, k * 0.047],
                    [0.183, 1.179, 0.0],
                    [0.168, 1.116, -k * 0.063],
                    [0.146, 1.052, -k * 0.113],
                    [0.119, 0.975, -k * 0.153],
                    [0.084, 0.928, -k * 0.196],
                ]
            )
            if k < 0:
                path[6:10, 0] += 0.009
            strip = np.linspace(-0.5, 0.5, 5 if self.lod < 2 else 2)
            offset = np.gradient(path, axis=0)
            forward = unit(path * v([1.0, 0.0, 1.0]) + v([0.0, 0.029, 0.0]))
            width = unit(np.cross(offset, forward))
            # The strap goes over the shoulder and lies across the throat
            # of the other strap. Bevel just the long edges.
            q = path[:, None, :] + 0.057 * strip[None, :, None] * width[:, None, :]
            q -= 0.009 * strip[None, :, None] ** 2 * forward[:, None, :]
            belt = Shape(q, gridcols(len(strip), len(path)))
            dye = "pale" if pale else "lacing"
            self.put(dye, wrap(belt, 0.959, 1.204, SPINE, CHEST), None)
            if self.lod < 2:
                for line in (q[:, 0], q[:, -1]):
                    self.put(
                        "band", wrap(ribbon(line, 0.0031, 4), 0.959, 1.204, SPINE, CHEST), None
                    )
                self.bead(
                    "brass", path[6] + v([0.007, 0.0, 0.0]), (0.007, 0.021, 0.018), CHEST, n=8
                )
        if duty != "drum":
            # A blanket rolled tightly over a square hide knapsack.
            pack = cube(0.094, 1) if self.lod < 2 else cube(0.0)
            self.put("band", pack.place(T(-0.213, 1.178, 0.0) @ S(0.161, 0.401, 0.369)), CHEST)
            if self.lod < 2:
                cover = cube(0.027, 1).place(T(-0.287, 1.301, 0.0) @ S(0.044, 0.144, 0.388))
                self.put("hide", cover, CHEST)
            pole = T(-0.22, 1.414, 0.0) @ X(pi / 2)
            self.put("cloak", drum(self.n).place(pole @ S(0.077, 0.469, 0.078)), CHEST)
            for k in (-1, 1):
                self.put(
                    "hide",
                    drum(9, 0).place(pole @ T(0.0, 0.144 * k, 0.0) @ S(0.081, 0.036, 0.082)),
                    CHEST,
                )
            if self.lod < 2:
                pouch = pack.place(T(0.041, 0.867, 0.241) @ Y(0.21) @ S(0.193, 0.143, 0.071))
                self.put("hide", pouch, PELVIS)
                self.bead("brass", (0.056, 0.864, 0.283), (0.009, 0.009, 0.006), PELVIS)

    def firelock(self):
        # The dark stock opens out into a curved butt and tapers toward the
        # hand. A polished ridge catches light along the far side.
        n = (18, 13, 9, 7)[self.lod]
        stock = shell(
            [
                (0.0, 0.037, 0.103, 0.027),
                (0.013, 0.041, 0.108, 0.028),
                (0.088, 0.031, 0.087, 0.026),
                (0.221, 0.021, 0.047, 0.021),
                (0.286, 0.014, 0.026, 0.017),
                (0.391, 0.011, 0.016, 0.015),
                (0.493, 0.011, 0.013, 0.013),
                (0.911, 0.011, 0.011, 0.013),
                (1.306, 0.008, 0.009, 0.012),
                (1.344, 0.007, 0.006, 0.009),
            ],
            n,
        )
        self.put("shaft", stock, WEAPON)
        self.put("bronze", trim(stock, n, 0, 0.0061), WEAPON)
        barrel = lathe(
            [
                (0.012, 0.316),
                (0.014, 0.417),
                (0.012, 0.97),
                (0.009, 1.421),
                (0.012, 1.433),
                (0.011, 1.464),
                (0.007, 1.463),
                (0.007, 1.428),
            ],
            n,
        )
        self.put("gunmetal", barrel.place(T(0.009, 0.0, 0.0)), WEAPON)
        for h in (0.348, 0.532, 1.003, 1.31):
            self.put("bronze", drum(n, 0).place(T(0.005, h, 0.0) @ S(0.023, 0.026, 0.018)), WEAPON)
        if self.lod < 2:
            self.put(
                "bright", drum(n, 0).place(T(0.005, 1.414, 0.0) @ S(0.021, 0.016, 0.017)), WEAPON
            )
            self.line(
                "iron",
                [
                    (0.017, 0.358, 0.013),
                    (0.026, 0.397, 0.021),
                    (0.013, 0.421, 0.021),
                    (0.02, 0.437, 0.023),
                ],
                [0.006, 0.009, 0.008, 0.011],
                WEAPON,
                6,
            )
            self.line(
                "brass",
                [
                    (-0.024, 0.279, 0.0),
                    (-0.036, 0.311, 0.0),
                    (-0.034, 0.362, 0.0),
                    (-0.013, 0.387, 0.0),
                ],
                0.0046,
                WEAPON,
                6,
            )
            self.bead("bronze", (0.009, 0.384, 0.017), (0.013, 0.017, 0.007), WEAPON, n=8)
            # Leather sling behind the fore-end, leaving both hands free.
            sling = ribbon(
                [
                    (-0.047, 0.204, 0.004),
                    (-0.069, 0.373, 0.026),
                    (-0.054, 0.592, 0.039),
                    (-0.037, 0.939, 0.032),
                    (-0.017, 1.267, 0.0),
                ],
                0.0087,
                6,
            )
            self.put("lacing", sling, WEAPON)
        if self.actor.duty != "ready":
            mount = v(
                [
                    [-0.011, 1.352, 0.011],
                    [-0.016, 1.416, 0.013],
                    [-0.029, 1.445, 0.029],
                    [-0.029, 1.48, 0.029],
                ]
            )
            self.line("iron", mount, 0.0097, WEAPON, n)
            triangle = lathe([(0.013, 1.474), (0.017, 1.516), (0.012, 1.753), (0.0007, 1.896)], 3)
            self.put("bright", triangle.place(T(-0.029, 0.0, 0.029)), WEAPON)

    def kit(self):
        n = self.n
        taper = lathe([(0.124, -0.271), (0.141, -0.261), (0.156, -0.087), (0.156, 0.0)], n)
        self.put("bronze", taper.place(T(DRUM)), PELVIS)
        self.put(
            "pale", drum(n, 0).place(T(DRUM) @ T(0.0, -0.013, 0.0) @ S(0.157, 0.026, 0.157)), PELVIS
        )
        for y in (-0.263, -0.025):
            self.put(
                "scarlet",
                drum(n, 0).place(T(DRUM) @ T(0.0, y, 0.0) @ S(0.166, 0.044, 0.166)),
                PELVIS,
            )
            for s in (-1, 1):
                self.put(
                    "brass",
                    rim(0.017, n, 5).place(T(DRUM) @ T(0.0, y + 0.021 * s, 0.0) @ S(0.167)),
                    PELVIS,
                )
        for i in range(13):
            p = []
            for j in range(3):
                u = tau * (i + 0.5 * j) / 13.0
                p.append(DRUM + v([0.168 * cos(u), -0.031 if j == 1 else -0.251, 0.168 * sin(u)]))
            self.line("cream", p, 0.0054, PELVIS, n=6)
            self.bead("brass", p[1], (0.008, 0.015, 0.008), PELVIS, n=6)
        for k, j in ((1, 0), (-1, OTHER)):
            self.line(
                "lacing",
                [(0.0, -0.084, 0.0), (0.0, 0.063, 0.0), (0.0, TAP, 0.0)],
                [0.012, 0.011, 0.006],
                WEAPON + j,
                n=9,
            )
            self.bead("cord", (0.0, TAP, 0.0), (0.01, 0.01, 0.01), WEAPON + j, n=9)
            belt = ribbon(
                [[0.064, 1.11, k * 0.189], [0.249, 1.073, k * 0.159], [0.337, 0.996, k * 0.141]],
                0.013,
                7,
            )
            self.put("hide", wrap(belt, 0.981, 1.153, PELVIS, SPINE), None)

    def standard(self):
        h = self.actor.flag
        pole = lathe(
            [
                (0.016, 0.0),
                (0.027, 0.071),
                (0.024, 0.666),
                (0.014, 0.738),
                (0.014, 1.404),
                (0.024, 1.48),
                (0.021, h),
            ],
            11,
        )
        self.put("shaft", pole, WEAPON)
        self.put("brass", drum(11, 0).place(T(0.0, h, 0.0) @ S(0.049, 0.124, 0.049)), WEAPON)
        self.put(
            "brass", lathe([(0.081, h + 0.044), (0.097, h + 0.081), (0.0, h + 0.317)], 6), WEAPON
        )
        for sign in (-1, 1):
            self.line(
                "brass", [(0.0, h + 0.063, 0.0), (0.157 * sign, h + 0.163, 0.0)], 0.019, WEAPON, n=7
            )

    def outfit(self):
        a = self.actor
        duty = a.duty
        if duty in ("flag", "ready", "drum"):
            grip = True
        else:
            grip = ("straight" if duty == "salute" else a.attitude == 1, a.attitude == -1)
        self.put("winter", bare(a, self.lod, covered=True, grip=grip), None)
        self.face()
        self.cap(duty)
        self.greatcoat(duty)
        if duty == "drum":
            self.kit()
        elif duty == "flag":
            self.standard()
        else:
            self.firelock()
        return self.materialize(3)


@lru_cache(maxsize=42)
def outfit(role, seed, side, duty, flag, lod):
    return Regiment(Trooper(role, seed, attitude=side, duty=duty, flag=flag), lod).outfit()

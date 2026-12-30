"""Hand-loomed wool, veils and offerings in the gateway procession.

The cut of a tunic, its bindings, the sash and the panels of a mantle
are evaluated on one pattern. The front is +X, warp runs up the body.
The kneeling figures below the stairs have a second pattern which turns
at the knees and pools on the stone.
"""

from math import cos, pi, sin, tau

import numpy as np
from monument.geometry import Shape, gridcols, ribbon
from monument.space import unit, v

from history_cast import Wardrobe, attach, bare, blend
from history_fold import garment, hemheight, settle
from history_motion import CHEST, OTHER, PELVIS, SPINE, TASSEL, F
from history_silk import shoe, sweep, trim
from walker_form import ARM, COLLAR, FOOT, FOREARM, ramp, side
from walker_mesh import select

# The narrow stripe of a border stays legible at long distance. The shade,
# actual dyed yarn, nap and glints of the edge are resolved in the material.
DRESSES = (
    ("linen", "indigo", "sand"),
    ("robe", "pale", "veil"),
    ("ochre", "wine", "pale"),
    ("lapis", "cream", "claret"),
    ("olive", "sand", "cream"),
    ("sand", "lapis", "linen"),
    ("spice", "aubergine", "pale"),
    ("cream", "reed", "sand"),
    ("claret", "ochre", "sand"),
    ("veil", "cream", "indigo"),
    ("linen", "ochre", "cream"),
    ("indigo", "reed", "pale"),
    ("reed", "cream", "ochre"),
)
# Dress, mantle, headcloth and the manner of draping the shoulders.
# 0 bares one shoulder of the dress, 1 folds a mantle over both, 2 carries
# the long end over one arm and 3 uses a single straight woven panel.
FRONT = {
    28: ("ochre", "claret", "pale", 2),
    49: ("indigo", "lapis", "cream", 3),
    88: ("robe", "reed", "sand", 2),
    81: ("claret", "spice", "ochre", 0),
    62: ("olive", "claret", "linen", 1),
    119: ("reed", "linen", "sand", 1),
    120: ("olive", "spice", "pale", 0),
    121: ("cream", "claret", "reed", 3),
    122: ("spice", "aubergine", "linen", 2),
    123: ("pale", "indigo", "sand", 0),
    124: ("ochre", "claret", "linen", 1),
    125: ("indigo", "cream", "lapis", 2),
    126: ("reed", "lapis", "pale", 3),
    127: ("linen", "olive", "claret", 2),
    128: ("lapis", "sand", "ochre", 0),
    129: ("ochre", "aubergine", "sand", 1),
    130: ("cream", "indigo", "reed", 2),
    131: ("robe", "cream", "pale", 1),
}


def cloth(q, closed=False, shade=1.0):
    return Shape(q, gridcols(q.shape[1], q.shape[0], closed), ambient=shade)


def shade(f):
    return np.clip(0.824 + 0.179 * f, 0.462, 1.0)


def cord(p):
    return np.vstack((p, p[0]))


def fold(a):
    s = np.sin(a)
    return s * (0.812 - 0.343 * s) + 0.163 * np.sin(a * 2.0 + 0.716)


class Drape(Wardrobe):
    def __init__(self, a, lod, knee):
        super().__init__(a, lod)
        self.s = s = a.seed
        self.female = s % 4 in (1, 2)
        self.kneel = a.row < 0
        self.near = lod <= 1
        self.height = knee if self.kneel else 0.0
        self.dress, self.mantle, self.cover, self.style = FRONT.get(
            s, (*DRESSES[(s * 19 + 3) % len(DRESSES)], (s * 13 + s // 3) % 4)
        )
        self.width = (0.876 if self.female else 1.01) + 0.071 * sin(0.655 * s)
        self.weight = 0.887 + 0.111 * sin(7.149 * s) + (0.074 if not self.female else 0.0)
        self.slope = self.s % 2 * 2 - 1
        self.knot = 0.921 + 0.027 * sin(s * 4.77)
        self.offset = 0.417 * s
        self.pleats = 7 + int(self.s * 1.72) % 6
        self.n = (82, 58, 38, 21)[lod]
        self.floor = self.height - 0.0012 if self.kneel else hemheight(s)
        self.skirt = settle(s, self.kneel, self.width, self.weight, self.floor, pleat=self.lod < 3)
        skirt = [(0.812, 0.179, 0.162, 0.204)]
        stations = skirt + [
            (0.884, 0.171, 0.151, 0.199),
            (0.923, 0.141, 0.129, 0.17),
            (0.954, 0.145, 0.131, 0.168),
            (0.982, 0.164, 0.147, 0.187),
            (1.019, 0.164, 0.144, 0.189),
            (1.069, 0.152, 0.138, 0.18),
            (1.164, 0.167, 0.136, 0.185),
            (1.229, 0.177 if self.female else 0.168, 0.135, 0.204),
            (1.283, 0.169, 0.127, 0.211),
            (1.336, 0.143, 0.115, 0.211),
            (1.372, 0.121, 0.092, 0.183),
            (1.399, 0.098, 0.077, 0.131),
            (1.413, 0.083, 0.061, 0.084),
        ]
        self.cut = v(stations).T

    def tailor(self, dye, mesh):
        """Cloth pools, so the bottom edge does not slide as the head bows."""
        y = mesh.data[:, 1]
        lower = ramp(0.562 if self.kneel else 0.146, 0.863, y)
        w = blend(TASSEL, PELVIS, lower)
        spine = ramp(0.904, 1.043, y)
        chest = ramp(1.043, 1.239, y)
        w[:, PELVIS] -= spine
        w[:, SPINE] += spine - chest
        w[:, CHEST] += chest
        self.put(dye, attach(mesh, w), None)

    def cut_at(self, y, u, padding=0.0, soft=1.0):
        """One bias-cut piece, pulled at the belt and from one shoulder."""
        y, u = np.broadcast_arrays(y, u)
        front, back, width = (np.interp(y, self.cut[0], r) for r in self.cut[1:])
        c, d = np.cos(u), np.sin(u)
        a = self.offset
        b = self.slope
        fy = ramp(0.91, 0.21, y)
        low = ramp(0.913, 0.79, y)
        pull = ramp(0.954, 1.26, y) * ramp(1.428, 1.326, y)
        lateral = 1.0 + (self.width - 1.0) * (0.46 + 0.54 * ramp(0.577, 0.917, y))
        # Under the brooch, the folds run diagonally. At the waist the yarn
        # doubles back, compressing into tight horizontal creases.
        waist = np.exp(-(((y - self.knot - 0.021) / 0.109) ** 2))
        layer = np.exp(-(((y - 0.983) / 0.041) ** 2))
        crimp = b * 0.159 * np.sin(u + 0.19 * a) + 0.061 * np.sin(3 * u + a)
        wave = self.pleats * (u + crimp) + 0.761 * np.sin(u * 2.0 + 3.486 * y + a)
        wave += 0.569 * np.sin(3.0 * u + b * y * 5.61 - 0.23 * a) + fy * 0.713 + b * 0.361 * y
        gathers = fold(wave + a + 1.93 * fy + 1.647 * pull)
        line = fold(wave * 2.0 + 0.616 * fy + 0.33 * np.sin(y * 12.0 + a))
        w0 = y * 77.0 + 2.71 * np.sin(u * 2.0 + self.offset) + 0.911 * np.cos(4.0 * u + 0.15 * a)
        belts = fold(w0) + 0.497 * fold(1.76 * w0)
        bias = (
            (1.34 - y) * 41.0
            + 7.67 * np.sin(u * b + 0.32)
            + 1.933 * np.cos(u * 2.0 + 0.84 * self.offset)
        )
        shoulder = fold(bias) + 0.53 * fold(bias * 1.783 + 2.7 * u)
        undulation = (gathers + 0.347 * line) * (0.062 + 0.586 * low + 0.43 * fy + 0.136 * waist)
        undulation += 0.513 * shoulder * pull + 0.616 * belts * waist
        undulation += 0.224 * np.cos(4.0 * u + 4.352 * y + a)
        if self.kneel:
            undulation = undulation * 0.629 + 0.429 * low * fold(
                61.0 * y + 4.716 * d + 0.777 * c + a
            )
        radius = (front + back) * 0.5
        cx = (front - back) * 0.5
        r = (self.weight - 1.0) * (0.118 + 0.031 * pull) * ramp(1.387, 1.217, y)
        r += (0.024 * undulation - 0.008 * waist + 0.013 * layer) * soft + padding
        belt = 1.0 - 0.051 * waist - 0.027 * low
        x = cx + (radius + r) * c
        z = (width * belt * lateral + r) * d
        # Re-sample the ironed-on border at exactly the same material
        # coordinates as the hanging tunic, even when it passes a fold.
        relief = ramp(0.914, 0.814, y)
        below = garment(self.skirt, y, u, self.floor)
        x = x * (1.0 - relief) + (below[..., 0] + padding * c) * relief
        z = z * (1.0 - relief) + (below[..., 2] + padding * d) * relief
        weights = 1.0 - 0.917 * relief
        ambient = 0.949 - 0.11 * (1.0 - np.cos(wave * 0.811 + 0.117 * self.s))
        ao = (shade(undulation + 0.156) * weights + ambient * (1.0 - weights)) * (
            1.0 - 0.254 * waist
        )
        if self.kneel:
            ao *= 1.0 - 0.271 * ramp(0.68, 0.49, y) * np.exp(-((z / 0.091) ** 2))
        y = y * (1.0 - relief) + below[..., 1] * relief
        return np.stack((x, y, z), axis=-1), ao

    def tunic(self):
        n = self.n
        s = self.s
        u = -tau * np.arange(n) / n
        bottom = self.floor
        top = 1.413
        # Extra rows gather at the belt and at the rolled hem of the garment.
        lower = np.linspace(bottom + 0.051, 0.838, (24, 18, 11, 7)[self.lod])
        waist = np.linspace(0.849, 1.071, (17, 13, 8, 4)[self.lod])
        shoulders = np.linspace(1.104, top, (18, 13, 8, 6)[self.lod])
        y = np.r_[bottom, bottom + 0.009, bottom + 0.021, bottom + 0.039, lower, waist, shoulders][
            :, None
        ]
        p, ao = self.cut_at(y, u)
        self.tailor(self.dress, cloth(p, True, ao))
        if self.near:
            for i, r in ((1, 0.0046), (3, 0.0027)):
                self.tailor(self.mantle, ribbon(cord(p[i]), r, 4))
        # A pair of narrow patterned bands sewn through the full length.
        if self.style in (0, 3) and self.lod < 3:
            for sign in (-1, 1):
                u0 = (
                    0.571 * sign
                    + 0.062 * np.sin(4.17 * y + s)
                    + 0.083 * (y - self.floor) * self.slope
                )
                band = u0 + np.linspace(0.127, -0.127, 6 if self.near else 3)
                stripe, shadow = self.cut_at(y, band, 0.0061)
                self.tailor("tablet", cloth(stripe, False, shadow))
                if self.near:
                    for col in (0, -1):
                        self.tailor(self.mantle, ribbon(stripe[:, col], 0.0042, 4))
        # A wide hand-wound sash, irregular cords or simply the tie tucked
        # under the mantle. A low knot with two weighted braided ends.
        if self.style in (1, 3) or s % 7 == 1:
            t = np.linspace(0.0, 1.0, (12, 9, 7, 5)[self.lod])[:, None]
            u = -tau * np.arange(n) / n
            h = self.knot + (t - 0.462) * (0.074 + 0.014 * cos(s))
            h = h + 0.024 * np.sin(u + 0.92 * s) + 0.008 * np.sin(3.0 * u + 3.01 * t + self.offset)
            pad = 0.016 + 0.019 * np.sin(t * pi) + 0.0053 * np.sin(22.0 * t + 1.17 * u)
            sash, ao = self.cut_at(h, u, pad, 0.47)
            self.tailor(self.mantle, cloth(sash, True, ao))
            if self.near:
                for i in (0, -2):
                    self.tailor("twine", ribbon(cord(sash[i]), 0.0041, 5))
        elif s % 3:
            u0 = np.linspace(0.0, tau * 2.0, 48)
            height = self.knot + 0.026 - 0.022 * u0 / tau - 0.017 * np.cos(u0 - 0.69)
            tie = self.cut_at(height, u0, 0.022, 0.49)[0]
            self.tailor("cord", ribbon(tie, 0.0093, 6))
            for k in (-1, 1):
                h = np.linspace(height[-1], 0.638 + 0.081 * (1.0 - k), 11)
                curve = self.cut_at(
                    h, np.linspace(0.0, (0.223 + k * 0.209) * self.slope, 11), 0.014
                )[0]
                self.tailor("lacing", ribbon(curve, 0.007, 5))
                self.tailor("brass", ribbon(curve[-2:], 0.0088, 5))
        neckline = p[-1]
        self.tailor(self.mantle, ribbon(cord(neckline), 0.0093, 5))

    def mantle_panel(self):
        """Across one shoulder a mantle falls in heavy oblique swags. The
        straight end breaks into tassels below the diagonally woven border."""
        n = (58, 42, 26, 13)[self.lod]
        k = self.slope
        m = self.style
        s = self.s
        # The folded end hangs between arm and chest. Bias changes the
        # apparent width as the shoulder turns toward the traveller.
        if m in (2, 3):
            column = np.linspace(-1.0, 1.0, (29, 20, 13, 7)[self.lod])[None, :]
            end = 0.581 if self.kneel else 0.28 + 0.133 * cos(s)
            h = np.linspace(0.0, 1.0, (43, 31, 21, 13)[self.lod])[:, None]
            r = np.sin(pi * h)
            y = (
                end
                + h * (1.381 - end)
                + 0.057 * (1.0 - h) ** 3 * column * k
                + 0.018 * np.sin(3.0 * column + s) * (1.0 - h)
            )
            centre = k * (0.813 + 0.083 * h if m == 3 else 0.581 + 0.179 * h + 0.143 * cos(s))
            u = centre - (0.417 + 0.047 * r) * column
            pleat = fold(column * 13.623 + 0.531 * np.sin(4.13 * h + s) + 0.41 * r)
            pad = (
                0.026
                + 0.014 * pleat
                + 0.007 * np.cos(17.53 * h + column)
                + 0.023 * np.exp(-(((y - self.knot) / 0.081) ** 2))
            )
            q, ao = self.cut_at(y, u, pad, 0.74)
            hem = cloth(q, False, ao * shade(pleat + 0.53))
            self.tailor(self.mantle, hem)
            if self.near:
                for ix in (0, -1):
                    self.tailor("twine", ribbon(q[:, ix], 0.0053, 4))
                self.tailor("tablet", ribbon(q[0], 0.0143, 6))
                for i, p in enumerate(q[0, ::2]):
                    tip = p + v([0.007, self.rng.uniform(-0.067, -0.033), 0.009 * cos(i)])
                    self.tailor(
                        "twine", ribbon([p, (tip + p) * 0.5, tip], [0.0036, 0.003, 0.0019], 4)
                    )
        if m == 0:
            # The uncovered neckline carries a bronze pendant.
            if self.near:
                u = np.linspace(-1.0, 1.0, 23)
                y = 1.22 + 0.169 * u * u
                q = self.cut_at(y, u * 1.104, 0.016)[0]
                self.tailor("brass", ribbon(q, 0.0037, 5))
                for i, p in enumerate(q):
                    if i % 2 == 1:
                        self.bead("bead", p, (0.007, 0.008, 0.007), CHEST, n=6)
                p = q[11]
                self.bead("brass", p + [0.0, -0.013, 0.0], (0.011, 0.026, 0.021), CHEST)
                self.bead("bead", p + [0.009, -0.013, 0.0], (0.004, 0.016, 0.009), CHEST, n=7)
            return
        t = np.linspace(0.0, 1.0, (29, 21, 12, 8)[self.lod])[:, None]
        # A panel between the armholes. Return its corners under the
        # shoulder bindings instead of pushing a whole sleeve through it.
        n = max(11, round(n * 0.681))
        arc = np.linspace(1.0, -1.0, n)[None, :]
        u = arc * (0.651 + 0.547 * t)
        edge = ramp(0.681, 0.979, np.abs(arc))
        slope = 0.197 if m == 1 else 0.326
        front = ramp(-0.44, 0.694, np.cos(u))
        # The low point sweeps from the opposite hip to the collarbone.
        low = (1.181 if m == 1 else 1.12) + slope * arc * k * 0.677
        low = low - front * (0.111 if m != 3 else -0.047) * (0.57 + 0.41 * cos(s))
        low += 0.032 * np.cos(2.0 * u + 0.417 * s)
        y = low * (1.0 - t) + (1.409 - 0.047 * edge) * t
        crease = (
            t * (3.74 + 0.36 * cos(s)) * tau
            + 0.733 * np.sin(2.37 * u + k * 4.0 * t)
            + 0.596 * np.cos(5.13 * u - 0.218 * s)
        )
        folds = (0.017 * fold(crease) + 0.0053 * np.cos(crease * 2.137)) * (
            0.821 + 0.167 * np.sin(2.0 * u + s)
        )
        bulge = 0.017 + 0.026 * np.sin(pi * t) + 0.014 * np.cos(t * 2.1 - 0.94) + folds
        if m in (2, 3):
            bulge += 0.031 * np.exp(-(((np.sin(u) - 0.573 * k) / 0.46) ** 2)) * front
        p, ao = self.cut_at(y, u, bulge * (1.0 - edge) - 0.041 * edge, 0.29)
        p[:, :, 2] *= 1.0 - 0.097 * front + 0.23 * edge
        self.tailor(
            self.mantle if m != 3 else self.cover, cloth(p, False, shade(folds * 43.0 + 0.18) * ao)
        )
        if self.lod < 3:
            self.tailor("tablet", ribbon(p[0], 0.012, 5))
        if self.near:
            self.tailor("twine", ribbon(p[1], 0.0034, 5))
            self.tailor("twine", ribbon(p[-2], 0.0043, 5))
            if m in (1, 3):
                # Hammered clasp set with blue faience.
                at = p[round(0.72 * len(t)), round((0.50 - 0.22 * k) * n)]
                self.bead("brass", at + v([0.008, 0.0, 0.0]), (0.013, 0.029, 0.028), CHEST)
                self.bead("bead", at + v([0.019, 0.0, 0.0]), (0.007, 0.017, 0.016), CHEST, n=9)
                for angle in np.linspace(0.0, tau, 9, endpoint=False):
                    self.bead(
                        "brass",
                        at + v([0.017, 0.023 * cos(angle), 0.023 * sin(angle)]),
                        (0.004, 0.004, 0.004),
                        CHEST,
                        n=5,
                    )

    def sleeves(self):
        skinny = self.female
        rolled = not skinny and self.s % 5 in (0, 2, 3)
        n = (30, 21, 14, 9)[self.lod]
        ease = 0.902 if skinny else 0.967 + 0.117 * cos(self.s)
        long = self.style == 0 and skinny
        for k, j in ((1, 0), (-1, OTHER)):
            start, elbow, wrist = (side(q, k) for q in (F.shoulder, F.elbow, F.wrist))
            upper = np.linspace(-0.31, 1.237, (20, 15, 12, 8)[self.lod])
            phase = self.offset + k * 3.117
            profile = np.interp(
                upper,
                [-0.31, -0.226, 0.0, 0.271, 0.461, 0.72, 0.93, 1.137, 1.237],
                [0.025, 0.069, 0.096, 0.097, 0.083, 0.078, 0.073, 0.067, 0.028],
            )
            profile = profile * ease + 0.0061 * np.sin(upper * 29.12 + phase) * ramp(
                -0.19, 0.41, upper
            )
            a = 0.319 if rolled else 0.921
            low = np.linspace(-0.183, a + 0.046, (17, 13, 10, 7)[self.lod])
            r = np.interp(
                low,
                [-0.183, -0.09, 0.18, 0.39, 0.61, 0.77, 0.94, 1.0],
                [0.036, 0.068, 0.071, 0.064, 0.061, 0.063, 0.036, 0.027],
            )
            if long:
                r += 0.029 * ramp(0.21, 0.629, low) * ramp(0.911, 0.722, low)
            r += 0.0057 * np.sin(32.4 * low + phase)
            a0 = sweep(start, elbow, np.column_stack((upper, profile)), n, 0.0054, phase)
            a1 = sweep(elbow, wrist, np.column_stack((low, r)), n, 0.0052, phase)
            for layer in (a0, a1):
                p = layer.data[:, :3]
                d = (p - elbow) @ unit(wrist - start)
                w = blend(ARM + j, FOREARM + j, ramp(-0.077, 0.063, d))
                high = ramp(0.047, -0.053, (p - start) @ unit(elbow - start))
                w[:, ARM + j] -= high * 0.561
                w[:, COLLAR + j] += high * 0.561
                self.put(self.dress, layer, w)
            r0 = 0.077 if rolled else 0.052
            band = [
                (a - 0.141, r0 - 0.007),
                (a - 0.123, r0 + 0.004),
                (a - 0.067, r0 + 0.003),
                (a - 0.029, r0 + 0.001),
                (a + 0.011, r0 + 0.002),
                (a + 0.049, r0 - 0.014),
                (a + 0.051, r0 - 0.029),
            ]
            ring = sweep(elbow, wrist, band if self.near else band[::2], n, 0.0023, k)
            self.put(self.mantle, ring, FOREARM + j)
            if self.near:
                for i in (1, 4):
                    self.put("twine", trim(ring, n, i, 0.0034), FOREARM + j)
                if self.female and self.s % 3:
                    ring = sweep(
                        elbow,
                        wrist,
                        [(0.986, 0.038), (0.993, 0.04), (1.019, 0.04), (1.021, 0.034)],
                        n,
                    )
                    self.put("brass", ring, FOREARM + j)

    def sandals(self):
        if self.kneel:
            return
        whole = bare(self.actor, self.lod, grip=False)
        foot = whole.data[:, 1] < 0.313
        self.put("skin", select(whole, foot[whole.indices].any(axis=1)), None)
        for k, j in ((1, 0), (-1, OTHER)):
            self.put("hide", shoe(k, self.lod, j)[0], None)
            for q in (
                [
                    [0.077, 0.003, 0.164],
                    [0.061, 0.044, 0.18],
                    [0.028, 0.065, 0.201],
                    [0.001, 0.053, 0.224],
                    [-0.029, 0.014, 0.235],
                ],
                [
                    [-0.079, 0.004, 0.193],
                    [-0.061, 0.068, 0.201],
                    [-0.028, 0.066, 0.181],
                    [-0.013, 0.054, 0.143],
                    [-0.003, 0.009, 0.124],
                ],
            ):
                p = v(q) * v([1.0, 1.0, k])
                self.line("hide", p, 0.0096, FOOT + j, 5)
            self.bead("bronze", (0.016, 0.061, k * 0.205), (0.009, 0.007, 0.012), FOOT + j, n=7)

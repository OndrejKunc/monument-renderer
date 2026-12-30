"""The timber biplane from What Comes After Us, refitted for two flying sets.

Adapted from craft_wing.py and craft_flight.py in our earlier film. The
carrier has a strengthened upper wing with a flush walking beam. Its sister
has the original washout and moves independently. Both use a simplified
cockpit and camera-appropriate sampling of the same physical sections.
"""

from dataclasses import dataclass
from functools import lru_cache
from math import cos, pi, sin, sqrt, tau

import numpy as np
from monument.geometry import (
    ball,
    black,
    bronze,
    drum,
    gold,
    gun,
    mat,
    rim,
    steel,
    surface,
)
from monument.space import I, S, T, X, Y, Z, bar, series, smooth, unit, v
from scipy.interpolate import PchipInterpolator

from history_craft import standard

LINEN = mat("deb680", 0.013, 0.632, 0.0, 0.08, 226, 1.0)
CORDED = mat("c5955c", 0.013, 0.653, 0.0, 0.09, 226, 0.0)
OLD_GOLD = mat("c78c42", 0.797, 0.276, 0.0, 0.117, 202)
WALNUT = mat("754125", 0.047, 0.397, 0.0, 0.087, 201)
SPRUCE = mat("ad6332", 0.043, 0.343, 0.0, 0.129, 201)
SILK = mat("e4b782", 0.027, 0.61, 0.0, 0.181, 203)
RED = mat("941d18", 0.021, 0.651, 0.0, 0.091, 203)
FLAG = mat("8d1816", 0.034, 0.697, 0.0, 0.117, 203)
STAY = mat("726b5d", 0.761, 0.313, 0.0, 0.091)
STRAP = mat("2a1c16", 0.111, 0.381, 0.0, 0.137)
BOOT = mat("1e3241", 0.587, 0.287, 0.0, 0.117)
FABRIC = mat("e4c187", 0.012, 0.68, 0.0, 0.13, 203)
ENAMEL = mat("143044", 0.41, 0.32, 0.0, 0.14, 202)
BAND = mat("912e17", 0.08, 0.55, 0.0, 0.18)
RUBBER = mat("1e1917", 0.091, 0.617, 0.0, 0.141)
BURNISHED = mat("928575", 0.84, 0.231, 0.0, 0.113, 202)


def flight_deck(s):
    # A scarf in the slipstream and a dark goggled head above the cockpit rim.
    s.add(ball(24, 8), T(0.0, 0.438, -0.218) @ S(0.311, 0.074, 0.486), black)
    s.add(rim(0.093, 36, 6), T(0.0, 0.468, -0.218) @ S(0.287, 0.237, 0.416), STRAP)
    s.add(ball(14, 7), T(0.0, 0.533, -0.326) @ S(0.194, 0.216, 0.147), STRAP)

    def line_of_sight(c):
        rise = smooth(0.56, 0.799, c.u)
        return T(0.0, 0.652, -0.317) @ Y(-0.723 * rise) @ X(-0.19 * rise + 0.061 * cos(9.0 * c.u))

    with s.scope(line_of_sight):
        s.add(ball(18, 9), T(0.0, 0.113, 0.0) @ S(0.113, 0.149, 0.133), WALNUT)
        s.add(ball(18, 9), T(0.0, 0.14, -0.017) @ S(0.124, 0.139, 0.144), STRAP)
        for k in (-1, 1):
            s.cyl((k * 0.114, 0.106, -0.021), 0.053, 0.037, BOOT, Z(pi / 2.0), n=11)
            s.cyl((k * 0.131, 0.106, -0.021), 0.039, 0.014, OLD_GOLD, Z(pi / 2.0), n=9)
            s.add(ball(10, 6), T(0.062 * k, 0.129, 0.117) @ S(0.054, 0.039, 0.037), BOOT)
            s.add(
                rim(0.147, 13, 4),
                T(0.062 * k, 0.129, 0.131) @ X(pi / 2) @ S(0.051, 0.051, 0.041),
                OLD_GOLD,
            )
    s.add(ball(14, 7), T(0.0, 0.649, -0.349) @ S(0.146, 0.051, 0.152), RED)
    # A red scarf draws out the path of the companion's turn. The pilot
    # looks out to port and tips a gloved hand to the walker as they pass.
    standard(
        s,
        T(-0.063, 0.698, -0.389) @ Y(-pi / 2.0) @ Z(-0.113) @ X(0.391),
        (1.197, 0.113),
        "b82615",
        4,
        seed=961,
        detail=0.571,
    )
    elbow = v([-0.254, 0.163, 0.025])

    def reach(c):
        rise = smooth(0.56, 0.781, c.u)
        return T(-0.131, 0.576, -0.346) @ Z(0.64 * (1.0 - rise) + 0.041 * sin(c.local * 13.0))

    def wave(c):
        rise = smooth(0.601, 0.822, c.u)
        swing = 0.118 + 0.379 * sin((c.u - 0.766) * 34.1)
        return T(elbow) @ Z(-1.046 * (1.0 - rise) + rise * swing)

    with s.scope(reach):
        s.link((0.0, 0.0, 0.0), elbow, 0.067, STRAP, n=9)
        s.add(ball(11, 7), T(elbow) @ S(0.066), STRAP)
        with s.scope(wave):
            s.cyl((0.0, 0.112, 0.0), 0.059, 0.238, STRAP, n=9)
            s.cyl((0.0, 0.211, 0.0), 0.062, 0.037, BOOT, n=9)
            s.cyl((0.0, 0.222, 0.0), 0.063, 0.011, OLD_GOLD, n=9)
            s.add(ball(13, 7), T(y=0.273) @ Y(-0.311) @ S(0.056, 0.067, 0.039), STRAP)
            for i, reach_y in enumerate((0.362, 0.387, 0.396, 0.384)):
                dx = 0.027 * (i - 1.5)
                s.link((dx, 0.296, 0.0), (1.386 * dx, reach_y, 0.013), 0.014, STRAP, n=6)
            s.link((0.031, 0.247, 0.029), (0.084, 0.319, 0.047), 0.021, STRAP, n=7)


def rotate(point, direction, angle):
    """Rotation about the actual pin line. Both endpoints remain invariant."""
    x, y, z = unit(direction)
    skew = v([[0.0, -z, y], [z, 0.0, -x], [-y, x, 0.0]])
    m = I.copy()
    m[:3, :3] += sin(angle) * skew + (1.0 - cos(angle)) * (skew @ skew)
    m[:3, 3] = point - m[:3, :3] @ point
    return m


def move(m, p):
    return m[:3, :3] @ p + m[:3, 3]


def controls(u):
    # The pilot leads the rolling acceleration, pulls back through the
    # turn, then checks the bank with the opposite aileron.
    bank = 0.173 * sin(1.34 * pi * u + 0.363) + 0.031 * sin(7.31 * u - 0.27)
    pitch = 0.061 + 0.127 * sin(1.09 * pi * u - 0.197)
    yaw = 0.046 + 0.089 * sin(0.971 * pi * u - 0.013) - 0.023 * smooth(0.691, 0.976, u)
    return bank, pitch, yaw


def eyelet(s, point, size=0.017):
    s.add(ball(11, 7), T(point) @ S(size), gun)
    s.add(
        drum(10, 0.073),
        T(point) @ Z(pi / 2.0) @ S(size * 0.441, size * 2.35, size * 0.441),
        OLD_GOLD,
    )


def brace(s, a, b, r=0.0043):
    """Stainless cable with slim screw tensioners and swaged end fittings."""
    a, b = v(a), v(b)
    length = np.linalg.norm(b - a)
    s.link(a, b, r, STAY, 8)
    for p, q in ((a, b), (b, a)):
        d = (q - p) / length
        s.link(p, p + 0.057 * d, r * 2.73, gun, 9)
        s.link(p + 0.057 * d, p + 0.131 * d, r * 2.03, OLD_GOLD, 7)
        s.link(p + 0.128 * d, p + 0.149 * d, r * 2.36, steel, 7)


def pull(s, source, target, r=0.0047):
    """The target travels with the control horn, the fairlead stays fixed."""
    if not callable(source):
        p = v(source)
        source = lambda c: p

    def cable(c):
        return bar(source(c), target(c), r)

    s.add(drum(7, 0.0), cable, STAY)


def strut(s, a, b, width=0.061, depth=0.104):
    """Streamlined ash interplane strut with brass-bound ferrules."""
    d = unit(b - a)
    m = bar(a, b)
    # Fifteen percent thicker on the nose. All long grain follows the spar.
    t = np.linspace(0.0, tau, 22, endpoint=False)[None, :]
    u = v([-0.5, -0.439, -0.31, 0.0, 0.31, 0.439, 0.5])[:, None]
    x = 0.5 * width * np.cos(t) * (1.0 + 0.139 * np.sin(t)) * (1.0 - 0.39 * u * u)
    z = -0.5 * depth * np.sin(t)
    s.add(surface(x, u, z, closed=True), m, WALNUT)
    for p, sign in ((a, 1.0), (b, -1.0)):
        off = d * sign
        s.add(ball(11, 5), T(p) @ S(0.057, 0.014, 0.077), BOOT)
        s.add(
            drum(11, 0.063),
            bar(p - 0.011 * off, p + 0.093 * off, 0.52 * width, 0.564 * depth),
            steel,
        )
        for h in (0.014, 0.081):
            s.add(
                drum(11, 0.027),
                bar(p + (h - 0.005) * off, p + (h + 0.005) * off, 0.536 * width, 0.577 * depth),
                OLD_GOLD,
            )
        s.cyl(p + 0.053 * off, 0.011, width + 0.013, gun, Z(pi / 2.0), n=9)


@dataclass(frozen=True)
class Plane:
    half: float
    y: float
    z: float
    chord: float = 1.773
    ribs: int = 17
    tail: bool = False
    carrier: bool = False

    @property
    def axis(self):
        return self.z - (0.113 if self.tail else 0.361)

    @property
    def ends(self):
        if self.tail:
            return 0.243, self.half * 8.0 / 9.0
        return self.half * 8.0 / self.ribs, self.half * 16.0 / self.ribs

    def span(self, x):
        r = np.abs(x) / self.half
        start = 0.591 if self.tail else 0.824
        tip = np.clip((r - start) / (1.0 - start), 0.0, 1.0)
        width = self.chord * (1.0 - 0.083 * r) * np.sqrt(np.maximum(0.000003, 1.0 - tip**2))
        centre = self.z + (0.227 if self.tail else 0.111) * (1.0 - r)
        return r, width, centre

    def cut(self, x, margin=0.0):
        _, width, centre = self.span(x)
        return 0.5 + (centre - self.axis + margin) / width

    def rib(self, x):
        return x * self.ribs / self.half

    def section(self, x, t, face):
        """Camber, thickness, conical washout and sag of the two linen skins."""
        r, width, centre = self.span(x)
        u = np.clip(np.asarray(t), 0.0, 1.0)
        z = centre + width * (0.5 - u)
        if self.tail:
            camber = 0.012 * u * (1.0 - u)
            twist = 0.021
            thick = 0.061
            rise = self.y + 0.009 * np.abs(x)
        else:
            camber = (0.176 - 0.033 * r) * u * (1.0 - u) * (1.13 - 0.27 * u)
            twist = 0.072 - 0.039 * r
            thick = 0.093 - 0.019 * r
            rise = self.y + 0.037 * np.abs(x)
        # A rounded nose and a finite stitched trailing edge. Ease the
        # centreline into a straight hinge pin at the articulating seam.
        h = 0.2969 * np.sqrt(u) - u * (0.126 + u * (0.3516 - u * (0.2843 - 0.1015 * u)))
        height = rise + width * (camber + twist * (0.5 - u))
        joint = self.pin(x)[..., 1]
        height += np.exp(-(((z - self.axis) / 0.103) ** 2)) * (joint - height)
        sag = 0.0037 * np.sin(pi * self.rib(x)) ** 2 * np.sin(pi * u) ** 2
        y = height + face * width * (5.0 * thick * h - sag)
        if self.carrier and face > 0.0:
            # A reinforced, level tread along the main spar of our camera ship.
            factor = np.clip((0.49 - abs(z - 0.926)) / 0.283, 0.0, 1.0) * np.clip(
                (4.974 - abs(x)) / 0.351, 0.0, 1.0
            )
            y = y + (1.5743 - y) * factor * factor * (3.0 - 2.0 * factor)
        return np.stack(np.broadcast_arrays(x, y, z), axis=-1)

    def pin(self, x):
        y = (
            (self.y - 0.003 + 0.009 * np.abs(x))
            if self.tail
            else (self.y + 0.021 + 0.037 * np.abs(x))
        )
        return np.stack(np.broadcast_arrays(x, y, self.axis), axis=-1)

    def hinge(self, k, c):
        lo, hi = self.ends
        r = self.pin(k * lo)
        axis = self.pin(k * hi) - r
        bank, pitch, _ = controls(c.u)
        # The paired lower wing is driven by the upper horn. The up-going
        # surface travels further to counter the extra drag on the other side.
        ratio = 0.857 if self.y < 0.0 else 1.0
        angle = ratio * bank * (1.0 + 0.13 * k * np.tanh(bank * 23.0)) - 0.016 * k
        return rotate(r, axis, k * pitch if self.tail else angle)

    def cloth(self, s, x, part):
        # A local half-cosine sampling concentrates strands at the leading
        # edge. Close both lips of every real gap with a separate cut edge.
        x = x[:, None]
        lo = self.cut(x, 0.011) if part == 2 else 0.0
        hi = self.cut(x, -0.011) if part == 1 else 1.0
        t = np.linspace(0.0, pi, 11 if part == 2 else (29 if self.carrier else 17))[None, :]
        u = lo + (hi - lo) * (0.5 - 0.5 * np.cos(t))
        uv = np.stack(np.broadcast_arrays(self.rib(x), u), axis=-1)
        top = self.section(x, u, 1.0)
        bottom = self.section(x, u, -1.0)
        for pts, flip in [(top, True), (bottom, False)]:
            s.add(surface(*np.moveaxis(pts, -1, 0), uv=uv, flip=flip), I, LINEN)
        for i in [0, -1]:
            for a, b in [(top[i], bottom[i]), (top[:, i], bottom[:, i])]:
                if np.max(np.abs(a - b)) < 1e-7:
                    continue
                side = np.stack((a, b), axis=0)
                s.add(surface(*np.moveaxis(side, -1, 0)), I, CORDED)
        if part != 2:
            s.pipe((top[:, 0] + bottom[:, 0]) * 0.5, 0.0113, SPRUCE, n=9)
        if part != 1:
            s.pipe((top[:, -1] + bottom[:, -1]) * 0.5, 0.0071, WALNUT, n=8)
        if part in (1, 2):
            edge = -1 if part == 1 else 0
            s.pipe(top[:, edge], 0.0043, STRAP, n=6)
            s.pipe(bottom[:, edge], 0.0043, STRAP, n=6)

    def panel(self, s, a, b, part):
        count = round(abs(b - a) * self.ribs * (6 if self.carrier else 3) / self.half) + 5
        if abs(b) > 0.99 * self.half:
            # Ease into the circular end cap.
            x = a + (b - a) * np.sin(np.linspace(0.0, 0.5 * pi, count))
        else:
            x = np.linspace(a, b, count)
        if x[-1] < x[0]:
            x = x[::-1]
        self.cloth(s, x, part)

    def halfplane(self, s, k):
        lo, hi = self.ends
        start = 0.0 if not self.tail else 0.151
        # Clear the rudder through the full elevator travel.
        self.panel(s, k * start, k * lo, 1 if self.tail else 0)
        self.panel(s, k * lo, k * hi, 1)
        self.panel(s, k * hi, k * self.half, 0)
        for x in k * np.linspace(lo + 0.094, hi - 0.103, 4):
            p = self.pin(x)
            axis = unit(self.pin(x + 0.01) - p)
            for i in [-1, 0, 1]:
                a = p + (0.031 * i - 0.014) * axis
                b = p + (0.031 * i + 0.014) * axis
                s.link(a, b, 0.0163, OLD_GOLD if i == 0 else gun, n=9)
            # Hinge straps touch the stitched outer skin on both faces.
            u = self.cut(x)
            for sign in (-1.0, 1.0):
                end = self.section(x, u - 0.061, sign)
                s.link(p, end, 0.0094, gun, 7)
                s.add(ball(9, 7), T(end) @ S(0.009, 0.006, 0.009), OLD_GOLD)

        def travel(c):
            return self.hinge(k, c)

        with s.scope(travel):
            self.panel(s, k * (lo + 0.011), k * (hi - 0.013), 2)
            x = k * (lo + 0.174)
            foot = self.pin(x) + v([0.0, 0.0, -0.116])
            for side in (-1.0, 1.0):
                tip = foot + v([0.0, 0.143 * side, -0.053])
                s.beam(foot, tip, 0.019, 0.029, BOOT)
                s.link(foot + v([0.0, 0.0, -0.107]), tip, 0.007, steel, 7)
                eyelet(s, tip)

        def horn(side):
            target = foot + v([0.0, 0.143 * side, -0.053])
            return lambda c: move(travel(c), target)

        return horn


def wings(s, carrier=False):
    bottom = Plane(4.77, -0.12, 0.44)
    top = Plane(5.13, 1.28, 0.84, carrier=carrier)
    for k in (-1.0, 1.0):
        lower = bottom.halfplane(s, k)
        upper = top.halfplane(s, k)
        # The lower bellcrank sends the pilot's input to the upper plane.
        pull(s, lower(1.0), upper(-1.0), 0.0081)
        lead = v([k * 0.294, -0.201, 0.13])
        eyelet(s, lead)
        pull(s, lead, lower(-1.0), 0.0063)
        for chord in (0.221, 0.653):
            track = []
            for j, (xb, xt) in enumerate(((0.319, 0.884), (1.964, 2.112), (3.928, 4.224))):
                a = bottom.section(xb * k, chord, 1.0)
                b = top.section(xt * k, chord, -1.0)
                if j == 0:
                    a = v([xb * k, 0.321, 0.481 + (1.0 - chord) * 0.837])
                strut(s, a, b)
                track.append((a, b))
            for j in (0, 1):
                a, b = track[j]
                p, q = track[j + 1]
                brace(s, a, q)
                brace(s, b, p)
            if chord < 0.5:
                front = track
            else:
                for (a, b), (p, q) in zip(front, track):
                    brace(s, a, q, 0.0037)
                    brace(s, b, p, 0.0037)


def fin(s):
    """Fixed fin and pintle-hung rudder."""
    place = T(0.0, 0.47, -4.05) @ Z(pi / 2.0)
    pin = 0.433
    heights = np.linspace(-0.71, 0.817, 42)[:, None]
    t = np.linspace(0.0, tau, 24, endpoint=False)[None, :]
    edge = np.clip((np.abs(heights - 0.067) - 0.439) / 0.339, 0.0, 1.0)
    radius = np.sqrt(np.maximum(0.001, 1.0 - edge * edge))
    leading = pin - 0.013
    trailing = leading - 1.071 * radius
    span = 0.5 * (leading - trailing)
    z = leading + span * (np.cos(t) - 1.0)
    w = 0.047 * radius * np.sin(t) * (1.0 + 0.481 * np.cos(t))
    rudder = surface(heights, w, z, closed=True, flip=True)
    fixed = np.linspace(-0.409, 0.787, 32)[:, None]
    width = 0.41 * (1.0 - np.clip((fixed + 0.39) / 1.21, 0.0, 1.0) ** 1.31) ** 0.771 + 0.009
    forward = surface(
        fixed,
        0.043 * np.sin(t) * np.sqrt(width / 0.41),
        pin + 0.016 + width * (0.5 + 0.5 * np.cos(t)),
        closed=True,
        flip=True,
    )

    def pivot(c):
        return place @ T(z=pin) @ X(controls(c.u)[2]) @ T(z=-pin)

    with s.scope(place):
        s.add(forward, I, RED)
        for i in [0, -1]:
            x = fixed[i, 0]
            w = width[i, 0]
            m = T(x, 0.0, pin + 0.016 + 0.5 * w) @ S(0.004, 0.043 * sqrt(w / 0.41), 0.5 * w)
            s.add(ball(15, 6), m, RED)
        s.link((-0.536, 0.0, pin), (0.784, 0.0, pin), 0.014, WALNUT, 9)
        for h in [-0.491, -0.236, 0.167, 0.637, 0.733]:
            s.cyl((h, 0.0, pin), 0.021, 0.067, OLD_GOLD, Z(pi / 2.0), n=11)
    with s.scope(pivot):
        s.add(rudder, I, FLAG)
        path = np.stack((heights[:, 0], np.zeros(len(heights)), trailing[:, 0]), axis=-1)
        s.pipe(path, 0.0081, STRAP, n=8)
        # Clear the elevator gap with the rudder posts and horn.
        for k in (-1.0, 1.0):
            end = v([-0.517, k * 0.193, 0.274])
            s.beam((-0.517, 0.0, 0.261), end, 0.021, 0.027, BOOT)
            s.link((-0.517, 0.0, 0.123), end, 0.0084, steel, 8)
            eyelet(s, end)
        # Narrow stitched tapes follow the padding on both sides.
        for h in (-0.511, -0.341, -0.178, 0.679):
            edge = np.clip((abs(h - 0.067) - 0.439) / 0.339, 0.0, 1.0)
            r = sqrt(max(0.001, 1.0 - edge * edge))
            a = t[0]
            seam = np.stack(
                (
                    h + 0.0 * a,
                    0.047 * r * np.sin(a) * (1.0 + 0.481 * np.cos(a)),
                    leading + 0.5355 * r * (np.cos(a) - 1.0),
                ),
                axis=-1,
            )
            s.pipe(seam, 0.0027, STRAP, n=5)
    for k in (-1.0, 1.0):
        end = v([-0.517, -k * 0.193, 0.274])
        fairlead = v([k * 0.281, 0.017, -1.47])
        eyelet(s, fairlead, 0.0143)
        pull(s, fairlead, lambda c, end=end: move(pivot(c), end))
    return move(place, v([0.639, 0.0, pin]))


def empennage(s):
    top = fin(s)
    stabilizer = Plane(1.82, 0.169, -3.93, 1.141, 9, True)
    for k in (-1.0, 1.0):
        horn = stabilizer.halfplane(s, k)
        shoulder = stabilizer.section(k * 1.336, 0.377, 1.0)
        eyelet(s, shoulder, 0.0163)
        brace(s, top, shoulder, 0.0047)
        brace(s, (k * 0.069, 0.013, -3.379), shoulder, 0.0041)
        for side in (-1.0, 1.0):
            p = v([k * 0.267, 0.113 + side * 0.141, -1.47])
            eyelet(s, p, 0.014)
            pull(s, p, horn(side))
    # The central spar bridges the two roots ahead of the rudder post.
    s.add(ball(39, 17), T(0.0, 0.181, -3.394) @ S(0.316, 0.023, 0.214), SILK)
    s.link((-0.174, 0.181, -3.41), (0.174, 0.181, -3.41), 0.021, WALNUT, n=9)
    # A bent ash shoe bears the tail. A fixed steel stirrup on the keel
    # carries the spring clear of the lower edge of the moving rudder.
    foot = v([0.0, -0.087, -3.19])
    heel = v([0.0, -0.361, -3.741])
    pivot = v([0.0, -0.439, -3.796])
    s.link(foot, heel, 0.037, WALNUT)
    s.link((0.0, 0.041, -3.523), heel, 0.023, steel)
    s.link(heel, pivot, 0.031, gun)
    u = np.linspace(0.0, 1.0, 37)
    path = v([u * 0.0, -0.437 - 0.141 * u - 0.041 * np.sin(1.35 * pi * u), -3.791 - 0.647 * u]).T
    s.pipe(path, 0.0413, WALNUT, 11)
    s.pipe(path + v([0.0, -0.029, 0.0]), 0.0163, steel, 9)
    s.cyl(pivot, 0.057, 0.091, BOOT, Z(pi / 2), n=17)
    s.cyl(pivot, 0.024, 0.104, OLD_GOLD, Z(pi / 2), n=9)
    a = np.linspace(0.0, 14 * pi, 213)
    line = np.linspace(heel, path[26], len(a))
    s.pipe(line + v([0.031 * np.cos(a), 0.029 * np.sin(a), -0.013 * np.sin(a)]).T, 0.0071, gun, 7)


STATIONS = v(
    [
        (-3.607, 0.047, 0.124, 0.147),
        (-3.44, 0.099, 0.156, 0.127),
        (-3.12, 0.153, 0.213, 0.093),
        (-1.6, 0.274, 0.332, 0.083),
        (-0.92, 0.337, 0.378, 0.087),
        (-0.33, 0.396, 0.408, 0.081),
        (0.45, 0.422, 0.423, 0.053),
        (1.12, 0.461, 0.465, 0.06),
        (1.66, 0.47, 0.475, 0.062),
    ]
)
PROFILE = PchipInterpolator(STATIONS[:, 0], STATIONS[:, 1:])


def section(z, a, rise=0.0):
    w, h, mid = np.moveaxis(PROFILE(z), -1, 0)

    def power(x):
        return np.sign(x) * np.abs(x) ** 0.72

    x = (w + rise) * power(np.cos(a))
    y = mid + (h + rise) * power(np.sin(a))
    return np.stack(np.broadcast_arrays(x, y, z), axis=-1)


def body(s):
    around = np.linspace(-pi, pi, 48, endpoint=False)[None, :]
    for i, cloth in enumerate([WALNUT, BAND, FABRIC, FABRIC, ENAMEL, ENAMEL, ENAMEL, ENAMEL]):
        a, b = STATIONS[i : i + 2, 0]
        z = np.linspace(a, b, 9)[:, None]
        points = section(z, around)
        s.add(surface(*np.moveaxis(points, -1, 0), closed=True), I, cloth)
        for k in [0.0, pi]:
            for delta in [-0.301, 0.301]:
                theta = k + delta * cos(k)
                path = section(z[:, 0], theta, 0.002)
                s.pipe(path, 0.0107, OLD_GOLD if delta > 0 else WALNUT, n=7)
            if i >= 4:
                dots = section(np.linspace(a + 0.041, b - 0.041, 9), k + 0.213 * cos(k), 0.001)
                s.add(ball(7, 4), series(dots, 0.0061), OLD_GOLD)
    # Laced and stitched seams over the aft stringers. The front panels are
    # removable cowling cheeks retained with flush brass rivets.
    for i, z in enumerate(
        (-3.44, -3.12, -2.61, -2.08, -1.6, -1.137, -0.92, -0.81, -0.763, 0.393, 1.12, 1.47)
    ):
        arc = section(z, np.linspace(-pi, pi, 49), 0.0)
        s.pipe(
            arc,
            0.0091 if i in (0, 1, 6, 7, 8, 11) else 0.003,
            [
                OLD_GOLD,
                OLD_GOLD,
                WALNUT,
                WALNUT,
                WALNUT,
                WALNUT,
                OLD_GOLD,
                OLD_GOLD,
                OLD_GOLD,
                BOOT,
                BOOT,
                OLD_GOLD,
            ][i],
            8,
        )
        if i >= 6:
            pins = section(z, np.arange(30) * tau / 30, 0.007)
            s.add(ball(7, 4), series(pins, 0.0071), steel)
    for k in (0.0, pi):
        for j in range(7):
            z = 1.173 + 0.039 * j
            slot = section(z, -0.141 * cos(k) + k, 0.001)
            s.add(ball(17, 9), T(slot) @ X(-0.161) @ S(0.023, 0.081, 0.0147), gun)
            s.add(
                ball(19, 11),
                T(slot) @ T(0.013 * cos(k), 0.0, 0.007) @ X(-0.161) @ S(0.021, 0.079, 0.0113),
                ENAMEL,
            )
    # A continuous leather fillet joins the cockpit and the tail.
    z = np.linspace(-3.281, -0.757, 61)
    s.pipe(section(z, 0.5 * pi), 0.013, STRAP, n=11)
    empennage(s)
    flight_deck(s)


def gear(s):
    s.link((-0.987, -1.03, 1.0), (0.987, -1.03, 1.0), 0.041, steel)
    for k in (-1.0, 1.0):
        shoe = v([k * 0.714, -1.03, 1.0])
        for z in (-0.09, 1.417):
            start = v([k * 0.306, -0.164, z])
            strut(s, shoe, start, 0.067, 0.083)
            brace(s, start, (-k * 0.714, -1.03, 1.0))
        # Wrapped shock cords, split axle clamps and the spoke flanges.
        for x in np.linspace(0.636, 0.754, 8):
            s.hoop((k * x, -1.013, 1.0), 0.066, 0.009, STRAP, Z(pi / 2), n=19)
        with s.scope(T(k * 0.892, -1.03, 1.0) @ Z(pi * 0.5)):
            s.hoop((0, 0, 0), 0.337, 0.05, RUBBER, n=36)
            for radius, axial in ((0.377, 0.031), (0.386, 0.0), (0.377, -0.031)):
                s.hoop((0, axial, 0), radius, 0.0031, STRAP, n=32)
            for side in (-1.0, 1.0):
                s.hoop((0, side * 0.016, 0), 0.299, 0.014, steel, n=32)
                s.hoop((0, side * 0.011, 0), 0.281, 0.006, OLD_GOLD, n=32)
                s.cyl((0, side * 0.061, 0), 0.071, 0.009, BOOT, n=31)
                s.cyl((0, side * 0.111, 0), 0.039, 0.021, gun, n=8)
            s.cyl((0, 0, 0), 0.053, 0.22, gold)
            for i, a in enumerate(np.arange(32) * tau / 32.0):
                d = -1 if i % 2 else 1
                hub = v([0.063 * cos(a + 0.51 * d), 0.061 * d, 0.063 * sin(a + 0.51 * d)])
                toe = v([0.291 * cos(a), 0.011 * d, 0.291 * sin(a)])
                s.link(hub, toe, 0.0041, STAY, 6)
                s.add(ball(9, 5), T(toe) @ S(0.0077), OLD_GOLD)


@lru_cache(None)
def blade():
    x = np.linspace(0.022, 1.0, 61)[:, None]
    width = PchipInterpolator(
        [0.0, 0.14, 0.38, 0.77, 0.94, 1.0], [0.093, 0.064, 0.089, 0.111, 0.072, 0.00031]
    )(x)
    t = np.linspace(0, tau, 16, endpoint=False)[None, :]
    thick = np.minimum(0.04, width * 0.22 / x**0.32)
    twist = 0.21 + 0.79 * (1.0 - x) ** 2
    a, b = np.cos(t) * width, np.sin(t) * thick
    return surface(
        a * np.cos(twist) + b * np.sin(twist) + 0.046 * x**2,
        1.31 * x,
        -a * np.sin(twist) + b * np.cos(twist),
        closed=True,
    )


def motor(s, carrier):
    with s.scope(T(0, 0.061, 1.68)):
        s.cyl((0, 0, 0.072), 0.523, 0.397, BURNISHED, X(pi / 2), 96)
        for z in (-0.081, 0.18, 0.251):
            s.hoop((0, 0, z), 0.522, 0.016, gold, X(pi / 2))
        s.cyl((0, 0, 0.281), 0.476, 0.023, black, X(pi / 2))
        for a in np.arange(32) * tau / 32:
            with s.scope(Z(a)):
                s.cyl((0.0, 0.493, 0.276), 0.009, 0.013, gun, X(pi / 2.0), n=7)
                s.cyl((0.0, 0.526, 0.013), 0.009, 0.009, OLD_GOLD, n=9)
                if sin(a) < 0.0:
                    s.link((0.0, 0.521, 0.086), (0.0, 0.521, 0.137), 0.007, gun, 8)
        # A rotary: the full cylinder bank turns with the propeller. A
        # shared pose prevents relative phase drift during the shutter.
        # A small offset in revs keeps the two separate banks out of phase.
        with s.scope(lambda c: Z(c.local * 109.284 if carrier else 0.311 + c.local * 112.461)):
            for i in range(9):
                with s.scope(Z(tau * i / 9)):
                    s.cyl((0, 0.285, 0.346), 0.081, 0.339, gun, n=12)
                    for y in np.linspace(0.191, 0.427, 13):
                        s.cyl((0, y, 0.346), 0.098, 0.0097, steel, n=12)
                    s.cyl((0, 0.441, 0.346), 0.079, 0.024, OLD_GOLD, n=24)
                    s.link((0.065, 0.124, 0.41), (0.041, 0.413, 0.421), 0.011, bronze)
                    s.link((-0.057, 0.134, 0.429), (-0.034, 0.456, 0.416), 0.009, steel)
                    s.pipe(
                        [
                            [0.0, 0.121, 0.437],
                            [0.064, 0.171, 0.437],
                            [0.12, 0.293, 0.407],
                            [0.113, 0.393, 0.384],
                            [0.041, 0.435, 0.387],
                        ],
                        0.0113,
                        STRAP,
                        n=7,
                    )
            s.cyl((0, 0, 0.361), 0.164, 0.214, steel, X(pi / 2))
            with s.scope(T(0, 0, 0.53)):
                for a in (0.0, pi):
                    with s.scope(Z(a)):
                        wood = blade()
                        s.add(wood, I, SPRUCE)
                        # Follow one edge of the twisted section from the
                        # hub to the tip, staying on the same chord sample.
                        lead = wood.data.reshape(61, 16, 9)[:, 0, :3]
                        s.pipe(lead, 0.0051, bronze, 7)
                s.cyl((0, 0, 0), 0.127, 0.18, gold, X(pi / 2))
                s.hoop((0.0, 0.0, 0.093), 0.114, 0.011, steel, X(pi / 2), n=41)
                s.cyl((0, 0, 0.101), 0.059, 0.028, gun, X(pi / 2), n=8)
                for a in np.arange(8) * tau / 8:
                    s.cyl(
                        (0.094 * cos(a), 0.094 * sin(a), 0.097), 0.011, 0.023, steel, X(pi / 2), 8
                    )


def biplane(s, carrier=False):
    body(s)
    wings(s, carrier)
    gear(s)
    motor(s, carrier)

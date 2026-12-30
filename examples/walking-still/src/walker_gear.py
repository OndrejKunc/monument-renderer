"""Walking Still • repeated fittings in a joint's local frame."""

from collections import defaultdict
from math import cos, sin, tau

import numpy as np

from monument.geometry import Shape, ball, cube, drum, gridcols, join, ribbon, rim
from monument.space import I, T, S, X, Y, Z, bar, v
from walker_form import along


def basis(at, y, z=(0, 0, 1)):
    m = T(at)
    m[:3, :3] = along(y, z)
    return m


def plate(profile, y0, y1, arc, n=25, flip=False):
    """Feed a fitted strip (arc midpoint, arc radius) around local Y."""
    u = np.linspace(y0, y1, 9)[:, None]
    t = np.linspace(arc[0] - arc[1], arc[0] + arc[1], n)[None, :]
    q = profile(u, t)
    f = gridcols(n, len(u))
    return Shape(q, f if flip else f[:, ::-1])


class Fittings:
    """One indexed batch per finish per moving attachment."""

    def __init__(self, actor, bone, frame=I):
        self.actor, self.bone, self.frame = actor, bone, frame
        self.parts = defaultdict(list)

    def mesh(self, shape, surface, m=I):
        self.parts[surface].append(shape.place(m))

    def bar(self, p, q, radius, surface, n=10):
        self.mesh(drum(n, 0.04), surface, bar(p, q, radius))

    def cable(self, pts, radius, surface, n=8):
        self.parts[surface].append(ribbon(pts, radius, n))

    def stud(self, p, radius, surface, n=12):
        self.mesh(ball(n, max(5, n // 2)), surface, T(p) @ S(radius))

    def box(self, p, size, surface, tilt=I, bevel=0.13):
        self.mesh(cube(bevel, 1 if bevel < 0.045 else 2), surface, T(p) @ tilt @ S(size))

    def disk(self, p, r, h, surface, tilt=I, n=28):
        self.mesh(drum(n, 0.064), surface, T(p) @ tilt @ S(r, h, r))

    def hoop(self, p, r, wire, surface, tilt=I, n=36):
        self.mesh(rim(round(wire / r, 4), n, 7), surface, T(p) @ tilt @ S(r))

    def send(self):
        for material, shapes in self.parts.items():
            shape = join(*shapes).place(self.frame)
            self.actor.sew(shape, material, self.bone)
        self.parts.clear()


class Finish:
    def __init__(self, actor):
        m = actor.material
        self.black = m(130, "161e24", 0.52, 0.392, wear=0.275)
        self.ivory = m(131, "c0cacb", 0.48, 0.312, wear=0.113)
        self.ceramic = m(131, "e2ddcd", 0.37, 0.362, wear=0.094)
        self.steel = m(132, "526173", 0.894, 0.278, wear=0.233)
        self.silver = m(132, "b6c1ca", 0.887, 0.231, wear=0.151)
        self.copper = m(133, "bd733f", 0.885, 0.27, wear=0.14)
        self.gold = m(133, "e0b367", 0.87, 0.252, wear=0.113)
        self.blue = m(134, "6ecadf", 0.314, 0.217, 1.53, wear=0.056)
        self.amber = m(134, "ffb65f", 0.43, 0.234, 1.36, wear=0.057)
        self.denim = m(135, "293b50", 0.644, 0.36, wear=0.181)


def bearing(parts, centre, radius, finish, sign, ring=True, tilt=I):
    """A raised motor cartridge and split retaining ring. Axis is local ±Z."""
    k = sign
    r = radius
    c = v(centre)

    def p(depth):
        return c + tilt[:3, :3] @ v([0, 0, depth * k * r])

    yz = tilt @ X(k * np.pi * 0.5)
    layers = [
        (0.0, 1.0, 0.254, finish.black),
        (0.11, 0.916, 0.153, finish.silver),
        (0.219, 0.854, 0.13, finish.denim),
        (0.279, 0.689, 0.048, finish.copper),
        (0.305, 0.604, 0.19, finish.black),
        (0.41, 0.527, 0.104, finish.steel),
        (0.481, 0.367, 0.046, finish.silver),
        (0.5, 0.293, 0.051, finish.black),
        (0.528, 0.173, 0.035, finish.amber if ring else finish.blue),
    ]
    for depth, rad, height, material in layers:
        parts.disk(p(depth), rad * r, height * r, material, yz, n=32)
    parts.hoop(p(0.297), 0.781 * r, 0.027 * r, finish.blue if ring else finish.gold, yz)
    parts.hoop(p(0.45), 0.462 * r, 0.036 * r, finish.gold, yz)
    for i in range(10):
        a = i * tau / 10.0
        at = p(0.316) + tilt[:3, :3] @ v([cos(a) * r * 0.681, sin(a) * r * 0.681, 0])
        parts.disk(at, 0.047 * r, 0.057 * r, finish.black, yz, 6)
    for i in range(7):
        a = (i - 3) * 0.153
        at = p(0.262) + tilt[:3, :3] @ v([-cos(a) * r * 0.852, sin(a) * r * 0.852, 0])
        parts.box(at, (0.108 * r, 0.033 * r, 0.073 * r), finish.silver, tilt @ Z(-a), 0.03)

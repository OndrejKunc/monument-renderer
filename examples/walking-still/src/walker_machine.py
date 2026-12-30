"""An open load path from each toe to the upper cervical joint.

There is no underlying person inside these parts. Two femoral forks carry a
suspended pelvis. An articulated column, side stays and light costal arches
carry the shoulders, the lungs are empty space. Narrow hydraulic rams and
bundles of return tendons connect the joints. Every removable part is bound
to the original walker survey, so the step and the grip can continue.
"""

from math import cos, sin, pi, tau

import numpy as np
from scipy.interpolate import CubicSpline

from monument.geometry import ball, join, ribbon
from monument.space import T, S, X, Y, Z, v, unit
from walker_cloth import weights, trunk
from walker_form import (
    SPINE,
    PELVIS,
    CHEST,
    NECK,
    ARM,
    FOREARM,
    THIGH,
    SHIN,
    FOOT,
    TOE,
    COLLAR,
    OTHER,
    side,
    ramp,
)
from walker_gear import Fittings, basis
from walker_mesh import rings


class Materials:
    """Black-anodised fibre, ground titanium lips and dark copper windings."""

    def __init__(self, a):
        m = a.material
        self.black = m(130, "161921", 0.45, 0.392, wear=0.275)
        self.carbon = m(135, "262d37", 0.62, 0.35, wear=0.21)
        self.steel = m(132, "576370", 0.78, 0.311, wear=0.236)
        self.silver = m(132, "b6bfca", 0.85, 0.247, wear=0.151)
        self.ceramic = m(131, "c7bfad", 0.48, 0.342, wear=0.144)
        self.copper = m(133, "a95a32", 0.83, 0.327, wear=0.22)
        self.gold = m(133, "d69756", 0.82, 0.292, wear=0.172)
        self.blue = m(134, "87ddef", 0.241, 0.224, 1.485, wear=0.092)
        self.amber = m(134, "ffd491", 0.32, 0.224, 1.72, wear=0.074)


def curve(pts, n=23):
    return CubicSpline(np.linspace(0, 1, len(pts)), pts)(np.linspace(0, 1, n))


def release(g, at, t, span=0.191):
    """Assemble from distal to proximal, into the receding human surface."""
    with g.actor.changing(t, span, at):
        g.send()


def taper(g, points, width, depth, coat, normal=(0.0, 0.0, 1.0)):
    """Milled strut with elliptical section and rolled ends."""
    p = v(points)
    tangent = unit(np.gradient(p, axis=0))
    left = unit(np.cross(tangent, v(normal)))
    right = unit(np.cross(tangent, left))
    t = np.linspace(0.0, tau, 16, endpoint=False)[None, :, None]
    u = np.linspace(0.0, 1.0, len(p))

    def section(profile):
        return np.interp(u, np.linspace(0, 1, len(profile)), profile)[:, None, None]

    q = p[:, None, :] + section(width) * np.cos(t) * left[:, None, :]
    q += section(depth) * np.sin(t) * right[:, None, :]
    mesh = rings(q)
    if np.sum((mesh.data[:, :3] - np.repeat(p, 16, axis=0)) * mesh.data[:, 3:6]) < 0.0:
        mesh.data[:, 3:6] *= -1.0
    g.mesh(mesh, coat)


def bearing(g, f, p, r, k):
    """Side looking hollow motor, chamfer, two seals and radial lock screws."""
    p = v(p)
    axis = X(k * pi / 2)

    def face(z):
        return p + [0.0, 0.0, z * k * r]

    for depth, w, h, m in [
        (0.0, 1.01, 0.317, f.black),
        (0.157, 0.933, 0.147, f.steel),
        (0.228, 0.852, 0.046, f.silver),
        (0.275, 0.821, 0.092, f.carbon),
        (0.319, 0.641, 0.052, f.black),
        (0.342, 0.389, 0.072, f.copper),
        (0.384, 0.272, 0.052, f.black),
    ]:
        g.disk(face(depth), w * r, h * r, m, axis, n=24)
    g.hoop(face(0.336), 0.564 * r, 0.021 * r, f.gold, axis, 32)
    g.hoop(face(0.406), 0.216 * r, 0.022 * r, f.blue, axis, 28)
    for i in range(8):
        theta = i * pi / 4.0
        at = face(0.344) + v([cos(theta) * 0.722 * r, sin(theta) * 0.722 * r, 0.0])
        g.disk(at, r * 0.053, r * 0.064, f.silver, axis, 6)
    for i in range(8):
        theta = 0.084 * i + 0.174
        at = face(0.347) + v([cos(theta) * 0.474 * r, sin(theta) * 0.474 * r, 0.0])
        g.box(at, (0.081 * r, 0.043 * r, 0.024 * r), f.gold if i else f.amber, Z(theta), 0.03)


def pivot(actor, f, k, j, at, bone, radius, time):
    """A cross-pin with an open fork, dark rubber seals and an outer race."""
    p = side(at, k)
    g = Fittings(actor, bone + j, T(p))
    r = radius
    g.disk([0.0, 0.0, 0.0], 0.781 * r, 1.844 * r, f.carbon, X(pi / 2), 24)
    g.disk([0.0, 0.0, 0.0], 0.963 * r, 0.747 * r, f.black, X(pi / 2), 27)
    for d in (-1, 1):
        g.disk([0.0, 0.0, d * r * 0.574], 0.841 * r, 0.129 * r, f.copper, X(pi / 2), 20)
        g.disk([0.0, 0.0, d * r * 0.81], 0.872 * r, 0.351 * r, f.steel, X(pi / 2), 24)
    bearing(g, f, [0.0, 0.0, k * r * 0.964], r, k)
    g.hoop([0.0, 0.0, -k * r * 1.013], 0.627 * r, 0.031 * r, f.gold, X(pi / 2))
    release(g, p, time, 0.144)


def ram(g, f, start, end, r, invert=False):
    """Interleaved plunger, collet, polished rod and crimped copper hose."""
    a, b = (v(end), v(start)) if invert else (v(start), v(end))

    def at(t):
        return a + (b - a) * t

    g.bar(a, b, r * 0.63, f.silver, 13)
    for low, high, radius, mat in [
        (0.0, 0.077, 0.991, f.steel),
        (0.071, 0.613, 1.0, f.carbon),
        (0.107, 0.144, 1.024, f.copper),
        (0.544, 0.623, 1.092, f.steel),
        (0.62, 0.671, 0.957, f.black),
        (0.655, 0.682, 0.921, f.gold),
        (0.901, 1.0, 0.876, f.steel),
        (0.874, 0.914, 0.777, f.copper),
    ]:
        g.bar(at(low), at(high), r * radius, mat, 12)
    g.stud(a, r * 1.034, f.steel, 10)
    g.stud(b, r * 0.926, f.black, 10)


def section(actor, f, k, j, bone, start, end, width, time, span):
    """The two sides of each limb carry different loads. A fluted curved
    spar takes compression. A fluid system and braided cables act in tension.
    The central space is intentionally clear even when seen in profile.
    """
    top = side(start, k)
    bottom = side(end, k)
    m = basis(top, top - bottom)
    size = np.linalg.norm(top - bottom)
    g = Fittings(actor, bone + j, m)
    r = width
    leg = bone in (SHIN, THIGH)
    upper = bone in (ARM, THIGH)
    s = -1 if bone in (SHIN, ARM) else 1

    def point(u, x, z):
        return v([s * x * r, -u * size, k * z * r])

    # The rear spar and the front cylinder both split to meet the cross-pin.
    path = curve(
        [
            point(0.016, 0.0, 0.0),
            point(0.154, -0.621, 0.083),
            point(0.37, -0.738, 0.122),
            point(0.698, -0.547, 0.067),
            point(0.864, -0.41, 0.03),
            point(0.994, 0.0, 0.0),
        ],
        31,
    )
    taper(
        g,
        path,
        r * np.array([0.23, 0.318, 0.288, 0.224, 0.183, 0.193, 0.294, 0.237]),
        r * np.array([0.336, 0.387, 0.461, 0.383, 0.312, 0.301, 0.411, 0.351]),
        f.carbon,
    )
    st = np.linspace(0.0, 1.0, len(path))
    flank = path.copy()
    flank[:, 2] += (
        r * k * np.interp(st, [0.0, 0.22, 0.71, 0.89, 1.0], [0.302, 0.463, 0.311, 0.394, 0.337])
    )
    taper(
        g,
        flank,
        r * np.array([0.091, 0.284, 0.216, 0.188, 0.161, 0.216, 0.113]),
        r * np.array([0.052, 0.07, 0.041]),
        f.silver if upper else f.steel,
    )
    g.cable(flank + [r * 0.078 * s, 0.0, k * 0.043 * r], r * 0.034, f.black, 6)
    g.cable(flank[2:-6] + [-r * 0.081 * s, 0.0, k * 0.053 * r], r * 0.025, f.gold, 6)
    for h in (5, 8, 22, 25):
        g.stud(flank[h] + [0.0, 0.0, k * 0.063 * r], r * 0.054, f.black, 7)

    for d in (-1, 1):
        start = point(0.162, 0.586, 0.32 * d)
        end = point(0.874, 0.468, 0.268 * d)
        ram(g, f, start, end, 0.207 * r if upper else 0.193 * r, invert=d < 0)
        g.bar(point(0.034, 0.0, 0.347 * d), start, r * 0.224, f.steel)
        g.bar(end, point(0.966, 0.0, 0.327 * d), r * 0.177, f.carbon)
        g.bar(point(0.122, 0.405, 0.326 * d), point(0.183, -0.47, 0.252 * d), r * 0.093, f.steel)
        g.bar(point(0.877, 0.399, 0.27 * d), point(0.819, -0.41, 0.156 * d), r * 0.071, f.black)
    # Concentric wire ropes are swept independently to keep true gaps
    # between each strand, even in the closest view of the hand.
    count = 8 if leg else 6
    t = np.linspace(0.0, 1.0, 39)
    for i in range(count):
        theta = 2 * pi * i / count + t * (3.18 if upper else 5.84)
        dx = r * (0.098 * np.cos(theta) + 0.063 * np.sin(7.7 * t) - 0.078)
        dz = k * r * (0.46 + 0.098 * np.sin(theta) - 0.211 * t)
        p = np.stack((dx, -size * (0.061 + 0.881 * t), dz), axis=1)
        g.cable(p, r * 0.042, (f.copper, f.steel, f.gold, f.black)[i % 4], 6)
        if i == 0:
            g.cable(p + [0.0, 0.0, k * r * 0.184], r * 0.029, f.blue, 6)
    if leg:
        # A long exposed electrical coil against the back of the calf.
        t = np.linspace(0.0, 1.0, 181)
        x = s * r * (-0.934 + 0.078 * np.cos(t * 33.0 * pi))
        z = k * r * (-0.07 + 0.078 * np.sin(t * 33.0 * pi))
        g.cable(np.stack([x, -size * (0.183 + 0.325 * t), z], axis=1), r * 0.028, f.copper, 5)
    for sign in (-1, 1):
        for high in (False, True):
            t = 0.089 if high else 0.899
            end = 0.022 if high else 0.982
            yoke = [
                point(end, 0.0, 0.429 * sign),
                point(t, 0.164, 0.51 * sign),
                point(t + 0.057 * (1 if high else -1), 0.491, 0.363 * sign),
            ]
            g.cable(curve(yoke, 7), r * 0.081, f.silver, 8)
    release(g, bottom, time, span)


def scapula(actor, f, k, j):
    """Shoulder girdle between the spine and mobile upper arm."""
    a = actor.form
    g = Fittings(actor, COLLAR + j)
    pivot0 = side(a.shoulder, k)
    q = curve([[0.086, 1.319, 0.0], [0.089, 1.35, 0.052 * k], [0.045, 1.354, 0.129 * k], pivot0])
    taper(g, q, [0.017, 0.02, 0.014, 0.025], [0.012, 0.013, 0.021], f.steel, (0.0, 1.0, 0.0))
    g.cable(q + [0.0, 0.014, 0.0], 0.0032, f.ceramic)
    g.cable(q + [0.0, 0.012, 0.007 * k], 0.0016, f.copper)
    back = curve(
        [pivot0, [-0.072, 1.345, 0.141 * k], [-0.103, 1.316, 0.088 * k], [-0.083, 1.268, 0.021 * k]]
    )
    taper(g, back, [0.018, 0.021, 0.01, 0.014], [0.017, 0.02, 0.015], f.carbon, (0.0, 1.0, 0.0))
    g.cable(back + [-0.014, 0.009, 0.0], 0.0032, f.silver)
    low = [-0.087, 1.214, 0.073 * k]
    g.bar(pivot0, low, 0.012, f.steel)
    g.bar(low, back[-1], 0.0087, f.black)
    g.stud(low, 0.014, f.copper)
    release(g, pivot0, 124.44, 0.317)


def thorax(actor, f):
    """Nested open costal arches. Air and background pass between the blades.
    Upper ribs turn up into the clavicles. The last two end freely.
    """
    for level in range(7):
        y = 1.324 - level * 0.0334
        g = Fittings(actor, CHEST)
        for k in (-1, 1):
            tmax = pi if level < 5 else 2.376 - 0.436 * (level - 5)
            t = np.linspace(0.024, tmax, 33)
            sin0, cos0 = np.sin(t), np.cos(t)
            width = [0.126, 0.155, 0.16, 0.154, 0.144, 0.139, 0.126][level]
            depth = [0.083, 0.101, 0.117, 0.123, 0.119, 0.113, 0.1][level]
            x = 0.013 - depth * cos0
            z = k * (0.014 + 0.021 * cos0 + width * sin0)
            h = y - (0.017 + 0.0044 * level) * sin0**2 + 0.009 * cos0 - 0.029 * sin0 * cos0
            q = np.stack((x, h, z), axis=-1)
            w = [0.012, 0.014, 0.014, 0.012, 0.01, 0.009, 0.0078][level]
            taper(
                g,
                q,
                w * np.array([0.821, 1.0, 0.84, 0.591, 0.847, 0.982]),
                w * np.array([0.672, 0.54, 0.548, 0.702, 0.521]),
                f.carbon if level % 3 else f.steel,
                (0.0, 1.0, 0.0),
            )
            # Ground top edges, inset brass nerve on the outer face.
            normal = unit(np.stack([-cos0, 0.0 * t, k * sin0], axis=1))
            seam = q + w * 0.776 * normal
            g.cable(seam, 0.0027 if level < 4 else 0.0018, f.silver, 7)
            g.cable(seam + [0.0, -0.004, 0.0], 0.00132, f.gold if level % 2 else f.copper, 6)
            if level in (1, 4):
                g.cable(seam[3:17] + [0.0, 0.003, 0.0022 * k], 0.0012, f.blue, 5)
            g.stud(q[0], 0.0113, f.steel)
            g.stud(q[-1], 0.0091, f.copper)
            if level < 5:
                g.bar(q[-1], [0.116, y - 0.008, 0.0], 0.0087, f.carbon)
            for i in [3, 26, 29]:
                g.stud(seam[i] + normal[i] * 0.0021, 0.00275, f.black, 8)
        release(g, [0.0, y, 0.0], 123.836 + 1.57 * (y - 0.883), 0.213)
    g = Fittings(actor, CHEST)
    q = curve([[0.093, 1.338, 0.0], [0.119, 1.288, 0.0], [0.137, 1.213, 0.0], [0.106, 1.136, 0.0]])
    taper(g, q, [0.023, 0.024, 0.016, 0.009], [0.025, 0.021, 0.019, 0.016], f.black)
    g.cable(q + [0.015, 0.0, 0.0], 0.006, f.steel)
    for k in (-1, 1):
        g.cable(q + [0.01, 0.0, 0.016 * k], 0.0032, f.copper)
        g.cable(q[3:17] + [0.015, 0.0, 0.012 * k], 0.0017, f.blue)
    release(g, [0.0, 1.207, 0.0], 124.13, 0.284)
    # Suspended cardiac pump. Its ring looks forwards, not through the side.
    pump = v([0.061, 1.227, 0.037])
    g = Fittings(actor, CHEST, T(pump) @ Y(pi / 2))
    g.disk([0, 0, 0], 0.035, 0.051, f.carbon, X(pi / 2))
    for j in range(6):
        g.hoop([0, 0, 0.006 * j - 0.019], 0.035, 0.0023, f.copper, X(pi / 2))
    bearing(g, f, [0.0, 0.0, 0.024], 0.033, 1)
    g.cable(
        curve(
            [
                [0, 0, -0.013],
                [-0.027, 0.023, -0.031],
                [-0.028, 0.051, -0.011],
                [0.021, 0.089, -0.018],
                [0.032, 0.098, 0.019],
            ]
        ),
        0.0062,
        f.copper,
    )
    release(g, pump, 124.16, 0.268)


def column(actor, f):
    """Vertebrae and tendons use the existing spine bend weights."""
    t = np.linspace(0.0, 1.0, 62)
    sy = np.linspace(0.868, 1.379, len(t))

    def centre(y):
        return np.interp(
            y, [0.84, 0.951, 1.13, 1.268, 1.381], [-0.041, -0.056, -0.081, -0.079, -0.031]
        )

    def tube(q, r, m, t0=123.67):
        with actor.changing(t0, 0.39, (0.0, 0.85, 0.0)):
            trunk(actor, ribbon(q, r, 8), m)

    for j in range(11):
        angle = j * tau / 11.0 + 3.81 * t
        q = np.stack([centre(sy) + 0.023 * np.cos(angle), sy, 0.023 * np.sin(angle)], axis=1)
        tube(q, 0.0049, [f.carbon, f.copper, f.silver, f.steel][j % 4])
    for i, y in enumerate(np.linspace(0.881, 1.374, 15)):
        p = v([centre(y), y, 0.0])
        g = Fittings(actor, SPINE, T(p))
        r = 0.044 - 0.012 * ramp(0.971, 1.371, y)
        g.disk([0.0, 0.0, 0.0], r, 0.021, f.black, n=23)
        g.disk([0.0, 0.01, 0.0], r * 0.93, 0.006, f.steel, n=23)
        g.hoop([0.0, 0.011, 0.0], r * 0.947, 0.00161, f.gold, n=28)
        g.box([-0.746 * r, 0.0, 0.0], [0.031, 0.023, 0.039], f.steel, X(0.041))
        g.box([-r - 0.004, 0.0, 0.0], [0.011, 0.013, 0.026], f.carbon)
        g.box([-r - 0.01, 0.0, 0.0], [0.002, 0.005, 0.014], f.blue if i % 4 == 0 else f.copper)
        for k in (-1, 1):
            g.disk([0.0, 0.0, k * r * 0.871], 0.0096, 0.013, f.silver, X(pi / 2), 12)
            g.disk([0.0, 0.0, k * (r + 0.004)], 0.0061, 0.007, f.black, X(pi / 2), 12)
        with actor.changing(123.54 + 1.747 * (y - 0.86), 0.196, p):
            for m, shapes in g.parts.items():
                trunk(actor, join(*shapes).place(T(p)), m)
    # Two distinct tension fields enclose the open abdomen.
    for k in (-1, 1):
        for j in range(4):
            q = curve(
                [
                    [0.072 - j * 0.018, 0.878, 0.068 * k],
                    [0.059 - 0.013 * j, 0.988, (0.071 + j * 0.009) * k],
                    [0.068 - 0.009 * j, 1.068, (0.084 + 0.009 * j) * k],
                    [0.091 - 0.009 * j, 1.15, 0.095 * k],
                ],
                26,
            )
            tube(q, 0.0061 if j in (0, 3) else 0.0031, [f.carbon, f.copper, f.silver, f.steel][j])
        q = curve(
            [
                [-0.054, 0.899, 0.102 * k],
                [-0.039, 0.962, 0.076 * k],
                [-0.038, 1.056, 0.088 * k],
                [-0.057, 1.149, 0.122 * k],
            ]
        )
        tube(q, 0.0082, f.steel)
        tube(q + [0.007, 0.0, 0.006 * k], 0.0032, f.black)
        tube(q + [-0.006, 0.0, 0.007 * k], 0.0021, f.gold)
    g = Fittings(actor, PELVIS)
    a = actor.form
    for k in (-1, 1):
        end = side(a.hip, k)
        q = curve(
            [
                [0.046, 0.826, 0.0],
                [0.061, 0.841, 0.067 * k],
                end,
                [-0.038, 0.929, 0.118 * k],
                [-0.055, 0.938, 0.023 * k],
            ]
        )
        taper(
            g,
            q,
            [0.015, 0.026, 0.027, 0.014, 0.019],
            [0.014, 0.02, 0.023, 0.017, 0.017],
            f.steel,
            (1.0, 0.0, 0.0),
        )
        g.cable(q + [0.012, 0.006, 0.003 * k], 0.0031, f.gold)
        g.bar([-0.049, 0.899, 0], end, 0.024, f.black)
        g.bar([0.047, 0.847, 0], end, 0.014, f.carbon)
        g.bar([0.063, 0.882, 0.071 * k], end, 0.019, f.carbon)
        g.stud([0.063, 0.882, 0.071 * k], 0.0182, f.steel)
        g.bar([0.063, 0.882, 0.071 * k], [0.054, 0.844, 0], 0.013, f.silver)
    g.bar([0.048, 0.831, 0.0], [-0.05, 0.913, 0.0], 0.021, f.carbon)
    release(g, [0.0, 0.873, 0.0], 123.52, 0.279)


def neck(actor, f):
    """The natural jaw and the back of the neck meet a shallow split socket."""
    g = Fittings(actor, NECK)
    for h, r, l, m in [
        (1.37, 0.054, 0.041, f.carbon),
        (1.389, 0.056, 0.008, f.copper),
        (1.398, 0.062, 0.007, f.steel),
        (1.41, 0.078, 0.018, f.black),
        (1.417, 0.081, 0.008, f.gold),
        (1.425, 0.079, 0.011, f.steel),
    ]:
        g.mesh(ball(38, 13), m, T(0.008, h, 0.0) @ S(r, l, 0.985 * r))
    g.hoop([0.008, 1.418, 0.0], 0.081, 0.00198, f.gold)
    g.hoop([0.008, 1.412, 0.0], 0.079, 0.0016, f.blue)
    for k in (-1, 1):
        g.bar([0.027, 1.365, 0.044 * k], [0.017, 1.41, 0.051 * k], 0.009, f.silver)
        g.bar([0.027, 1.35, 0.044 * k], [0.027, 1.379, 0.044 * k], 0.012, f.black)
        for i in range(5):
            q = curve(
                [
                    [-0.02 + 0.009 * i, 1.406, 0.056 * k],
                    [-0.033 + 0.008 * i, 1.34, 0.073 * k],
                    [-0.011 + 0.008 * i, 1.303, 0.092 * k],
                ]
            )
            g.cable(q, 0.0031, f.copper if i == 2 else f.carbon)
    release(g, [0.0, 1.371, 0.0], 124.579, 0.227)


def feet(actor, f, k, j, t):
    """Split spring feet with four independent toe pads and a hollow arch."""
    a = actor.form
    frame = T(side(a.ankle, k) * [1, 0, 1]) @ Y(-a.foot_angle * k)
    g = Fittings(actor, FOOT + j, frame)
    for s in (-1, 1):
        q = curve(
            [
                [-0.043, 0.014, 0.02 * s],
                [-0.014, 0.067, 0.021 * s],
                [0.051, 0.065, 0.022 * s],
                [0.136, 0.023, 0.033 * s],
            ]
        )
        taper(g, q, [0.011, 0.016, 0.009, 0.007], [0.012, 0.012, 0.009], f.steel)
        g.cable(q + [0.0, 0.009, 0.008 * s], 0.0021, f.gold)
        g.bar([-0.036, 0.018, 0.02 * s], [0.042, 0.059, 0.02 * s], 0.0087, f.black)
        g.bar([0.015, 0.059, 0.023 * s], [0.119, 0.032, 0.026 * s], 0.0047, f.silver)
    g.box([-0.028, 0.012, 0.0], [0.069, 0.023, 0.074], f.black, bevel=0.23)
    g.box([-0.027, 0.023, 0.0], [0.063, 0.011, 0.068], f.carbon, bevel=0.17)
    g.bar([0.127, 0.026, -0.036], [0.127, 0.026, 0.036], 0.015, f.steel)
    release(g, side(a.ankle, k), t, 0.173)
    g = Fittings(actor, TOE + j, frame)
    for i in range(4):
        z = (i - 1.5) * 0.0219 * k
        length = 0.081 - 0.0071 * i
        c = [0.13 + 0.5 * length, 0.012, z]
        g.box(c, [length, 0.022, 0.0205], f.black, bevel=0.21)
        g.bar([0.121, 0.026, z], [0.133 + length, 0.019, z], 0.0079, f.carbon)
        g.bar([0.127, 0.033, z], [0.119 + length, 0.023, z], 0.0034, f.silver)
        g.disk([0.133, 0.023, z], 0.0113, 0.0089, f.copper, X(pi / 2), 12)
    release(g, side(a.toe, k), t - 0.04, 0.167)


def assemble(actor):
    from walker_hand import articulated

    a = actor.form
    f = Materials(actor)
    for k, j in [(1, 0), (-1, OTHER)]:
        wrist = 116.965 if k == 1 else 119.165
        articulated(actor, f, k)
        pivot(actor, f, k, j, a.wrist, FOREARM, 0.022, wrist - 0.19)
        section(actor, f, k, j, FOREARM, a.elbow, a.wrist, 0.044, wrist - 0.14, 0.181)
        pivot(actor, f, k, j, a.elbow, FOREARM, 0.034, wrist + 0.446)
        section(actor, f, k, j, ARM, a.shoulder, a.elbow, 0.051, wrist + 0.489, 0.211)
        pivot(actor, f, k, j, a.shoulder, ARM, 0.048, wrist + 1.146)
        scapula(actor, f, k, j)

        lag = 0.207 if k < 0 else 0.0
        feet(actor, f, k, j, 122.197 + lag)
        pivot(actor, f, k, j, a.ankle, SHIN, 0.032, 122.304 + lag)
        section(actor, f, k, j, SHIN, a.knee, a.ankle, 0.048, 122.33 + lag, 0.199)
        pivot(actor, f, k, j, a.knee, SHIN, 0.043, 122.804 + lag)
        section(actor, f, k, j, THIGH, a.hip, a.knee, 0.063, 122.873 + lag, 0.243)
        pivot(actor, f, k, j, a.hip, THIGH, 0.056, 123.459)
    column(actor, f)
    thorax(actor, f)
    neck(actor, f)
    from walker_muscle import rise

    rise(actor)

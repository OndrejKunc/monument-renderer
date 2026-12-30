"""The second and third stages of the mechanical walk.

The first steel frame is still articulated underneath. An opposing pair
of spiral tendons winds from the actual wrist, ankle and collar sockets.
After the viaduct a lighter set of ceramic vanes follows those bundles
up the body. The last row opens across the clavicles on the intake of
breath. All dimensions below are in metres, in the surveyed bind pose.
"""

from math import pi, tau

import numpy as np
from scipy.interpolate import PchipInterpolator

from monument.geometry import join
from monument.space import v, unit
from walker_cloth import trunk
from walker_form import ARM, FOREARM, SHIN, THIGH, CHEST, NECK, OTHER, side
from walker_gear import Fittings, basis
from walker_machine import curve
from walker_mesh import rings


class Finish:
    def __init__(self, actor):
        m = actor.material
        self.tow = m(135, "232b34", 0.561, 0.342, wear=0.114)
        self.satin = m(135, "4b565f", 0.587, 0.371, wear=0.099)
        self.ceramic = m(131, "ece4d3", 0.247, 0.287, wear=0.049)
        self.pearl = m(131, "a4b7c8", 0.537, 0.317, wear=0.091)
        self.thread = m(133, "bd6b40", 0.789, 0.257, wear=0.158)
        self.sun = m(133, "ebbe74", 0.767, 0.248, wear=0.134)
        self.hot = m(134, "ffb65c", 0.374, 0.217, 1.161, wear=0.029)
        self.cool = m(134, "86d6de", 0.216, 0.247, 1.372, wear=0.047)


def attach(g, origin, time, duration):
    """Use one growth radius across all finishes in this welded part.

    The light follows the displacement in the vertex pass. The remains
    on the scanner use these exact same parts and unmodified bind pose.
    """
    parts = [(m, join(*pieces).place(g.frame)) for m, pieces in g.parts.items()]
    extent = max(
        float(np.linalg.norm(mesh.data[:, :3] - origin, axis=1).max()) for _, mesh in parts
    )
    with g.actor.changing(time, duration, origin):
        for m, mesh in parts:
            coat = (*m[:8], 6.0, 1.0 / extent, *m[10:])
            if g.bone is None:
                trunk(g.actor, mesh, coat)
            else:
                g.actor.sew(mesh, coat, g.bone)
    g.parts.clear()


def fair(x, heights):
    return PchipInterpolator(np.linspace(0.0, 1.0, len(heights)), heights)(x)


def petal(g, path, out, width, depth, coat, edge=None, spine=None):
    """Closed lenticular cross section with a true bevel on each edge."""
    p = v(path)
    u = np.linspace(0.0, 1.0, len(p))
    tangent = unit(np.gradient(p, axis=0))
    left = unit(np.cross(out, tangent))
    normal = unit(np.cross(tangent, left))
    w = fair(u, width)[:, None]
    d = fair(u, depth)[:, None]
    t = np.arange(20) * tau / 20.0
    co = np.cos(t)[None, :, None]
    si = np.sin(t)[None, :, None]
    # The upper crown is broad and gently ridged. The back is hollowed.
    sx = np.sign(co) * np.abs(co) ** 0.812
    sy = np.sign(si) * np.abs(si) ** 0.717 * (0.923 + 0.111 * np.exp(-(((sx + 0.163) / 0.13) ** 2)))
    q = p[:, None] + sx * (w * left)[:, None] + sy * (d * normal)[:, None]
    piece = rings(q)
    if np.sum((piece.data[:, :3] - np.repeat(p, 20, axis=0)) * piece.data[:, 3:6]) < 0.0:
        piece.data[:, 3:6] *= -1.0
    g.mesh(piece, coat)
    if edge:
        g.cable((p + 0.916 * left * w + 0.573 * d * normal)[2:-2], 0.00136, edge, 6)
    if spine:
        g.cable((p - 0.295 * left * w + 1.033 * d * normal)[4:-5], 0.00123, spine, 6)


def winding(g, f, shape, arc, spread, turn, number):
    """Lay the copper tracer and each filament on a common tension line."""
    u = np.linspace(0.0, 1.0, 45)
    s = np.sin(u * pi) ** 0.737
    for i, w in enumerate(np.linspace(-1.0, 1.0, number)):
        theta = arc + turn * (u - 0.5) + w * spread * s
        # The tendons dive back into the bearing at both ends.
        p, n = shape(0.079 + 0.847 * u, theta)
        radius = 0.00341 if number > 10 else 0.00277
        p -= n * (0.015 + 0.009 * (1.0 - s) + 0.0023 * w * w)[:, None]
        arc0 = p + 0.0021 * n
        g.cable(arc0, radius * 1.548, f.satin if i % 5 == 1 else f.tow, 7)
        if i % 3 == 0:
            tracer = arc0 + 1.587 * radius * n
            g.cable(tracer, 0.00117, f.thread if i % 2 else f.sun, 6)
        if i == number // 2:
            g.cable(arc0[3:-3] + 1.568 * radius * n[3:-3], 0.00103, f.hot, 6)


# Depth, half breadth, forward offset and unplated bearing clearance.
# The shorter forearm is fuller near its elbow; the lower leg has a
# projecting calf below the knee, and narrows again above the heel.
PROFILES = {
    THIGH: (
        [0.062, 0.083, 0.086, 0.084, 0.072, 0.054, 0.044],
        [0.047, 0.06, 0.065, 0.062, 0.054, 0.043, 0.039],
        [0.0, 0.006, 0.008, 0.008, 0.004, 0.0, 0.0],
        0.088,
    ),
    SHIN: (
        [0.044, 0.061, 0.067, 0.057, 0.044, 0.036, 0.034],
        [0.037, 0.046, 0.049, 0.047, 0.039, 0.034, 0.028],
        [0.0, -0.006, -0.013, -0.009, -0.003, 0.0, 0.0],
        0.086,
    ),
    ARM: (
        [0.05, 0.066, 0.059, 0.059, 0.053, 0.043, 0.034],
        [0.038, 0.05, 0.047, 0.041, 0.039, 0.031, 0.027],
        [0.0, -0.006, -0.004, 0.003, 0.004, 0.002, 0.0],
        0.134,
    ),
    FOREARM: (
        [0.035, 0.051, 0.056, 0.049, 0.039, 0.03, 0.021],
        [0.03, 0.042, 0.044, 0.04, 0.034, 0.024, 0.021],
        [0.0, -0.002, 0.004, 0.006, 0.004, 0.0, 0.0],
        0.11,
    ),
}


def limb(actor, f, k, j, bone, start, end, when, bloom):
    a = side(start, k)
    b = side(end, k)
    size = np.linalg.norm(a - b)
    frame = basis(a, a - b)
    g = Fittings(actor, bone + j, frame)
    dx, dz, offset, tip = PROFILES[bone]
    upper = bone in (THIGH, ARM)
    leg = bone in (THIGH, SHIN)
    rake = 0.531 if upper else -0.437

    def shape(u, t):
        c, s = np.cos(t), np.sin(t) * k
        x, z = fair(u, dx), fair(u, dz)
        p = np.stack([fair(u, offset) + x * c, -u * size, z * s], axis=1)
        n = unit(np.stack([c / x, 0.0 * c, s / z], axis=1))
        return p, n

    for i, angle in enumerate([0.974, 3.55, -0.862]):
        winding(g, f, shape, angle, 0.719 if i != 1 else 0.813, rake, 13 if leg else 9)
        attach(g, b, when + i * 0.144, 0.721)
    # Interlocking asymmetric flutes leave the piston, fasteners and
    # centre line visible. No complete tube encircles a moving joint.
    for i, (angle, arc, twist, lo, hi) in enumerate(
        (
            (0.48, 0.532, rake, tip, 0.915),
            (2.302, 0.381, rake * 0.842, tip + 0.013, 0.842),
            (1.739, 0.322, rake * 0.89, tip + 0.049, 0.948),
            (-1.132, 0.311, -rake * 0.431, tip + 0.012, 0.931),
        )
    ):
        u = np.linspace(lo, hi, 39)
        t = angle + twist * (u - 0.5) + 0.182 * np.sin(pi * u) * (1 if upper else -1)
        p, n = shape(u, t)
        w = (max(dx) if i in (0, 1) else max(dz)) * arc
        width = np.array([0.032, 0.523, 0.912, 0.893, 0.701, 0.388, 0.038]) * w
        coat = f.ceramic if i in (0, 1) else f.pearl
        petal(
            g,
            p,
            n,
            width,
            [0.0007, 0.009, 0.011, 0.009, 0.007, 0.0008],
            coat,
            f.sun if i < 2 else f.thread,
            f.cool if i == 2 else f.sun if i == 0 else None,
        )
        if i in (0, 1):
            # Two countersunk heads, each with a much smaller copper pin.
            for u0 in [8, 12]:
                centre = p[u0] + n[u0] * 0.0093
                g.stud(centre, 0.00237, f.tow, 8)
                g.stud(centre + n[u0] * 0.0017, 0.00116, f.sun, 7)
        attach(g, a, bloom + i * 0.166, 0.873)


def ribs(actor, f, k):
    """The sternum remains open at the centre, showing the pump."""
    g = Fittings(actor, CHEST)
    z = np.array([0.0, 0.0, k])
    low = v([-0.072, 1.067, 0.087 * k])
    for i in range(14):
        s = i / 13
        path = curve(
            [
                [0.048 - 0.071 * s, 0.88, 0.104 * k],
                [0.071 - 0.105 * s, 0.962, (0.079 + 0.026 * s) * k],
                [0.055 - 0.111 * s, 1.087, (0.109 + 0.014 * s) * k],
                [0.051 - 0.14 * s, 1.211, 0.154 * k],
            ],
            29,
        )
        g.cable(path, 0.00511, f.satin if i % 4 == 0 else f.tow, 7)
        if i % 3 == 0:
            g.cable(path + z * 0.00447, 0.00108, f.thread, 6)
    attach(g, low, 128.424, 0.947)
    t = np.linspace(0.0, 1.0, 39)
    bulge = np.sin(t * pi)

    for i in range(15):
        u = i / 14.0
        route = curve(
            [
                [-0.082, 1.328 - u * 0.205, 0.034 * k],
                [-0.065, 1.329 - u * 0.194, (0.141 + 0.018 * (1.0 - u)) * k],
                [0.024, 1.32 - u * 0.191, (0.171 - 0.014 * u) * k],
                [0.103, 1.33 - u * 0.187, 0.116 * k],
                [0.109 + 0.032 * np.sin(pi * u), 1.346 - u * 0.169, 0.026 * k],
            ],
            39,
        )
        g.cable(route, 0.00647 if i % 3 else 0.00411, f.tow if i % 5 else f.thread, 8)
        if i in (0, 7, 10):
            g.cable(route + z * 0.0042, 0.0027, f.sun, 7)
    attach(g, np.array([-0.077, 1.123, 0.042 * k]), 129.673, 1.366)
    # Three swept abdominal leaves rising to meet the last costal arch.
    for i in range(3):
        q = curve(
            [
                [0.073 - 0.034 * i, 0.893, 0.087 * k],
                [0.088 - 0.049 * i, 0.961, (0.078 + 0.016 * i) * k],
                [0.073 - 0.034 * i, 1.057, (0.112 + 0.007 * i) * k],
                [0.031 - 0.037 * i, 1.16, 0.145 * k],
            ],
            39,
        )
        n = unit(
            np.stack(
                [0.87 - 0.52 * i + 0.076 * bulge, 0.12 * t, k * (0.514 + 0.419 * i + 0.24 * t)], 1
            )
        )
        petal(
            g,
            q,
            n,
            [0.001, 0.016, 0.018, 0.02, 0.001],
            [0.0005, 0.007, 0.008, 0.001],
            f.pearl if i == 1 else f.ceramic,
            f.sun,
        )
        attach(g, q[0], 136.42 + 0.18 * i, 0.792)
    # A succession of cream ceramic blades sweeps from the heart
    # towards the deltoid. The tips are folded back over the spine.
    for i in range(5):
        h = 1.174 + 0.037 * i
        chord = 0.158 + 0.014 * np.sin(0.766 * i)
        x = 0.134 + 0.017 * np.sin(0.836 * i) - 0.009 * max(0, i - 2)
        q = curve(
            [
                [x - 0.021, h - 0.057, 0.019 * k],
                [x, h - 0.031, 0.069 * k],
                [x - 0.043, h + 0.004, 0.121 * k],
                [0.009, h + 0.024, chord * k],
                [-0.069, h + 0.017, (chord - 0.03) * k],
                [-0.111, h + 0.011, 0.049 * k],
                [-0.091, h + 0.012, 0.014 * k],
            ],
            53,
        )
        q[:, 1] -= 0.025 * max(0, i - 2) * np.linspace(0.0, 1.0, len(q)) ** 2
        n = unit(np.column_stack([q[:, 0] - 0.008, 0.005 + np.zeros(len(q)), q[:, 2] * 0.74]))
        width = np.array([0.0015, 0.0136, 0.0164, 0.0151, 0.012, 0.009, 0.0009])
        if i == 4:
            width[1:4] *= 1.295
        petal(
            g,
            q,
            n,
            width,
            [0.001, 0.011, 0.013, 0.008, 0.006, 0.001],
            f.pearl if i == 1 else f.ceramic,
            f.sun if i > 0 else f.thread,
            f.cool if i == 3 else f.sun if i == 0 else None,
        )
        attach(g, q[0], 137.012 + i * 0.33, 0.963)


def throat(actor, f, k, j):
    """Keep the collar below the jaw. Leave a narrow open heat vent."""
    pin = side(actor.form.shoulder, k)
    g = Fittings(actor, CHEST)
    for i in range(5):
        p = curve(
            [
                [-0.089 + 0.007 * i, 1.341, 0.121 * k],
                [-0.061 + 0.009 * i, 1.373, 0.071 * k],
                [-0.032 + 0.014 * i, 1.406, 0.066 * k],
            ],
            21,
        )
        g.cable(p, 0.0051, f.tow if i % 2 else f.satin, 7)
    attach(g, pin, 138.522, 0.76)
    g = Fittings(actor, ARM + j)
    # Elliptical open deltoid. The metal bearing and the air around it
    # remain visible when the arm swings past the hero's silhouette.
    t = np.linspace(-2.01, 2.13, 41)
    z = k * (pin[2] * k + 0.034 + 0.006 * np.cos(t))
    q = np.stack([pin[0] + 0.059 * np.sin(t), pin[1] + 0.061 * np.cos(t), z], axis=1)
    n = unit(np.stack([np.sin(t), np.cos(t), k * (0.755 + 0.062 * np.cos(t))], axis=1))
    petal(
        g,
        q,
        n,
        [0.001, 0.013, 0.024, 0.026, 0.021, 0.011, 0.001],
        [0.0008, 0.011, 0.013, 0.008, 0.001],
        f.ceramic,
        f.sun,
        f.cool,
    )
    attach(g, pin, 137.461, 0.981)
    g = Fittings(actor, NECK)
    for i in range(3):
        sx = 0.074 + 0.008 * i
        t = np.linspace(0.064 + 0.172 * i, pi - 0.051 - 0.081 * i, 42)
        y = 1.388 - 0.019 * i - 0.013 * np.cos(t - 0.31) - 0.013 * np.sin(1.7 * t)
        q = np.stack([0.008 + sx * np.cos(t), y, sx * k * np.sin(t)], axis=1)
        n = unit(np.stack([np.cos(t), 0.077 * np.sin(t), k * np.sin(t)], axis=1))
        petal(
            g,
            q,
            n,
            [0.001, 0.009, 0.011, 0.012, 0.009, 0.001],
            [0.001, 0.006, 0.006, 0.001],
            f.pearl if i == 1 else f.ceramic,
            f.sun,
            f.cool if i == 0 else None,
        )
        attach(g, q[-1], 139.191 - 0.139 * i, 0.941)


def instep(actor, f, k, j):
    """Stop the arch just before the hinge. Each of the four sprung
    toe pads can still roll across its own tip and carry the body away.
    """
    from monument.space import T, Y
    from walker_form import FOOT, TOE

    a = actor.form
    pivot = side(a.ankle, k)
    frame = T(pivot * [1.0, 0.0, 1.0]) @ Y(-a.foot_angle * k)
    g = Fittings(actor, FOOT + j, frame)
    for i in [-1, 0, 1]:
        t = np.linspace(0.0, 1.0, 29)
        q = curve(
            [
                [-0.036, 0.025, 0.022 * i],
                [-0.021, 0.067, 0.028 * i],
                [0.017, 0.071, 0.027 * i],
                [0.066, 0.054, 0.03 * i],
                [0.101, 0.041, 0.032 * i],
                [0.129, 0.032, 0.031 * i],
            ],
            len(t),
        )
        q[:, 1] += 0.0087 * (i == 0) * np.sin(pi * t)
        n = unit(
            np.stack([0.68 * np.tanh(5.0 * t - 1.42), 1.0 - 0.41 * t, 0.0 * t + 0.837 * i], axis=1)
        )
        petal(
            g,
            q,
            n,
            [0.001, 0.013, 0.012, 0.01, 0.015, 0.001],
            [0.0005, 0.006, 0.0037, 0.0006],
            f.pearl if i == 0 else f.ceramic,
            f.sun,
        )
    attach(g, pivot, 133.162 + (0.144 if k < 0 else 0.0), 0.648)
    g = Fittings(actor, TOE + j, frame)
    for i in range(4):
        t = np.linspace(0.0, 1.0, 19)
        x = 0.135 + (0.07 - 0.0067 * i) * t
        z = (i - 1.5) * 0.0219 * k
        q = np.stack([x, 0.035 + 0.0042 * np.sin(t * pi) - 0.011 * t**3, z + 0.0 * t], axis=1)
        n = unit(np.stack([0.33 * t, 0.0 * t + 1.0, t * 0.0], axis=1))
        petal(
            g,
            q,
            n,
            [0.001, 0.008, 0.007, 0.0065, 0.0005],
            [0.0004, 0.003, 0.003, 0.0004],
            f.pearl if i else f.ceramic,
        )
    attach(g, side(a.toe, k), 133.034 + (0.137 if k < 0 else 0.0), 0.397)


def temple(actor, f):
    """Continue the small interleaved wires from the right hinge onto
    the fitted temple. Only the leading terminal reaches the outer orbit.
    """
    from scipy.interpolate import LinearNDInterpolator
    from walker_form import HEAD

    mesh = actor.mesh.data
    x, y, z = mesh[:, :3].T
    region = (x > 0.042) & (x < 0.149) & (y > 1.49) & (y < 1.663) & (z > 0.041)
    cheek = LinearNDInterpolator(mesh[region, :2], z[region], rescale=True)
    g = Fittings(actor, HEAD)
    at = v([0.047, 1.565, 0.091])
    for i in range(3):
        q = curve(
            [
                at,
                [0.059, 1.566 - 0.0053 * i, 0.0795],
                [0.071, 1.581 - 0.011 * i, 0.074],
                [0.083, 1.581 - 0.007 * i, 0.071],
                [0.094, 1.577 - 0.003 * i, 0.068],
                [0.105, 1.572 - 0.001 * i, 0.063],
            ],
            46,
        )
        d = cheek(q[:, 0], q[:, 1])
        u = np.linspace(0.0, 1.0, len(q))
        w = np.clip((u - 0.053) / 0.371, 0.0, 1.0)
        w = w * w * (3.0 - 2.0 * w)
        q[:, 2] = q[:, 2] * (1.0 - w) + (d + 0.00112) * w
        if not np.all(np.isfinite(q)):
            raise ValueError("Temple lead has left the skin chart")
        r = v([0.0, 0.0, 1.0])
        n = unit(np.stack([0.51 * u, -0.09 * u, 0.98 + u * 0.0], axis=1))
        if i == 1:
            petal(
                g,
                q,
                n,
                [0.0034, 0.0042, 0.0027, 0.00118, 0.0005, 0.0001],
                [0.002, 0.0012, 0.00078, 0.00041],
                f.satin,
                f.sun,
            )
            g.cable(q + 0.00127 * r, 0.000569, f.cool, 7)
            g.stud(q[-1], 0.00267, f.sun, 14)
            g.stud(q[-1] + n[-1] * 0.00101, 0.00198, f.tow, 12)
            g.stud(q[-1] + n[-1] * 0.00225, 0.00097, f.cool, 11)
            for ii in range(10, 31, 3):
                g.cable(
                    curve(
                        [
                            q[ii],
                            q[ii + 3] + v([0.0, 0.002, 0.0005]),
                            q[ii + 4] + v([0.0, 0.0036, 0.0001]),
                        ],
                        7,
                    ),
                    0.00047,
                    f.sun,
                    6,
                )
        else:
            g.cable(q[:31], 0.00069, f.satin, 7)
            g.cable(q[13:] + 0.00038 * r, 0.00041, f.sun, 6)
            g.stud(q[32] + r * 0.00031, 0.00088, f.ceramic, 9)
        attach(g, at, 138.431 + abs(i - 1) * 0.349, 0.787 + 0.141 * i)


def rise(actor):
    """Three view-dependent sets share one clock including the reflection."""
    if actor.name not in {"ring", "meadow", "ascent", "threshold"}:
        return
    a = actor.form
    f = Finish(actor)
    temple(actor, f)
    for k, j in [(1, 0), (-1, OTHER)]:
        lag = 0.179 if k < 0 else 0.0
        # Let the reflected foot initiate the change. The echo in glass,
        # the shadow on the grass and the final shell all use the same cut.
        instep(actor, f, k, j)
        limb(actor, f, k, j, SHIN, a.knee, a.ankle, 126.53 + lag, 133.177 + lag)
        limb(actor, f, k, j, THIGH, a.hip, a.knee, 127.448 + lag, 134.338 + lag)
        limb(actor, f, k, j, FOREARM, a.elbow, a.wrist, 128.441 + lag, 135.173 + lag)
        limb(actor, f, k, j, ARM, a.shoulder, a.elbow, 129.123 + lag, 136.207 + lag)
        ribs(actor, f, k)
        throat(actor, f, k, j)

"""The orbital sling. A rising space frame, not a circle on the sky.

The far end follows the curvature away from the city. The first 300 m
carry service galleries and power couplers. The axial line of light can be
followed all the way up the span until both rails disappear into the air.
"""

from functools import lru_cache
from math import cos, sin, pi, tau

import numpy as np
from monument.geometry import ball, cube, lathe, mat, solid, wheel
from monument.space import T, S, X, Y, bar, series, unit, v
from future_works import (
    BRASS,
    EDGE,
    HONEY,
    ICE,
    LUMEN,
    NICKEL,
    SLATE,
    WHITE,
    Parts,
    box,
    gasket,
    install,
    stick,
    xyz,
)
from future_city import BEACON, ENAMEL, GLAZE, PLUME
from future_spires import SEA

ARC = mat("ffbb63", 0.184, 0.17, 7.31, 0.0, 340)
POWER = mat("96eaff", 0.127, 0.182, 4.77, 0.0, 340)
SPINE = mat("38404d", 0.786, 0.263, 0.0, 0.173, 341)
PANELS = mat("2b334f", 0.676, 0.183, 0.0, 0.041, 342)
QUARTZ = mat("e0cba9", 0.34, 0.297, 0.0, 0.183, 341)
RECESS = mat("16202c", 0.636, 0.321, 0.0, 0.163, 341)
COPPER = mat("ad592e", 0.771, 0.256, 0.0, 0.146, 341)
LEAF = mat("d39853", 0.749, 0.216, 0.0, 0.148, 341)
COURIER = mat("fff2cc", 0.183, 0.217, 14.31, 0.0, 343)


def sling(t):
    # The outgoing rail folds away over the horizon into a second basin.
    # Keep C1 continuity at the crest and a visible landing beyond the city.
    return xyz(
        -42.0 + 12.0 * t + 698.0 * t * t + 369.0 * t**3,
        SEA + 379.0 * t + 207.0 * t * t - 1853.0 * np.maximum(0.0, t - 0.506) ** 2,
        -114.0 - 34.0 * t - 315.0 * t * t - 867.0 * t**3,
    )


def sample(t):
    core = sling(t)
    aim = unit(sling(t + 0.001) - sling(t - 0.001))
    u = unit(np.cross(aim, v([0.0, 0.0, 1.0])))
    g = (
        u * np.cos(0.287 - 0.36 * t)[..., None]
        + np.cross(u, aim) * np.sin(0.287 - 0.36 * t)[..., None]
    )
    return core, g, aim, np.cross(g, aim)


def stations(t):
    p, face, up, edge = sample(t)
    m = series(p)
    m[:, :3, 0], m[:, :3, 1], m[:, :3, 2] = face, up, edge
    return m


@lru_cache(None)
def magnet():
    """Split, jacketed power coupler around the open launch channel."""
    m = Parts()
    m.set(RECESS, wheel(0.717, 28).place(S(9.49, 3.17, 6.11)))
    m.set(SPINE, wheel(0.763, 28).place(S(9.84, 1.33, 6.37)))
    m.set(POWER, wheel(0.894, 28).place(S(9.896, 0.316, 6.427)))
    for k in (-1.0, 1.0):
        m.set(QUARTZ, wheel(0.791, 28).place(T(y=k * 1.713) @ S(9.613, 0.671, 6.076)))
        m.set(BRASS, wheel(0.724, 28).place(T(y=k * 2.206) @ S(9.027, 0.327, 5.86)))
        m.set(ARC, wheel(0.946, 24).place(T(y=k * 2.391) @ S(9.017, 0.151, 5.86)))
        for d in (-1.0, 1.0):
            anchor = T(7.927 * k, 0.0, 3.171 * d)
            m.set(WHITE, box((0.0, 0.0, 0.0), (3.17, 4.77, 2.71), 0.133).place(anchor))
            m.set(SLATE, box((0.0, 0.0, 0.76 * d), (3.671, 3.83, 1.853), 0.117).place(anchor))
            m.set(ENAMEL, box((0.0, 0.0, 1.63 * d), (2.43, 3.1, 0.411), 0.136).place(anchor))
            m.set(BRASS, gasket((0.0, 0.0, 1.99 * d), 0.916, 0.683, 10, X(pi * 0.5)).place(anchor))
            m.set(BEACON, gasket((0.0, 0.0, 2.316 * d), 0.427, 0.373, 9, X(pi * 0.5)).place(anchor))
    for j in range(18):
        a = j * tau / 18.0
        m.set(QUARTZ, box((9.997 * cos(a), 0.0, 6.314 * sin(a)), (0.73, 3.97, 0.793), 0.0, Y(-a)))
    return m.freeze()


def scaffold(s, t):
    centre, axis, heading, side = sample(t)

    def offset(x, z):
        return centre + axis * x + side * z

    def links(pts, size, colour, mesh=cube(0.0)):
        s.add(mesh, bar(pts[:-1], pts[1:], size), colour)

    for k in (-1.0, 1.0):
        # The paired trusses use the lattice and copper bus arrangement of
        # the previous film's orbital construction yard on a bending path.
        inner = offset(4.81 * k, 0.0)
        outer = offset(7.81 * k, 0.0)
        links(inner, 1.811, RECESS)
        links(outer, 1.393, QUARTZ)
        links(offset(8.613 * k, 0.0), 0.347, ARC)
        links(offset(4.017 * k, 0.0), 0.421, POWER)
        for sign in (-1.0, 1.0):
            top = offset(7.661 * k, 2.9 * sign)
            mid = offset(6.187 * k, 1.71 * sign)
            bottom = offset(4.783 * k, 2.87 * sign)
            links(top, 0.667, QUARTZ)
            links(mid, 0.613, BRASS)
            links(bottom, 0.566, SPINE)
            links(offset(7.793 * k, 3.306 * sign), 0.196, ICE)
            links(offset(4.77 * k, 3.263 * sign), 0.173, HONEY)
            s.add(cube(0.0), bar(top, bottom, 0.377, 0.433), NICKEL)
            s.add(cube(0.0), bar(outer[:-1], top[1:], 0.277, 0.39), WHITE)
            s.add(cube(0.0), bar(inner[1:], bottom[:-1], 0.291, 0.307), EDGE)
            s.add(cube(0.0), bar(top[:-1], bottom[1:], 0.269, 0.273), QUARTZ)
            s.add(cube(0.0), bar(mid[1:], bottom[:-1], 0.168), BRASS)
            s.add(cube(0.0), bar(mid[1:], top[:-1], 0.168), NICKEL)
        # A protective lattice occupies alternate cells along the spine.
        s.add(cube(0.0), bar(offset(7.43 * k, -3.1), offset(7.43 * k, 3.1), 0.483), WHITE)
        s.add(cube(0.0), bar(offset(5.41 * k, -3.1), offset(5.41 * k, 3.1), 0.341), SPINE)
    links(centre, 1.527, RECESS)
    links(offset(0.0, 1.0), 0.641, ARC)
    links(offset(0.0, 1.474), 0.266, LUMEN)
    for k in (-1.0, 1.0):
        links(offset(1.37 * k, 0.0), 0.493, POWER)
        s.add(cube(0.0), bar(offset(1.417 * k, 0.0), offset(4.619 * k, 0.0), 0.431), SLATE)
        s.add(cube(0.0), bar(offset(1.41 * k, 0.0)[1:], offset(4.717 * k, 0.0)[:-1], 0.283), WHITE)


@lru_cache(None)
def array():
    """A foldable lamella with three long solar cells and a white return."""
    m = Parts()
    for k in (-1.0, 1.0):
        m.set(SPINE, stick((6.31, k * 5.1, 0.0), (14.41, k * 3.417 - 3.713, 0.0), 1.14, 1.136))
        m.set(COPPER, stick((7.73, k * 6.173, 0.0), (17.16, -5.27, 0.0), 0.617, 0.776))
        m.set(LEAF, gasket((9.273, k * 6.117, 0.0), 1.377, 2.411, 12, X(pi * 0.5)))
        m.set(RECESS, gasket((9.273, k * 6.117, 1.236), 0.81, 0.427, 9, X(pi * 0.5)))
    shell = [
        (8.1, -7.14),
        (12.47, -8.746),
        (18.37, -15.27),
        (19.83, -15.68),
        (19.338, -9.723),
        (17.1, -4.06),
        (13.271, 2.661),
        (9.113, 8.376),
    ]
    m.set(QUARTZ, solid(shell, 0.643))
    inner = [
        (10.5, -6.87),
        (13.0, -8.34),
        (19.213, -14.91),
        (18.73, -9.47),
        (16.71, -4.61),
        (12.81, 2.537),
        (10.5, 5.13),
    ]
    m.set(PANELS, solid(inner, 0.833))
    m.set(COPPER, stick((11.24, -3.713, 0.423), (18.84, -11.31, 0.423), 0.429, 0.269))
    m.set(LEAF, stick((11.24, 0.737, 0.437), (17.4, -5.429, 0.437), 0.226, 0.19))
    m.set(ARC, stick((10.101, 6.17, 0.476), (15.91, -2.163, 0.476), 0.193, 0.213))
    m.set(QUARTZ, stick((9.23, 7.36, 0.71), (10.39, -6.371, 0.711), 0.843, 0.87))
    m.set(BEACON, gasket((19.547, -15.57, 0.0), 0.233, 0.537, 8))
    return m.freeze()


@lru_cache(None)
def iris():
    """A pair of radial generators with open spokes above the guide."""
    m = Parts()
    m.set(SPINE, wheel(0.871, 42).place(S(17.943, 1.317, 12.617)))
    m.set(ARC, wheel(0.97, 42).place(S(18.237, 0.419, 12.839)))
    for j in range(21):
        t = tau * j / 21.0
        a = (8.591 * cos(t), 0.0, 5.731 * sin(t))
        b = (17.59 * cos(t + 0.13), 0.0, 12.197 * sin(t + 0.13))
        m.set(LEAF, stick(a, b, 0.367, 0.781))
        m.set(COPPER, stick((a[0], -2.731, a[2]), b, 0.411, 0.417))
        if j % 3 == 0:
            m.set(QUARTZ, box(b, (2.43, 4.717, 2.337), 0.16, Y(-t)))
            m.set(PLUME, box((b[0], 1.441, b[2]), (2.531, 0.396, 2.43), 0.14, Y(-t)))
        else:
            m.set(RECESS, box(b, (2.311, 2.147, 2.34), 0.0, Y(-t)))
    for k in (-1.0, 1.0):
        m.set(LEAF, wheel(0.946, 42).place(T(y=k * 1.691) @ S(17.24, 0.697, 12.417)))
        m.set(POWER, wheel(0.951, 36).place(T(y=k * 1.674) @ S(14.26, 0.396, 10.493)))
    return m.freeze()


def galleries(s, t):
    # Suspended conductor rails follow the rise of the truss, with a much
    # shallower catenary between neighbouring pylons. The lower cable stops
    # early, preserving the traveller's clean silhouette below the arch.
    p, g, up, edge = sample(t)
    for sign in (-1.0, 1.0):
        n = len(t)
        ratio = np.arange(n)[:, None] / 14.0
        phase = ratio - np.floor(ratio)
        sag = 4.0 * phase * (1.0 - phase)
        width = (21.27 if sign < 0.0 else 14.167) - sag * (3.627 if sign < 0.0 else 1.673)
        root = p + g * sign * 8.331
        top = p + g * sign * width
        pts = top + edge * 1.627
        s.pipe(pts, 0.237, LEAF, 6)
        s.pipe(pts + g * (0.493 * sign), 0.107, ARC, 5)
        if sign < 0.0:
            s.pipe(pts - edge * 3.254, 0.149, SPINE, 5)
            s.pipe(pts - edge * 3.254 + g * 0.317, 0.11, POWER, 5)
        pyl = np.arange(0, n, 14)
        seat = root[pyl]
        end = pts[pyl]
        s.add(cube(0.0), bar(seat, end, 1.07, 1.491), QUARTZ)
        for k in (-1.0, 1.0):
            s.add(cube(0.0), bar(seat + up[pyl] * (5.31 * k), end, 0.417, 0.337), COPPER)
            s.add(cube(0.0), bar(seat + up[pyl] * (11.41 * k), end, 0.134, 0.211), SPINE)
        s.add(ball(7, 4), series(end, 0.523), BEACON)
        s.add(cube(0.0), bar(root[::3], pts[::3], 0.134, 0.136), SLATE)


@lru_cache(None)
def climber():
    m = Parts()
    m.set(RECESS, box((0.0, 0.0, 0.0), (3.9, 17.327, 2.97), 0.139))
    m.set(
        QUARTZ,
        lathe(
            [
                (1.45, -8.13),
                (2.44, -7.46),
                (2.441, 6.73),
                (1.84, 8.67),
                (0.986, 10.461),
                (0.19, 11.713),
            ],
            n=24,
            smoothness=True,
        ),
    )
    for k in (-1.0, 1.0):
        m.set(ENAMEL, box((2.356 * k, 0.0, 0.0), (0.376, 12.42, 1.716), 0.116))
        m.set(GLAZE, box((0.0, 4.419, k * 2.17), (2.91, 2.961, 0.473), 0.149))
        m.set(ARC, box((0.0, 2.47, k * 2.267), (2.957, 0.418, 0.426)))
        m.set(PLUME, box((2.571 * k, -4.23, 0.0), (0.46, 3.26, 0.841)))
    m.set(POWER, gasket((0.0, -8.327, 0.0), 2.13, 0.837, 18))
    return m.freeze()


@lru_cache(None)
def guide():
    u = np.linspace(0.0, 1.143, 4097)
    p = sling(u)
    length = np.r_[0.0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]
    return length, u


def berth(t, j=0):
    length, u = guide()
    d = 66.31 + (t - 129.717) * 101.3 + j * 233.41
    u0 = np.interp(np.array([d]), length, u)
    return stations(u0)[0] @ T(z=4.27)


def tether(s):
    # Track stations at nearly constant pitch in world space. Beyond the
    # galleries the bracing thins down so the skyline keeps a clean contour.
    length, u = guide()
    t = np.interp(
        np.r_[
            np.arange(31.0, 381.0, 5.17),
            np.arange(381.0, 731.0, 9.17),
            np.arange(731.0, 1169.0, 17.16),
        ],
        length,
        u,
    )
    scaffold(s, t)
    # Distant struts merge into each other optically. Continue the silhouette
    # all the way down into the haze with the three longitudinal rails.
    far = np.linspace(t[-1], 1.139, 32)
    p, g, _, _ = sample(far)
    for k in (-1.0, 0.0, 1.0):
        s.pipe(p + g * k * 6.117, 1.783 if k else 1.114, SPINE if k else ARC, 6)
    install(s, magnet(), stations(t[1:112:7]))
    install(s, iris(), stations(t[[9, 37, 65, 93, 122]]))
    galleries(s, t[2:129])
    for k in (-1.0, 1.0):
        arrays = stations(t[6 if k < 0.0 else 13 : 103 : 14])
        # The lower return vanes fold nearer the guide than the exposed
        # panels over the sunward side, leaving the view of the crown open.
        folding = 0.877 if k > 0.0 else 1.0
        install(s, array(), arrays @ S(k * folding, 1.0, 1.0) @ T(0.0, 0.0, 1.614) @ Y(0.143))
    for j in range(3):
        with s.scope(lambda c, j=j: berth(c.t, j)):
            install(s, climber())
            if j == 0:
                s.add(ball(9, 5), T(0.0, -8.61, 0.0) @ S(1.61, 3.737, 1.61), COURIER)

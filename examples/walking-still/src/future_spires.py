"""Vertical districts, seen from above the tide.

Each shell has a ring coordinate for the curved glass façade. The outer
fins, sky lobbies and the canopies behind them are separate volumes.
"""

from functools import lru_cache
from math import cos, sin, pi, tau

import numpy as np
from monument.geometry import Shape, ball, cube, gridcols, lathe, mat, ribbon, wheel
from monument.space import I, T, S, Y, bar, series, unit, v
from future_works import (
    BRASS,
    CARBON,
    CERAMIC,
    EDGE,
    HONEY,
    ICE,
    LUMEN,
    NICKEL,
    SLATE,
    WHITE,
    Parts,
    gasket,
    box,
    install,
    rows,
    stick,
    sweep,
    xyz,
)

SEA = -67.7
VITREOUS = mat("426c73", 0.716, 0.172, 0.0, 0.018, 322, 1.0, 1.0)
NIGHT = mat("213644", 0.644, 0.204, 0.0, 0.014, 322, 1.0, 0.7)
PRISM = mat("b0997e", 0.718, 0.197, 0.0, 0.017, 322, 1.0, 0.86)
FAWN = mat("b38b67", 0.394, 0.37, 0.0, 0.176, 321)
GARDEN = mat("596230", 0.07, 0.687, 0.0, 0.284, 324)
SALT = mat("939285", 0.24, 0.45, 0.0, 0.163, 321)
AZURE = mat("3fa4ac", 0.493, 0.184, 0.0, 0.036, 322, 1.0, 1.34)


def annulus(y, r, dy, dr, count):
    # A thin flaring eave. Hard edge at the weather face.
    return lathe(
        [(r - dr, y - 0.5 * dy), (r, y - 0.34 * dy), (r, y + 0.39 * dy), (r - dr, y + 0.5 * dy)],
        n=count,
    )


def skin(levels, radii, count, *, twist=0.0, lean=0.0, flute=0.0, sides=8):
    # Duplicate the seam vertices so their coordinates run 0..1. No normal
    # discontinuity on the glass. The sun sees the actual fluted silhouette.
    h = v(levels)[:, None]
    r = v(radii)[:, None]
    theta = np.linspace(0.0, tau, count + 1)[None, :]
    a = theta + h * twist
    corrugated = r * (1.0 + flute * np.cos(sides * theta))
    front = xyz(lean * h * h + corrugated * np.cos(a), h, -corrugated * np.sin(a))
    uv = np.broadcast_to(np.linspace(0.0, 1.0, count + 1), (len(h), count + 1))
    st = np.stack(np.broadcast_arrays(uv, h), axis=-1)
    ns = unit(np.cross(np.gradient(front, axis=1), np.gradient(front, axis=0)))
    ns[:, 0] = ns[:, -1] = unit(ns[:, 0] + ns[:, -1])
    return Shape(front, gridcols(count + 1, len(h)), ns, st)


def vane(y, r, a, half, depth, *, lean=0.0):
    """Continuous blade in the vertical plane. The outside edge is chamfered."""
    u = v(a).reshape(-1, 1)
    h = v(y)[:, None]
    radii = v(r)[:, None] + v(depth).reshape(-1, 1) * v([-0.76, -0.76, 0.63, 1.0, 1.0, 0.63])
    width = v(half).reshape(-1, 1) * v([-1.0, 1.0, 1.0, 0.71, -0.71, -1.0])
    return sweep(
        xyz(
            radii * np.cos(u) - width * np.sin(u) + lean * h * h,
            h,
            -radii * np.sin(u) - width * np.cos(u),
        ),
        caps=True,
    )


@lru_cache(None)
def organ(variant=0, near=True):
    """Curved glass core with broad white porcelain wings.
    Each of the three variants has a different rhythm on the skyline.
    """
    o = Parts()
    y, r = [
        (
            [0.0, 0.076, 0.136, 0.357, 0.721, 0.836, 0.942],
            [1.01, 0.981, 0.873, 0.752, 0.793, 0.782, 0.71],
        ),
        (
            [0.0, 0.147, 0.233, 0.517, 0.741, 0.846, 0.931],
            [0.974, 0.936, 0.879, 0.818, 0.691, 0.566, 0.387],
        ),
        (
            [0.0, 0.082, 0.218, 0.418, 0.676, 0.849, 0.941],
            [1.02, 0.913, 0.754, 0.747, 0.877, 0.933, 0.796],
        ),
    ][variant]
    y = np.array(y)
    r = np.array(r)
    count = 36 if near else 18
    turn = (0.173, 0.827, -0.357)[variant]
    lean = (0.023, -0.44, 0.237)[variant]
    upper = np.r_[y, 0.966, 0.989]
    widths = np.r_[r, r[-1] * 0.813, r[-1] * 0.449]
    o.set("glass", skin(upper, widths, count, twist=turn, lean=lean, flute=0.037, sides=6))
    o.set(CARBON, gasket((lean * 0.986, 0.986, 0.0), widths[-1] * 1.029, 0.008, count))
    # Every gallery contains a champagne stripe recessed behind the eave.
    for j in [1, 3, 5, 6]:
        yy = y[j]
        rr = r[j]
        off = T(lean * yy * yy, 0.0, 0.0)
        o.set(WHITE, annulus(yy, rr + 0.134, 0.011, 0.224, count).place(off))
        o.set(SLATE, annulus(yy - 0.009, rr + 0.114, 0.006, 0.183, count).place(off))
        o.set("stripe", annulus(yy - 0.0128, rr + 0.107, 0.0026, 0.18, count).place(off))
        if near:
            o.set(GARDEN, annulus(yy + 0.006, rr + 0.078, 0.012, 0.16, count).place(off))
            o.set(EDGE, annulus(yy + 0.014, rr + 0.118, 0.0021, 0.074, count).place(off))
    for j in range(6):
        b = j * tau / 6.0
        h = np.r_[y, 0.971, 1.01 + 0.026 * cos(j * 2.7 + variant)]
        w = np.r_[r, r[-1] * 0.876, r[-1] * 0.746]
        a = b + turn * h
        scale = np.array([0.258, 0.197, 0.143, 0.107, 0.114, 0.149, 0.074, 0.063, 0.016])
        thickness = np.array([0.36, 0.32, 0.257, 0.137, 0.111, 0.14, 0.117, 0.096, 0.039])
        o.set("wall", vane(h, w + 0.05, a, scale, thickness, lean=lean))
        if near:
            o.set(BRASS, vane(h, w + 0.053 + thickness, a, scale * 0.417, 0.034, lean=lean))
            o.set("stripe", vane(h, w + 0.084 + thickness, a, scale * 0.123, 0.0143, lean=lean))
            for k in (-1.0, 1.0):
                o.set(NICKEL, vane(y, r + 0.04, b + turn * y + k * 0.317, 0.018, 0.046, lean=lean))
            # The sails come to a point high above the last occupied floor.
            if j % 2 != 1:
                tip = h[-1] + 0.034 + 0.03 * cos(j)
                o.set(
                    SLATE,
                    stick(
                        (w[-1] * cos(a[-1]) + lean, h[-1] - 0.041, -w[-1] * sin(a[-1])),
                        (w[-1] * cos(a[-1]) + lean, tip, -w[-1] * sin(a[-1])),
                        0.027,
                        0.018,
                    ),
                )
                o.set(
                    HONEY,
                    gasket((w[-1] * cos(a[-1]) + lean, tip, -w[-1] * sin(a[-1])), 0.027, 0.0031, 6),
                )
    return o.freeze()


@lru_cache(None)
def terrace(variant=0):
    """Stepped shipyard buildings. Projecting lobbies rest on V struts."""
    o = Parts()
    side = (0.0, 0.137, -0.291)[variant]
    count = 10 if variant == 1 else 12
    h = np.array([0.0, 0.13, 0.52, 0.812, 0.891, 0.949])
    r = np.array([1.13, 1.08, 0.933, 0.934, 0.839, 0.683])
    o.set("glass", skin(h, r, count, lean=side))
    for y, rad in zip(h[1:], r[1:]):
        off = T(side * y * y, 0.0, 0.0)
        o.set("wall", annulus(y, rad + 0.154, 0.031, 0.316, count).place(off))
        o.set("stripe", annulus(y - 0.021, rad + 0.11, 0.008, 0.29, count).place(off))
    for j in range(0, count, 2):
        a = j * tau / count
        o.set("wall", vane(h, r + 0.023, a, 0.087, 0.122, lean=side))
    o.set(
        SLATE,
        gasket((side, 0.948, 0.0), 0.773, 0.063, count),
        gasket((side, 0.978, 0.0), 0.553, 0.043, count),
    )
    o.set("wall", gasket((side, 0.993, 0.0), 0.383, 0.065, count))
    # Distinct observatories and cooling crowns give scale to the rooftops
    # as the camera rises over the central basin.
    o.set(EDGE, annulus(0.976, 0.853, 0.0043, 0.144, count).place(T(side)))
    o.set("stripe", annulus(0.986, 0.594, 0.0043, 0.073, count).place(T(side)))
    if variant == 0:
        o.set("glass", ball(11, 6).place(T(side, 1.012, 0.0) @ S(0.493, 0.073, 0.493)))
        o.set(BRASS, annulus(1.034, 0.493, 0.0041, 0.069, count).place(T(side)))
    elif variant == 1:
        for k in (-1.0, 1.0):
            anchor = T(side + k * 0.317, 1.027, 0.0)
            o.set("wall", box((0.0, 0.0, 0.0), (0.171, 0.021, 0.684)).place(anchor))
            o.set("stripe", box((0.0, 0.004, 0.0), (0.187, 0.0031, 0.671)).place(anchor))
            o.set(BRASS, box((0.0, 0.037, 0.0), (0.031, 0.076, 0.031)).place(anchor))
            o.set(HONEY, box((0.0, 0.077, 0.0), (0.043, 0.007, 0.043)).place(anchor))
    else:
        o.set("wall", annulus(1.037, 0.457, 0.016, 0.091, count).place(T(side)))
        o.set("stripe", annulus(1.027, 0.439, 0.004, 0.036, count).place(T(side)))
        for j in range(7):
            a = tau * j / 7.0
            o.set(
                "wall",
                stick(
                    (side + 0.373 * cos(a), 1.04, 0.373 * sin(a)),
                    (side + 0.694 * cos(a), 0.973, 0.694 * sin(a)),
                    0.031,
                    0.086,
                ),
            )
    for j in range(count):
        a = tau * j / count
        x, z = cos(a), sin(a)
        o.set(
            BRASS,
            stick(
                (side + 0.84 * x, 0.943, 0.84 * z), (side + 0.84 * x, 0.977, 0.84 * z), 0.017, 0.017
            ),
        )
        aux = T(side + 0.734 * x, 0.97, 0.734 * z) @ Y(-a)
        o.set(GARDEN if j % 3 else "glass", box((0.0, 0.0, 0.0), (0.131, 0.021, 0.176)).place(aux))
        o.set(
            "stripe",
            stick(
                (side + 0.646 * x, 0.966, 0.646 * z),
                (side + 0.281 * x, 1.032, 0.281 * z),
                0.019,
                0.034,
            ),
        )
    return o.freeze()


def family(seed, number):
    rng = np.random.default_rng(seed)
    panes, walls, edges = [], [], []
    for _ in range(number):
        panes.append((VITREOUS, PRISM, NIGHT, AZURE)[rng.choice(4, p=[0.43, 0.14, 0.29, 0.14])])
        walls.append((CERAMIC, WHITE, WHITE, FAWN, SALT)[rng.integers(5)])
        edges.append((HONEY, LUMEN, ICE, HONEY, EDGE)[rng.integers(5)])
    return {"glass": v(panes), "wall": v(walls), "stripe": v(edges)}


def blocks(s, rng, low):
    """Negative space is as important as density here. Preserve two fans of
    open sea, one toward the rising sun and the other down the river axis.
    """
    far, sizes, skins = [], [], []
    windbreak, ribs, markers = [], [], []
    for ring, count in [(264.0, 51), (353.0, 74), (469.0, 81), (589.0, 104), (736.0, 129)]:
        for i in range(count):
            angle = tau * (i + 0.33) / count
            if pi * 0.736 < angle < 1.618 * pi:
                continue
            r = ring + rng.uniform(-0.041, 0.041) * ring
            x, z = 18.0 + r * sin(angle), -r * cos(angle)
            w, d = rng.uniform(9.0, 26.0, 2)
            floors = rng.integers(9, 35)
            if rng.random() < 0.112:
                floors = rng.integers(39, 67)
            # Preserve the glimpse of the low ridge between the towers, and
            # let the high sling keep a clear silhouette over the north shore.
            if 0.761 < angle < 1.218:
                floors = min(floors, 12.0)
            if angle < 0.594 or angle > tau - 0.131:
                floors = min(floors, (39.0 + 0.103 * ring) / 3.48)
            h = floors * 3.48
            surface0 = mat(
                rng.choice(["4f646f", "435056", "586c78", "72878f", "99816c"]),
                0.447,
                0.329,
                0.0,
                0.0,
                323,
                rng.uniform(0.071, 0.273),
                rng.uniform(13.0, 163.0),
            )

            def stack(xx, zz, level, height, width, length):
                far.append((xx, level + height * 0.5, zz))
                sizes.append((width, height, length))
                skins.append(surface0)

            stack(x, z, SEA, h, w, d)
            top = SEA + h
            if floors > 17:
                stack(x + 1.17, z, top, 0.19 * h, 0.74 * w, 0.81 * d)
                top += 0.19 * h
                ribs.append(((x, top, z), (0.801 * w, 1.46, 0.856 * d)))
            if floors > 26:
                windbreak.append(((x - w * 0.17, top + 5.791, z), (0.291 * w, 11.59, 0.38 * d)))
                windbreak.append(((x - w * 0.17, top + 16.0, z), (0.374, 11.82, 0.374)))
                markers.append(((x - w * 0.17, top + 22.0, z), (0.563, 0.51, 0.563)))
                for k in (-1.0, 1.0):
                    ribs.append(((x + k * 0.51 * w, SEA + h * 0.5, z + 0.37 * d), (1.17, h, 0.67)))
    s.add(cube(0.0), series(far, sizes), v(skins))
    s.add(cube(0.0), rows(ribs), WHITE)
    s.add(cube(0.0), rows(windbreak), SLATE)
    s.add(cube(0.0), rows(markers), HONEY)
    mids = [[], [], []]
    grouped = [[], [], []]
    for ring, count in [(136.0, 24), (193.0, 37)]:
        for j in range(count):
            a = tau * (j + 0.41) / count
            if a > pi * 0.721 and a < 1.627 * pi:
                continue
            if 0.714 < a < 1.157 or a < 0.217 or a > tau - 0.136:
                continue
            d = ring + rng.uniform(-11.0, 11.0)
            x, z = 18.0 + sin(a) * d, -cos(a) * d
            # A diagonal mouth opens toward the mountain on the horizon.
            h = rng.uniform(51.0, 113.0)
            if 0.84 < a < 1.39 or 0.0 < a < 0.683:
                h *= 0.687
            w = rng.uniform(6.0, 13.0)
            g = T(x, SEA, z) @ Y(a + 1.371) @ S(w, h, w * rng.uniform(0.66, 1.08))
            if j % 4 == 2:
                grouped[j % 3].append(g)
            else:
                mids[j % 3].append(g)
    for k in range(3):
        if mids[k]:
            install(s, terrace(k), v(mids[k]), family(k + 707, len(mids[k])))
        if grouped[k]:
            install(s, organ(k, False), v(grouped[k]), family(k + 83, len(grouped[k])))


def districts(s, rng, low=False, ring=False):
    """The blue channel below the bridge is open all the way to the sea."""
    from future_joins import rise

    with s.scope(rise(103.71, 106.24, 286.0, 131.71, 133.21)):
        blocks(s, rng, low)
    for x, z, top, r, d, yaw, style, glass, wall in [
        # Station ahead of the path, also visible through the mirror.
        (60.0, 17.0, 11.0, 8.73, 7.61, -0.261, 2, NIGHT, CERAMIC),
        (74.0, 41.0, 24.0, 11.86, 8.76, 0.441, 1, VITREOUS, WHITE),
        (91.0, -9.0, -6.0, 9.18, 8.23, 0.53, 0, VITREOUS, WHITE),
        (133.0, 28.0, 26.0, 8.63, 7.76, -0.13, 1, PRISM, FAWN),
        (106.0, -41.0, 19.0, 10.36, 9.13, 0.36, 1, NIGHT, CERAMIC),
        (86.0, -72.0, -4.0, 8.527, 6.7, 0.327, 2, PRISM, CERAMIC),
        (103.0, -105.0, 21.0, 11.3, 8.15, -0.64, 0, AZURE, WHITE),
        # North quay, then the organ pipes reflected in the tidal basin.
        (51.0, -88.0, -1.0, 6.345, 7.893, 0.96, 1, PRISM, FAWN),
        (23.0, -148.0, 8.0, 10.913, 7.23, -0.427, 1, AZURE, CERAMIC),
        (-1.0, -131.0, 6.0, 9.739, 8.11, 0.942, 0, VITREOUS, FAWN),
        (-19.0, -73.0, 23.0, 8.88, 8.793, 0.719, 1, NIGHT, WHITE),
        (-31.0, -36.0, 6.0, 8.337, 6.728, 1.621, 2, AZURE, CERAMIC),
        (-46.0, -58.0, -5.0, 8.952, 9.373, -0.8, 0, VITREOUS, WHITE),
    ]:
        if ring and (z > 0.0 or (x < -26.0 and z > -61.0)):
            continue
        beat = ((x * 0.043 + z * 0.076) % 1.0) * 0.613
        with s.scope(rise(104.17 + beat, 106.11 + beat, 75.0, 131.77 + beat, 133.24)):
            install(
                s,
                organ(style, not low),
                T(x, SEA, z) @ Y(yaw) @ S(r, top - SEA, d),
                {"wall": wall, "glass": glass, "stripe": HONEY if style else ICE},
            )
    piers = [[], [], []]
    for j, (x, z, level, r) in enumerate(
        [
            (41.0, 3.0, -18.0, 5.57),
            (54.0, -5.0, -22.0, 8.21),
            (83.0, 12.0, -16.0, 9.67),
            (67.0, -15.0, -7.0, 7.847),
            (46.0, -27.0, -33.0, 8.37),
            (51.0, -42.0, -23.0, 6.4),
            (41.0, -87.0, -41.0, 5.91),
            (3.17, -66.0, -46.0, 5.73),
            (-9.0, -51.0, -18.0, 6.64),
            (-14.0, -27.0, -31.0, 6.881),
            (-4.0, -12.0, -38.0, 6.517),
            (36.0, -11.0, -42.0, 5.81),
            (48.0, 21.0, -23.0, 8.323),
            (79.0, -57.0, -14.0, 6.12),
            (91.0, -27.0, -12.0, 6.5),
            (-17.0, -9.0, -14.0, 5.81),
            (-29.0, -22.0, -2.0, 6.517),
            (-37.0, -9.0, 10.0, 7.19),
        ]
    ):
        angle = rng.uniform(0.0, 2.0)
        # Drop only the piers hidden below the parapet. Keep consuming
        # their random turn so the traffic and the visible piers match.
        if ring and (z > -17.0 or (x < 0.0 and z > -52.0)):
            continue
        piers[j % 3].append(T(x, SEA, z) @ Y(angle) @ S(r, level - SEA, r * 0.871))
    for style in range(3):
        if piers[style]:
            install(s, terrace(style), v(piers[style]), family(631 + style, len(piers[style])))
    with s.scope(rise(104.59, 106.79, 79.0)), s.scope(T(63.0, -8.67, -33.0) @ Y(-1.073)):
        conservatory(s, low, ring)
    with s.scope(rise(104.84, 107.06, 78.0)), s.scope(T(54.0, 0.0, -61.0) @ Y(-0.74)):
        split_spire(s, low)


def conservatory(s, low, ring=False):
    """The central orchard. Stacked, inhabited gardens held around a glass
    winter garden. A crown of trees gives the arches a familiar unit of size."""
    rng = np.random.default_rng(4137)
    s.add(
        skin([0.0, 0.14, 0.58, 0.81, 0.944, 1.0], [1.0, 0.91, 0.61, 0.71, 0.84, 0.92], 38),
        T(y=-60.0) @ S(9.0, 60.0, 7.3),
        NIGHT,
    )
    x = np.cos(np.arange(16) * tau / 16)
    z = np.sin(np.arange(16) * tau / 16)
    s.add(
        cube(0.0),
        bar(xyz(x * 8.84, -59.0, z * 7.23), xyz(x * 5.713, -28.0, z * 4.827), 0.477),
        WHITE,
    )
    s.add(
        cube(0.0),
        bar(xyz(x * 5.713, -28.0, z * 4.827), xyz(x * 9.943, -1.84, z * 8.426), 0.337),
        BRASS,
    )
    for j in range(2 if ring else 4):
        y = -j * 5.761
        radius = (14.923, 11.84, 10.773, 8.87)[j]
        # Distinct swept eaves, ribbed soffit and a recessed band of light.
        below = [
            (5.137, -3.1),
            (6.773, -2.43),
            (radius * 0.89, -1.17),
            (radius - 0.16, -0.861),
            (radius, -0.71),
            (radius, -0.157),
            (radius - 0.57, 0.0),
            (5.7, 0.0),
        ]
        s.add(lathe(below, n=48), T(y=y) @ S(1.0, 1.0, 0.797), WHITE)
        s.add(annulus(y - 0.521, radius + 0.071, 0.289, 0.597, 48), S(1.0, 1.0, 0.797), SLATE)
        s.add(annulus(y - 0.636, radius + 0.116, 0.092, 0.337, 48), S(1.0, 1.0, 0.797), HONEY)
        s.add(annulus(y + 0.133, radius - 0.81, 0.421, 3.11, 48), S(1.0, 1.0, 0.797), GARDEN)
        s.add(annulus(y + 0.891, radius - 0.24, 0.093, 0.117, 48), S(1.0, 1.0, 0.797), EDGE)
        a = np.arange(64) * tau / 64
        xx = (radius - 0.273) * np.cos(a)
        zz = (radius - 0.273) * np.sin(a) * 0.797
        s.add(cube(0.0), bar(xyz(xx, y - 0.13, zz), xyz(xx, y + 0.96, zz), 0.061), NICKEL)
        s.add(
            cube(0.0),
            bar(
                xyz(xx * 0.92, y - 1.11, zz * 0.92),
                xyz(xx * 0.59, y - 3.716, zz * 0.59),
                0.14,
                0.31,
            ),
            BRASS,
        )
        count = 23 if low else 58
        t = rng.uniform(0.0, tau, count)
        r = radius - rng.uniform(1.377, 3.261, count)
        height = rng.uniform(0.736, 2.741, count) * (1.0 if not j else 0.671)
        roots = xyz(r * np.cos(t), y + 0.117, r * np.sin(t) * 0.791)
        centres = roots + xyz(rng.uniform(-0.347, 0.347, count), height * 0.83, 0.0)
        s.add(cube(0.0), bar(roots, centres, 0.138), FAWN)
        tints = v(
            [
                GARDEN,
                mat("666833", 0.036, 0.664, 0.0, 0.151, 324),
                mat("a27329", 0.1, 0.611, 0.0, 0.184, 324),
                mat("96351a", 0.087, 0.663, 0.0, 0.143, 324),
            ]
        )
        size = xyz(0.327 * height, 0.53 * height, 0.437 * height)
        pigments = tints[rng.integers(4, size=count)]
        height *= rng.uniform(0.73, 1.16, count)
        s.add(ball(7, 5), series(centres, size * 0.79, t), pigments)
        for d in range(3 if j == 0 else 2):
            a = t * 17.73 + 2.094 * d
            branch = centres + xyz(
                0.177 * height * np.cos(a), (0.163 * d - 0.161) * height, 0.246 * height * np.sin(a)
            )
            s.add(
                ball(6, 4),
                series(branch, size * rng.uniform(0.381, 0.731, (count, 1)), a),
                pigments,
            )
        if j == 0:
            # Individual clusters of young leaves, irregular in every axis.
            # They keep an intricate silhouette against the sky and dome.
            clumps = 7 if low else 15
            buds = np.repeat(centres, clumps, axis=0)
            normal = unit(rng.normal(size=buds.shape))
            ext = np.repeat(size, clumps, axis=0)
            h = rng.uniform(0.23, 0.397, len(buds))
            foliage = buds + normal * ext * rng.uniform(0.653, 1.043, (len(buds), 1))
            colors = np.repeat(pigments, clumps, axis=0)
            colors[:, :3] *= rng.uniform(0.617, 1.731, (len(buds), 1))
            s.add(
                ball(4, 3),
                series(foliage, ext * h[:, None], rng.uniform(0.0, tau, len(buds))),
                colors,
            )
        if not low:
            # Trailing vines break the bright horizontal lines of the eaves.
            positions = xyz(
                (radius + 0.178) * np.cos(t), y - 0.213, (radius + 0.13) * np.sin(t) * 0.797
            )
            s.add(
                ball(5, 3),
                series(positions, xyz(0.12 * height, 0.497 * height, 0.18 * height)),
                GARDEN,
            )
            stem = ribbon(
                [
                    (0.0, 0.0, 0.0),
                    (0.047, -0.43, 0.017),
                    (0.016, -0.71, 0.031),
                    (0.043, -1.23, 0.013),
                ],
                [0.043, 0.061, 0.041, 0.013],
                4,
            )
            s.add(stem, series(positions, height * 0.837, t), pigments)
    a = np.linspace(0.0, pi * 0.5, 11)
    r = np.cos(a)
    h = np.sin(a)
    s.add(skin(h, r, 40, flute=0.023, sides=10), S(8.373, 5.94, 6.347), AZURE)
    for j in range(24):
        t = tau * j / 24.0
        pts = xyz(8.51 * r * cos(t), 6.01 * h, 6.51 * r * sin(t))
        s.pipe(pts, 0.079 if j % 3 else 0.157, WHITE if j % 3 else EDGE, 6)
    for y in (0.607, 2.641, 4.977):
        radius = 8.637 * np.sqrt(1.0 - (y / 6.11) ** 2)
        s.add(annulus(y, radius, 0.117, 0.229, 36), S(1.0, 1.0, 0.747), BRASS)
    s.cyl((0.0, 6.15, 0.0), 1.071, 0.511, EDGE, n=24)
    s.cyl((0.0, 6.411, 0.0), 0.989, 0.113, LUMEN, n=24)
    # A thin set of paired elevated paths curves toward the next platform.
    t = np.linspace(0.0, 1.0, 21)
    for side in (-1.0, 1.0):
        x = side * (4.617 + 18.0 * t)
        y = -6.31 - 0.446 * sin(pi * 0.027) * t + 1.317 * np.sin(t * pi)
        z = 6.517 + 4.113 * t * t
        s.pipe(xyz(x, y, z), 0.374, NICKEL, 9)
        s.pipe(xyz(x, y + 0.36, z + 0.02), 0.171, WHITE, 7)
        s.pipe(xyz(x, y + 0.096, z + 0.377), 0.097, HONEY, 6)


def split_spire(s, low):
    """Twin inhabited sails open around an elevator race. Arc-shaped spines,
    oblique outriggers and three suspended observation decks break the rhythm
    of the smaller towers without competing with the orbital machine."""
    h = np.linspace(0.0, 1.0, 18)
    for sign in (-1.0, 1.0):

        def sail(u):
            return 2.41 + 4.75 * np.sin(pi * u * 0.912) + 0.59 * u

        x = sign * sail(h)
        y = SEA + (83.73 + 3.41 * sign) * h
        w = 3.811 - 1.46 * h - 1.743 * h**9
        z = 4.1 - 1.117 * h - 2.311 * h**9
        # The outer spar is ivory. Inset black glass faces the light well.
        at = np.linspace(0.0, tau, 25)[None, :]
        shell = xyz(x[:, None] + w[:, None] * np.cos(at), y[:, None], -z[:, None] * np.sin(at))
        uv = np.stack(np.broadcast_arrays(at / tau, h[:, None]), axis=-1)
        mesh = Shape(shell, gridcols(25, len(h)), uv=uv)
        # Uniform UV density irrespective of the number of longitudinal sections.
        s.add(
            mesh,
            I,
            mat("2d4d5b", 0.681, 0.161, 0.0, 0.024, 322, 1.0, 1.0),
            extra=(14.0, 28.0, 0.0, 0.0),
        )
        for t in (0.0, 0.481, 1.043, 1.727, 2.217, 2.841):
            points = xyz(x + sign * w * np.cos(t), y, z * np.sin(t))
            radius = 0.43 if t < 0.7 else 0.237
            s.pipe(points, radius, CERAMIC if t < 2.0 else EDGE, 7)
            if t < 0.7:
                s.pipe(points + v([0.161 * sign, 0.0, 0.37]), 0.081, ICE, 6)
        for i in range(3, 17):
            s.add(wheel(0.77, 18), T(x[i], y[i], 0.0) @ S(w[i] * 1.131, 0.617, z[i] * 1.131), WHITE)
            s.add(
                wheel(0.84, 18),
                T(x[i], y[i] - 0.43, 0.0) @ S(w[i] * 1.081, 0.173, z[i] * 1.081),
                BRASS,
            )
        s.link((x[-1], y[-1] - 0.46, 0.0), (x[-1] * 0.851, y[-1] + 4.61, 0.0), 0.147, EDGE, n=8)
        s.cyl((x[-1] * 0.851, y[-1] + 4.61, 0.0), 0.181, 0.741, HONEY, n=7, b=0.0)
        # Structural harp suspended between the two towers. Deliberately
        # leave the central void clear through the middle floors.
        for j in range(6):
            s.link(
                (x[-2], y[-2], 0.0),
                (sign * (0.483 + j * 0.671), -2.279, 1.827),
                0.046 if j else 0.091,
                BRASS,
                n=5,
            )
    for y in (-37.0, -19.631, -2.37):
        extent = 6.97 if y < -9.0 else 5.85
        s.box((0.0, y, 0.0), (2.0 * extent, 1.53, 4.43), SLATE, 0.113)
        s.box((0.0, y + 0.643, 0.0), (2.0 * extent, 0.327, 4.69), WHITE, 0.137)
        s.box((0.0, y - 0.473, 0.0), (2.0 * extent, 0.151, 4.513), LUMEN, 0.0)
        s.box((0.0, y + 0.056, 2.219), (2.0 * extent, 0.483, 0.191), GARDEN, 0.0)
        for k in (-1.0, 1.0):
            s.beam((k * extent, y - 4.113, 0.0), (0.0, y - 0.71, 0.0), 0.53, 1.473, NICKEL)

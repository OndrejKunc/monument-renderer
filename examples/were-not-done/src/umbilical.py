"""Paired cryo service booms folding outboard on launch day.
The hinge and coupler move as one articulated part. Each boom routes
its two fluid circuits through the pivot instead of a loose overhead line.
"""

from gantry import *

HINGE = 8.147
BACK = -8.541


def angle(t, side, tier):
    start = 144.017 + 0.051 * (side > 0) + 0.121 * (tier == 0)
    # Detach at crawl speed, accelerate clear, then damp the final travel.
    return side * (1.79 * smooth(start, start + 2.124, t) + 0.026 * smooth(start, start + 0.211, t))


def nozzle(s, side, y, z):
    facing = Z(-pi * 0.5 * side)
    # Recessed socket and the ring of the lock on the pivoting equipment.
    for d, r, h, paint in [
        (3.179, 0.321, 0.287, graphite),
        (3.232, 0.35, 0.216, zinc),
        (3.349, 0.324, 0.178, billet),
        (3.437, 0.321, 0.136, oxide),
        (3.668, 0.257, 0.397, chrome),
        (3.919, 0.283, 0.114, handrail),
        (4.11, 0.244, 0.314, billet),
        (4.247, 0.317, 0.143, graphite),
    ]:
        s.cyl((d * side, y, z), r, h, paint, facing, n=29, b=0.041)
    s.add(wheel(0.573, 30), T(side * 3.068, y, z) @ facing @ S(0.331, 0.213, 0.331), clamp)
    s.cyl((3.118 * side, y, z), 0.217, 0.063, heatshield, facing, n=29)
    s.cyl((3.075 * side, y, z), 0.163, 0.057, unlit, facing, n=29)
    s.cyl((2.989 * side, y, z), 0.237, 0.061, loam, facing, n=32)
    ms = v([T(3.569 * side, y, z) @ X(i * tau / 9.0) @ T(0.0, 0.0, 0.378) for i in range(9)])
    s.add(drum(10, 0.0), ms @ facing @ S(0.031, 0.731, 0.031), chrome)
    s.add(drum(8, 0.0), ms @ T(x=-side * 0.397) @ facing @ S(0.053, 0.081, 0.053), graphite)
    s.add(cube(0.119), ms @ T(x=-side * 0.25) @ S(0.359, 0.103, 0.119), oxide)
    s.add(cube(0.036, 1), ms @ T(x=side * 0.21) @ S(0.141, 0.117, 0.127), nickel)
    for k in (-1, 1):
        m = T(4.231 * side, y + k * 0.54, z)
        s.add(cube(0.071), m @ S(0.717, 0.427, 0.661), slate)
        s.add(cube(0.031), m @ T(-0.164 * side, 0.0, 0.0) @ S(0.43, 0.328, 0.714), safety)
        s.add(drum(14), m @ T(-0.473 * side, 0.0, 0.0) @ facing @ S(0.082, 0.263, 0.082), nickel)
        s.add(drum(22), m @ T(-0.564 * side, 0.0, 0.0) @ facing @ S(0.127, 0.094, 0.127), clamp)
        s.add(cube(0.031), m @ T(0.19 * side, -k * 0.313, 0.0) @ S(0.179, 0.431, 0.556), graphite)


def boom(s, side, tier):
    y, z = [(34.977, -0.381), (57.428, -0.119)][tier]
    x = side * HINGE
    home = s.parent
    # Solid mast pivots with service pipes at both ends.
    s.box((x, y - 0.883, BACK - 0.711), (2.176, 0.513, 1.744), slate, b=0.019)
    s.box((x, y + 0.644, BACK - 0.714), (2.193, 0.431, 1.734), slate, b=0.019)
    for k in (-1, 1):
        s.cyl((x, y + 0.927 * k, BACK), 0.722, 0.269, safety, n=33)
        s.cyl((x, y + 1.142 * k, BACK), 0.59, 0.316, fogblue, n=33)
        s.cyl((x, y + 1.317 * k, BACK), 0.407, 0.197, primer, n=33)
        s.cyl((x, y + 0.581 * k, BACK), 0.534, 0.513, nickel, n=33)
        s.box((x, y + 1.16 * k, BACK - 0.987), (1.953, 0.477, 2.079), fogblue, b=0.017)
        s.beam(
            (x, y + 1.183 * k, BACK - 0.188), (x, y + 2.623 * k, BACK - 1.583), 0.371, 0.296, slate
        )
        pin(s, T(x, y + k * 1.099, BACK) @ radial(16, 0.644, 0.0), 0.043, chrome, True)
    base = T(x, y, BACK)
    s.under(s.group(lambda c: base @ Y(angle(c.t, side, tier)) @ T(-x, -y, -BACK)))
    s.cyl((x, y, BACK), 0.646, 1.491, primer, n=38)
    s.cyl((x, y, BACK), 0.681, 0.214, graphite, n=41)
    nozzle(s, side, y, z)
    # Profiled truss with transverse pick-up. Front portion in the free
    # space between the solid motors. Leave a path by the upper raceway.
    a = side * 4.283
    for dy in (-0.797, 0.127):
        for dz in (-0.51, 0.51):
            s.box(
                (x + dz, y + dy, (BACK + z) * 0.5),
                (0.177, 0.214, z - BACK + 1.143),
                primer,
                b=0.041,
            )
            s.box(
                ((x + a) * 0.5, y + dy, z + dz), (abs(x - a) + 0.47, 0.211, 0.157), primer, b=0.041
            )
            s.box(
                (x + dz, y + dy + 0.111, (BACK + z) * 0.5),
                (0.246, 0.031, z - BACK + 1.177),
                oxide,
                b=0.023,
            )
            s.box(
                ((x + a) * 0.5, y + dy + 0.111, z + dz),
                (abs(x - a) + 0.483, 0.031, 0.211),
                oxide,
                b=0.023,
            )
    for dz in (-0.51, 0.51):
        for i in range(8):
            z0 = mix(BACK, z, float(i) / 8)
            z1 = mix(BACK, z, float(i + 1) / 8)
            j = float(i % 2)
            s.beam(
                (x + dz, y - 0.781 + 0.877 * j, z0),
                (x + dz, y + 0.096 - 0.877 * j, z1),
                0.093,
                0.081,
                oxide,
            )
            s.beam((x + dz, y - 0.781, z1), (x + dz, y + 0.138, z1), 0.127, 0.112, graphite)
            s.box((x + dz, y - 0.113, z1), (0.161, 0.223, 0.181), safety, b=0.027)
        for i in range(4):
            x0 = mix(a, x, i * 0.25)
            x1 = mix(a, x, (i + 1) * 0.25)
            k = i % 2
            s.beam(
                (x0, y - 0.781 + 0.871 * k, z + dz),
                (x1, y + 0.09 - 0.871 * k, z + dz),
                0.097,
                0.087,
                primer,
            )
            s.beam((x1, y - 0.781, z + dz), (x1, y + 0.086, z + dz), 0.11, 0.109, oxide)
    s.box((x, y - 0.829, (BACK + z) * 0.5), (1.149, 0.113, z - BACK + 0.176), tread, b=0.011)
    s.box(((x + a) * 0.5, y - 0.834, z), (abs(x - a) + 1.081, 0.111, 1.146), tread, b=0.011)
    # Multi-diameter insulated hoses follow the service corridor, tapering
    # down to the actual connector. Cleats bind them to the truss.
    for width, dy, d, skin, sock in [
        (0.188, 0.39, 0.02, ceramic, graphite),
        (0.108, 0.077, -0.232, rust, nickel),
        (0.057, 0.046, 0.319, graphite, safety),
        (0.057, 0.133, 0.361, graphite, safety),
    ]:
        path = [
            (side * 4.226, y + dy * 0.2, z + d * 0.33),
            (side * 4.737, y + dy * 0.6, z + d * 0.76),
            (side * 5.311, y + dy, z + d),
            (side * 6.147, y + dy, z + d),
            (side * (HINGE + d - 0.81), y + dy, z + d),
            (side * (HINGE + d - 0.261), y + dy, z + d - 0.141),
            (side * (HINGE + d), y + dy, z + d - 0.737),
            (side * (HINGE + d), y + dy, -1.936),
            (side * (HINGE + d), y + dy, -4.331),
            (side * (HINGE + d), y + dy, -6.79),
            (side * (HINGE + d), y + dy, -7.327),
            (side * (HINGE + 0.217 * d), y + dy, -7.921),
        ]
        plumbing(s, path, width, skin, 37, 11)
        positions = v(
            [(side * (HINGE + d), y + dy, u) for u in (-2.32, -3.317, -4.331, -6.087, -7.0)]
        )
        s.add(
            drum(12), series(positions) @ X(pi / 2) @ S(width * 1.139, 0.081, width * 1.139), sock
        )
        s.add(
            drum(12),
            series([(side * 5.392, y + dy, z + d), (side * 6.251, y + dy, z + d)])
            @ Z(pi / 2)
            @ S(width * 1.16, 0.093, width * 1.16),
            sock,
        )
    for i in range(3):
        path = [
            (4.018 * side, y - 0.376, z + 0.034),
            (4.311 * side, y - 0.967, z + 0.093),
            (4.78 * side, y - 1.235 - i * 0.081, z + 0.164),
            (5.331 * side, y - 1.639 - i * 0.111, z + 0.211),
            (6.611 * side, y - 1.513 - i * 0.083, z + 0.357),
            (7.413 * side, y - 0.881, z + 0.441),
            (8.181 * side, y - 0.307, z + 0.346),
        ]
        plumbing(s, path, 0.029, cable if i != 1 else safety, 34, 8)
    for k in range(2):
        s.box(((6.77 + 0.717 * k) * side, y - 0.976, z), (0.11, 0.41, 1.173), clamp, b=0.023)
    for ai in (0.0, 0.31):
        pos = (x, y + 0.381 + ai, z + 0.371)
        s.box(pos, (0.317, 0.276, 0.243), slate, b=0.044)
        s.box(
            v(pos) + v([0.0, 0.0, 0.121]),
            (0.23, 0.129, 0.072),
            cream_light if ai else amber,
            b=0.074,
        )
    edge(s, (x + 0.591 * side, y - 0.66, BACK), (x + 0.591 * side, y - 0.66, z + 0.478), cream)
    # Indices painted on the front plates, legible at the maintenance distance.
    s.box((side * 6.977, y - 0.289, z + 0.594), (1.371, 0.676, 0.086), slate, b=0.019)
    incise(
        s,
        ("LH" if side < 0 else "LO") + ("  02" if tier == 1 else "  01"),
        (side * 6.977, y - 0.289, z + 0.65),
        1.057,
        0.011,
        ceramic,
        name="BarlowCondensed-Bold",
    )
    s.under(home)


def disconnects(s):
    for side in (-1.0, 1.0):
        for tier in (0, 1):
            boom(s, side, tier)

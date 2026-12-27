"""Transport, flameproof field wiring and the perimeter of the launch site."""

import numpy as np
from scipy.spatial import cKDTree

from form import S, T, X, Y, Z, ball, bar, cos, cube, drum, lit, mat, pi, series, sin, unit, v
from shore_port import (
    ALLOY,
    BEACON,
    BLUE,
    INK,
    LAMP,
    OCHRE,
    PIPE,
    SAPPHIRE,
    SCARLET,
    SHADOW,
    THERMAL,
    Yard,
)
from shore_site import intersections

FLASH = lit("c7ddff", 3.76)
CHROME = mat("cfd1ce", 0.83, 0.38)
CURB = mat("81796d", 0.079, 0.718)
RUBBER = mat("22242b", 0.02, 0.764)
PAINT = mat("f4f4ef", 0.167, 0.531)
LENS = mat("132333", 0.29, 0.19)
GARNET = mat("b32017", 0.39, 0.417)


def approach(s):
    """Continue the paired rails at the exact gauge used by the platform."""
    yard = Yard(s, 0.0, 0.0, 0.0)
    rail = yard.box
    for side in (-1, 1):
        for d in (-0.87, 0.87):
            x = side * (3.816 + d)
            rail(x, 0.074, 271.0, 0.277, 0.145, 430.24, SHADOW)
            rail(x, 0.151, 271.0, 0.099, 0.04, 430.21, CHROME)
        sleepers = np.arange(56.336, 486.0, 0.987)
        end = series([(side * 3.732, 0.037, z) for z in sleepers])
        yard.mesh(cube(0), end @ S(2.777, 0.064, 0.148), ALLOY)
        for k, rim in [(6.33, OCHRE), (5.903, PAINT)]:
            rail(side * k, 0.043, 271.0, 0.146, 0.092, 430.24, rim)
        for z1, z2 in [(56.0, 98.0), (111.0, 259.0), (273.0, 341.0), (353.0, 424.0)]:
            span = np.arange(z1, z2, 0.697)
            marks = series([(side * 6.948, 0.041, z) for z in span])
            yard.mesh(cube(0), marks @ S(0.384, 0.126, 0.583), CURB)
            markers = marks[::6]
            yard.mesh(cube(0), markers @ T(y=0.166) @ S(0.244, 0.519, 0.233), OCHRE)
            yard.mesh(cube(0), markers @ T(y=0.424) @ S(0.183, 0.091, 0.171), FLASH)


def coordinates(line, run, offset=0.0):
    p, n, chain, *_ = line
    xz = np.column_stack([np.interp(run, chain, t) for t in p.T])
    normal = unit(np.column_stack([np.interp(run, chain, t) for t in n.T]))
    xz += normal * offset
    angle = np.arctan2(-normal[:, 1], normal[:, 0])
    return xz, angle


def grade_lights(s, plan):
    # Recessed amber route lighting around the ring road. Tall lamps are
    # excluded from the plume axis and from the level crossing approaches.
    keep_clear = cKDTree([center for center, _ in intersections(plan)])
    posts = []
    poles = []
    for i, line in enumerate(plan.lines):
        p, n, chain, w, y, k = line
        if i == 0:
            continue
        for sign in (-1, 1):
            t = np.arange(3.127, chain[-1] - 2.0, 6.38 if i in (1, 2) else 17.30)
            xz, angle = coordinates(line, t, sign * (w * 0.5 + 0.71))
            dist, index = keep_clear.query(xz)
            ok = (dist > 9.6) & (np.hypot(*xz.T) > 59.0)
            h, _, wet, forest, clear = plan.land(*xz.T)
            ok &= (clear > -0.43) & (wet > 4.0)
            pos = np.column_stack([xz[:, 0], h + 0.251, xz[:, 1]])
            posts.append(series(pos[ok], yaw=angle[ok]))
        runs = np.arange(22.17, chain[-1] - 9.0, 36.42 if i < 4 else 54.37)
        xz, angle = coordinates(line, runs, w * 0.5 + 1.886)
        dist, index = keep_clear.query(xz)
        h, _, wet, forest, clear = plan.land(*xz.T)
        keep = (
            (dist > 12.0)
            & (np.hypot(*xz.T) > 72.0)
            & (clear > 0.58)
            & (wet > 8.0)
            & (forest < 0.13)
        )
        pos = np.column_stack([xz[:, 0], h, xz[:, 1]])
        poles.append(series(pos[keep], yaw=angle[keep]))
    points = np.concatenate(posts)
    for y, h, r, surf in [
        (0.0, 0.667, 0.144, THERMAL),
        (0.23, 0.18, 0.16, INK),
        (0.257, 0.043, 0.183, LAMP),
    ]:
        s.add(cube(0), points @ T(y=y) @ S(r, h, r), surf)
    lamps = np.concatenate(poles)
    for trans, surf in [
        (T(y=0.264) @ S(0.71, 0.66, 0.71), CURB),
        (T(y=1.1) @ S(0.31, 1.66, 0.31), INK),
        (T(y=4.31) @ S(0.164, 8.31, 0.164), PIPE),
        (bar((0.0, 7.617, 0.0), (-1.43, 8.471, 0.0), 0.117), ALLOY),
        (T(-1.091, 8.467, 0.0) @ S(2.36, 0.184, 0.131), PIPE),
        (T(-2.01, 8.431, 0.0) @ S(1.38, 0.273, 0.617), ALLOY),
        (T(-2.014, 8.284, 0.0) @ S(1.181, 0.097, 0.526), LAMP),
    ]:
        s.add(cube(0), lamps @ trans, surf)


def guardrails(s, plan):
    for i, a, b, sign in [
        (2, 9.0, 119.0, 1.0),
        (2, 177.0, 221.0, 1.0),
        (2, 311.0, 391.0, -1.0),
        (2, 461.0, 542.0, -1.0),
        (2, 731.0, 815.0, 1.0),
        (1, 93.0, 136.0, 1.0),
        (3, 27.0, 59.0, 1.0),
        (4, 26.0, 128.0, -1.0),
        (9, 113.0, 191.0, 1.0),
        (10, 33.0, 147.0, -1.0),
    ]:
        line = plan.lines[i]
        p, n, chain, w, y, k = line
        count = int((b - a) / 2.43)
        points, angle = coordinates(line, np.linspace(a, b, count), sign * (0.5 * w + 1.644))
        xy = np.column_stack([points[:, 0], np.full(count, 0.42), points[:, 1]])
        xy[[0, -1], 1] = -0.216
        legs = series(xy[1:-1], yaw=angle[1:-1])
        s.add(cube(0), legs @ T(y=-0.231) @ S(0.137, 0.794, 0.121), ALLOY)
        s.add(cube(0), legs[::3] @ T(y=0.177) @ S(0.157, 0.17, 0.299), OCHRE)
        for high, finish in [(0.04, THERMAL), (-0.084, ALLOY)]:
            row = xy + v([0.0, high, 0.0])
            s.add(cube(0), bar(row[:-1], row[1:], 0.138, 0.147), finish)


def wheels(vehicle, axles, width, r):
    tires = []
    hubs = []
    for z in axles:
        for side in (-1, 1):
            tires.append((side * (width * 0.5 - 0.251), r, z))
            hubs.append((side * (width * 0.5 - 0.071), r, z))
    for pos, rad, depth, skin in [(tires, r, 0.412, RUBBER), (hubs, 0.617 * r, 0.186, ALLOY)]:
        vehicle.mesh(drum(10, 0), series(pos) @ Z(pi * 0.5) @ S(rad, depth, rad), skin)


def utility(vehicle, paint=PAINT, powered=False):
    """Survey van with marked flanks and a roof work light."""
    body = vehicle.box
    wheels(vehicle, [-1.854, 1.791], 2.119, 0.393)
    body(0.0, 0.424, 0.0, 1.844, 0.349, 5.585, RUBBER)
    body(0.0, 0.913, 0.0, 2.073, 0.881, 5.614, paint)
    body(0.0, 1.688, -0.221, 2.04, 0.924, 4.987, paint)
    body(0.0, 2.163, -0.276, 2.084, 0.146, 4.903, THERMAL)
    body(0.0, 1.681, 2.379, 1.938, 0.89, 0.241, LENS, X(-0.26))
    body(0.0, 1.184, 2.614, 2.041, 0.336, 0.917, paint)
    body(0.0, 0.811, 2.873, 1.497, 0.473, 0.231, INK)
    body(0.0, 0.553, 2.864, 2.15, 0.297, 0.421, ALLOY)
    body(0.0, 0.498, -2.841, 2.147, 0.281, 0.277, ALLOY)
    body(0.0, 2.317, 0.628, 1.623, 0.177, 0.336, INK)
    for side in (-1, 1):
        body(side * 1.019, 1.727, 1.463, 0.086, 0.687, 1.464, LENS)
        body(side * 0.481, 1.721, -2.747, 0.841, 0.663, 0.146, LENS)
        body(side * 1.042, 1.216, -0.671, 0.054, 0.21, 4.361, BLUE)
        body(side * 1.184, 1.547, 1.904, 0.245, 0.324, 0.133, INK)
        body(side * 0.841, 0.842, 2.93, 0.48, 0.251, 0.183, LAMP if powered else THERMAL)
        body(side * 0.973, 0.911, -2.853, 0.144, 0.567, 0.134, BEACON if powered else GARNET)
        body(side * 0.647, 2.389, 0.626, 0.311, 0.117, 0.274, OCHRE)


def response(vehicle, kind=0, powered=False):
    """Three-axle response tender or utility tanker."""
    body = vehicle.box
    shaft = vehicle.shaft
    paint = GARNET if not kind else PAINT
    wheels(vehicle, [-3.717, -2.044, 3.027], 2.862, 0.611)
    body(0.0, 0.696, 0.0, 2.286, 0.561, 9.791, RUBBER)
    body(0.0, 1.241, 2.977, 2.886, 0.932, 3.964, paint)
    body(0.0, 2.431, 2.784, 2.788, 1.62, 3.333, paint)
    body(0.0, 2.563, 4.571, 2.701, 1.21, 0.331, LENS, X(-0.28))
    body(0.0, 2.533, 4.734, 0.119, 1.261, 0.107, ALLOY, X(-0.28))
    body(0.0, 3.263, 2.809, 2.963, 0.249, 3.471, THERMAL)
    body(0.0, 1.369, 5.042, 2.223, 0.724, 0.241, INK)
    for dy in (1.194, 1.426, 1.656):
        body(0.0, dy, 5.154, 2.087, 0.086, 0.073, PIPE)
    body(0.0, 0.931, 4.98, 3.015, 0.293, 0.585, ALLOY)
    body(0.0, 0.792, -4.931, 2.887, 0.297, 0.494, ALLOY)
    body(0.0, 1.047, -1.966, 2.867, 0.403, 5.886, INK)
    if kind:
        shaft(0.0, 2.41, -1.971, 1.347, 5.85, THERMAL, X(pi * 0.5), 14)
        for t in (-4.051, -1.97, 0.116):
            shaft(0.0, 2.41, t, 1.391, 0.177, SAPPHIRE, X(pi * 0.5), 14)
        shaft(0.0, 3.819, -2.0, 0.479, 0.261, ALLOY, n=8)
        body(0.0, 2.14, -4.986, 1.43, 0.134, 0.149, PIPE)
    else:
        body(0.0, 2.281, -1.974, 2.892, 2.157, 5.891, paint)
        body(0.0, 3.42, -1.984, 2.929, 0.188, 5.998, THERMAL)
        shaft(0.0, 3.264, -1.154, 0.331, 1.697, PIPE)
        shaft(0.0, 4.077, -0.348, 0.139, 2.712, ALLOY, X(pi * 0.5))
        body(0.0, 2.067, -4.974, 2.341, 1.61, 0.162, ALLOY)
        for sign in (-1, 1):
            for dz in (-3.817, -1.986, -0.131):
                body(sign * 1.449, 2.36, dz, 0.111, 1.472, 1.627, PIPE)
            body(sign * 1.46, 1.396, -1.947, 0.147, 0.171, 5.762, OCHRE)
            body(sign * 1.07, 3.646, -1.946, 0.116, 0.21, 5.797, PIPE)
    for side in (-1, 1):
        body(side * 1.417, 2.497, 3.214, 0.139, 0.973, 1.917, LENS)
        body(side * 1.627, 2.357, 3.89, 0.361, 0.512, 0.196, INK)
        body(side * 1.277, 1.357, 5.041, 0.339, 0.391, 0.347, FLASH if powered else THERMAL)
        body(side * 1.167, 0.823, -5.177, 0.39, 0.193, 0.149, BEACON if powered else SCARLET)
        body(side * 1.03, 3.491, 3.918, 0.663, 0.261, 0.356, BLUE if not powered else LAMP)
        body(side * 1.455, 1.356, 3.0, 0.127, 0.211, 3.884, OCHRE)
    shaft(1.121, 3.873, 1.706, 0.051, 1.279, INK, n=5)


def convoy(s, plan):
    # The nearest lots are clear. A pair of response vehicles are already
    # driving away from the table on the outer access road to the west.
    def egress(index, start, length, speed, offset):
        lane = plan.lines[index]

        def pose(c):
            travelled = np.clip((c.t - 140.0) * speed, 0.0, length)
            xz, yaw = coordinates(lane, np.array([start + travelled]), offset)
            return T(xz[0, 0], lane[4] - 0.012, xz[0, 1]) @ Y(yaw[0])

        return s.group(pose, parent=0)

    s.under(egress(1, 182.0, 157.0, 9.77, 1.691))
    response(Yard(s, 0.0, 0.0, 0.0), powered=True)
    s.under(egress(1, 152.0, 162.0, 9.72, 1.691))
    utility(Yard(s, 0.0, 0.0, 0.0), paint=OCHRE, powered=True)
    s.under(egress(11, 63.0, 274.0, 12.319, 1.817))
    utility(Yard(s, 0.0, 0.0, 0.0), powered=True)
    s.under(0)
    # Radio and umbilical crews, logistics, and tenders at serviced bays.
    for x, z, yaw, kind in [
        (-377.0, -113.0, 0.0, 1),
        (-383.0, -113.0, 0.0, 1),
        (-318.0, -122.0, pi, 0),
        (247.0, -76.0, pi, 1),
        (255.0, -76.0, pi, 1),
        (175.0, 196.0, 0.0, 0),
        (182.0, 196.0, 0.0, 0),
        (-601.0, 145.0, 0.0, 1),
        (-615.0, 146.0, 0.0, 1),
        (-47.0, 447.0, 0.0, 0),
    ]:
        response(Yard(s, x, 0.043, z, yaw), kind)
    for x, z, yaw, n in [
        (-283.0, -111.0, pi, 3),
        (-416.0, -154.0, pi * 0.5, 2),
        (-317.0, 242.0, 0.0, 5),
        (-239.0, 243.0, pi, 5),
        (163.0, -71.0, pi, 2),
        (251.0, 222.0, 0.0, 3),
        (58.0, 442.0, pi, 3),
    ]:
        for k in range(n):
            pos = v([x, 0.043, z]) + v([cos(yaw) * 4.347 * k, 0.0, -sin(yaw) * 4.347 * k])
            utility(Yard(s, *pos, yaw), paint=(PAINT, THERMAL, BLUE, OCHRE, PAINT)[k])


def trunk_main(s, plan, route, level):
    """Underground valves break out above ground over a bank of plinths.
    The two runs sit outside the primary blast apron. Their bends follow
    the route as continuous insulated tubes and terminate below grade.
    """
    from shore_site import rounded

    p, n, run = rounded(route, radius=4.127)
    h, _, _, _, _ = plan.land(*p.T)
    pos = np.column_stack([p[:, 0], h, p[:, 1]])
    deck = pos.copy()
    deck[:, 1] = level
    # Lower paired feet and the raised maintenance beam.
    for sign in (-1, 1):
        a, b = pos[::2].copy(), deck[::2].copy()
        shift = np.column_stack([n[::2, 0], n[::2, 0] * 0, n[::2, 1]]) * sign * 1.243
        a += shift
        b += shift
        a[:, 1] -= 0.52
        b[:, 1] -= 0.311
        s.add(cube(0), bar(a, b, 0.334, 0.334), CURB)
        feet = a.copy()
        feet[:, 1] += 0.472
        s.add(cube(0), series(feet) @ S(0.719, 0.513, 0.719), SHADOW)
    direction = np.arctan2(-n[:, 1], n[:, 0])
    support = series(deck[::2], yaw=direction[::2])
    s.add(cube(0), support @ T(y=-0.341) @ S(3.393, 0.297, 0.633), PIPE)
    s.add(cube(0), support @ T(y=-0.454) @ S(3.63, 0.163, 0.982), ALLOY)
    # Offset curves share tangent orientation even at the expansion joints.
    for j, (r, d, coat) in enumerate(
        ((0.273, -0.998, ALLOY), (0.24, 0.0, SHADOW), (0.221, 0.984, PIPE))
    ):
        line = deck.copy()
        line[:, 0] += d * n[:, 0]
        line[:, 2] += d * n[:, 1]
        line[:, 1] += r - 0.161
        begin = v([0.0, -(level + 1.94), 0.0])
        tube = np.vstack((line[0] + begin, line, line[-1] + begin))
        s.pipe(tube, r, coat, 10)
        sleeves = series(line[1::3], yaw=direction[1::3])
        s.add(
            drum(10, 0),
            sleeves @ X(pi * 0.5) @ S(r * 1.164, 0.211, r * 1.164),
            BLUE if not j else PIPE,
        )
        collar = series(line[[0, -1]], yaw=direction[[0, -1]])
        s.add(ball(10, 6), collar @ S(r * 1.076), coat)
        for t in (0, -1):
            x, y, z = line[t]
            s.cyl((x, y - 0.642, z), r * 1.274, 0.173, SAPPHIRE, n=10, b=0)
            s.cyl((x, y + 0.312, z), 0.086, 0.744, ALLOY, n=8, b=0)
            s.cyl((x, y + 0.669, z), 0.271, 0.071, SCARLET, n=8, b=0)
    # Concrete ends, remote controller, pilot lamp and access hoops.
    for k in (0, -1):
        x, y, z = pos[k]
        rack = Yard(s, x, y, z, direction[k])
        body = rack.box
        sign = -1.0 if k == 0 else 1.0
        body(0.0, -0.23, 0.0, 6.237, 0.921, 4.52, CURB)
        body(0.0, 0.26, 0.0, 4.79, 0.15, 2.978, ALLOY)
        body(2.46, 0.893, sign * 0.282, 0.717, 1.713, 2.317, SAPPHIRE)
        body(2.46, 1.777, sign * 0.282, 0.827, 0.194, 2.471, THERMAL)
        body(2.44, 2.048, sign * 0.159, 0.218, 0.534, 0.223, LAMP)
        for t in (-1.88, 0.0, 1.88):
            body(t, 0.89, 2.08 * sign, 0.081, 1.38, 0.078, OCHRE)
        for y in (0.774, 1.553):
            body(0.0, y, 2.08 * sign, 3.911, 0.071, 0.074, OCHRE)
        body(-2.313, 2.376, sign * 0.37, 0.137, 4.621, 0.134, ALLOY)
        body(-2.314, 4.79, sign * 0.37, 0.259, 0.26, 0.267, BEACON)


def cable_trench(s, plan, route, width=2.081):
    """Raised lids on concrete ducting follow the turf into the road verge."""
    from shore_site import rounded

    p, n, run = rounded(route, radius=3.18)
    h, _, _, _, _ = plan.land(*p.T)
    pos = np.column_stack([p[:, 0], h, p[:, 1]])

    def tray(row, width, depth, gap=1.0):
        first, last = row[:-1], row[1:]
        path = last - first
        right = unit(np.cross(v([0.0, 1.0, 0.0]), path))
        up = unit(np.cross(path, right))
        stack = series(0.5 * (first + last))
        stack[:, :3, 0] = right * width
        stack[:, :3, 1] = up * depth
        stack[:, :3, 2] = path * gap
        return stack

    # Ramp the final panels down to the inspection joint below the turf.
    pos[:, 1] -= 0.574 * np.clip(1.0 - (run[-1] - run) / 3.517, 0.0, 1.0)
    raw = pos.copy()
    raw[:, 1] -= 0.147
    s.add(cube(0), tray(raw, width + 0.276, 0.448), CURB)
    mid = pos + v([0.0, 0.102, 0.0])
    s.add(cube(0), tray(mid, width, 0.127, 0.973), CURB)
    for sign in (-1, 1):
        rail = mid.copy()
        rail[:, 0] += n[:, 0] * sign * (width * 0.5 - 0.16)
        rail[:, 2] += n[:, 1] * sign * (width * 0.5 - 0.16)
        rail[:, 1] += 0.083
        s.add(cube(0), tray(rail, 0.091, 0.074), ALLOY)


def kiosk(s, plan, x, z, side):
    h = float(plan.land(np.array([x]), np.array([z]))[0][0])
    yard = Yard(s, x, h, z, pi * 0.5 if side < 0.0 else -pi * 0.5)
    body = yard.box
    body(0.0, -0.179, 0.0, 9.38, 0.924, 6.693, CURB)
    body(0.0, 0.362, 0.0, 9.131, 0.217, 6.481, SHADOW)
    body(0.0, 1.96, 0.0, 7.597, 3.126, 4.918, THERMAL)
    body(0.0, 3.579, 0.0, 8.118, 0.228, 5.156, BLUE)
    body(0.0, 3.709, 0.0, 8.386, 0.187, 5.317, ALLOY)
    for sign in (-1, 1):
        body(0.0, 1.914, sign * 2.52, 6.926, 2.597, 0.241, ALLOY)
        body(0.0, 2.917, sign * 2.652, 6.917, 0.421, 0.139, BLUE)
        body(0.0, 1.632, sign * 2.659, 4.161, 1.858, 0.118, SHADOW)
        body(0.0, 1.632, sign * 2.737, 0.121, 1.976, 0.127, PIPE)
        body(1.472, 4.174, sign * 1.077, 2.136, 0.767, 1.496, THERMAL)
        body(1.472, 4.512, sign * 1.063, 1.116, 0.132, 1.122, SHADOW)
        body(-2.968, 1.707, sign * 2.796, 0.774, 1.671, 0.23, THERMAL)
        body(-2.968, 2.117, sign * 2.938, 0.489, 0.239, 0.083, LAMP)
    body(-3.831, 3.374, 0.0, 0.118, 6.074, 0.136, PIPE)
    body(-3.831, 6.379, 0.0, 0.223, 0.148, 0.217, BEACON)


def pump_gallery(s, plan):
    # The buried legs stop at the edge of the inner apron. Road crossings
    # are kept underground so that no maintenance vehicle fouls a pipe.
    trunk_main(s, plan, [(-39.0, -57.0), (-39.0, -69.0), (-57.0, -87.0), (-101.0, -87.0)], 1.554)
    trunk_main(s, plan, [(42.0, -57.0), (57.0, -57.0), (81.0, -81.0), (99.0, -81.0)], 1.634)
    cable_trench(s, plan, [(-39.0, -56.0), (-39.0, -47.6)])
    cable_trench(s, plan, [(41.0, -57.0), (36.0, -57.0), (31.0, -52.0)])
    cable_trench(s, plan, [(-102.0, -87.0), (-130.0, -87.0)], 3.776)
    cable_trench(s, plan, [(100.0, -81.0), (122.0, -81.0)], 3.776)
    kiosk(s, plan, -107.0, -87.0, -1.0)
    kiosk(s, plan, 105.0, -81.0, 1.0)


def service(s, plan):
    approach(s)
    grade_lights(s, plan)
    guardrails(s, plan)
    pump_gallery(s, plan)
    convoy(s, plan)

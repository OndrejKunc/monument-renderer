"""Macro model of a flip-chip assembly.

One unit here is a centimetre. The freshly exposed 18.4 mm field becomes
a single diced part. An uncovered interposer gives the camera access to the
bumps, memory stacks, routing, passivation and the metal artwork layer.
"""

from apex_fab import *
from apex_stage import PITCH


DIE = PITCH * 10.0
TOP = 0.3575
CORE = 0.28
SUB = 0.164
IP = 0.244
laminate = finish("0b202a", 0.356, 0.391, 4, 0.117)
epoxy = finish("101623", 0.24, 0.354, 5, 0.181)
silicide = finish("1c232f", 0.414, 0.236, 2, 0.128)
resist = finish("0c2e39", 0.393, 0.224, 3, 0.109)
polymer = finish("242b38", 0.343, 0.551, 5, 0.227)
lead = finish("a9a5a2", 0.839, 0.212, 4, 0.369)
sn = finish("cbd1d7", 0.749, 0.262, 4, 0.321)
oxide = finish("655243", 0.217, 0.386, 3, 0.527)
mount_gold = finish("bc863c", 0.893, 0.193, 2, 0.551)
ceramic = finish("d2c7a6", 0.109, 0.356, 3, 0.761)
barrier = finish("3b3431", 0.88, 0.261, 2, 0.191)
front = mat("103674", 0.831, 0.154, 0.0, 0.0, 206)
ram = mat("223659", 0.753, 0.224, 0.0, 0.0, 206, 1)
grid_surface = mat("133c49", 0.39, 0.24, 0.0, 0.0, 206, 2)
pcb = mat("0e2931", 0.31, 0.298, 0.0, 0.0, 206, 3)
etched = mat("e5ab4d", 0.87, 0.212, 0.0, 0.0, 208)
recess = mat("1e283a", 0.662, 0.214, 0.0, 0.0, 208, 1)


@lru_cache(60)
def outline(w, d, r):
    a = np.linspace(0.0, pi * 0.5, 12)
    z = np.stack([w * 0.5 - r + r * np.cos(a), d * 0.5 - r + r * np.sin(a)], axis=-1)
    return np.concatenate([z, z[::-1] * [-1.0, 1.0], -z, z[::-1] * [1.0, -1.0]])


@lru_cache(90)
def ceramic_ring(w, d, r, thick, width):
    outer = outline(w, d, r)
    holes = []
    if width > 0:
        holes = [outline(w - 2.0 * width, d - 2.0 * width, max(0.0002, r - width))]
    return solid(outer, thick, holes)


def border(s, w, d, r, lo, hi, coat, width=0.0, base=I):
    s.add(ceramic_ring(w, d, r, hi - lo, width), base @ T(0.0, 0.5 * (lo + hi)) @ X(pi / 2), coat)


def seats(s, base, footprint=(0.1, 0.05, 0.044), coat=oxide):
    # Reflowed termination, nickel cap and ceramic core on the solder mask.
    m = v(base).reshape(-1, 4, 4) @ S(*footprint)
    s.add(cube(0.112, 1), m @ T(0.0, 0.507) @ S(0.919, 0.878, 0.96), coat)
    for k in (-1, 1):
        p = m @ T(k * 0.422)
        s.add(cube(0.14, 1), p @ T(0.0, 0.067) @ S(0.401, 0.128, 1.227), mount_gold)
        s.add(cube(0.234, 1), p @ T(0.0, 0.216) @ S(0.363, 0.383, 1.278), lead)
        s.add(cube(0.136, 1), m @ T(k * 0.392, 0.566) @ S(0.202, 0.884, 0.999), sn)


def route(s, polys, width, height, finish_id=0, base=I, offset=0.0, seed=67):
    """Oriented ribbons with distance attributes continuous over each bend.
    Surface and edge polygons are separate to let the passivation soften the
    copper without hiding the narrow glint along one side of the traces.
    """
    pts = v(polys)
    rng = np.random.default_rng(seed)
    jitter = rng.uniform(-0.041, 0.051, len(pts))
    amount = rng.uniform(0.381, 0.957, len(pts))
    patina = rng.uniform(0.41, 0.961, len(pts))
    if finish_id == 0:
        ink = mat("ae7134", 0.824, 0.296, 0.0, 0.0, 207)
    elif finish_id == 1:
        ink = mat("ba904f", 0.846, 0.264, 0.0, 0.0, 207, 1)
    else:
        ink = mat("87704f", 0.888, 0.259, 0.0, 0.0, 207, 2)
    total = np.linalg.norm(pts[:, 0, [0, 2]], axis=-1) + offset
    for i in range(pts.shape[1] - 1):
        a, b = pts[:, i], pts[:, i + 1]
        delta = b - a
        d = np.linalg.norm(delta, axis=-1)
        good = d > 0.000023
        if not np.any(good):
            continue
        axis = np.arctan2(delta[:, 0], delta[:, 2])
        size = np.stack((d * 0.0 + width, d * 0.0 + height, d + 0.23 * width), axis=-1)
        m = series(0.5 * (a + b), size, axis)
        packed = np.stack((total + jitter, total + d + jitter, amount, patina), axis=-1)
        s.add(cube(0.0), base @ m[good], ink, extra=packed[good])
        total += d
    return total


def stitch(s, coords, r, base=I):
    p = base @ series(coords)
    s.add(drum(16, 0.0), p @ S(r, 0.003, r), mount_gold)
    s.add(drum(12, 0.0), p @ T(0.0, 0.0016) @ S(0.617 * r, 0.0011, 0.617 * r), silicide)


def gold_star():
    # The metallisation has a planar top, a sloping bevel and an inset
    # perimeter. Internal facets are not wedges converging at the centre.
    a = tau * np.arange(10) / 10.0
    rr = np.where(np.arange(10) % 2, 0.381966, 1.0)
    xy = rr[:, None] * np.column_stack([np.sin(a), np.cos(a)])
    surface0 = solid(0.908 * xy, 0.14).place(T(0.0, 0.0, 0.93))
    outer = solid(xy, 0.54).place(T(0.0, 0.0, 0.27))
    sides = []
    for j in range(10):
        p = xy[j]
        q = xy[(j + 1) % 10]
        wall = [(*q, 0.54), (*p, 0.54), (*(0.908 * p), 0.87), (*(0.908 * q), 0.87)]
        sides.append(Shape(wall, [[0, 1, 2], [0, 2, 3]]))
    return join(surface0, outer, *sides)


def active_die(s):
    # Fine-pitch microbumps are exposed along the edge only. The centre
    # of the array is behind the epoxy underfill.
    s.box((0.0, 0.261, 0.0), (1.777, 0.034, 1.777), epoxy, 0.039)
    x = np.arange(-0.887, 0.892, 0.028)
    for i in range(4):
        m = Y(i * pi * 0.5)
        p = series(np.stack((x, x * 0.0 + 0.262, x * 0.0 + 0.898), axis=-1))
        s.add(ball(10, 6), m @ p @ S(0.0096, 0.0188, 0.0096), lead)
        s.add(cube(0.1, 1), m @ p @ T(0.0, -0.016) @ S(0.017, 0.004, 0.024), mount_gold)
    s.box((0.0, (TOP + CORE) * 0.5, 0.0), (DIE, TOP - CORE, DIE), silicide, 0.0037)
    s.box((0.0, TOP - 0.0028, 0.0), (DIE - 0.006, 0.00569, DIE - 0.006), front, 0.0021)
    border(s, DIE - 0.011, DIE - 0.011, 0.021, TOP - 0.0017, TOP + 0.00027, mount_gold, 0.00237)
    # A twelve-star metallisation is flush to the passivation at this scale.
    ring = 0.611
    angle = tau * np.arange(12) / 12.0
    pos = np.column_stack(
        [np.sin(angle) * ring, angle * 0.0 + TOP + 0.00011, -np.cos(angle) * ring]
    )
    obj = gold_star()
    marks = series(pos) @ X(-pi * 0.5)
    keys = np.column_stack([np.arange(12) / 12.0, np.sin(angle), np.cos(angle), angle * 0.0 + 1.0])
    s.add(obj, marks @ S(0.126, 0.126, 0.00053), recess, extra=keys)
    s.add(obj, marks @ T(0.0, 0.0, 0.00061) @ S(0.118, 0.118, 0.00254), etched, extra=keys)


def memory(s):
    # Four HBM stacks, each with a logic base die, eight memory layers and
    # an exposed passivated lid. Orthogonal redistribution ribbons bridge the
    # moat to the centre die. No wires cross the top of the package.
    for i, k in enumerate((-1, 1)):
        for j, q in enumerate((-1, 1)):
            m = T(k * 1.391, 0.0, q * 0.477)
            border(s, 0.741, 0.881, 0.018, IP, 0.258, ebony, base=m)
            border(s, 0.716, 0.856, 0.011, 0.259, 0.272, tungsten, base=m)
            for layer in range(8):
                y = 0.272 + layer * 0.00817
                s.add(
                    cube(0.002, 1),
                    m @ T(0.0, y + 0.0041) @ S(0.699, 0.0073, 0.847),
                    silicide if layer % 2 else polymer,
                )
            s.add(
                cube(0.003, 1),
                m @ T(0.0, 0.339) @ S(0.697, 0.0041, 0.844),
                ram,
                extra=(i * 2 + j, 0.0, 0.0, 0.0),
            )
            border(s, 0.705, 0.852, 0.013, 0.336, 0.3417, barrier, 0.0048, m)
            for x in (-0.348, 0.348):
                a = np.arange(36) * 0.0223 - 0.39
                mm = series(np.stack((a * 0.0 + x, a * 0.0 + 0.276, a), axis=-1))
                s.add(cube(0.0), m @ mm @ S(0.0031, 0.013, 0.0077), mount_gold)
            m0 = T(0.0, 0.0, q * 0.477) @ Y((pi * 0.5) * k)
            idx = np.arange(97)
            xs = (idx - 48.0) * 0.0083
            ramp = 0.0091 * np.sin(xs * 26.0)
            h = IP + 0.0017
            t0 = np.stack((xs, xs * 0 + h, xs * 0 + 0.892), axis=-1)
            t1 = t0 + v([0.0, 0.0, 0.0421])
            t2 = t1 + np.stack((ramp, xs * 0.0, abs(ramp)), axis=-1)
            t3 = t2 + v([0.0, 0.0, 0.0971])
            route(
                s, np.stack([t0, t1, t2, t3], axis=1), 0.00348, 0.00096, 1, m0, seed=312 + i * 2 + j
            )
    # Matching stripes of Kelvin sense points in the gap between stacks.
    for k in (-1, 1):
        x = np.linspace(1.121, 1.727, 43) * k
        m = series(np.stack([x, x * 0.0 + IP + 0.0015, x * 0.0], axis=-1))
        s.add(cube(0.0), m @ S(0.00771, 0.003, 0.0413), mount_gold)


def fanout(s):
    # Fine-lines on the package, ending at plated vias or the capacitor
    # land. Splayed bends are shifted and grouped to maintain pair spacing.
    for edge in range(4):
        m = Y(edge * pi * 0.5)
        count = 208 if edge % 2 == 0 else 114
        start = 0.976 if edge % 2 == 0 else 1.801
        stop = 1.351 if edge % 2 == 0 else 2.059
        idx = np.arange(count)
        xs = (idx - (count - 1) * 0.5) * 0.0151
        h = SUB + 0.00143
        p0 = np.stack((xs, xs * 0.0 + h, xs * 0.0 + start), axis=-1)
        p1 = p0.copy()
        p1[:, 2] += 0.121 - 0.041 * np.abs(xs) + 0.013 * np.sin(9.0 * np.abs(xs))
        p2 = p1.copy()
        p2[:, 0] += xs * 0.124
        p2[:, 2] += np.abs(xs) * 0.124
        p3 = p2.copy()
        p3[:, 2] = stop + 0.023 * (idx % 2)
        wires = np.stack([p0, p1, p2, p3], axis=1)
        route(s, wires, 0.0064, 0.00173, 1, m, seed=481 + edge)
        stitch(s, p3, 0.00767, m)
        xs = np.linspace(-0.951, 0.951, 32) if edge % 2 else np.linspace(-1.722, 1.722, 54)
        contact = series(np.stack((xs, xs * 0.0 + SUB + 0.006, xs * 0.0 + stop + 0.085), axis=-1))
        seats(s, m @ contact @ Y(pi / 2), (0.109, 0.033, 0.039), ceramic if edge % 2 else oxide)
        if edge % 2 == 0:
            local = np.arange(35)
            x = (local - 17.0) * 0.0436
            tray = series(np.stack((x, x * 0.0 + IP + 0.00154, x * 0.0 + 0.986), axis=-1))
            seats(s, m @ tray @ Y(pi / 2), (0.055, 0.016, 0.027), epoxy)


def interposer(s):
    # Ball-grid array underside, stacked build-up layers and edge seal.
    x, z = np.meshgrid(np.linspace(-2.163, 2.163, 51), np.linspace(-1.449, 1.449, 35))
    xx = x.ravel()
    zz = z.ravel()
    picks = (np.abs(xx) > 1.381) | (np.abs(zz) > 0.987)
    seats0 = series(np.column_stack([xx[picks], xx[picks] * 0.0 + 0.031, zz[picks]]))
    s.add(ball(12, 8), seats0 @ S(0.032, 0.0307, 0.032), lead)
    s.add(drum(12, 0.0), seats0 @ T(0.0, -0.028) @ S(0.034, 0.006, 0.034), mount_gold)
    border(s, 4.786, 3.442, 0.136, 0.061, SUB, laminate)
    for i in range(4):
        y = 0.076 + i * 0.023
        border(s, 4.787, 3.443, 0.136, y, y + 0.0037, barrier, 0.019)
    border(s, 4.731, 3.392, 0.119, SUB - 0.001, SUB + 0.00032, resist)
    border(s, 4.721, 3.371, 0.116, SUB + 0.0005, SUB + 0.0033, mount_gold, 0.017)
    border(s, 4.609, 3.294, 0.112, SUB + 0.0008, SUB + 0.026, ebony, 0.077)
    border(s, 4.59, 3.273, 0.106, SUB + 0.026, SUB + 0.032, gunmetal, 0.058)
    border(s, 4.548, 3.231, 0.082, SUB + 0.032, SUB + 0.0333, bright, 0.017)
    for k in (-1, 1):
        for j in (-1, 1):
            px = 2.197 * k
            pz = 1.53 * j
            s.cyl((px, SUB + 0.031, pz), 0.048, 0.025, ebony, n=24)
            s.cyl((px, SUB + 0.042, pz), 0.029, 0.006, brassplate, n=24)
            s.cyl((px, SUB + 0.045, pz), 0.017, 0.003, gunmetal, n=12)
    # Interposer stand-off below the transparent redistribution layer.
    border(s, 3.748, 2.174, 0.047, SUB, 0.192, epoxy)
    border(s, 3.712, 2.139, 0.043, 0.192, IP - 0.004, silicide)
    s.box((0.0, IP - 0.002, 0.0), (3.709, 0.004, 2.137), grid_surface, 0.0041)
    border(s, 3.706, 2.134, 0.021, IP, IP + 0.0013, mount_gold, 0.0023)
    fanout(s)
    memory(s)
    active_die(s)


def motherboard(s):
    """Etched differential pairs, inner current plane, plated vias and
    board-level decoupling pass under the package. The positive and negative
    legs of a pair share the same bends. Keep-outs follow the corner diagonal.
    """
    s.box((0.0, -0.091, 0.0), (18.0, 0.181, 18.0), pcb, 0.002)
    for edge in range(4):
        m = Y(edge * pi * 0.5)
        side = edge % 2 == 1
        gen = np.random.default_rng(814 + edge * 317)
        n = 27 if side else 41
        terminal = 2.291 if side else 1.657
        pairs = np.arange(-n + 1, n)
        centre = pairs * 0.0473
        idx = np.repeat(np.arange(len(pairs)), 2)
        offsets = np.tile([-0.0089, 0.0089], len(pairs))
        x0 = np.repeat(centre, 2) + offsets
        z0 = terminal - 0.132
        points = [np.column_stack((x0, x0 * 0.0 + 0.00142, x0 * 0.0 + z0))]
        z1 = terminal + 0.452 - 0.082 * np.abs(x0) + 0.019 * np.sin(7.0 * np.abs(x0))
        points.append(np.column_stack((x0, x0 * 0.0 + 0.00142, z1)))
        dist = x0 * 0.694 + 0.147 * np.sign(x0)
        x1 = x0 + dist
        z2 = z1 + np.abs(dist)
        points.append(np.column_stack((x1, x0 * 0.0 + 0.00142, z2)))
        z3 = terminal + 2.18 + 0.101 * np.cos(x1 * 2.7)
        points.append(np.column_stack((x1, x0 * 0.0 + 0.00142, z3)))
        dist2 = np.sign(x0) * (0.261 + 0.117 * np.cos(np.abs(x1) * 2.21))
        x2 = x1 + dist2
        z4 = z3 + np.abs(dist2)
        points.append(np.column_stack((x2, x0 * 0.0 + 0.00142, z4)))
        tails = gen.uniform(0.141, 0.413, len(centre))
        terminal_z = z4 + 0.604 + tails[idx] + 0.136 * (offsets > 0.0)
        points.append(np.column_stack((x2, x0 * 0.0 + 0.00142, terminal_z)))
        route(s, np.stack(points, axis=1), 0.00803, 0.00231, 0, m, seed=921 + edge)
        stitch(s, points[-1], 0.0103, m)
        # Guard paths follow the gap between each differential pair,
        # including the mirrored break-out at the centre.
        inner = [0.5 * (q[1:-1:2] + q[2::2]) for q in points]
        route(s, np.stack(inner, axis=1), 0.00391, 0.00105, 2, m, seed=591 + edge)
        stitch(s, inner[-1], 0.0053, m)
        for k in (-1, 1):
            # Two decoupling banks on each side of the processor.
            xi = np.linspace(0.131, 0.998 if side else 1.571, 9 if side else 14) * k
            stacks = series(np.stack((xi, xi * 0.0 + 0.0033, xi * 0.0 + terminal + 0.344), axis=-1))
            seats(s, m @ stacks @ Y(pi / 2), (0.154, 0.063, 0.071), oxide)
            q = m @ stacks @ T(0.0, 0.0, 0.236) @ Y(pi / 2.0)
            seats(s, q, (0.161, 0.04, 0.06), ebony)
            xx = np.linspace(0.241, 0.941 if side else 1.234, 9 if side else 14) * k
            a = m @ series(np.stack((xx, xx * 0.0 + 0.0063, xx * 0.0 + terminal + 1.273), axis=-1))
            seats(s, a @ Y(pi / 2), (0.133, 0.073, 0.059), ceramic)
            # Tiny exterior packages and gull-wing pins outside the sightline.
            pc = m @ T((1.561 if side else 2.26) * k, 0.0, terminal + 1.16)
            s.add(cube(0.038), pc @ T(0.0, 0.091) @ S(0.709, 0.143, 0.837), polymer)
            s.add(cube(0.039), pc @ T(0.0, 0.163) @ S(0.641, 0.016, 0.781), epoxy)
            s.add(drum(20, 0.0), pc @ T(-0.237, 0.173, -0.293) @ S(0.032, 0.009, 0.032), gunmetal)
            for sign in (-1, 1):
                xs = np.arange(13) * 0.0561 - 0.335
                z = pc @ series(np.stack((xs * 0.0 + sign * 0.357, xs * 0.0 + 0.0071, xs), axis=-1))
                s.add(cube(0.096, 1), z @ T(sign * 0.06) @ S(0.143, 0.013, 0.032), lead)
                s.add(
                    cube(0.0),
                    z @ T(sign * 0.035, 0.039) @ Z(sign * 0.379) @ S(0.021, 0.087, 0.032),
                    sn,
                )
                s.add(cube(0.0), z @ T(0.0, 0.08) @ S(0.073, 0.021, 0.032), lead)
            # Ceramic reference fiducial. All four dots have the same keep-out.
            u = m @ T((1.53 if side else 2.15) * k, 0.0, terminal + 0.377)
            s.add(drum(36, 0.009), u @ S(0.174, 0.009, 0.174), nitrile)
            s.add(wheel(0.78, 32), u @ T(0.0, 0.0067) @ S(0.127, 0.008, 0.127), bright)
            s.add(drum(32, 0.039), u @ T(0.0, 0.009) @ S(0.074, 0.006, 0.074), mount_gold)
            s.add(drum(28, 0.051), u @ T(0.0, 0.013) @ S(0.063, 0.006, 0.063), ebony)
        for n in range(3):
            p = m @ T(-1.076 + n * 1.067, 0.0, terminal + 2.251)
            s.add(cube(0.051), p @ T(0.0, 0.126) @ S(0.894, 0.217, 0.826), hardcoat)
            s.add(cube(0.043), p @ T(0.0, 0.23) @ S(0.809, 0.078, 0.739), slate)
            s.add(cube(0.03), p @ T(0.0, 0.276) @ S(0.639, 0.033, 0.599), polymer)
            for k in (-1, 1):
                s.add(cube(0.13), p @ T(k * 0.422, 0.031) @ S(0.097, 0.061, 0.651), rail)
        # Board retention with undercut heatpipe bracket.
        for sign in (-1, 1):
            axis = m @ T(sign * 3.976, 0.0, terminal + 1.271)
            s.add(drum(42, 0.03), axis @ T(0.0, 0.147) @ S(0.277, 0.291, 0.277), ebony)
            screws(s, axis @ T(0.0, 0.293), 0.162, tin, n=36)
        for i in range(3):
            zp = terminal + 3.377 + i * 0.179
            s.add(
                drum(36, 0.009),
                m @ T(0.0, 0.138, zp) @ Z(pi * 0.5) @ S(0.078, 6.771, 0.078),
                copperplate,
            )
            for x1 in (-3.377, 3.377):
                s.add(cube(0.02), m @ T(x1, 0.114, zp) @ S(0.31, 0.28, 0.189), tin)

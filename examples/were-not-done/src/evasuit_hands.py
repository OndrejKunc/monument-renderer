"""Two pressurised gloves bearing on a 32 mm extravehicular handrail.

Work in the cross section normal to the tube. Each differential fingertip
section rolls around the physical clearance radius. It stays there however
thick its dorsal insulation, including at the two articulations.
"""

from evasuit_arms import AXIS_Y, AXIS_Z, RAIL_R, WRIST, GRIP, FORE, mirror
from evasuit_cut import *

DIGITS = [
    # transverse centre, half width, depth of insulation, terminal angle, PIP, DIP
    (-0.0441, 0.01494, 0.01473, 3.316, 0.885, 2.087),
    (-0.0140, 0.01539, 0.01531, 3.541, 1.036, 2.214),
    (0.0155, 0.01474, 0.01496, 3.392, 1.061, 2.126),
    (0.0429, 0.01371, 0.01342, 2.961, 0.946, 1.912),
]
ORIGIN = v([GRIP, AXIS_Y, AXIS_Z])
CROWN = fabric("ede8d8", 520, 0.671, 0.000253)
DIMPLE = fabric("8a94a0", 522, 0.683, 0.00113)
BAND = fabric("edeadb", 521, 0.677, 0.000293)
BRIM = fabric("414e5d", 529, 0.593, 0.000129)


def touch_mesh(j, side):
    x, r, w, stop, prox, dist = DIGITS[j]
    stop += 0.036 * side * np.sin(j * 2.7 + 0.3)
    start = -1.047 - 0.072 * j
    ph = np.linspace(-0.5 * pi, 1.5 * pi, 57)[None, :]
    u = np.linspace(0.0, 1.0, 131)[:, None]
    q = mix(start, stop, u)
    # Constrained triangular fan closing the tip, with a round overcap.
    end = f(q, stop - 0.374, stop)
    tendon = 0.921 + 0.094 * bell((q - 0.157) / 0.637) + 0.079 * bell((q - prox - 0.041) / 0.291)
    tendon += 0.04 * bell((q - dist) / 0.211) - end * 0.881
    pinching = 0.961 + 0.037 * np.sin(2.81 * q + 0.45 * j) * np.cos(4.61 * q)
    rx = (
        r
        * tendon
        * pinching
        * (1.0 + 0.041 * bell((q - prox) / 0.239) - 0.061 * bell((q - 1.583) / 0.397))
    )
    rx *= 1.0 + 0.024 * np.cos(q * 8.21 + 1.93 * j + 1.17 * side)
    ry = w * tendon
    ca = np.cos(ph)
    sa = np.sin(ph)
    dorsal = f(sa, -0.379, 0.537)
    middle = bell((q - 1.071) / 0.921)
    # Tiny transverse asymmetry marks the tendon and the seams between pads.
    axis = (
        x + 0.00141 * np.sin(0.817 * q + 0.973 * j + side * 0.473) - 0.00133 * middle * (j - 1.67)
    )
    axis += (j - 1.4) * 0.00173 * bell((q + 1.0) / 0.631)
    axis += 0.00107 * np.cos(1.71 * q + 0.517 * j) * np.sin(0.67 * q + side)
    axis += 0.00077 * np.sin(3.21 * q + 1.03 * j - 0.71 * side)
    smooth = 0.00041 * np.sin(5.71 * q + 0.73 * j) + 0.000299 * np.cos(11.9 * q - 1.67 * side)
    flexion = 0.000697 * roll((q - prox - 0.067 * np.cos(ph * 2.0 + side)) / 0.0571)
    flexion += 0.000701 * roll((q - dist - 0.063 * np.sin(ph * 3.0 + side)) / 0.064)
    flexion -= 0.00111 * bell((q - prox) / 0.034) + 0.00089 * bell((q - dist) / 0.041)
    flexion += 0.00079 * bell((q - 0.371) / 0.274) + 0.000397 * bell((q - dist - 0.219) / 0.29)
    # Straight phalanges press the soft insulation into a rounded facet.
    # Their tension breaks in the fan of cloth on either side of a joint.
    mid = (prox + dist) * 0.5
    flexion += 0.00211 * bell((q - prox + 0.0931) / 0.224) + 0.00187 * bell(
        (q - dist + 0.041) / 0.19
    )
    flexion -= 0.00317 * bell((q - mid) / 0.388)
    flexion -= 0.00121 * bell((q - 0.401) / 0.231)
    flexion += 0.00097 * roll((q - prox - 0.173 + 0.075 * np.sin(2.0 * ph - 0.613 * j)) / 0.068)
    flexion += 0.00087 * roll((q - dist + 0.199 + 0.093 * np.cos(2.0 * ph + 0.621 * j)) / 0.071)
    flexion += 0.00057 * roll((q - mid - 0.197 * np.cos(ph - 0.67 * side)) / 0.057)
    flexion += 0.000471 * np.sin(8.0 * ph + 3.31 * q) * np.cos(5.0 * ph - 17.71 * q + 0.61 * j)
    # The inward glove surface follows the 16 mm contact radius. The tip lifts
    # only when the last cross section is already rolling away from the tube.
    shaft = RAIL_R + ry - 0.000009 + 0.0051 * end
    depth = shaft + ry * signpow(sa, 0.83) + dorsal * (smooth + flexion) * (1.0 - end)
    px = axis + rx * signpow(ca, 0.883)
    # The pressure in adjacent bladders flattens the facing walls at their
    # shared tangent plane. A tiny clearance keeps the gussets separated.
    squeeze = 0.00117
    if j:
        lower = 0.5 * (x + DIGITS[j - 1][0]) + 0.000119
        px = lower + squeeze * np.logaddexp(0.0, (px - lower) / squeeze)
    if j + 1 < len(DIGITS):
        upper = 0.5 * (x + DIGITS[j + 1][0]) - 0.000119
        px = upper - squeeze * np.logaddexp(0.0, (upper - px) / squeeze)
    p = grid(px, np.cos(q) * depth, np.sin(q) * depth)
    occlusion = 0.911 + 0.089 * sa - 0.246 * (bell((q - prox) / 0.067) + bell((q - dist) / 0.068))
    occlusion -= 0.11 * f(np.abs(ca), 0.917, 1.0)
    cloth = Cloth(p, pair(ph * r, q * 0.03191), occlusion)
    return cloth, start, stop, prox, dist


def finger(d, j, side):
    cloth, a, b, hinge, tip = touch_mesh(j, side)
    d.add(KEVLAR, cloth.mesh)
    cap(d, cloth, KEVLAR)
    turn = lambda q: (q - a) / (b - a)
    # Three independently articulated thermal protectors. The straps stop
    # before the articulation, leaving a strip of exposed expansion joint.
    for i, (lo, hi) in enumerate(
        [(a + 0.171, hinge - 0.094), (hinge + 0.087, tip - 0.094), (tip + 0.094, b - 0.341)]
    ):
        t = np.linspace(0.0, 1.0, 41)[:, None]
        s = np.linspace(-1.0, 1.0, 34)[None, :]
        h = f(t, 0.0, 0.087) * f(t, 1.0, 0.883)
        width = (1.74 - 0.101 * i) - 0.321 * bell(t / 0.06) - 0.373 * bell((1.0 - t) / 0.096)
        u = 0.5 + width * s / tau
        aa = lo + 0.0461 * np.sin(s * pi + 0.91 * i - 0.63 * j)
        bb = hi + 0.0431 * np.cos(s * pi - 0.71 * j + 0.521 * side)
        v0 = turn(mix(aa, bb, t))
        relief = (0.00081 + 0.00047 * np.cos(s * 1.52)) * h + 0.000463 * (1.0 - h)
        relief += 0.000651 * bell((t - 0.623) / 0.191) * np.cos(1.39 * s)
        relief += h * 0.000327 * roll((t - 0.164 - 0.081 * np.cos(s * 4.9 + j)) / 0.044)
        relief += h * 0.000491 * roll((t - 0.766 + 0.093 * np.sin(s * 3.1 + side)) / 0.0517)
        cloth.facing(
            d, u, v0, relief, CROWN if i < 2 else DIMPLE, uv=pair(s * 0.023, t * 0.031 * (hi - lo))
        )
        for k in (1, -2):
            col = HEMP if i < 2 else BRIM
            stitch(d, cloth, u[:, k], v0[:, k], col, 0.00093, 0.000183, 0.001813)
        # Reversed welts close the rolled edges against the expansion joint.
        # They also leave a clean seam at grazing angles above the rail.
        for k in (0, -1):
            p = cloth.sample(u[k], v0[k], relief[k] - 0.000161)
            d.add(HEMP if i < 2 else BRIM, pipe(p, 0.000537, 7))
            p = cloth.sample(u[:, k], v0[:, k], relief[:, k] - 0.00027)
            d.add(PIPING if i < 2 else BRIM, pipe(p, 0.000588, 7))
        if i < 2:
            for k in (3, -4):
                p, n = cloth.sample(u[k], v0[k], relief[k], True)
                d.add(HEMP, threadway(p, 0.000176, n, 0.000127, 0.00191, 0.687))
                d.add(PIPING, pipe(p, 0.000116, 5))
            for k in (4, -5):
                p, n = cloth.sample(u[:, k], v0[:, k], relief[:, k], True)
                d.add(PIPING, threadway(p, 0.000189, n, 0.000123, 0.00171, 0.681))
        else:
            for row in (7, 13, 19, 25, 31):
                sel = slice(row // 8 + 2, -row // 8 - 2)
                p, n = cloth.sample(u[row, sel], v0[row, sel], relief[row, sel], True)
                d.add(HALO, pipe(p, 0.000427, 6))
    for angle in (hinge, tip):
        for shift in (-0.049, +0.047):
            phi = np.linspace(-0.073, pi + 0.073, 37)
            welt_line(
                d, cloth, phi / tau + 0.25, turn(angle + shift + phi * 0.0), PAD, 0.00013, 0.00059
            )


def thumb_mesh(side):
    # The opposed thumb turns round the underside, over the index finger pad.
    knots = v(
        [
            [-0.028, 0.044, -0.087],
            [-0.046, 0.028, -0.066],
            [-0.061, 0.014, -0.049],
            [-0.068, 0.001, -0.04],
            [-0.073, -0.018, -0.033],
            [-0.074, -0.034, -0.022],
            [-0.064, -0.048, -0.006],
            [-0.046, -0.057, 0.011],
            [-0.031, -0.055, 0.019],
            [-0.022, -0.051, 0.022],
        ]
    )
    knots[:, 0] += 0.00173 * side * np.sin(np.linspace(0.0, pi, len(knots)))
    p = polyline(knots, 85)
    tangents = unit(np.gradient(p, axis=0))
    u = v([0.0, 1.0, 0.0])
    cols = []
    for t in tangents:
        u = unit(u - t * np.dot(u, t))
        cols.append(u)
    x = v(cols)
    y = np.cross(tangents, x)
    q = np.linspace(-pi, pi, 50)[None, :]
    t = np.linspace(0.0, 1.0, len(x))[:, None]
    r = field(
        t,
        [
            (0.0, 0.019),
            (0.131, 0.023),
            (0.23, 0.02361),
            (0.381, 0.01913),
            (0.57, 0.01869),
            (0.779, 0.01641),
            (0.907, 0.01471),
            (0.965, 0.01073),
            (1.0, 0.00047),
        ],
    )
    r = (
        r
        + 0.00093 * roll((t - 0.591 - 0.017 * np.sin(3.0 * q)) / 0.0191)
        + 0.00077 * roll((t - 0.377 - 0.021 * np.cos(2.0 * q)) / 0.0211)
    )
    r += 0.00067 * roll((t - 0.537 + 0.029 * np.sin(2.0 * q)) / 0.0181)
    r += 0.00063 * roll((t - 0.668 + 0.017 * np.cos(q)) / 0.0169)
    r += 0.000711 * np.cos(7.0 * q + 31.0 * t) * np.sin(4.0 * q - 37.0 * t) * f(t, 0.91, 0.713)
    radial = x[:, None, :] * np.cos(q)[..., None] + y[:, None, :] * np.sin(q)[..., None]
    xyz = p[:, None] + r[..., None] * radial
    return Cloth(xyz, pair(q * 0.019, t * 0.176))


def thumb(d, side):
    cloth = thumb_mesh(side)
    d.add(KEVLAR, cloth.mesh)
    cap(d, cloth, KEVLAR)
    for i, (first, last) in enumerate([(0.039, 0.344), (0.369, 0.594), (0.621, 0.944)]):
        t = np.linspace(0.0, 1.0, 35)[:, None]
        a = np.linspace(-1.0, 1.0, 45)[None, :]
        u = 0.553 + 0.337 * a * (0.951 - 0.11 * bell(t / 0.13) - 0.113 * bell((1.0 - t) / 0.117))
        v0 = first + (last - first) * t + 0.0071 * np.sin(a * 3.1)
        h = 0.00047 + 0.000841 * f(t, 0.0, 0.127) * f(t, 1.0, 0.867)
        h = h + 0.000433 * roll((t - 0.837 + 0.031 * np.cos(4.0 * a)) / 0.079)
        cloth.facing(d, u, v0, h, CROWN if i < 2 else DIMPLE, uv=pair(a * 0.037, v0 * 0.176))
        for k in (0, -1):
            p = cloth.sample(u[:, k], v0[:, k], h[:, k] - 0.000211)
            d.add(BRIM, pipe(p, 0.000611, 7))
            p = cloth.sample(u[k], v0[k], h[k] - 0.000237)
            d.add(BRIM, pipe(p, 0.000513, 7))
        for k in (3, -4):
            p, n = cloth.sample(u[k], v0[k], h[k], True)
            d.add(HEMP, threadway(p, 0.000186, n, 0.000141, 0.00191, 0.687))
        if i == 2:
            for j in (7, 11, 15, 19, 23, 27):
                p = cloth.sample(u[j, 6:-6], v0[j, 6:-6], h[j, 6:-6])
                d.add(HALO, pipe(p, 0.000471, 7))
    for k in (0.353, 0.603):
        a = np.linspace(0.23, 0.885, 89)
        welt_line(d, cloth, a, k + 0.0061 * np.sin((a - 0.553) * 9.13), PAD, 0.000437, 0.000771)


def palm_mesh(side):
    # Orient the wrist section in the socket, transition to a transverse
    # knuckle line lying parallel to the rail.
    a = np.linspace(-pi, pi, 115)[None, :]
    z = np.linspace(-0.134, 0.007, 101)[:, None]
    x = field(
        z,
        [
            (-0.134, 0.027),
            (-0.107, 0.023),
            (-0.077, 0.018),
            (-0.049, 0.011),
            (-0.026, 0.004),
            (0.007, 0.0),
        ],
    )
    y = field(
        z,
        [
            (-0.134, 0.059),
            (-0.107, 0.05),
            (-0.074, 0.039),
            (-0.051, 0.033),
            (-0.026, 0.032),
            (0.007, 0.033),
        ],
    )
    rx = field(
        z,
        [
            (-0.134, 0.047),
            (-0.107, 0.055),
            (-0.081, 0.059),
            (-0.062, 0.062),
            (-0.039, 0.061),
            (-0.016, 0.057),
            (0.007, 0.048),
        ],
    )
    ry = field(
        z,
        [
            (-0.134, 0.043),
            (-0.107, 0.051),
            (-0.081, 0.048),
            (-0.064, 0.041),
            (-0.046, 0.032),
            (-0.032, 0.023),
            (-0.019, 0.0171),
            (-0.012, 0.0139),
            (0.0, 0.012),
            (0.007, 0.0031),
        ],
    )
    blend = f(z, -0.091, -0.037)
    direction = unit(FORE[None, :] * (1.0 - blend) + v([0.0, 0.0, 1.0]) * blend)
    right = unit(np.cross(v([0.0, 1.0, 0.0]), direction))
    up = np.cross(direction, right)
    sa = np.sin(a)
    ca = np.cos(a)
    k = 0.00123 * roll((z + 0.071 - 0.0031 * np.cos(a * 4.0 + side)) / 0.00347)
    k += 0.00119 * roll((z + 0.062 + 0.0037 * np.cos(a * 3.0)) / 0.0041)
    k += 0.00044 * np.sin(13.0 * a + 57.0 * z) * np.cos(11.0 * a + 139.0 * z)
    k += 0.00139 * np.cos(4.0 * pi * sa + 0.41) * bell((z + 0.032) / 0.019)
    p = grid(x, y, z) + (
        right[:, None] * (-rx * signpow(sa, 0.881))[..., None]
        + up[:, None] * ((ry + k) * signpow(ca, 0.83))[..., None]
    )
    return Cloth(p, pair(a * 0.057, z))


def dorsal(d, side):
    palm = palm_mesh(side)
    d.add(THERMAL, palm.mesh)
    cap(d, palm, THERMAL)
    axis = lambda z: (z + 0.134) / 0.141
    # A stretch bridge over the base of the thumb and an inset palm.
    z = np.linspace(-0.084, -0.014, 39)[:, None]
    # Two panels meet on the inner seam.
    for sign in (-1.0, 1.0):
        a = sign * np.linspace(pi, 1.66, 35)[None, :]
        if sign > 0:
            a = a[:, ::-1]
        palm.facing(d, a / tau + 0.5, axis(z), 0.000971, PAD, uv=pair(a * 0.043, z))
    for sign in (-1.0, 1.0):
        z1 = np.linspace(-0.093, -0.009, 71)
        u = 0.5 + sign * (1.71 + 0.143 * np.cos(49.0 * z1)) / tau
        welt_line(d, palm, u, axis(z1), HEMP, 0.000713, 0.000981)
        stitch(d, palm, u - 0.00717 * sign, axis(z1), PIPING, 0.000427, 0.000273, 0.00211)
    angle = np.linspace(-1.0, 1.0, 51)[None, :]
    f0 = np.linspace(0.0, 1.0, 47)[:, None]
    z0 = mix(-0.087, -0.029, f0)
    width = 1.139 - 0.179 * bell((f0 - 0.963) / 0.091)
    u = angle * width / tau + 0.5
    vv = axis(z0 + 0.004 * np.cos(3.21 * angle))
    h = 0.00241 * (1.0 - 0.397 * angle**2) * f(f0, 0.0, 0.071) * f(f0, 1.0, 0.913)
    palm.facing(d, u, vv, h, BAND, uv=pair(angle * 0.063, z0))
    for j in (0, -1):
        welt_line(d, palm, u[j], vv[j], PIPING, 0.00096, 0.000981)
        stitch(d, palm, u[:, j], vv[:, j], HEMP, 0.00141, 0.00034)
    for side0 in (-1, 1):
        for i in range(2):
            ff = np.linspace(0.0, 1.0, 37)
            u0 = side0 * (0.061 + 0.009 * i + 0.033 * ff)
            z = mix(-0.081, -0.037, ff)
            welt_line(d, palm, 0.5 + u0, axis(z), PIPING, 0.00231, 0.000779)

    # A continuous restraint ribbon follows the bridge of the glove. Its
    # actuator pin and keeper loops sit over the outer radius of the wrist.
    q = np.linspace(-1.83, 1.78, 107)[None, :]
    j = np.linspace(-1.0, 1.0, 13)[:, None]
    path = -0.0657 - 0.0027 * np.cos(2.31 * q) + 0.00136 * np.sin(7.0 * q + side)
    vv = axis(path + 0.00671 * j)
    uu = q / tau + 0.5
    h = 0.00321 + 0.00191 * bell(q / 0.931) - 0.000571 * j**4
    palm.facing(d, uu, vv, h, INK if side > 0 else BALLISTIC, uv=pair(q * 0.056, j * 0.00671))
    for k in (0, -1):
        p, n = palm.sample(uu[0], vv[k], h[k], True)
        d.add(BRIM, pipe(p, 0.000714, 6))
    for k in (2, -3):
        p, n = palm.sample(uu[0], vv[k], h[k] + 0.00013, True)
        d.add(PIPING, threadway(p, 0.000211, n, 0.00021, 0.00219, 0.671))
    for x in (-1.107, -0.597, 0.993):
        u = (x + 0.09 * np.linspace(-1.0, 1.0, 7)[None, :]) / tau + 0.5
        row = np.linspace(-0.0117, 0.0117, 11)[:, None]
        h = (0.00477 + 0.00167 * bell(row / 0.0091)) * f(np.abs(row), 0.0118, 0.00871) + 0.00013
        palm.facing(d, u, axis(-0.0651 + row), h, BAND, uv=pair(u * 0.34, row))
        for k in (0, -1):
            welt_line(d, palm, u[0], axis(-0.0651 + row[k, 0]), BRIM, 0.00043, 0.00051)
    palm.stud(d, 0.352, axis(-0.066), 0.00381, BRUSHED, DARK, 0.00673)


@lru_cache(2)
def leather(side):
    d = Dress()
    dorsal(d, side)
    for j in range(4):
        finger(d, j, side)
    thumb(d, side)
    return d.finish()


def gloves(s):
    for side in (-1, 1):
        base = mirror(side) @ T(ORIGIN)
        for surface, mesh in leather(side):
            s.add(mesh, base, surface)

"""The carrier is specific to this film. White radial boosters, independent
aft thrust frames and an exposed four-point cradle for the returning orbiter.
"""

from thrust import *
from launch_path import *
from hermes import shuttle, AFT_HARDPOINTS
from typefoundry import legend
from seal import star


def wrapped(s, obj, r, y, angle, paint, off=0.006):
    """Use a tangent chart so that insignia follow the actual cylinder."""
    x, h, z = obj.data[:, :3].T
    phi = angle + x / r
    d = r + off + z
    nx, ny, nz = obj.data[:, 3:6].T
    s0 = np.sin(phi)
    c0 = np.cos(phi)
    xyz = np.c_[s0 * d, y + h, c0 * d]
    nn = np.c_[nx * c0 + nz * s0, ny, nz * c0 - nx * s0]
    s.add(Shape(xyz, obj.indices, nn, obj.data[:, 6:8]), I, paint)


def conform(obj, tolerance):
    """Split chords until the letter cannot intersect the curved tank.
    Only the front cap of the source type is used as the print surface.
    """
    cap = obj.indices[np.min(obj.data[obj.indices, 2], axis=1) > 0.00001]
    tri = obj.data[cap]
    saved = []
    while len(tri):
        span = np.ptp(tri[:, :, 0], axis=1)
        saved.append(tri[span <= tolerance])
        rest = tri[span > tolerance]
        if not len(rest):
            break
        longest = np.abs(rest[:, :, 0] - np.roll(rest[:, :, 0], -1, axis=1)).argmax(axis=1)
        i0, i1, i2 = np.transpose(
            rest[np.arange(len(rest))[:, None], (longest[:, None] + np.arange(3)[None]) % 3],
            (1, 0, 2),
        )
        middle = (i0 + i1) * 0.5
        tri = np.concatenate(
            [np.stack([i0, middle, i2], axis=1), np.stack([middle, i1, i2], axis=1)]
        )
    out = Shape.__new__(Shape)
    out.data = np.concatenate(saved).reshape(-1, 9)
    out.indices = np.arange(len(out.data), dtype=np.uint32).reshape(-1, 3)
    return out


def stencil(
    s, text, r, y, a, width, paint, turn=0.0, gap=0.087, off=0.012, face="BarlowCondensed-Bold"
):
    obj, w = legend(text, gap, 730, face)
    mark = obj.place(Z(turn) @ S(width / w, width / w, 0.002))
    wrapped(s, conform(mark, sqrt(0.012 * r)), r, y, a, paint, off=off)


def stripe(s, r, y, a, width, height, finish):
    x = np.linspace(-width * 0.5, width * 0.5, ceil(width * 31) + 3)
    vtx = surface(x[None], v([-height * 0.5, height * 0.5])[:, None], 0)
    wrapped(s, vtx, r, y, a, finish, 0.007)


def constellation(s, r, y, a, width, n=12):
    for k in range(n):
        pos = np.array([sin(k * tau / n), cos(k * tau / n)]) * (width / 3.0)
        wrapped(
            s,
            star().place(T(pos[0], pos[1], 0.0) @ S(width * 0.057, width * 0.057, 0.091)),
            r,
            y,
            a,
            daygold,
            0.018,
        )


def ring(s, r, y, h, skin, n=152, w=0.059):
    s.add(wheel(1.0 - w / r, n), T(y=y) @ S(r, h, r), skin)


def rocket_skin(paint=ceramic, depth=1.0):
    return (*paint[:7], 440.0, depth, 0.0, 0.0, 0.0)


def cylinder(s, base, end, r, finish, n):
    # Shell rustication and the cryogenic frost use physical rather than
    # dimensionless axial distance in the shader.
    m = lathe([(r, base), (r, end)], n)
    s.add(m, I, finish)


def leg(s, fine):
    """Moulded composite case on a flared skirt. +Z points away from the core."""
    r = 1.724
    n = 123 if fine else 56
    bell(s, False, fine)
    s.add(
        lathe(
            [
                (1.257, 4.031),
                (1.412, 1.713),
                (1.517, 0.664),
                (1.584, 0.629),
                (1.683, 0.69),
                (1.721, 0.873),
                (1.721, 2.833),
            ],
            n,
        ),
        I,
        composite,
    )
    s.cyl((0.0, 4.024, 0.0), 1.43, 0.107, composite, n=n)
    ring(s, 1.731, 1.561, 1.637, ivory, n)
    for y, h, rr, finish in [
        (0.754, 0.139, 1.724, clamp),
        (0.819, 0.037, 1.73, nickel),
        (1.019, 0.067, 1.753, marine),
        (2.47, 0.31, 1.764, marine),
        (2.721, 0.171, 1.749, river),
        (2.848, 0.031, 1.743, billet),
    ]:
        ring(s, rr, y, h, finish, n)
    cylinder(s, 2.707, 26.311, r, rocket_skin(chalk), n)
    # Different aft thrust collars and forward separation clamps.
    for y in [3.111, 8.741, 16.187, 22.128, 25.9]:
        ring(s, r + 0.016, y, 0.036, ivory, n)
        if fine:
            ring(s, r + 0.021, y - 0.046, 0.036, composite, n)
            ring(s, r + 0.018, y + 0.108, 0.122, ceramic, n)
            pin(s, radial(49, r + 0.027, y + 0.117, 0.15), 0.012, clamp)
    ring(s, 1.733, 5.61, 0.473, marine, n)
    ring(s, 1.732, 5.987, 0.081, daygold, n)
    ring(s, 1.758, 24.187, 0.387, ivory, n)
    ring(s, 1.748, 24.469, 0.086, clamp, n)
    ring(s, 1.744, 24.953, 0.783, river, n)
    ring(s, 1.749, 25.561, 0.117, marine, n)
    s.cyl((0.0, 26.452, 0.0), r, 0.527, ivory, n=n, b=0.009)
    # Tangent ogive and nose service cover.
    pp = np.array(
        [
            (26.611, r),
            (27.717, r - 0.029),
            (28.731, r - 0.108),
            (30.613, 1.319),
            (31.784, 0.967),
            (32.963, 0.61),
            (34.047, 0.31),
            (34.61, 0.117),
            (34.77, 0.057),
            (34.797, 0.001),
        ]
    )
    shape = PchipInterpolator(*pp.T)
    y = np.linspace(pp[0, 0], pp[-1, 0], 53)
    s.add(lathe(np.c_[shape(y), y], n, smoothness=True), I, chalk)
    for k in (26.711, 27.008, 28.164, 31.846, 34.097):
        lo, hi = k - 0.021, k + 0.021
        s.add(
            lathe([(shape(lo) + 0.006, lo), (shape(hi) + 0.006, hi)], n),
            I,
            ivory if k < 30.0 else nickel,
        )
    s.cyl((0.0, 34.737, 0.0), 0.061, 0.147, clamp, n=18, b=0.111)
    s.hoop((0.0, 26.601, 0.0), r, 0.039, river, n=n)
    # Long conduit on the outside, banded, with a metal service shoe.
    for side in (-1, 1):
        m = Y(side * 0.821)
        s.add(cube(0.044), m @ T(0.0, 14.651, r) @ S(0.188, 24.417, 0.127), ivory)
        s.add(cube(0.101), m @ T(0.0, 14.653, r + 0.066) @ S(0.151, 24.39, 0.077), chalk)
        s.add(
            cube(0.071, 1),
            v(
                [
                    m @ T(0.0, t, r + 0.074) @ S(0.243, 0.087, 0.164)
                    for t in np.arange(2.81, 26.167, 1.87)
                ]
            ),
            zinc,
        )
        s.add(cube(0.181), m @ T(0.0, 25.7, r + 0.093) @ S(0.393, 1.087, 0.173), ceramic)
        if fine:
            mm = v(
                [
                    m @ T(x, y, r + 0.117)
                    for x in (-0.081, 0.081)
                    for y in np.arange(3.2, 25.89, 0.784)
                ]
            )
            s.add(drum(10, 0.0), mm @ X(pi / 2) @ S(0.016, 0.017, 0.016), billet)
            s.add(
                cube(0.091, 1),
                v(
                    [
                        m @ T(x, y, r + 0.087) @ S(0.127, 0.29, 0.097)
                        for x in (-0.237, 0.237)
                        for y in [3.416, 23.71]
                    ]
                ),
                charcoal,
            )
    # Rear attach shoe and separation bars, entirely on the inward face.
    for base, radius in [(2.911, 0.347), (24.342, 0.441)]:
        for j in (-1, 1):
            s.add(cube(0.111), T(0.647 * j, base, -1.621) @ S(0.463, radius * 2, 0.437), billet)
            s.add(drum(20), T(0.653 * j, base, -1.813) @ Z(pi / 2) @ S(0.201, 0.536, 0.201), inox)
    # Circumferential optic alignment targets and band identifiers.
    for angle in (0.0, 1.422, -1.422):
        stripe(s, r, 22.744, angle, 0.841, 0.842, river)
        for k in (-1, 1):
            stripe(s, r + 0.004, 22.744 + 0.21 * k, angle + 0.21 * k / r, 0.403, 0.404, ceramic)
        if abs(angle) > 0.02:
            stripe(s, r, 18.86, angle, 0.167, 4.93, river)
            continue
        stencil(s, "EUROPE", r, 14.116, angle, 5.779, river, turn=pi / 2, gap=0.146)
        stripe(s, r, 18.721, 0.0, 1.478, 1.014, marine)
        constellation(s, r, 18.727, 0.0, 1.036)
        stripe(s, r, 10.288, 0.0, 0.859, 0.067, softgold)
        if fine:
            stencil(s, "SOLID   04", r, 9.917, angle, 1.184, ink, gap=0.173)
    for k in range(10):
        s.add(cube(0.073, 1), radial(3, 1.756, 1.324, 0.11 * k) @ S(0.119, 0.83, 0.116), ceramic)
    if fine:
        pin(s, radial(81, 1.767, 0.87, 0.377), 0.02, billet)
        pin(s, radial(47, 1.739, 24.196, 0.5), 0.03, zinc)
        for h in (1.39, 3.717, 23.611):
            for a in (-0.54, 0.56):
                stripe(s, r + 0.012, h, a, 0.236, 0.14, ink)
                stripe(s, r + 0.016, h - 0.171, a, 0.471, 0.034, river)
                stripe(s, r + 0.016, h - 0.234, a, 0.366, 0.022, river)
        s.add(drum(18), radial(14, 1.634, 0.639) @ S(0.076, 0.147, 0.076), iron)


iron = mat("353941", 0.817, 0.357, 0.0, 0.26, 444)


def body(s, fine):
    n = 192 if fine else 96
    bell(s, True, fine)
    # Dark thrust frame recessed behind a ported protective skirt.
    s.add(
        lathe(
            [
                (2.114, 4.11),
                (2.19, 2.88),
                (2.291, 2.411),
                (2.481, 2.367),
                (2.611, 2.424),
                (2.693, 2.531),
                (2.701, 4.441),
            ],
            n,
        ),
        I,
        composite,
    )
    s.cyl((0.0, 4.134, 0.0), 2.417, 0.136, composite, n=n)
    s.add(lathe([(2.686, 2.517), (2.701, 2.876), (2.704, 4.171), (2.704, 5.067)], n), I, ivory)
    for k in range(3):
        ring(s, 2.725, 2.436 + 0.124 * k, 0.074, clamp, n)
    # Shear panels in a triangulated annulus.
    m = radial(29, 0.0, 0.0)
    s.add(cube(0.038, 1), m @ T(0.0, 3.294, 2.688) @ S(0.311, 1.441, 0.127), ivory)
    s.add(drum(10), m @ bar((0.0, 2.57, 2.21), (0.39, 4.23, 1.406), 0.064), billet)
    s.add(drum(10), m @ bar((0.0, 2.57, 2.21), (-0.39, 4.23, 1.431), 0.064), billet)
    s.add(cube(0.103, 1), m @ T(0.0, 2.626, 2.336) @ S(0.311, 0.38, 0.451), inox)
    r = 2.7
    # Metallic cream foam, white weather jackets and a navy interstage.
    for a, b, paint in [
        (4.041, 5.147, ceramic),
        (5.141, 6.337, marine),
        (6.331, 15.961, cork),
        (15.951, 17.221, ivory),
        (17.212, 19.174, composite),
        (19.17, 26.483, ceramic),
        (26.47, 30.43, marine),
        (30.412, 34.38, chalk),
        (34.371, 35.781, ivory),
        (35.77, 42.047, ceramic),
        (42.04, 43.211, ivory),
        (43.203, 44.531, river),
        (44.52, 46.91, ceramic),
        (46.903, 47.321, ivory),
    ]:
        cylinder(s, a, b, r, rocket_skin(paint) if paint[7] == 440 else paint, n)
    for y, h, co in [
        (4.17, 0.067, composite),
        (4.87, 0.131, marine),
        (6.28, 0.074, daygold),
        (6.626, 0.309, ceramic),
        (10.17, 0.121, ivory),
        (15.731, 0.226, ceramic),
        (16.826, 0.194, composite),
        (17.137, 0.084, nickel),
        (19.241, 0.074, clamp),
        (20.261, 0.037, billet),
        (26.332, 0.251, ivory),
        (30.543, 0.103, daygold),
        (31.161, 0.036, billet),
        (34.341, 0.143, clamp),
        (35.694, 0.247, zinc),
        (41.73, 0.226, marine),
        (41.874, 0.116, composite),
        (43.097, 0.047, billet),
        (44.436, 0.061, daygold),
        (46.811, 0.263, clamp),
    ]:
        ring(s, 2.734, y, h, co, n)
    for angle in (0.0, pi / 2, -pi / 2, pi):
        # A single broad mark on the forward face. Fit the transverse
        # service bays with access plates instead of repeating the name.
        if abs(sin(angle)) < 0.5:
            constellation(s, r, 28.514, angle, 3.669)
            stencil(s, "EUROPE", r, 32.473, angle, 3.827, river, gap=0.137)
            stencil(s, "H E R M E S   II", r, 31.617, angle, 2.247, ink, gap=0.117)
            stripe(s, r, 33.213, angle, 3.737, 0.084, softgold)
            stripe(s, r, 37.121, angle, 1.153, 0.041, marine)
            stripe(s, r, 37.361, angle, 0.881, 0.346, ivory)
            stencil(s, "E  103", r, 37.361, angle, 0.739, ink, gap=0.144, off=0.018)
            for j in (-1, 1):
                m = Y(angle + j * 0.391)
                s.add(cube(0.069), m @ T(0.0, 39.819, 2.686) @ S(0.331, 0.527, 0.064), ivory)
                s.add(cube(0.071), m @ T(0.0, 39.841, 2.722) @ S(0.25, 0.419, 0.03), ceramic)
                s.add(cube(0.063), m @ T(0.0, 39.727, 2.741) @ S(0.107, 0.04, 0.019), clamp)
                for k in range(3):
                    stripe(s, r, 40.421 + k * 0.074, angle + 0.411 * j, 0.217, 0.037, billet)
        else:
            stripe(s, r, 39.351, angle, 2.731, 1.82, marine)
            constellation(s, r, 39.351, angle, 1.82)
            stripe(s, r, 38.013, angle, 2.711, 0.049, softgold)
            if fine:
                stencil(s, "COMPOSITE   103", r, 37.741, angle, 1.413, composite)
            stripe(s, r, 32.731, angle, 0.747, 0.476, river)
            stripe(s, r + 0.01, 32.844, angle + 0.071, 0.357, 0.217, chalk)
            stripe(s, r + 0.01, 32.614, angle - 0.071, 0.357, 0.217, chalk)
        if fine:
            stripe(s, r, 45.611, angle, 0.297, 0.297, river)
            stripe(s, r, 45.441, angle, 1.461, 0.091, marine)
    # The four trusses mark the interstage and remain after booster separation.
    q = radial(86, r + 0.037, 18.149)
    s.add(cube(0.031, 1), q @ S(0.093, 1.86, 0.119), ivory)
    for y in [17.296, 17.413, 18.873, 19.07]:
        ring(s, 2.791, y, 0.073, zinc, n)
    if fine:
        for i in [3.117, 5.066, 16.734, 19.367, 30.813, 34.297, 35.517, 41.971, 43.031, 46.774]:
            pin(s, radial(93, 2.718, i, 0.5), 0.016, clamp)
    # Feed lines clear each booster by running along cardinal tangencies.
    # Azimuth .38 places the harness outside the central lettering.
    for i, angle in enumerate([0.027, pi - 0.031, pi / 2 + 0.011, -pi / 2 - 0.022]):
        m = Y(angle)
        s.add(cube(0.019), m @ T(0.0, 13.946, 2.716) @ S(0.473, 19.65, 0.299), ivory)
        s.add(cube(0.021), m @ T(0.0, 13.946, 2.861) @ S(0.389, 19.316, 0.15), ceramic)
        if i == 1:
            s.add(cube(0.025), m @ T(0.0, 27.928, 2.713) @ S(0.227, 7.931, 0.211), ink)
        if not i % 2:
            for side in (-1, 1):
                mm = m @ T(0.364 * side, 0.0, 2.377)
                plumbing(
                    s,
                    [
                        (0.0, 2.841, 0.0),
                        (0.0, 3.711, 0.277),
                        (0.0, 4.711, 0.39),
                        (0.0, 13.43, 0.39),
                        (0.0, 21.417, 0.39),
                        (0.0, 23.317, 0.39),
                        (0.0, 23.891, 0.126),
                        (0.0, 24.351, 0.0),
                    ],
                    0.093,
                    ceramic,
                    66,
                    15,
                    mm,
                )
            pin(
                s,
                v(
                    [
                        m @ T(dx, y, 2.949)
                        for y in np.arange(4.241, 23.72, 0.979)
                        for dx in [-0.162, 0.162]
                    ]
                ),
                0.021,
                billet,
            )
        stripe(s, r, 23.614, angle, 0.834, 0.527, ivory)
        # Upper raceways and paired release panels.
        m = m @ Y(0.727)
        s.add(cube(0.042), m @ T(0.0, 36.427, 2.736) @ S(0.364, 20.932, 0.196), ivory)
        s.add(cube(0.024), m @ T(0.0, 36.557, 2.834) @ S(0.281, 20.58, 0.116), ceramic)
        s.add(
            cube(0.034, 1),
            v(
                [
                    m @ T(0.0, y, 2.891) @ S(0.391, 0.067, 0.109)
                    for y in np.arange(26.931, 46.83, 0.941)
                ]
            ),
            zinc,
        )
        s.add(cube(0.109, 1), m @ T(0.0, 43.877, 2.734) @ S(0.413, 1.671, 0.436), marine)
        if fine:
            s.add(cube(0.037), m @ T(0.0, 44.121, 2.951) @ S(0.291, 0.447, 0.227), billet)
            s.add(cube(0.019), m @ T(0.0, 37.0, 2.957) @ S(0.097, 10.43, 0.059), zinc)
    # External disconnects exactly on both steam outlets.
    for side, h, theta in [(-1.0, 42.68, 0.041), (1.0, 20.23, 0.139)]:
        m = Y(side * (pi * 0.5 + theta))
        s.add(cube(0.083), m @ T(0, h, 2.691) @ S(0.813, 0.817, 0.294), composite)
        s.add(drum(29, 0.041), m @ T(0, h, 2.816) @ X(pi / 2) @ S(0.321, 0.227, 0.321), nickel)
        s.add(drum(21), m @ T(0, h, 2.951) @ X(pi / 2) @ S(0.264, 0.047, 0.264), clamp)
        s.add(drum(20), m @ T(0.05, h + 0.093, 2.991) @ X(pi / 2) @ S(0.119, 0.084, 0.119), copper)
    for k in range(4):
        m = Y(k * pi / 2 + pi / 4)
        for y in [3.222, 24.653]:
            s.add(cube(0.077), m @ T(0.0, y, 2.673) @ S(1.37, 0.411, 0.321), inox)
            s.add(cube(0.066), m @ T(0.0, y, 2.79) @ S(1.147, 0.253, 0.227), composite)


def cradle(s, fine):
    """The large skirt, twelve open truss bays and four independent
    clear stanchions meet the hardpoints declared by the spacecraft."""
    n = 168 if fine else 80
    s.add(
        lathe(
            [(2.697, 47.317), (2.658, 47.587), (2.477, 48.317), (2.394, 48.912), (2.37, 49.201)], n
        ),
        I,
        ivory,
    )
    for h in [47.344, 47.424]:
        ring(s, 2.704, h, 0.054, marine, n)
    s.cyl((0.0, 49.127, 0.0), 2.413, 0.193, clamp, n=n)
    legs = radial(16, 0.0, 0.0, 0.5)
    s.add(drum(10), legs @ bar((0.0, 49.19, 2.263), (0.473, 49.566, 2.161), 0.064), billet)
    s.add(drum(10), legs @ bar((0.0, 49.19, 2.263), (-0.473, 49.566, 2.161), 0.064), billet)
    s.cyl((0.0, 49.518, 0.0), 2.221, 0.133, composite, n=n)
    ring(s, 2.363, 49.545, 0.14, river, n, 0.263)
    ring(s, 2.372, 49.607, 0.017, daygold, n)
    if fine:
        pin(s, radial(57, 2.219, 49.614), 0.039, zinc, True)
    for k in AFT_HARDPOINTS:
        top = (ORB_PLACEMENT @ np.r_[k.center, 1.0])[:3]
        lower = v((top[0], 49.572, top[2]))
        s.link(lower, top, 0.09, billet, n=18)
        s.cyl(lower + v([0.0, 0.131, 0.0]), 0.213, 0.236, loam, n=22)
        s.cyl(lower + v([0.0, 0.271, 0.0]), 0.141, 0.053, chrome, n=22)
        s.cyl(top - v([0.0, 0.111, 0.0]), 0.092, 0.131, chrome, n=21)
        s.cyl(top - v([0.0, 0.071, 0.0]), 0.107, 0.046, clamp, n=21)


chrome = nickel


def loadout(s, fine=True, stack=None):
    """Populate one complete launch vehicle. Its origin is the centre of
    the main bell. The time of every release is sampled at shutter time."""
    old = s.parent
    root = s.group((lambda c: launch_pose(c.t)) if stack is None else stack)
    s.under(root)
    body(s, fine)
    cradle(s, fine)
    s.under(s.group(ORB_PLACEMENT))
    shuttle(s, True)
    # Reuse the same vertices and index buffers across all four solids.
    unit_motor = Scene()
    leg(unit_motor, fine)
    for k, (i, j) in enumerate(FOUR):
        a = atan2(i, j)
        ids = [s.group(lambda c, k=k, a=a: booster(c.t, k) @ Y(a), root)]
        for parent, transform in unit_motor.transforms[1:]:
            ids.append(s.group(transform, ids[parent]))
        for obj, m, paint, g, xtra in unit_motor.items:
            s.add(obj, m, paint, ids[g], xtra)
    s.under(old)

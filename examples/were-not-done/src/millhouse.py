"""A horizontal mill engine in a brick engine house.
Lengths in model metres. The motion work and eccentric share the same master shaft.
"""

from instrument import *
from typefoundry import raised_type

PIVOT = (-2.866, 3.39, 0.0)
R, L = 1.118, 4.42
SLIDE_Z = 0.742
EYE_Z = 1.074
THROW = 2.0 * R
GLAND = 5.991
END = 8.87
ROD = 3.206
INNER_FACE = 6.362
TRACK = 3.374
RPM = 60.0 / (2.0 * beat)
SPEED = tau * RPM / 60.0
green = mat("14473e", 0.421, 0.289, 0.0, 0.221, 246)
rail = mat("315d4a", 0.332, 0.327, 0.0, 0.313, 246)
deep = mat("092720", 0.491, 0.335, 0.0, 0.376, 246)
red = mat("721d12", 0.314, 0.377, 0.0, 0.276, 246)
soot = mat("152023", 0.676, 0.414, 0.0, 0.311, 246)
oiled = mat("79604a", 0.821, 0.339, 0.0, 0.313, 240)
sandstone = mat("6c5a48", 0.066, 0.711, 0.0, 0.338, 6)
biscuit = mat("dcb982", 0.642, 0.376, 0.003, 0.257, 240)
hoop = mat("747880", 0.913, 0.203, 0.0, 0.13, 240, 1)
sausage = mat("432318", 0.037, 0.634, 0.0, 0.184, 232)
gearbronze = mat("ae7c3e", 0.854, 0.281, 0.0, 0.278, 242)


def shaft(t, phase=0.0):
    return 1.349 + phase - (t - 55.0) * SPEED


def slide(a, r, l):
    return r * cos(a) + sqrt(l * l - (r * sin(a)) ** 2)


def conrod(a, r, l):
    return T(r * cos(a), r * sin(a), 0) @ Z(asin(-r * sin(a) / l))


def test_travel():
    phases = np.linspace(-pi, pi, 2049)
    x = np.array([slide(a, R, L) for a in phases])
    m = v([conrod(a, R, L) for a in phases])
    pos = (m @ v([L, 0.0, 0.0, 1.0]))[:, :2]
    error = np.max(np.abs(pos - np.c_[x, x * 0]))
    assert error < 1.6e-6
    # Distance to each inner cylinder head with an 8 cm half-thickness piston.
    near = x.min() + ROD - 0.08 - INNER_FACE
    far = END - x.max() - ROD - 0.08
    assert min(near, far) > 0.015
    # The moving shoes fit between the guides and clear the gland at full extension.
    assert x.min() - 0.335 > 2.936 and x.max() + 0.411 < GLAND
    assert EYE_Z - 0.137 > SLIDE_Z + 0.182
    assert EYE_Z + 0.149 + 0.204 * 0.821 * 0.818 < 1.543 - 0.05
    return tuple(round(float(c), 7) for c in (error, near, far))


def woodruff(s, trans, r, k=1.0):
    # Cotter, centre, bearing shoulder and a grease port, axial Z.
    m = v(trans) @ S(r)
    for radius, z, width, skin, num in [
        (1.123, 0.0, 0.196, gunmetal, 72),
        (1.095, 0.071, 0.11, brass, 64),
        (0.921, 0.116, 0.111, stove, 62),
        (0.763, 0.169, 0.123, sheen, 48),
        (0.667, 0.214, 0.181, gunmetal, 48),
        (0.639, 0.231, 0.182, ironblack, 56),
        (0.56, 0.329, 0.037, steelblue, 48),
        (0.417, 0.403, 0.148, gunmetal, 8),
        (0.317, 0.432, 0.166, stainless, 8),
        (0.293, 0.498, 0.097, sheen, 32),
    ]:
        s.add(drum(num, 0.037), m @ T(z=z * k) @ X(pi / 2) @ S(radius, width, radius), skin)
    for radius, z, d, f in [
        (0.96, 0.11, 0.036, bright),
        (0.72, 0.19, 0.037, stainless),
        (0.546, 0.335, 0.023, bezel),
        (0.282, 0.544, 0.016, rivet),
    ]:
        s.add(rim(d / radius, 48, 7), m @ T(z=z * k) @ X(pi / 2) @ S(radius), f)
    studs = m @ array(10, y=0.828, z=0.169 * k) @ X(pi / 2)
    strain(s, studs, 0.066, 4, ironblack)
    s.add(drum(28, 0.097), m @ T(z=0.551) @ X(pi / 2.0) @ S(0.142, 0.044, 0.142), rivet)
    s.add(drum(6), m @ T(z=0.644) @ X(pi / 2.0) @ S(0.084, 0.169, 0.084), bezel)
    s.add(ball(16, 8), m @ T(z=0.712) @ S(0.084, 0.084, 0.057), brass)
    s.add(cube(0.061, 1), m @ T(0.231, 0.0, 0.331) @ S(0.431, 0.067, 0.053), bright)


def conrod_stock(s, phase, detail):
    parent = s.parent
    s.under(s.group(lambda c: conrod(shaft(c.t, phase), R, L) @ T(z=EYE_Z)))
    # Tapered roll-forged I section. Both ends are split bearings with bolted caps.
    upper = [
        (0.19, 0.178),
        (0.331, 0.162),
        (0.432, 0.143),
        (0.583, 0.118),
        (2.854, 0.093),
        (L - 0.451, 0.096),
        (L - 0.277, 0.129),
        (L - 0.117, 0.164),
    ]
    full = upper + [(x, -y) for x, y in upper[::-1]]
    s.add(solid(full, 0.146), I, steelblue)
    s.add(solid([(x, y * 0.799) for x, y in full], 0.153), I, gunmetal)
    s.add(solid([(x, y * 0.622) for x, y in full], 0.155), I, ironblack)
    s.box((L * 0.5, 0.0, 0.081), (L - 0.959, 0.017, 0.007), brass, 0.019)
    for side in (-1, 1):
        for thickness, depth, off, skin in [
            (0.036, 0.202, 0.0, sheen),
            (0.017, 0.218, 0.001, stainless),
        ]:
            pc = [(x, side * (y - off)) for x, y in upper] + [
                (x, side * (y - off - thickness)) for x, y in upper[::-1]
            ]
            s.add(solid(pc, depth), I, skin)
        for j in (0.0, L):
            end = (0.237 if j == 0 else 0.169) * (-1 if j == 0 else 1)
            s.box(
                (j + end * 0.092, side * abs(end) * 0.668, 0.0),
                (0.266, 0.158, 0.266),
                gunmetal,
                0.061,
            )
    for x, ra in ((0.0, 0.291), (L, 0.204)):
        cap = T(x, 0.0, 0.0)
        s.add(drum(64, 0.076), cap @ X(pi / 2.0) @ S(ra, 0.266, ra), hoop)
        s.add(cube(0.081), cap @ S(0.166, ra * 2.013, 0.301), gunmetal)
        if detail:
            woodruff(s, cap @ T(z=0.149), ra * 0.821)
        else:
            s.add(
                drum(24, 0.08),
                cap @ T(z=0.16) @ X(pi / 2) @ S(0.837 * ra, 0.061, ra * 0.837),
                brass,
            )
            s.add(
                drum(8, 0.036),
                cap @ T(z=0.207) @ X(pi / 2) @ S(0.526 * ra, 0.071, ra * 0.526),
                stove,
            )
        for sign in (-1, 1):
            m = T(x, sign * 0.91 * ra, 0.0) @ Z(pi / 2)
            s.add(drum(10, 0.071), m @ S(0.05, 0.423, 0.05), sheen)
            for k in (-1, 1):
                s.add(drum(6, 0.087), m @ T(y=k * 0.184) @ S(0.067, 0.093, 0.067), gunmetal)
                s.add(drum(16, 0.014), m @ T(y=k * 0.119) @ S(0.071, 0.029, 0.071), stainless)
    s.under(parent)


def crosshead(s, phase, detail=True):
    parent = s.parent
    s.under(s.group(lambda c: T(slide(shaft(c.t, phase), R, L), 0.0, SLIDE_Z)))
    s.box((0.0, 0.0, 0.0), (0.564, 0.728, 0.351), green, 0.089)
    # Bronze shoes run on oil over the parallel bars.
    for sign in (-1, 1):
        m = T(y=0.295 * sign)
        for off, w, h, d, f in [
            (0.0, 0.638, 0.097, 0.367, deep),
            (0.049, 0.664, 0.061, 0.419, rail),
            (0.089, 0.666, 0.042, 0.418, gearbronze),
            (0.117, 0.673, 0.026, 0.441, brass),
            (0.137, 0.669, 0.014, 0.426, gunmetal),
        ]:
            s.add(cube(0.026, 1), m @ T(y=sign * off) @ S(w, h, d), f)
        if detail:
            pads = T(0.0, sign * 0.38, 0.213) @ v([T(x=q) for q in (-0.258, -0.19, 0.189, 0.258)])
            panhead(s, pads @ S(0.017), stainless)
            s.add(cube(0.012, 1), m @ T(y=sign * 0.018, z=0.193) @ S(0.526, 0.016, 0.012), bright)
        s.add(cube(0.017, 1), m @ T(0.0, -sign * 0.067, 0.178) @ S(0.416, 0.064, 0.021), deep)
    s.cyl((0.0, 0.0, 0.188), 0.158, 0.187, latten, X(pi / 2), n=44)
    s.cyl((0.0, 0.0, 0.202), 0.098, 0.383, stainless, X(pi / 2), n=44)
    # The rod ends in a piston throughout the stroke. It never exits the rear cap.
    s.add(drum(52, 0.0), T(ROD * 0.5, 0.0, 0.0) @ Z(pi / 2) @ S(0.099, ROD, 0.099), stainless)
    for radius, x, width, f, n in (
        (0.167, 0.253, 0.139, rail, 48),
        (0.158, 0.341, 0.041, gunmetal, 48),
        (0.153, 0.377, 0.056, alloy, 8),
        (0.122, 0.405, 0.011, sheen, 36),
        (0.566, ROD, 0.16, scale, 52),
    ):
        s.add(drum(n, 0.073), T(x=x) @ Z(pi / 2.0) @ S(radius, width, radius), f)
    s.under(parent)


def wheelset(s, detail):
    # Machined outer crown and rope grooves. Two unequal bearing bands hold a split casting.
    for radius, w, z, d, f in [
        (2.93, 0.164, 0.0, 0.574, hoop),
        (2.806, 0.249, 0.0, 0.593, green),
        (2.653, 0.129, 0.0, 0.412, deep),
        (2.572, 0.083, 0.0, 0.369, rail),
        (0.757, 0.421, 0.0, 0.623, deep),
        (0.638, 0.17, 0.0, 0.697, green),
        (0.501, 0.073, 0.0, 0.778, hoop),
    ]:
        tube(s, radius, w, z, d, f, 212 if detail else 124)
    for k in (-1, 1):
        for rr, d, z, f in [
            (2.907, 0.019, 0.287, steelblue),
            (2.812, 0.013, 0.282, stove),
            (2.761, 0.016, 0.298, biscuit),
            (2.727, 0.007, 0.302, brass),
            (2.673, 0.034, 0.291, deep),
            (2.607, 0.013, 0.307, bezel),
            (2.54, 0.014, 0.227, rail),
            (0.748, 0.031, 0.311, brass),
            (0.624, 0.029, 0.366, alloy),
        ]:
            edge(s, rr, d, k * z, f, 166 if detail else 92)
    for z in np.linspace(-0.24, 0.24, 7):
        edge(s, 2.93, 0.006, z, gunmetal, 166 if detail else 96)
    ms = array(10)
    blade = [
        (0.487, 0.252),
        (0.819, 0.219),
        (0.963, 0.158),
        (1.984, 0.102),
        (2.264, 0.132),
        (2.40, 0.207),
        (2.617, 0.273),
    ]
    profile = blade + [(x, -y) for x, y in blade[::-1]]
    s.add(solid(profile, 0.29), ms, green)
    s.add(solid([(x, y * 0.631) for x, y in profile], 0.296), ms, deep)
    s.add(solid([(x, y * 0.541) for x, y in profile], 0.314), ms, green)
    s.add(solid([(x, y * 0.207) for x, y in profile], 0.327), ms, rail)
    for side in (-1.0, 1.0):
        line = [(x, side * y * 0.677) for x, y in blade] + [
            (x, side * y * 0.61) for x, y in blade[::-1]
        ]
        s.add(solid(line, 0.306), ms, biscuit)
        s.add(ribbon([(x, y * side * 0.931, 0.147) for x, y in blade], 0.017, 9), ms, rail)
    for x, w in [(0.756, 0.251), (2.451, 0.29)]:
        s.add(cube(0.061, 1), ms @ T(x=x) @ S(0.181, 2.0 * w, 0.382), green)
        s.add(cube(0.051, 1), ms @ T(x=x + 0.046) @ S(0.043, 2.011 * w, 0.397), deep)
        s.add(drum(24, 0.06), ms @ T(x, 0.0, 0.208) @ X(pi / 2) @ S(0.081, 0.051, 0.081), stove)
        s.add(drum(8, 0.075), ms @ T(x, 0.0, 0.237) @ X(pi / 2) @ S(0.056, 0.067, 0.056), alloy)
    if detail:
        strain(s, array(20, y=0.685, z=0.332, phase=0.5) @ X(pi / 2), 0.0344, 3, gunmetal)
        strain(s, array(40, y=2.673, z=0.314, phase=0.5) @ X(pi / 2), 0.026, 3, sheen)
        for sign in (-1, 1):
            pc = ms @ T(x=2.287, y=sign * 0.163, z=0.034)
            s.add(cube(0.093, 2), pc @ Z(0.721 * sign) @ S(0.61, 0.129, 0.146), deep)
    disc(s, 0.462, 0.0, 0.876, steelblue, 98)
    disc(s, 0.341, 0.367, 0.274, gunmetal)
    # Counterweight, crank boss and pin are integral to this rotating group.
    s.add(arch(0.66, 1.244, 0.284, 0.826 * pi, 1.174 * pi, 58), T(z=0.603), deep)
    s.add(arch(0.81, 1.172, 0.291, 0.856 * pi, 1.144 * pi, 48), T(z=0.603), green)
    s.add(arch(0.986, 1.013, 0.298, 0.864 * pi, 1.136 * pi, 46), T(z=0.603), biscuit)
    s.add(
        solid(
            [
                (-0.926, -0.411),
                (0.063, -0.376),
                (0.973, -0.317),
                (1.20, -0.311),
                (1.31, 0.0),
                (1.20, 0.311),
                (0.973, 0.317),
                (0.063, 0.376),
                (-0.926, 0.411),
            ],
            0.309,
        ),
        T(z=0.601),
        green,
    )
    s.box((0.473, 0.0, 0.767), (0.814, 0.186, 0.031), rail, 0.076)
    for side in (-1, 1):
        s.box((0.517, side * 0.243, 0.759), (0.941, 0.023, 0.009), brass, 0.0, Z(-side * 0.087))
    for x, r, z, d, k in [
        (R, 0.344, 0.61, 0.364, deep),
        (R, 0.286, 0.763, 0.184, bezel),
        (R, 0.161, 0.969, 0.519, hoop),
        (0.0, 0.32, 0.753, 0.116, gunmetal),
    ]:
        s.cyl((x, 0.0, z), r, d, k, X(pi / 2), n=54)
    if detail:
        woodruff(s, T(z=0.822), 0.261)
    else:
        disc(s, 0.24, 0.857, 0.141, sheen)


def cylinder(s, detail):
    # The gland, cylinder and steam jacket share a machined centre line.
    ms = T(0.0, 0.0, SLIDE_Z) @ Z(-pi / 2.0)
    for x, r, l, k in [
        (6.029, 0.23, 0.076, gearbronze),
        (6.116, 0.28, 0.112, deep),
        (6.24, 0.473, 0.187, green),
        (6.346, 0.753, 0.131, deep),
        (6.453, 0.843, 0.137, rail),
        (7.653, 0.824, 2.4, green),
        (8.819, 0.89, 0.172, deep),
    ]:
        s.add(wheel(0.103 / r, 84) if x <= 6.35 else wheel(0.691, 84), ms @ T(y=x) @ S(r, l, r), k)
    s.add(drum(96, 0.039), ms @ T(y=END + 0.035) @ S(0.737, 0.081, 0.737), deep)
    s.add(
        lathe(
            [
                (0.099, GLAND),
                (0.178, GLAND - 0.008),
                (0.219, GLAND + 0.004),
                (0.221, 6.019),
                (0.219, 6.043),
                (0.293, 6.066),
                (0.299, 6.077),
                (0.299, 6.108),
                (0.263, 6.126),
                (0.247, 6.207),
                (0.116, 6.204),
                (0.108, GLAND),
            ],
            68,
        ),
        ms,
        rub,
    )
    for x, ra, th, skin in [
        (GLAND, 0.147, 0.008, bright),
        (6.019, 0.211, 0.014, gunmetal),
        (6.122, 0.284, 0.017, bright),
        (6.262, 0.464, 0.018, brass),
        (6.282, 0.713, 0.029, brass),
        (6.476, 0.856, 0.037, rivet),
        (6.691, 0.841, 0.026, biscuit),
        (6.74, 0.841, 0.011, bezel),
        (7.02, 0.836, 0.021, brass),
        (8.316, 0.838, 0.021, brass),
        (8.537, 0.842, 0.011, bezel),
        (8.641, 0.841, 0.026, biscuit),
        (8.743, 0.908, 0.026, stainless),
        (8.893, 0.884, 0.022, gunmetal),
    ]:
        s.add(rim(th / ra, 96, 7), ms @ T(y=x) @ S(ra), skin)
    for x in (6.321, 6.792, 7.088, 8.231, 8.512, 8.822):
        ra = 0.864 if x < 6.45 or x > 8.6 else 0.841
        s.add(wheel(0.936, 80), ms @ T(y=x) @ S(ra, 0.061, ra), deep)
        s.add(wheel(0.963, 96), ms @ T(y=x) @ S(ra + 0.004, 0.014, ra + 0.004), gearbronze)
    if detail:
        for x, radius, n, w in [
            (6.29, 0.571, 16, 0.049),
            (6.319, 0.793, 32, 0.029),
            (8.956, 0.749, 22, 0.046),
        ]:
            orientation = pi / 2.0 if x > 8 else -pi / 2.0
            screw = T(x, 0.0, SLIDE_Z) @ Y(orientation) @ array(n, y=radius) @ X(pi / 2)
            strain(s, screw, w, 4, ironblack)
        strain(
            s,
            T(6.063, 0.0, SLIDE_Z) @ Y(-pi / 2) @ array(8, y=0.252) @ X(pi / 2),
            0.027,
            3,
            steelblue,
        )
        # Longitudinal cladding seams, tie rods, oil plugs.
        seam = v([ms @ Y(tau * q / 27.0) @ T(0.826, 7.561, 0.0) for q in range(27)])
        s.add(drum(7, 0.021), seam @ S(0.0067, 2.333, 0.0067), deep)
        rods = v([ms @ Y(tau * q / 8.0 + 0.193) @ T(0.867, 7.561, 0.0) for q in range(8)])
        s.add(drum(12, 0.071), rods @ S(0.027, 2.328, 0.027), gunmetal)
        for k in (-1, 1):
            s.add(drum(6, 0.047), rods @ T(y=1.167 * k) @ S(0.056, 0.116, 0.056), brass)
    # Steam chest and two cam-controlled rod linkages above the cylinder.
    s.box((7.642, 0.847, 0.677), (2.127, 0.373, 0.621), deep, 0.061)
    s.box((7.642, 1.016, 0.677), (2.226, 0.114, 0.664), rail, 0.043)
    s.box((7.642, 1.079, 0.677), (2.267, 0.034, 0.694), gearbronze, 0.031)
    if detail:
        strip = v([T(x, 1.102, z) for z in (0.421, 0.934) for x in np.linspace(6.608, 8.656, 13)])
        strain(s, strip, 0.026, 4, gunmetal)
    # The cast plate sits proud of the cylindrical jacket.
    for z, dim, col in [
        (1.57, (0.984, 0.37, 0.09), ironblack),
        (1.618, (0.94, 0.322, 0.036), brass),
        (1.632, (0.878, 0.263, 0.029), deep),
    ]:
        s.box((7.65, 0.0, z), dim, col, b=0.079)
    if detail:
        raised_type(s, "1886", (7.65, 0.0, 1.663), 0.513, 0.025, biscuit, 0.112, 771)
        panhead(s, v([T(x, 0.0, 1.649) for x in (7.277, 8.024)]) @ S(0.034), bezel)
    for x in (6.941, 8.31):
        for k in (-1, 1):
            s.box((x, -0.754, SLIDE_Z + 0.411 * k), (0.273, 0.319, 0.313), rail, 0.014)
        s.cyl((x, -1.038, 1.42), 0.061, 0.581, alloy, X(pi / 2), 16)
        s.cyl((x, -1.038, 1.71), 0.097, 0.126, brass, X(pi / 2), 8)
        m = T(x, -1.038, 1.803)
        s.add(rim(0.104, 24, 7), m @ X(pi / 2) @ S(0.169), red)
        s.add(drum(17, 0.057), m @ X(pi / 2) @ S(0.037, 0.061, 0.037), brass)
        s.add(cube(0.063, 1), m @ array(4, y=0.081) @ S(0.029, 0.162, 0.021), red)
    # A true bend on the steam inlet pipes, with two-piece bolted flanges.
    for i, x in enumerate((7.281, 8.131)):
        y = 1.533 + 0.441 * i
        a = np.linspace(0.0, 0.5 * pi, 14)
        upper = np.c_[a * 0.0 + x, y + 0.554 * np.sin(a), 0.138 + 0.554 * np.cos(a)]
        back = np.c_[a * 0.0 + x, y + 0.554 + 0.494 * (1.0 - np.cos(a)), -2.671 - 0.494 * np.sin(a)]
        s.pipe(np.r_[[[x, 1.026, 0.692]], upper, back, [[x, 9.122, -3.165]]], 0.137, pink, 24)
        for yy, z in ((1.231, 0.692), (3.386, -3.165), (4.7, -3.165), (6.577, -3.165)):
            s.cyl((x, yy, z), 0.207, 0.13, alloy, n=32)
            s.cyl((x, yy, z), 0.211, 0.022, deep, n=32)
            if detail:
                strain(
                    s,
                    T(x, yy + 0.063, z) @ X(-pi / 2.0) @ array(10, y=0.176) @ X(pi / 2),
                    0.013,
                    3,
                    gunmetal,
                )
        for z in (-0.03, -0.674, -1.971):
            s.cyl((x, y + 0.554, z), 0.169, 0.107, brass, X(pi / 2), 32)
            s.cyl((x, y + 0.554, z), 0.176, 0.021, stove, X(pi / 2), 32)


def bed(s, detail):
    # The crosshead shoe extends to |y| = .439 between planes at |y| = .441.
    for k in (-1.0, 1.0):
        s.box((4.611, k * 0.504, SLIDE_Z), (3.121, 0.126, 0.543), hoop, 0.011)
        s.box((4.656, k * 0.64, SLIDE_Z), (3.38, 0.165, 0.586), green, 0.038)
        s.box((4.656, k * 0.671, SLIDE_Z + 0.294), (3.32, 0.031, 0.023), rail, 0.086)
        s.box((4.656, k * 0.626, SLIDE_Z + 0.294), (3.274, 0.013, 0.024), biscuit, 0.014)
        s.box((4.631, k * 0.506, SLIDE_Z + 0.274), (3.091, 0.033, 0.026), gunmetal, 0.014)
        s.box((4.42, k * 0.539, SLIDE_Z + 0.276), (2.777, 0.009, 0.023), brass, 0.012)
        for i in np.linspace(3.21, 6.06, 5):
            s.cyl((i, k * 0.711, SLIDE_Z), 0.083, 0.062, deep, n=24)
            if detail:
                strain(s, T(i, k * 0.74, SLIDE_Z) @ Z(pi if k < 0 else 0.0), 0.041, 5, gunmetal)
        # Fixed side uprights sit behind the crosshead, leaving the full path clear.
        for x in (3.143, 4.432, 5.924):
            s.cyl((x, 0.0, 0.361), 0.063, 1.711, brass, n=24)
            for y in (0.202, 0.557, 0.771):
                s.cyl((x, k * y, 0.361), 0.093, 0.078, gunmetal if y == 0.771 else alloy, n=8)
        if detail:
            pads = T(0.0, k * 0.511, 1.031) @ v(
                [T(x=q) for q in (3.154, 3.396, 4.012, 4.747, 5.428, 6.047)]
            )
            panhead(s, pads @ S(0.026), stainless)
    for y, dim, f in [
        (-0.816, (6.14, 0.194, 1.497), rail),
        (-0.923, (6.173, 0.094, 1.584), green),
        (-1.296, (6.081, 0.673, 1.494), deep),
        (-1.643, (6.19, 0.137, 1.622), rail),
        (-1.746, (6.263, 0.113, 1.768), green),
        (-1.841, (6.339, 0.106, 1.88), stove),
        (-2.586, (6.141, 1.413, 1.723), sandstone),
        (-3.254, (6.417, 0.277, 1.995), soot),
    ]:
        s.box((6.211, y, 0.566), dim, f, 0.021)
    for y in (-0.716, -0.94, -1.611, -1.722):
        s.box((6.211, y, 1.367), (6.011, 0.019, 0.027), bezel, 0.019)
    ribs = v([T(x, -1.269, 1.316) for x in np.linspace(3.27, 9.134, 17)])
    s.add(cube(0.036, 1), ribs @ S(0.111, 0.644, 0.183), green)
    s.add(cube(0.039, 1), ribs @ T(z=0.093) @ S(0.036, 0.621, 0.009), rail)
    s.add(cube(0.029, 1), ribs @ T(y=-0.347) @ S(0.273, 0.112, 0.265), deep)
    for y in (-0.824, -1.723):
        p = v([T(x, y, 1.429) @ X(pi / 2) for x in np.linspace(3.288, 9.127, 17)])
        if detail:
            strain(s, p, 0.038, 3, gunmetal)
        else:
            s.add(drum(6, 0.037), p @ S(0.06, 0.099, 0.06), stove)
    s.box((0.0, -1.566, -1.067), (1.86, 3.52, 0.864), deep, 0.058)
    s.cyl((0.0, 0.0, -1.383), 0.296, 3.13, steel, X(pi / 2), n=44)
    for z in (-1.631, -1.42, -0.671, -0.512):
        s.cyl((0.0, 0.0, z), 0.53, 0.174, brass, X(pi / 2), n=48)
    s.box((0.0, -3.133, -1.067), (2.413, 0.536, 1.687), stove, 0.029)
    s.box((0.0, -2.884, -1.067), (2.24, 0.14, 1.436), green, 0.029)
    s.box((0.0, 0.078, -1.067), (1.924, 0.887, 1.067), green, 0.088)
    for x in (-0.728, 0.728):
        s.cyl((x, 0.34, -1.067), 0.107, 0.604, sheen, n=14)
        s.cyl((x, 0.516, -1.067), 0.153, 0.146, ironblack, n=6)


def governor(s, phase, detail):
    x, z = 6.131, 0.661
    s.cyl((x, 1.533, z), 0.048, 1.894, sheen)
    m = T(x, 0.756, z)
    s.add(
        lathe(
            [
                (0.226, 0.0),
                (0.154, 0.087),
                (0.148, 0.173),
                (0.103, 0.299),
                (0.083, 0.493),
                (0.097, 0.563),
                (0.104, 0.61),
                (0.057, 0.672),
            ],
            28,
        ),
        m,
        brass,
    )
    for y, r, t, skin in (
        (0.93, 0.193, 0.111, green),
        (1.086, 0.146, 0.067, bezel),
        (1.304, 0.123, 0.064, gearbronze),
        (1.49, 0.109, 0.131, gunmetal),
    ):
        s.cyl((x, y, z), r, t, skin, n=32)
    parent = s.parent
    s.under(s.group(lambda c: T(x, 1.806, z) @ Y(-shaft(c.t, phase) * 2.172)))
    for k in (-1.0, 1.0):
        s.link((0.0, 0.528, 0.0), (k * 0.457, 0.0, 0.0), 0.026, brass)
        s.link((0.0, -0.243, 0.0), (k * 0.319, 0.157, 0.0), 0.023, steelblue)
        s.add(ball(34, 18), T(k * 0.457, 0.0, 0.0) @ S(0.137), bezel)
        s.hoop((k * 0.457, 0.0, 0.0), 0.137, 0.006, alloy, n=28)
        s.cyl((k * 0.328, 0.152, 0.0), 0.044, 0.103, rivet, X(pi / 2), n=20)
        s.cyl((k * 0.328, 0.152, 0.051), 0.031, 0.057, sheen, X(pi / 2), n=6)
    for y in (-0.217, 0.526):
        s.cyl((0.0, y, 0.0), 0.074, 0.136, brass, n=22)
        s.cyl((0.0, y, 0.0), 0.033, 0.181, sheen, X(pi / 2), n=8)
    s.under(parent)
    for k in (-1, 1):
        m = T(6.378, 1.338, z + k * 0.121)
        s.add(cube(0.036, 1), m @ Z(-0.396) @ S(0.759, 0.043, 0.039), gearbronze)
        s.add(
            drum(8, 0.0), m @ T(0.076, -0.026, 0.0) @ X(pi / 2.0) @ S(0.04, 0.081, 0.04), stainless
        )
    s.cyl((6.761, 1.204, z), 0.044, 0.287, steelblue)


def engine(s, phase, detail):
    base = s.parent
    s.under(s.group(lambda c: Z(shaft(c.t, phase))))
    wheelset(s, detail)
    s.under(base)
    conrod_stock(s, phase, detail)
    crosshead(s, phase, detail)
    bed(s, detail)
    cylinder(s, detail)
    governor(s, phase, detail)


def shopfit(s):
    # The stone plinths, glazing bars and service shafts repeat through the works.
    shop(s)
    for i in range(4):
        s.under(s.group(T(v(PIVOT) + v([0, 0, -5.43 * i])), 0))
        engine(s, i * 1.671, i == 0)
    s.under(0)
    for z in np.arange(-25.0, 24.0, 2.65):
        pipes(
            s,
            [
                (-8.0, 0.0, z),
                (-8.0, 10.43, z),
                (-7.3, 11.06, z),
                (7.16, 11.06, z),
                (8.0, 10.41, z),
                (8.0, 0.0, z),
            ],
            0.121,
            iron,
            steel,
        )
    for k in (-1, 1):
        x = k * 10.36
        s.cyl((x, 9.21, 0.0), 0.219, 47.0, iron, X(pi / 2))
        for z in np.arange(-20.0, 20.0, 5.43):
            s.under(s.group(lambda c, x=x, z=z: T(x, 9.21, z) @ Z(5.89 * c.t)))
            tube(s, 1.08, 0.154, 0.0, 0.41, gunmetal, 72)
            s.add(cube(0.174, 1), array(8, x=0.56) @ S(0.87, 0.094, 0.084), cast)
            disc(s, 0.31, 0.0, 0.492, ironblack, 56)
            s.under(0)
            for dx in (-1.02, 1.02):
                s.box((x + dx, 4.65, z), (0.054, 9.19, 0.271), sausage)
    spray(
        s,
        4260,
        pos=(-0.63, 3.31, 1.04),
        spread=(14.0, 5.87, 17.4),
        vel=(0.268, 0.53, 0.0),
        variation=(0.121, 0.6, 0.16),
        r=0.00497,
        color=(3.91, 2.85, 1.01),
        seed=43,
    )


def spinning(small=False):
    s = Scene(small)
    shopfit(s)
    foundry_floor(s)
    return s


def foundry_floor(s):
    # Elevated red-brick bolsters with dressed stone bands.
    roots = v([T(v(PIVOT) + v([0, 0, -5.43 * i])) for i in range(4)])
    colors = ("61362b", "75402e", "81513e", "5c3529", "825840", "79432f", "5f392a", "634437")
    bricks = [mat(a, 0.096, 0.691, 0.0, 0.58, 6) for a in colors]
    rng = np.random.default_rng(8143)
    spans = v(
        [
            T(3.43 + (j + 0.50 * (i % 2)) * 0.394, -3.067 + 0.173 * i, 1.411)
            for i in range(7)
            for j in range(15)
        ]
    )
    wall = (roots[:, None] @ spans).reshape(-1, 4, 4)
    s.add(cube(0.031, 1), wall @ S(0.384, 0.166, 0.117), rng.choice(bricks, len(wall)))
    for y, h, dim, col in [
        (-3.224, 0.139, 1.88, sandstone),
        (-3.103, 0.081, 1.939, cast),
        (-1.967, 0.107, 1.936, cast),
    ]:
        s.add(cube(0.037, 2), roots @ T(6.211, y, 0.566) @ S(6.38, h, dim), col)
    ends = roots[:, None] @ v([T(3.263 + 5.88 * i, -2.564, 1.44) for i in range(2)])
    s.add(cube(0.043, 1), ends @ S(0.376, 1.266, 0.184), deep)
    s.add(cube(0.122, 2), ends @ T(z=0.078) @ S(0.301, 1.216, 0.099), green)
    strips = (roots[:, None] @ v([T(4.187 + 1.316 * i, -2.57, 1.467) for i in range(4)])).reshape(
        -1, 4, 4
    )
    s.add(cube(0.07, 2), strips @ S(0.116, 1.118, 0.093), stove)
    s.add(cube(0.045, 1), strips @ T(z=0.044) @ S(0.074, 1.059, 0.017), gunmetal)
    for k in (-1, 1):
        m = strips @ T(y=k * 0.441, z=0.071)
        s.add(cube(0.093, 2), m @ S(0.161, 0.143, 0.05), ironblack)
        strain(s, m @ T(z=0.038) @ X(pi / 2), 0.034, 3, alloy)
    # Inspection covers, oil drain run and a ladder across the engine house.
    for j in range(3):
        m = roots @ T(-2.51 + j * 1.697, -3.364, 1.637)
        s.add(cube(0.042, 2), m @ S(1.663, 0.053, 0.491), rivet)
        s.add(cube(0.033, 1), m @ T(y=0.037) @ S(1.557, 0.044, 0.436), stove)
        vents = v([T(0.058 * k, 0.051, 0.0) for k in range(-13, 14)])
        s.add(
            cube(0.147, 1),
            (m[:, None] @ vents).reshape(-1, 4, 4) @ S(0.018, 0.021, 0.401),
            steelblue,
        )
    s.add(drum(24), roots @ T(6.164, -2.847, 1.662) @ Z(pi / 2) @ S(0.041, 6.536, 0.041), pink)
    s.add(drum(16), roots @ T(6.164, -2.671, 1.668) @ Z(pi / 2) @ S(0.031, 6.536, 0.031), brass)
    s.add(drum(21), roots @ T(3.593, -2.173, 1.663) @ S(0.041, 1.413, 0.041), pink)
    s.add(drum(21), roots @ T(8.829, -2.126, 1.661) @ S(0.041, 1.301, 0.041), pink)
    # Radial machining on bearing blocks and a small set of oil lines.
    machine = roots[0]
    for j in range(1):
        f = machine @ T(5.631, -0.883, 1.543)
        a = np.linspace(0, pi / 2, 18)
        joint = np.c_[0.381 * np.sin(a), 0.121 + 0.371 * (1.0 - np.cos(a)), 0.0 * a]
        path = np.r_[
            [[0.0, -0.116, 0.0]],
            joint,
            [
                [0.381, 0.814, 0.0],
                [0.381, 1.396, 0.0],
                [0.381, 1.511, -0.112],
                [0.381, 1.511, -0.613],
            ],
        ]
        s.add(ribbon(path, 0.021, 12), f, alloy)
        s.add(drum(12), f @ T(0.381, 0.591, 0.0) @ S(0.05, 0.101, 0.05), cast)
        s.add(drum(6, 0.0), f @ T(0.381, 0.689, 0.0) @ S(0.046, 0.131, 0.046), brass)
    # Lower workshop windows: beyond them, occluded rafters and the upper panes.
    for sign in (-1, 1):
        zs = np.arange(-29.0, 29.0, 3.92)
        col = series(np.c_[sign * 16.983 + 0.0 * zs, zs * 0, zs], 1.0)
        s.add(cube(0.047, 1), col @ T(y=2.651) @ S(0.346, 5.301, 0.416), stove)
        s.add(cube(0.08, 1), col @ T(y=0.652) @ S(0.632, 1.41, 0.647), cast)
        lights = v([T(0.0, 8.3, 1.531), T(0.0, 14.4, 1.531)])
        window = mat("8cabc3", 0.082, 0.419, 0.51, 0.061, 247)
        wall1 = (col[:, None] @ lights).reshape(-1, 4, 4)
        s.add(cube(0.0), wall1 @ S(0.049, 3.8, 3.056), window)
        for dx in (-0.05, 0.05):
            s.add(cube(0.0), wall1 @ T(dx, 0.0, 0.0) @ S(0.094, 0.063, 3.34), rivet)
            s.add(cube(0.0), wall1 @ T(dx, 0.0, 0.0) @ S(0.084, 3.834, 0.077), rivet)
        for y in (6.332, 10.184, 12.433, 16.381):
            s.box((16.861 * sign, y, 0.0), (0.72, 0.171, 61.21), cast, 0.026)
        m1 = T(12.246 * sign, 0.0, -4.1)
        for j in (-1.0, 1.0):
            s.add(drum(14), m1 @ T(0.0, 5.49, 0.417 * j) @ S(0.03, 10.98, 0.03), ironblack)
        rung = v([m1 @ T(0.0, y, 0.0) for y in np.arange(0.175, 10.98, 0.246)])
        s.add(drum(12), rung @ X(pi / 2.0) @ S(0.024, 0.831, 0.024), gunmetal)
        p = v([m1 @ T(-sign * 0.066, y, 0.0) for y in np.arange(2.2, 11.0, 1.144)])
        s.add(rim(0.032, 34, 8), p @ S(0.545), ironblack)
    # Piping silhouettes and a graduated safety rail behind the line.
    uprights = series(
        np.c_[np.full(27, -7.54), np.full(27, 0.622), np.linspace(-22.5, 19.0, 27)], 1.0
    )
    s.add(drum(16), uprights @ S(0.057, 1.248, 0.057), gunmetal)
    s.add(ball(13, 7), uprights @ T(y=0.631) @ S(0.086), gearbronze)
    for y in (0.63, 1.251):
        s.cyl((-7.54, y, -1.75), 0.041, 41.5, rail, X(pi / 2))
    s.box((0.0, 0.019, 0.0), (42.0, 0.023, 58.0), mat("393635", 0.34, 0.387, 0.0, 0.31, 248), 0.0)

"""Neck bayonet, hard upper torso and stitched restraint garment."""

from evasuit_cut import *


def collar(s):
    # The upper contact annulus shares its plane with the helmet. Leave the
    # inside bore clear until the first expansion gasket 11 mm further down.
    turned(
        s,
        I,
        POLISHED,
        [
            (0.1515, -0.163),
            (0.1817, -0.163),
            (0.1835, -0.1612),
            (0.1835, -0.154),
            (0.1515, -0.154),
            (0.1515, -0.163),
        ],
        180,
    )
    for r0, r1, h0, h1, col in [
        (0.1515, 0.184, -0.166, -0.163, SEAL),
        (0.117, 0.181, -0.187, -0.166, INK),
        (0.108, 0.165, -0.195, -0.171, SEAL),
        (0.153, 0.185, -0.172, -0.166, BRUSHED),
        (0.153, 0.187, -0.175, -0.172, CHAMPAGNE),
        (0.141, 0.188, -0.192, -0.175, NIGHT),
        (0.143, 0.191, -0.205, -0.192, ENAMEL),
        (0.141, 0.188, -0.213, -0.205, DARK),
        (0.137, 0.185, -0.219, -0.213, SEAL),
        (0.133, 0.182, -0.227, -0.219, PEARL),
    ]:
        bezel(s, I, col, r0, r1, h0, h1, 0.000983, 160)
    for i in range(60):
        k = Y(i * tau / 60.0)
        block = k @ T(y=-0.184, z=0.1878)
        if i % 5:
            tile(s, block, PLUG, 0.00161, 0.0084, 0.00076, 0.00063, 0.00019, 3)
        else:
            tile(s, block @ T(z=-0.001), CLOSED, 0.031, 0.0138, 0.0027, 0.00171, 0.000799)
            tile(s, block @ T(z=0.00047), CHAMPAGNE, 0.018, 0.0141, 0.00361, 0.00133, 0.000791)
            for x in (-0.011, 0.011):
                stud(s, block @ T(x=x, z=0.0018), 0.00193)
        if not i % 2:
            stud(s, k @ T(y=-0.1985, z=0.191), 0.00261)
    for i in range(8):
        k = Y((i + 0.5) * tau / 8.0) @ T(y=-0.194, z=0.183)
        tile(s, k, SEAL, 0.048, 0.042, 0.008, 0.006)
        tile(s, k @ T(z=0.0057), ENAMEL, 0.041, 0.039, 0.008, 0.006)
        tile(s, k @ T(y=-0.001, z=0.0131), PLUG, 0.021, 0.029, 0.007, 0.003)
        tile(s, k @ T(y=0.002, z=0.0193), POLISHED, 0.019, 0.016, 0.004, 0.002)
        for j in (-1, 1):
            stud(s, k @ T(x=j * 0.015, y=-0.006, z=0.0136), 0.0024)
        pin(s, k @ T(y=-0.008, z=0.0199), BRASS, 0.0047, 0.0024, 18)
    # Centreline detent, the release key and captive lever.
    m = T(0.0, -0.211, 0.189)
    outline = [
        (-0.029, -0.021),
        (0.029, -0.021),
        (0.039, -0.012),
        (0.039, 0.008),
        (0.029, 0.013),
        (-0.029, 0.013),
        (-0.039, 0.008),
        (-0.039, -0.012),
    ]
    cover(s, m, SEAL, outline, 0.01, 0.004)
    cover(s, m @ T(z=0.007), ENAMEL, outline, 0.008, 0.004)
    tile(s, m @ T(y=-0.003, z=0.014), CLOSED, 0.047, 0.021, 0.005)
    tile(s, m @ T(y=-0.003, z=0.018), CHAMPAGNE, 0.032, 0.014, 0.006, 0.003)
    for i in range(-2, 3):
        tile(
            s,
            m @ T(x=0.0047 * i, y=-0.003, z=0.024),
            BRASS,
            0.00137,
            0.009,
            0.00083,
            0.00062,
            0.00019,
        )
    for i in (-1, 1):
        stud(s, m @ T(i * 0.031, -0.003, 0.015), 0.00361, BRUSHED)


LOW = -0.77
TOP = -0.174


def ys(y):
    return (y - LOW) / (TOP - LOW)


def ts(a):
    return a / tau + 0.5


def core():
    """Broad-shouldered pressure vessel, floating ribs and thermal layer."""
    y = np.linspace(LOW, TOP, 239)[:, None]
    a = np.linspace(-pi, pi, 229)[None, :]
    radius = field(
        y,
        [
            (LOW, 0.204),
            (-0.726, 0.212),
            (-0.667, 0.201),
            (-0.631, 0.208),
            (-0.589, 0.201),
            (-0.523, 0.209),
            (-0.45, 0.223),
            (-0.385, 0.238),
            (-0.308, 0.25),
            (-0.272, 0.247),
            (-0.237, 0.235),
            (-0.213, 0.212),
            (-0.194, 0.153),
            (TOP, 0.121),
        ],
    )
    depth = field(
        y,
        [
            (LOW, 0.141),
            (-0.681, 0.147),
            (-0.613, 0.143),
            (-0.551, 0.149),
            (-0.47, 0.159),
            (-0.401, 0.166),
            (-0.302, 0.168),
            (-0.254, 0.17),
            (-0.201, 0.164),
            (TOP, 0.137),
        ],
    )
    center = field(
        y, [(LOW, -0.021), (-0.61, -0.019), (-0.431, -0.009), (-0.302, -0.004), (TOP, 0.0)]
    )
    front = np.cos(a)
    rigidity = f(y, -0.551, -0.421)
    wrinkles = 0.991 * roll(
        (y + 0.589 + 0.027 * np.cos(2.0 * a) + 0.022 * np.sin(3.0 * a)) / 0.00941
    )
    wrinkles += 1.17 * roll(
        (y + 0.622 + 0.029 * np.sin(a + 0.7) + 0.017 * np.cos(4.0 * a + 1.0)) / 0.00811
    )
    wrinkles += 0.921 * roll(
        (y + 0.655 + 0.019 * np.sin(a - 0.171) + 0.0063 * np.cos(5.0 * a + 1.0)) / 0.00687
    )
    wrinkles += 1.12 * roll(
        (y + 0.543 - 0.041 * np.cos(a + 0.39) + 0.0137 * np.cos(5.0 * a)) / 0.00911
    )
    wrinkles += 0.941 * roll(
        (y + 0.511 - 0.026 * np.cos(2.0 * a - 0.41) + 0.016 * np.cos(3.0 * a + 1.0)) / 0.00812
    )
    wrinkles += 0.739 * roll(
        (y + 0.491 - 0.043 * np.cos(a - 0.71) + 0.011 * np.sin(6.0 * a)) / 0.00697
    )
    wrinkles += 0.481 * np.sin(7.0 * a - 31.0 * y) * np.cos(8.0 * a + 93.0 * y)
    wrinkles += (
        0.181 * np.sin(27.0 * a + 66.0 * y) * np.cos(9.0 * a - 39.0 * y + 0.41 * np.sin(6.0 * a))
    )
    r = wrinkles * (0.00591 - 0.00471 * rigidity)
    r += 0.00181 * welt((np.abs(a) - 1.12 + 0.071 * np.sin(y * 21.0)) / 0.019)
    r += 0.00211 * welt((y + 0.46 + 0.031 * np.cos(3.0 * a)) / 0.00381)
    r += 0.00219 * welt((y + 0.734) / 0.00471)
    exponent = 0.861 - 0.128 * rigidity + 0.057 * f(y, -0.281, -0.201)
    xyz = grid(
        (radius + r) * signpow(np.sin(a), exponent),
        y,
        center + (depth + r) * signpow(front, exponent),
    )
    occlusion = 0.941 - 0.114 * f(y, -0.252, -0.18) - 0.139 * f(np.abs(y + 0.702), 0.057, 0.031)
    return Cloth(xyz, pair(a * 0.195, y), occlusion + 0.0 * a)


def restraints(s, cloth):
    d = Dress()
    a = np.linspace(-pi, pi, 215)
    for side in (-1, 1):
        y = np.linspace(-0.71, -0.216, 211)
        curve = side * (1.12 - 0.071 * np.sin(y * 21.0))
        welt_line(d, cloth, ts(curve), ys(y), HEMP, 0.00091, 0.00173)
        for j in (-1, 1):
            stitch(d, cloth, ts(curve + j * 0.022), ys(y), size=0.000345, period=0.00371)
        # Diagonal shoulder webs broaden above the articulated bearing.
        k = np.linspace(0.0, 1.0, 97)[:, None]
        j = np.linspace(-1.0, 1.0, 33)[None, :]
        y = -0.523 + k * 0.315
        path = side * (0.791 + 0.14 * np.sin(2.17 * k) + 0.087 * np.sin(4.21 * k - 0.71))
        lateral = j * (0.114 + 0.098 * k)
        strip = ts(path + lateral)
        row = ys(y + 0.013 * np.cos(j * 2.7) * f(k, 0.69, 0.97))
        rise = 0.00231 + 0.00193 * np.cos(1.43 * j)
        cloth.facing(d, strip, row, rise, BALLISTIC, uv=pair(lateral * 0.211, y))
        for i in (0, -1):
            v0 = row[:, i]
            welt_line(d, cloth, strip[:, i], v0, REEF, 0.00171, 0.001791)
        for i in (3, -4):
            stitch(d, cloth, strip[:, i], row[:, i], PIPING, 0.003079, 0.00029)
        for i in (7, -8):
            stitch(d, cloth, strip[:, i], row[:, i], GILT, 0.00388, 0.000318)
        # Self-retracting harness covered on both shoulders with an enamel plate.
        for h in (0.283, 0.418, 0.78):
            h0 = y[round(h * (len(k) - 1)), 0]
            key = ts(float(path[round(h * (len(k) - 1)), 0]))
            cloth.stud(d, key, ys(h0), 0.00791, POLISHED, CLOSED, 0.00631)
    cut = -0.46 - 0.031 * np.cos(3.0 * a)
    welt_line(d, cloth, ts(a), ys(cut), CORDURA, 0.00113, 0.0027)
    for j in (-1.0, 1.0):
        stitch(d, cloth, ts(a), ys(cut + j * 0.00573), PIPING, 0.00051, 0.00042, 0.00421)
    # Crimped side bellows of the waist seal.
    for y0 in (-0.581, -0.598, -0.613):
        y = y0 - 0.016 * np.cos(2.0 * a)
        welt_line(d, cloth, ts(a), ys(y), PARCHMENT, 0.000711, 0.00163)
        stitch(d, cloth, ts(a), ys(y - 0.00331), HEMP, 0.00039, 0.000281, 0.00417)
    give(s, d)


def waist(s):
    m = T(0.0, -0.698, -0.019) @ S(1.0, 1.0, 0.723)
    for low, high, r, col in [
        (-0.056, -0.043, 0.219, CLOSED),
        (-0.044, -0.031, 0.221, CORDURA),
        (-0.031, -0.023, 0.222, DARK),
        (-0.024, 0.011, 0.217, INK),
        (0.011, 0.017, 0.224, PLUG),
        (0.018, 0.023, 0.223, CHAMPAGNE),
        (0.023, 0.038, 0.221, ENAMEL),
        (0.037, 0.045, 0.217, DARK),
    ]:
        bezel(s, m, col, r - 0.081, r, low, high, 0.00174, 136)
    for i in range(28):
        at = m @ Y((i + 0.5) * tau / 28)
        stud(s, at @ T(y=0.03, z=0.221), 0.00371)
        if i % 2 == 0:
            tile(s, at @ T(y=-0.005, z=0.214), PLUG, 0.019, 0.049, 0.008, 0.004)
            tile(s, at @ T(y=-0.005, z=0.222), NIGHT, 0.012, 0.029, 0.004, 0.002)
    centre = T(0.0, -0.706, 0.141)
    cutout = [
        (-0.066, -0.017),
        (-0.058, -0.031),
        (0.058, -0.031),
        (0.066, -0.017),
        (0.066, 0.017),
        (0.058, 0.031),
        (-0.058, 0.031),
        (-0.066, 0.017),
    ]
    cover(s, centre, SEAL, cutout, 0.013)
    cover(s, centre @ T(z=0.012), BRUSHED, cutout, 0.009)
    tile(s, centre @ T(z=0.02), CLOSED, 0.103, 0.051, 0.003, 0.006)
    tile(s, centre @ T(z=0.022), ENAMEL, 0.069, 0.043, 0.007, 0.005)
    tile(s, centre @ T(z=0.029), DARK, 0.057, 0.032, 0.005)
    tile(s, centre @ T(z=0.033), CHAMPAGNE, 0.029, 0.018, 0.009, 0.002)
    for j in (-1, 1):
        for i in (-1, 1):
            stud(s, centre @ T(0.044 * j, 0.015 * i, 0.024), 0.0033)
        # Lower umbilical covers.
        frame = T(j * 0.156, -0.779, 0.082) @ Y(j * 0.71)
        tile(s, frame, NIGHT, 0.093, 0.092, 0.019, 0.011, 0.0037)
        tile(s, frame @ T(z=0.013), CORDURA, 0.084, 0.093, 0.028, 0.008, 0.0047)
        tile(s, frame @ T(y=0.022, z=0.034), SNOW, 0.091, 0.054, 0.014, 0.008, 0.0037)
        tile(s, frame @ T(y=0.016, z=0.045), AZURE, 0.039, 0.013, 0.004)
        for i in (-1.0, 1.0):
            stud(s, frame @ T(0.029 * i, 0.017, 0.048), 0.0041)


def leg(side):
    """Continuous bifurcation from the waist into the two pressure trousers.

    Below the fork each ring is an ellipse. Over the saddle the inner side
    opens into half the pelvis. Mirrored legs share both diverging seams.
    """
    t = np.linspace(-1.145, -0.721, 153)[:, None]
    q = np.linspace(-pi / 2.0, 3.0 * pi / 2.0, 161)[None, :]
    u = q * 0.5 + pi * 0.25
    blend = f(t, -0.973, -0.879)
    r = field(
        t, [(-1.145, 0.096), (-1.079, 0.106), (-1.021, 0.113), (-0.973, 0.116), (-0.721, 0.116)]
    )
    waist = field(
        t, [(-1.145, 0.224), (-0.947, 0.224), (-0.871, 0.226), (-0.791, 0.219), (-0.721, 0.209)]
    )
    depth = field(
        t, [(-1.145, 0.15), (-0.978, 0.151), (-0.853, 0.159), (-0.786, 0.154), (-0.721, 0.142)]
    )
    radius = 0.00319 * np.sin(91.0 * t + 3.0 * q) * np.cos(31.0 * t + 4.0 * q + side)
    radius += 0.00371 * roll((t + 1.013 + 0.018 * np.cos(2.0 * q + 0.291 * side)) / 0.00741)
    radius += 0.00391 * roll((t + 0.966 + 0.027 * np.cos(2.0 * q - 1.071)) / 0.00811)
    radius += 0.00397 * roll((t + 0.91 + 0.017 * np.sin(2.0 * q + side)) / 0.00611)
    radius += 0.00344 * roll((t + 0.857 - 0.018 * np.sin(2.0 * q + 0.3)) / 0.00561)
    radius += 0.00274 * roll((t + 0.819 - 0.024 * np.sin(3.0 * q + 1.271 * side)) / 0.00821)
    radius += 0.00181 * welt((t + 0.817 + 0.021 * np.cos(2.0 * q)) / 0.00441)
    radius += 0.00269 * roll((t + 0.874 + 0.017 * np.sin(3.0 * q + 0.421 * side)) / 0.00691)
    radius *= f(np.sin(u), 0.0, 0.481)
    x = mix(0.116 + (r + radius) * np.sin(q), (waist + radius) * signpow(np.sin(u), 0.857), blend)
    z = (
        mix((1.31 * r + radius) * np.cos(q), (depth + radius) * signpow(np.cos(u), 0.857), blend)
        - 0.019
    )
    p = grid(x, t, z)
    ao = (
        1.0
        - 0.274 * bell((t + 0.973) / 0.034) * bell(np.sin(u) / 0.37)
        - 0.127 * f(t, -0.793, -0.735)
    )
    return Cloth(p, pair(q * 0.114, t), ao, False)


def trouser_rig(s, side):
    base = S(side, 1.0, 1.0)
    cloth = leg(side)
    s.add(cloth.mesh, base, PARCHMENT)
    d = Dress()
    phi = lambda q: (q + pi / 2.0) / tau
    height = lambda y: (y + 1.145) / 0.424
    a = np.linspace(-pi / 2.0, 3.0 * pi / 2.0, 181)[None, :]
    u = phi(a)
    for h in (-1.053, -1.041, -0.817):
        y = h - 0.021 * np.cos(2.0 * a)
        welt_line(d, cloth, u[0], height(y[0]), HEMP, 0.00063, 0.00161)
        stitch(d, cloth, u[0], height(y[0] + 0.00367), PIPING, 0.00044, 0.000317, 0.00371)
    # A two-part lap restraint. The thigh strap lies under the diagonal riser.
    width = np.linspace(-1.0, 1.0, 13)[:, None]
    y = -0.941 + 0.021 * np.sin(a + 0.33) + 0.0151 * width
    h = 0.00231 + 0.00137 * np.cos(width * 1.39)
    cloth.facing(d, u, height(y), h, BALLISTIC, uv=pair(a * 0.117, width * 0.0151))
    for k in (0, -1):
        welt_line(d, cloth, u[0], height(y[k]), REEF, 0.00221, 0.00117)
    for k in (2, -3):
        stitch(d, cloth, u[0], height(y[k]), HEMP, 0.00337, 0.00031)
    row = np.linspace(-0.941, -0.727, 85)[:, None]
    t = f(row, -0.944, -0.727)
    q = 0.141 - t * 0.903 + 0.129 * width.T
    x = phi(q)
    h = 0.00357 + 0.00159 * np.cos(width.T * 1.37) + 0.00367 * f(row, -0.915, -0.939)
    cloth.facing(d, x, height(row), h, BALLISTIC, uv=pair(width.T * 0.0157, row))
    for j in (0, -1):
        welt_line(d, cloth, x[:, j], height(row[:, 0]), REEF, h[:, j] - 0.00067, 0.00127)
    for j in (2, -3):
        stitch(d, cloth, x[:, j], height(row[:, 0]), PIPING, h[:, j] + 0.00013, 0.000277)
    give(s, d, base)
    # A friction slider follows the local normal and the heading of the web.
    centre = -0.859
    q0 = 0.141 - 0.903 * smooth(-0.944, -0.727, centre)
    p, n = cloth.sample(phi(q0), height(centre), 0.00491, True)
    p1 = cloth.sample(phi(q0 - 0.074), height(centre + 0.0113), 0.00491)
    m = base @ outside(p, n, p1 - p)
    for sign in (-1, 1):
        tile(s, m @ T(x=sign * 0.0187, z=-0.0047), PLUG, 0.0067, 0.043, 0.012, 0.0027, 0.00137)
        tile(s, m @ T(y=sign * 0.018, z=-0.0047), PLUG, 0.04, 0.0067, 0.012, 0.0027, 0.00137)
    tile(s, m @ T(z=0.002), BRUSHED, 0.04, 0.012, 0.006, 0.003)
    tile(s, m @ T(z=0.007), DARK, 0.023, 0.006, 0.0017, 0.0013, 0.00041)
    for sign in (-1, 1):
        stud(s, m @ T(x=0.017 * sign, z=0.008), 0.00173)


def lower_body(s):
    for side in (-1, 1):
        trouser_rig(s, side)


def shell(s):
    collar(s)
    shirt = core()
    s.add(shirt.mesh, I, THERMAL)
    restraints(s, shirt)
    waist(s)
    lower_body(s)

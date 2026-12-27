"""Dressed hands for the near rows. The grip closes around 35–45 mm of wool."""

from seam_cut import *


def metacarpals(dress, level, grip):
    # The palm is slightly cupped, with a gentler dorsal arc. Tighten the
    # elastic brims around the wrist before flaring to the knuckles.
    h = [27, 41, 97][level]
    w = [36, 69, 137][level]
    rows = [
        (-0.026, 0.028, 0.026, -0.006, 0.007),
        (-0.009, 0.033, 0.031, -0.003, 0.006),
        (0.003, 0.034, 0.029, -0.001, 0.005),
        (0.008, 0.04, 0.034, 0.0, 0.004),
        (0.012, 0.041, 0.035, -0.001, 0.004),
        (0.015, 0.039, 0.033, -0.001, 0.005),
        (0.019, 0.038, 0.031, -0.003, 0.006),
        (0.029, 0.042, 0.032, -0.005, 0.007),
        (0.043, 0.047, 0.03, -0.006, 0.009),
        (0.054, 0.048, 0.028, -0.005, 0.011),
        (0.069, 0.049, 0.024, -0.004, 0.012),
        (0.076, 0.049, 0.021, -0.004, 0.013),
        (0.086, 0.045, 0.016, -0.004, 0.013),
        (0.093, 0.034, 0.013, -0.009, 0.01),
        (0.094, 0.025, 0.007, -0.009, 0.006),
        (0.088, 0.009, 0.003, -0.009, 0.004),
    ]
    y, width, depth, x, z = [q[:, None] for q in loft(rows, h).T]
    param = np.linspace(0.0, 1.0, h)[:, None]
    a = np.linspace(-pi, pi, w + 1)[None, :]
    u = a / tau
    y0 = y.copy()
    crown = f(y, 0.035, 0.092)
    y = y - 0.0042 * np.sin(a - 0.058) * crown + 0.0009 * np.sin(4.0 * a - 58 * y)
    # Puckering around the wrist and metacarpal folds impressed in the grain.
    s = np.sin(a)
    c = np.cos(a)
    bias = np.cos(3.0 * a + 57.2 * y + 0.2)
    d = 0.00033 * np.sin(17.0 * a + 118.0 * y + 0.86 * bias) + 0.00031 * np.sin(9.0 * a - 63.0 * y)
    d += 0.00049 * np.cos(5.0 * a - 71.3 * y) + 0.00027 * np.sin(13.0 * a + 83.0 * y + 1.33 * bias)
    d += 0.00119 * np.cos(25.0 * a + 43.1 * y + 0.86 * bias) * bell((y - 0.0152) / 0.0083)
    d += 0.0013 * welt((y - 0.015 + 0.0013 * np.sin(4.0 * a)) / 0.0022)
    for i, angle in enumerate([-0.633, 0.07, 0.724]):
        shift = angle + 0.41 * (y - 0.016) + 0.091 * np.sin(24.0 * y + i * 1.272)
        d += 0.00151 * roll((a - shift) / 0.082) * bell((y - 0.062) / 0.031)
    d += 0.0016 * roll((y - 0.034 - 0.022 * s - 0.0021 * bias) / 0.0048) * bell((a + 0.871) / 0.61)
    d += 0.0013 * roll((y - 0.042 + 0.023 * s - 0.0021 * bias) / 0.0041) * bell((a - 0.914) / 0.617)
    d += 0.0011 * roll((y - 0.049 + 0.019 * s - 0.0011 * bias) / 0.0034) * bell((a - 0.894) / 0.526)
    p = grid(
        x + (width + d) * s * (1.0 + 0.139 * c * c), y, z + (depth + d) * c * (1.0 + 0.156 * s * s)
    )
    if not grip:
        p[:, :, 1] -= 0.173 * np.maximum(0.0, y - 0.056)
    l0 = np.clip(0.931 + d * 44.0 - 0.216 * bell((y - 0.015) / 0.003), 0.517, 1.0)
    shell = Cloth(p, pair(u, param), l0)
    dress.add("hide", shell.mesh)
    top = np.argmax(y0[:, 0]) + 1

    def where(t):
        return np.interp(t, y0[:top, 0], param[:top, 0])

    x = np.linspace(0.0, 1.0, 109 if level > 1 else 47)
    shell.seam(dress, x, where(0.0083), 0.00011, 0.00131, "welt")
    shell.seam(dress, x, where(0.013), 0.0001, 0.00052, "welt")
    if level > 1:
        shell.seam(dress, x, where(0.0113), 0.00029, 0.00028, "cord", True, step=0.00261)
    # Three tapered points sewn from inside the gloves. Their ridge is broad
    # near the knuckles but narrows on the wrist where the leather is gathered.
    v0 = np.linspace(0.0, 1.0, 49 if level > 1 else 21)
    for i in (-1, 0, 1):
        heat = np.sin(pi * v0) ** 0.674
        t = where(0.0223 + (0.0467 - 0.0041 * abs(i) - 0.0023 * i) * v0)
        q = 0.494 + 0.0182 * v0 + i * (0.041 + 0.042 * v0) + 0.00367 * np.sin(3.77 * v0 - 0.411 * i)
        shell.seam(dress, q, t, 0.00017 + 0.00032 * heat, 0.00027 + 0.00079 * heat, "point")
        if level > 1:
            for j in (-1, 1):
                shell.seam(
                    dress, q + j * 0.0041 * heat, t, 0.00018, 0.00029, "welt", True, step=0.00267
                )
    for i in (-1, 1):
        t = where(0.018 + 0.06 * v0)
        q = 0.5 + i * (0.198 + 0.024 * np.sin(2.84 * v0 + 0.448))
        shell.seam(dress, q, t, 0.00019, 0.00079, "welt")
        if level > 1:
            shell.seam(dress, q - i * 0.008, t, 0.00023, 0.00034, "cord", True, step=0.00301)
    return shell


def gauntlet(dress, level, pose):
    rows = [
        (-0.053, 0.026, 0.026, -0.013, 0.012),
        (-0.029, 0.035, 0.032, -0.006, 0.007),
        (-0.017, 0.039, 0.035, -0.004, 0.004),
        (-0.006, 0.04, 0.035, -0.001, 0.003),
        (0.002, 0.039, 0.036, -0.001, 0.002),
        (0.006, 0.039, 0.034, 0.0, 0.004),
        (0.009, 0.036, 0.031, 0.0, 0.003),
        (0.007, 0.03, 0.027, 0.0, 0.003),
    ]
    h = 32 if level > 1 else 15
    w = 138 if level > 1 else 63
    y, r, d, x, z = [q[:, None] for q in loft(rows, h).T]
    a = np.linspace(-pi, pi, w + 1)[None, :]
    t = np.linspace(0.0, 1.0, h)[:, None]
    theta = a + 0.071 * np.sin(3.1 * t + 0.283)
    # The odd cuff of the flag hand is hidden inside a pole grip.
    if pose == "flag":
        x = x * np.minimum(0.93, 0.88 - 4.1 * y)
    r0 = 0.00089 * np.cos(57.0 * theta) * (0.334 + 0.655 * f(y, -0.034, -0.006))
    r0 += 0.0009 * np.sin(9.0 * a - 52.0 * y) + 0.00077 * np.cos(14.0 * a + 39.0 * y)
    y = y + 0.00171 * np.sin(3.0 * a + 0.216) + 0.00067 * np.cos(7 * a - 5.31 * t)
    p = grid(x + (r + r0) * np.sin(a), y, z + (d + r0) * np.cos(a))
    shell = Cloth(p, pair(theta / tau, t))
    dress.add("rib", shell.mesh)
    return shell


def finger(dress, level, rows, i):
    thumb = i == 4
    h = 69 if level == 2 else 31
    w = 37 if level == 2 else 19
    q = np.linspace(0.0, 1.0, h)
    t = q[:, None]
    axis = v(rows)
    arclength = np.r_[0.0, np.cumsum(np.linalg.norm(np.diff(axis[:, :3], axis=0), axis=-1))]
    knots = arclength / arclength[-1]
    line = CubicSpline(knots, axis[:, :3], bc_type="natural")(q)
    radius = PchipInterpolator(knots, axis[:, 3])(q)[:, None]
    U, B, D = path_frame(line)
    twist = 0.137 * np.sin(t * 5.36 + 0.721 * i) + 0.064 * np.cos(t * 7.31 + 1.327 * i)
    a = np.linspace(-pi, pi, w + 1)[None, :]
    theta = a + twist
    c = np.cos(theta)
    s = np.sin(theta)
    # Knuckles form small compressed creases inside and stretch the outside.
    phase = 1.781 * i
    broad = 0.017 * np.cos(6.0 * a + 5.23 * t + phase) + 0.013 * np.sin(3.0 * a - 8.74 * t + phase)
    broad += 0.012 * np.sin(11.0 * a + 18.28 * t + 0.841)
    groove = 0.0
    for j, k in enumerate(([2, 4, 6] if thumb else [2, 4, 7])):
        at = (
            knots[k]
            + 0.026 * np.sin(2.0 * a + 1.263 * j + phase)
            + 0.006 * np.cos(7.0 * a - 0.391 * i)
        )
        n0 = (t - at) / (0.037 if thumb else 0.025)
        gate = 0.321 + 0.72 * f(-c, -0.74, 0.61)
        broad += 0.103 * roll(n0) * gate - 0.034 * bell(n0 / 2.5)
        broad += 0.057 * roll((n0 - 1.446) / 0.734) * gate
        groove += 0.111 * bell(n0 / 1.57)
    for side in (-1, 1):
        h0 = (a - side * 1.142 + 0.14 * np.sin(3.17 * t + phase)) / 0.154
        broad += 0.067 * welt(h0)
        groove += 0.19 * bell(h0)
    radius0 = radius * (1.0 + broad)
    o0 = 0.81 + 0.154 * f(t, 0.073, 0.261) - groove + 0.057 * c
    p = line[:, None, :] + U[:, None, :] * (c * (1.0 + 0.123 * s * s) * radius0)[:, :, None]
    p += B[:, None, :] * (s * (1.0 + 0.076 * c * c) * radius0)[:, :, None]
    shell = Cloth(p, pair(a / tau, t), np.clip(o0, 0.57, 1.0))
    dress.add("hide", shell.mesh)
    v0 = np.linspace(0.07, 0.983, 51 if level == 2 else 24)
    for side in (-1, 1):
        seam = 0.5 + (side * 1.142 - 0.14 * np.sin(3.17 * v0 + phase)) / tau
        shell.seam(dress, seam, v0, 0.00013, 0.00054, "welt")
        if level > 1:
            shell.seam(dress, seam - side * 0.017, v0, 0.00014, 0.00026, "cord", True, step=0.00231)
    return shell


@lru_cache(None)
def glove(level, pose):
    dress = Dress()
    grip = pose in ("scarf", "flag")
    metacarpals(dress, level, grip)
    gauntlet(dress, level, pose)
    for i, (dx, hi, r) in enumerate(
        [
            (-0.0382, -0.0012, 0.0131),
            (-0.0132, 0.0038, 0.0134),
            (0.0111, 0.0013, 0.0129),
            (0.0332, -0.0064, 0.01186),
        ]
    ):
        curl = (1.68 - i) * 0.00073
        rows = [
            (dx * 0.828, 0.05, 0.016, r * 0.611),
            (dx * 0.961, 0.066 + hi, 0.02, r * 0.977),
            (dx, 0.083 + hi, 0.022, r * 1.071),
            (dx + 0.0007, 0.097 + hi, 0.0181, r * 0.992),
            (dx + 0.0012, 0.109 + hi, 0.014, r * 1.008),
            (dx + 0.002, 0.1185 + hi, 0.004, r),
            (dx + 0.003, 0.122 + hi, -0.011, r * 0.974),
            (dx + 0.002, 0.117 + hi, -0.031, r * 0.924),
            (dx, 0.107 + hi, -0.045, r * 0.91),
            (dx - 0.002 + curl, 0.091 + hi, -0.05, r * 0.926),
            (dx - 0.003 + curl, 0.081 + hi, -0.046, r * 0.87),
            (dx - 0.003 + curl, 0.074 + hi, -0.042, r * 0.493),
            (dx - 0.003 + curl, 0.073 + hi, -0.039, 0.00009),
        ]
        if not grip:
            rows = [
                (x, (y - 0.062) * 0.792 + 0.061, z * (0.654 if z < 0.0 else 0.973), r)
                for x, y, z, r in rows
            ]
        finger(dress, level, rows, i)
    thumb = [
        (-0.022, 0.022, 0.008, 0.015),
        (-0.038, 0.033, 0.004, 0.018),
        (-0.048, 0.043, 0.004, 0.0196),
        (-0.055, 0.052, -0.001, 0.0186),
        (-0.059, 0.061, -0.013, 0.0168),
        (-0.058, 0.064, -0.027, 0.0157),
        (-0.054, 0.066, -0.042, 0.0149),
        (-0.045, 0.067, -0.056, 0.0142),
        (-0.029, 0.067, -0.061, 0.0129),
        (-0.018, 0.067, -0.058, 0.0083),
        (-0.014, 0.067, -0.054, 0.00012),
    ]
    if not grip:
        thumb = [(x * 0.942, y - 0.004, z * 0.77, r) for x, y, z, r in thumb]
    finger(dress, level, thumb, 4)
    return dress.finish()


def dress_hand(s, size, pose, matrix, seed, lead):
    palette = ["3c2f2c", "35313a", "262834", "503b32"]
    materials = {
        "hide": mat("44342f" if lead else palette[seed % 4], 0.016, 0.561, 0.0, 0.08, 124),
        "point": mat("604a39" if lead else "52494a", 0.017, 0.591, 0.0, 0.084, 125),
        "welt": mat("2b2428", 0.012, 0.612, 0.0, 0.076, 125),
        "cord": mat("967e68", 0.013, 0.636, 0.0, 0.07, 121, 1.0, 1.0),
        "rib": mat("292835", 0.011, 0.722, 0.0, 0.086, 126),
    }
    for key, mesh in glove(size, pose):
        s.add(mesh, matrix, materials[key])


def bearing(wrist, tilt):
    """Orient the fingers across the shaft. With X across the bundle,
    the curled grip points down the flagstaff instead of into the fabric.
    """
    pole = Z(tilt) @ X(-0.163)
    x = -pole[:3, 1]
    arm = v([0.551, 0.206, -0.842])
    y = unit(arm - x * np.dot(x, arm))
    z = unit(np.cross(x, y))
    orient = I.copy()
    orient[:3, :3] = np.column_stack([x, y, z])
    palm = T(wrist) @ orient
    center = (palm @ v([0.0, 0.085, -0.021, 1.0]))[:3]
    return palm, T(center) @ pole


def pennant(s, staff, wave):
    from city import banner

    parent = s.parent
    h = 0.543
    length = 1.473
    r = 0.011 * h
    s.under(s.group(staff @ Y(0.698) @ T(r, -0.547, 0.0)))
    banner(s, h=h, height=length, phase=wave, detail=1, rope=False)
    for t in (0.01, 0.489, 0.99):
        s.cyl((-r, length - h * t, 0.0), r * 1.41, 0.016, steel, n=12, b=0.045)
    s.under(parent)

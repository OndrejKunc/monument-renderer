"""Sewn winter sportswear for close lenses. Local -Z is the spectator's gaze.
The front and back armholes and the sleeve head share their cut line in 3D.
"""

from seam_cut import *


def hole(a, hanging=False):
    s = np.sin(a)
    c = np.cos(a)
    if hanging:
        return grid(0.152 + 0.027 * s + 0.008 * c * c, 1.396 - 0.107 * s, 0.013 + 0.114 * c)
    return grid(0.1665 + 0.0655 * s, 1.429 - 0.115 * s, 0.013 + 0.123 * c)


@lru_cache(None)
def shell(level, model, rest=0):
    dress = Dress()
    w = [28, 56, 132][level]
    cutout = [16, 36, 96][level]
    rows = [29, 56, 153][level]
    # The upper row sequence coincides exactly with the sleeve's quarter stations.
    seam = hole(np.linspace(pi / 2.0, -pi / 2.0, cutout + 1))
    top = seam[:, 1]
    y = np.r_[np.linspace(0.839, 1.314, rows, endpoint=False), top][:, None]

    width = PchipInterpolator(
        [0.839, 0.851, 0.873, 0.886, 0.941, 1.02, 1.077, 1.209, 1.314, 1.544],
        [0.19, 0.197, 0.193, 0.214, 0.213, 0.206, 0.198, 0.223, 0.232, 0.101],
    )(y)
    width[rows:, 0] = seam[:, 0]
    depth = PchipInterpolator(
        [0.839, 0.851, 0.873, 0.886, 0.941, 1.02, 1.077, 1.209, 1.314, 1.441, 1.544],
        [0.137, 0.139, 0.138, 0.152, 0.151, 0.146, 0.152, 0.153, 0.163, 0.164, 0.112],
    )(y)
    edge = np.zeros_like(y)
    edge[rows:, 0] = seam[:, 2] - 0.013
    q = np.linspace(-pi / 2.0, pi / 2.0, w + 1)[None, :]
    u = q / pi + 0.5
    x = np.sin(q) * width
    offset = 0.013 + 0.011 * np.sin((y - 0.877) * 13.681) * (1.0 - f(y, 1.188, 1.311))
    z = depth * np.sqrt(
        np.maximum(0.0, 1.0 - (1.0 - (edge / depth) ** 2) * np.abs(np.sin(q)) ** 2.29)
    )
    # Sewn insulation drops in loft at the rows. The pull from the raised arms
    # lifts the sides of each channel and pushes the centre toward the waist.
    v0 = (
        y
        + 0.004 * np.sin(23.61 * y + 3.1 * q + model * 1.17)
        - 0.047 * np.sin(q) ** 2
        + 0.013 * np.cos(2.26 * q - 1.6 * y)
    )
    f0 = 0.0038 * np.sin(12 * q + 0.83 * np.sin(11 * y + 3.0 * q)) + 0.0027 * np.sin(
        7 * q + 2.42 * y + 0.39 * np.cos(16 * q + 9.3 * y)
    )
    f0 += 0.0013 * np.sin(17 * q + 0.97 * np.sin(6.91 * y + 3.6 * q) + 19.71 * y)
    f0 += 0.00124 * np.cos(31.87 * q - 33.0 * y + 0.48 * np.cos(19.2 * y + 7.13 * q))
    pad = np.zeros_like(x)
    groove = 0.0
    density = 1.0 if model != 2 else 0.41
    for i, peak in enumerate((0.887, 0.984, 1.087, 1.19, 1.292, 1.396, 1.506)):
        d0 = (
            v0
            - peak
            - 0.007 * np.sin(4.4 * q + 1.3 * i)
            - 0.0018 * np.cos(17.0 * q - 11.0 * y + 0.41 * i)
        )
        t = d0 / 0.011
        # The depression of the seam and the larger inflation of each panel
        # are different scales, visible in the silhouette at grazing incidence.
        pad += density * (0.0111 * welt(t) - 0.0067 * bell(t / 2.82) + 0.00367)
        groove += 0.374 * bell(t / 0.82)
    f0 += pad * 0.552
    pull = 0.0
    for sign in (-1, 1):
        for i in range(3):
            along = sign * np.sin(q)
            station = 1.114 + 0.07 * i + (0.172 - 0.023 * i) * along
            stretch = bell((along - 0.623) / 0.612)
            pull += (
                0.012 * roll((y - station - 0.0091 * np.sin(q * 5 + i * 1.83)) / 0.017) * stretch
            )
    cutmask = 1.0 - f(np.abs(np.sin(q)), 0.87, 1.0) * f(y, 1.279, 1.314)
    f0 += 0.554 * pull - 0.008 * bell((v0 - 0.873) / 0.013) + 0.0065 * bell((v0 - 0.917) / 0.034)
    f0 *= cutmask
    x = x + f0 * np.sin(q)
    z = z + f0 * np.cos(q)
    z -= 0.063 * f(y, 1.274, 1.449) * (1.0 - f(np.abs(np.sin(q)), 0.587, 1.0))
    y0 = (
        y
        + (
            0.0062 * np.cos(7 * q + 9.41 * y)
            + 0.0055 * np.sin(q + 0.8 * y)
            + 0.0061 * np.sin(3.1 * q)
        )
        * cutmask
    )
    y0 += 0.013 * np.sin(1.7 * q - 6.1 * y) * (1.0 - f(y, 1.09, 1.28))
    x += 0.0052 * np.sin(14.1 * y) * cutmask * (1.0 - f(y, 1.08, 1.3))
    light = np.clip(1.0 - groove * 0.68 + f0 * 4.68, 0.514, 1.0)
    # Lower the dropped shoulder, including its whole armhole and side seam.
    for side in (-1, 1):
        if rest != 2 and rest != side:
            continue
        loose = hole(np.linspace(pi / 2.0, -pi / 2.0, cutout + 1), True)
        delta = np.concatenate([f(y[:rows], 1.061, 1.314) * (loose[0] - seam[0]), loose - seam])
        feather = f(side * np.sin(q), -0.06, 0.993)
        x += side * delta[:, 0:1] * feather
        y0 += delta[:, 1:2] * feather
        z += delta[:, 2:] * feather
    for sign in (-1, 1):
        pts = grid(x, y0, offset + sign * z)
        if sign < 0:
            pts = pts[:, ::-1]
        part = Cloth(pts, pair(u, v0), light if sign == 1 else light[:, ::-1], False)
        dress.add("body", part.mesh)
        if level:
            from seam_denim import drawcord

            drawcord(dress, part, level)
        if level and sign > 0:
            if model == 0:
                after_rain(dress, part, 829, 71, (0.041, 0.949), (0.194, 0.734))
            if model == 2:
                from seam_denim import shoulder_yoke

                shoulder_yoke(dress, part, level)
            # Drop-tail binding and two vertical stretch panels.
            for j in (0.094, 0.926):
                t = np.linspace(0.09, 0.611 if model == 2 else 0.666, rows)
                h = j + (0.5 - j) * 0.037 * np.cos(11 * t)
                part.seam(dress, h, t, 0.00037, 0.00172, "hem")
                if level == 2:
                    part.seam(
                        dress, h + np.sign(0.5 - j) * 0.012, t, 0.00041, 0.0005, "stitch", True
                    )
            if level == 2:
                for i, peak in enumerate((0.887, 0.984, 1.087, 1.19, 1.292)):
                    samples = np.linspace(0.044, 0.956, 161)
                    at = samples * (part.w - 1)
                    line = []
                    for index in at:
                        q0 = (index / (part.w - 1) - 0.5) * pi
                        height = (
                            v0[:, round(index)]
                            - 0.007 * np.sin(4.4 * q0 + 1.3 * i)
                            - 0.0018 * np.cos(17.0 * q0 - 11.0 * y[:, 0] + 0.41 * i)
                        )
                        line.append(np.interp(peak, height, np.linspace(0.0, 1.0, len(y))))
                    part.seam(dress, samples, line, 0.00024, 0.00042, "stitch", True, step=0.0042)
    return dress.finish()


def arm_path(t, kind, variant):
    from supporters import pose_points

    shoulder, elbow, wrist = pose_points(kind, variant)
    root = v([0.1665, 1.429, 0.013])
    if kind == "rest":
        elbow = elbow + v([-0.009, 0.0, 0.003])
        k = [0.0, 0.084, 0.151, 0.22, 0.314, 0.427, 0.507, 0.649, 0.854, 1.0]
        p = [
            (0.152, 1.396, 0.013),
            (0.206, 1.387, 0.016),
            (0.234, 1.362, 0.018),
            (0.246, 1.315, 0.015),
            (0.252, 1.257, 0.011),
            (0.259, 1.19, 0.012),
            elbow,
            mix(elbow, wrist, 0.255),
            mix(elbow, wrist, 0.653),
            wrist,
        ]
    elif kind == "flag":
        elbow = elbow + v([0.02, 0.0, 0.005])
        k = [0.0, 0.124, 0.253, 0.336, 0.408, 0.487, 0.621, 0.904, 1.0]
        p = [
            root,
            (0.239, 1.478, 0.011),
            mix(root, elbow, 0.731),
            mix(root, elbow, 0.869),
            elbow,
            mix(elbow, wrist, 0.132),
            mix(elbow, wrist, 0.321),
            mix(elbow, wrist, 0.837),
            wrist,
        ]
    else:
        k = [0.0, 0.091, 0.215, 0.361, 0.445, 0.527, 0.618, 0.769, 0.906, 1.0]
        p = [
            root,
            mix(root, elbow, 0.173),
            mix(root, elbow, 0.412),
            mix(root, elbow, 0.693),
            mix(root, elbow, 0.861),
            elbow,
            mix(elbow, wrist, 0.198),
            mix(elbow, wrist, 0.514),
            mix(elbow, wrist, 0.801),
            wrist,
        ]
    return CubicSpline(k, p, bc_type="natural")(t)


def baste(u, tilt, phase):
    # u is a turn around a sleeve with zero at the centre back.
    x = 2.0 * pi * u
    return (
        tilt * np.sin(x + phase)
        + 0.00571 * np.sin(2.0 * x - 0.45 * phase)
        + 0.0018 * np.cos(9 * x + 2.11 * phase)
    )


def strata(u, model, side):
    g = side * 0.473 - 0.79 * model
    return (
        0.073 + baste(u, 0.013, 1.728 + 0.16 * g),
        0.268 + baste(u, -0.031, 0.821 + 0.16 * g),
        0.416 + baste(u, 0.022, 2.273 + 0.13 * g),
        0.581 + baste(u, -0.022, 1.266 + 0.2 * g),
        0.722 + baste(u, -0.028, -0.176 + 0.2 * g),
        0.851 + baste(u, 0.017, 0.336 + 0.21 * g),
        0.913 + baste(u, 0.006, -0.617),
    )


def longseam(t, model, side):
    return 0.078 + 0.027 * np.cos(5.41 * t + side * 0.11) + 0.017 * np.sin(3.0 * t + 0.34 * model)


@lru_cache(None)
def arm(level, kind, variant, side, model):
    dress = Dress()
    h = [51, 93, 278][level]
    w = [32, 72, 192][level]
    phase = 0.741 * variant + 0.862 * model + 1.683 * side
    q = np.linspace(0.0, 1.0, h)
    t = q[:, None]
    a = np.linspace(-pi, pi, w + 1)[None, :]
    u = a / tau
    # Transport the cross-sections around a smoothed humerus and forearm.
    line = arm_path(q, kind, variant)
    U, B, D = path_frame(line)
    twist = 0.037 * np.cos(t * 2.7) + 0.073 * np.sin(t * 7.7 + phase) * f(t, 0.0, 0.267)
    theta = a + twist
    radius = PchipInterpolator(
        [
            0.0,
            0.043,
            0.114,
            0.19,
            0.261,
            0.343,
            0.383,
            0.481,
            0.535,
            0.626,
            0.721,
            0.814,
            0.866,
            0.895,
            0.907,
            0.93,
            0.954,
            0.977,
            1.0,
        ],
        [
            0.125,
            0.119,
            0.110,
            0.106,
            0.096,
            0.095,
            0.089,
            0.087,
            0.089,
            0.087,
            0.081,
            0.078,
            0.073,
            0.073,
            0.061,
            0.055,
            0.048,
            0.045,
            0.04,
        ],
    )(t)
    if kind == "rest":
        radius = radius * (1.0 - 0.108 * bell((t - 0.246) / 0.214))
    # Composite of primary air chambers, ripstop gathered into a stitch,
    # tension lines from the shoulder and compression at the bent elbow.
    wave = 0.0021 * np.sin(5.0 * a + 2.1 * t + phase + 1.58 * np.cos(2.0 * a + 7.4 * t))
    wave += 0.00149 * np.cos(
        11.0 * a - 0.62 * phase + 8.23 * t + 0.83 * np.cos(3.0 * a - 13.11 * t)
    )
    wave += 0.00096 * np.sin(14.0 * a - 9.0 * t + 0.87 * np.cos(18.0 * t - 4.0 * a + phase))
    wave += 0.000617 * np.cos(21.0 * a + 22.0 * t + 0.641 * np.sin(3.0 * a + 11.37 * t))
    seam = 0.0
    sink = 0.0
    flutes = strata(u, model, side)
    for i, t0 in enumerate(flutes):
        puckering = 0.00097 * np.cos(27.0 * a + i * 2.76 + phase) + 0.00146 * np.sin(
            13.0 * a + 5.681 * i
        )
        d = (t - t0 + puckering) / (0.013 if i != 6 else 0.009)
        seam += 0.0094 * welt(d) - 0.007 * bell(d / 2.671) + 0.00347
        sink += 0.381 * bell(d / 0.907) + 0.119 * bell(d / 2.67)
        wave += bell(d / 3.06) * (
            0.00071 * np.sin(41.0 * a + 1.131 * phase + i * 3.1)
            + 0.000491 * np.sin(29.0 * a - 3.0 * t + 1.571 * i)
        )
    seam = (seam - 0.0024 * len(flutes)) * 0.629
    if model == 2:
        seam *= 0.33
        sink *= 0.42
    # A two-piece sleeve with a curved outside edge and a folded underarm gusset.
    lengthwise = longseam(t, model, side)
    d = (u - lengthwise) / 0.012
    seam += 0.0046 * welt(d)
    sink += 0.29 * bell(d / 1.03)
    under = (u - 0.236 - 0.041 * np.cos(t * 6.1)) / 0.097
    seam -= 0.0058 * bell(under)
    # Large directional folds: an upper arm hauled above the shoulder, an elbow
    # compressed on its inside and dense creasing just before the turned cuff.
    kink = 1.0 if kind == "scarf" else 0.84
    crease = np.zeros_like(wave)
    for i, (y, tilt, amp, width, az, span) in enumerate(
        (
            (0.079, 0.127, 0.013, 0.021, 1.35, 0.76),
            (0.127, 0.12, 0.0113, 0.023, 1.0, 0.817),
            (0.224, 0.088, 0.007, 0.024, 0.52, 0.65),
            (0.361, 0.092, 0.0087, 0.021, 0.214, 0.76),
            (0.408, -0.097, 0.0077, 0.017, -0.08, 0.64),
            (0.476, -0.092, 0.0143, 0.031, 0.23, 0.747),
            (0.531, 0.089, 0.0134, 0.019, -0.491, 0.76),
            (0.549, -0.103, 0.011, 0.029, 0.44, 0.74),
            (0.598, 0.086, 0.0131, 0.023, 0.24, 0.8),
            (0.636, -0.066, 0.0084, 0.015, -0.349, 0.571),
            (0.679, 0.081, 0.008, 0.021, 0.27, 0.68),
            (0.764, -0.054, 0.0084, 0.016, 0.061, 0.533),
            (0.811, 0.069, 0.0096, 0.017, -0.327, 0.768),
            (0.834, -0.05, 0.0111, 0.016, 0.33, 0.544),
            (0.864, 0.037, 0.0087, 0.013, -0.106, 0.71),
            (0.895, -0.031, 0.0097, 0.017, 0.128, 0.817),
        )
    ):
        shift = 0.29 * np.sin(i * 1.92 + phase)
        locator = az + shift + 0.33 * np.cos(1.7 * phase + i * 1.31)
        gate = np.exp(-(1.0 - np.cos(a - locator)) / (span * span * 0.44))
        t0 = y + 0.012 * np.sin(phase + 0.971 * i) + tilt * np.sin(a - locator + 0.37 * shift)
        offset = 0.0051 * np.sin(4.0 * a + 11.0 * t + i * 3.7 + phase) + 0.0023 * np.sin(
            9.0 * a - 1.37 * phase + i * 0.71
        )
        d = (t - t0 + offset) / width
        crease += amp * roll(d) * gate * kink
    tension = bell((t - 0.463) / 0.134)
    crease += tension * (
        0.0031 * np.cos(5.0 * a + 24.7 * t + 0.66 * np.cos(9.0 * a + phase))
        + 0.00336 * np.sin(28.0 * t - 7.0 * a + phase)
    )
    crease += (
        0.0031
        * bell((t - 0.868) / 0.081)
        * np.sin(17 * a + 29.0 * t + 0.783 * np.sin(7 * a - 2.67 * phase))
    )
    # The trim covers the subtly rolled hem. The hidden return is short and
    # ends beneath the elastic rather than intruding into the glove.
    cut0 = f(t, 0.0, 0.049) * (1.0 - f(t, 0.889, 0.951))
    r = radius * 0.879 + (wave * 0.681 + seam * 0.877 + crease * 0.677) * cut0
    sy = np.sin(theta)
    cz = np.cos(theta)
    axial = 0.00246 * np.cos(4 * a + 11.6 * t + 0.66 * phase) + 0.00154 * np.sin(
        9 * a - 2.0 * phase + 16.372 * t
    )
    z0 = U[:, None] * ((r * cz) * (0.961 + 0.063 * f(t, 0.541, 0.876)))[..., None]
    xb = B[:, None] * (r * sy)[..., None]
    points = line[:, None] + z0 + xb + D[:, None] * (axial * cut0)[..., None]
    start = hole(a[0], kind == "rest")
    # The first ring exactly follows the armhole including its location on
    # the curved scapula. At the second ring the sleeve begins to stand proud.
    correction = start - points[0]
    points = points + correction[None, :, :] * (1.0 - f(t, 0.0, 0.131))[..., None]
    points[0] = start
    occ = np.clip(1.0 - 0.61 * sink + wave * 11.3 + np.minimum(0.0, crease) * 16.0, 0.427, 1.0)
    occ *= 0.56 + 0.44 * f(t, 0.0, 0.061)
    part = Cloth(points, pair(u, t), occ)
    dress.add("sleeve", part.mesh)
    if level:
        tailor_sleeve(dress, part, level, kind, variant, side, model)
    return dress.finish()


def tailor_sleeve(dress, part, level, kind, variant, side, model):
    lead = level == 2
    u = np.linspace(-0.5, 0.5, 191 if lead else 69)
    t = np.linspace(0.028, 0.907, 264 if lead else 78)
    track = longseam(t, model, side)
    part.seam(dress, track + 0.5, t, 0.00034, 0.0017, "hem")
    if lead:
        part.seam(dress, track + 0.513, t, 0.00047, 0.00041, "stitch", True, step=0.00357)
        part.seam(dress, track + 0.486, t, 0.00039, 0.00041, "stitch", True, step=0.00357)
    for i, st in enumerate(strata(u, model, side)):
        part.seam(dress, u + 0.5, st, 0.00031, 0.00089 if lead else 0.0012, "hem")
        if lead:
            part.seam(dress, u + 0.5, st + 0.005, 0.00059, 0.00051, "stitch", True, step=0.0041)
    part.seam(dress, u + 0.5, 0.0031, 0.00031, 0.0021, "dark")
    if lead:
        part.seam(dress, u + 0.5, 0.0163, 0.00041, 0.00057, "stitch", True)
    # A double piping catches light above the shoulder.
    ts = np.linspace(0.01, 0.913, 256 if lead else 85)
    band = longseam(ts, model, side)
    if model == 0:
        part.seam(dress, 0.5 + band + 0.019, ts, 0.00073, 0.00184, "piping")
        part.seam(dress, 0.5 + band + 0.027, ts, 0.00049, 0.00086, "piping")
    strap(dress, part, lead, model, side)
    if lead and kind == "scarf":
        after_rain(dress, part, 378 + side * 13, 132, (0.178, 0.837), (0.034, 0.931))
        if side < 0:
            rosette(dress, part)
        else:
            ticket(dress, part)


def strap(dress, part, lead, model, side):
    # The turned fabric cuff compresses the knit liner. A wrist tab,
    # button and seam are separate layers belonging to the same shell.
    u = np.linspace(0.0, 1.0, 161 if lead else 61)[None, :]
    j = np.linspace(0.0, 1.0, 25 if lead else 11)[:, None]
    edge = 0.913 + baste(u - 0.5, 0.006, -0.617)
    t = edge + (0.987 - edge) * j
    length = (
        0.0057
        + 0.0051 * bell((j - 0.079) / 0.16)
        + 0.0023 * bell((j - 0.79) / 0.49)
        + 0.00092 * np.sin(21.0 * tau * u + side)
    )
    r = part.sample(u, t, length)
    band = Cloth(r, pair(u - 0.5, j), np.clip(0.781 + 0.224 * np.sin(pi * j) + 0.0 * u, 0.631, 1.0))
    dress.add("band", band.mesh)
    arc = u.ravel()
    for y in (0.026, 0.944):
        band.seam(dress, arc, y, 0.00023, 0.00154, "hem")
        if lead:
            band.seam(dress, arc, 0.111 if y < 0.5 else 0.824, 0.00033, 0.00041, "stitch", True)
    if not lead:
        return
    q = np.linspace(0.0, 1.0, 51)[None, :]
    v0 = np.linspace(-1.0, 1.0, 17)[:, None]
    end = 0.687 - 0.014 * np.abs(v0) ** 2.1
    u = 0.344 + q * (end - 0.344)
    t = 0.491 + v0 * 0.298 + 0.039 * np.cos(q * 4.79 + side)
    face = 0.00369 + 0.002 * bell((q - 0.841) / 0.311) - 0.0018 * (v0**4)
    tab = Cloth(band.sample(u, t, face), pair(q, v0), closed=False)
    dress.add("tab", tab.mesh)
    q = q.ravel()
    for y in (0.087, 0.917):
        tab.seam(dress, q, y, 0.000126, 0.00038, "stitch", True)
    tab.stud(dress, 0.835, 0.5, 0.00641)
    tab.stud(dress, 0.682, 0.5, 0.0052, metal="dull", d=0.0019)


def rosette(dress, part):
    # A stitched disk with an indigo centre and a ring of twelve upright stars.
    # Place every thread and ray on the cloth across its actual folds.
    def place(x, y, d):
        return part.sample(0.491 + x / 0.718, 0.174 + y / 0.716, d)

    u = np.linspace(0.0, tau, 125)[None, :]

    def border(a, b, y0, y1, key, rows=3, puff=0.0001):
        m = np.linspace(0.0, 1.0, rows)[:, None]
        r = a + (b - a) * m
        h = y0 + (y1 - y0) * m + puff * np.sin(pi * m)
        x = r * np.cos(u)
        y = r * np.sin(u)
        dress.add(key, panel_mesh(place(x, y, h), pair(x, y), closed=True))

    border(0.00001, 0.038, 0.0046, 0.0048, "insignia", 21, 0.00069)
    border(0.0375, 0.0398, 0.0048, 0.00497, "dark", 4)
    border(0.0393, 0.0417, 0.0049, 0.00472, "gold", 5, 0.0009)
    border(0.0414, 0.0443, 0.00476, 0.0005, "hem", 6, 0.00123)
    for r, ht, kind, sz in [
        (0.0411, 0.00566, "thread", 0.00044),
        (0.0377, 0.0053, "thread", 0.00026),
        (0.043, 0.00374, "stitch", 0.00047),
    ]:
        p = place((r * np.cos(u)).ravel(), (r * np.sin(u)).ravel(), ht)
        dress.add(kind, binding(p, sz, 5))
    p = np.arange(12)[:, None] * tau / 12.0
    a = pi * 0.5 + np.arange(10)[None, :] * tau / 10.0
    r = np.where(np.arange(10) % 2 == 0, 0.00537, 0.002347)
    cx = 0.027 * np.cos(p)
    cy = 0.027 * np.sin(p)
    x = np.concatenate([cx, cx + r * np.cos(a)], axis=1)
    y = np.concatenate([cy, cy + r * np.sin(a)], axis=1)
    raised = np.r_[0.00763, np.repeat(0.00631, 10)]
    pts = place(x, y, raised)
    ids = np.arange(11)[None, 1:]
    idx = (
        np.stack([ids * 0, ids, np.roll(ids, -1, axis=1)], axis=-1)
        + 11 * np.arange(12)[:, None, None]
    )
    dress.add("gold", Shape(pts, idx, uv=pair(x, y)))


def ticket(dress, part):
    # A zipped sleeve pocket. Its bar tacks sit outside the running zipper.
    t = np.linspace(0.0, 1.0, 69)[:, None]
    u = np.linspace(0.0, 1.0, 35)[None, :]
    a = 0.386 + 0.156 * u + 0.009 * np.sin(t * 4.615) + 0.0045 * t
    b = 0.104 + 0.128 * t + 0.013 * np.sin(2.117 * u - 0.214)
    val = 0.0029 + 0.00173 * np.sin(pi * u) * np.sin(pi * t) + 0.0026 * bell((u - 0.224) / 0.157)
    patch = Cloth(part.sample(a, b, val), pair(u, t), closed=False)
    dress.add("tab", patch.mesh)
    x = np.linspace(0.0, 1.0, 47)
    for r in (0.046, 0.958):
        patch.seam(dress, x, r, 0.000467, 0.000411, "stitch", True)
        patch.seam(dress, r, x, 0.000386, 0.000411, "stitch", True)
    for r in (0.108, 0.875):
        patch.seam(dress, x, r, 0.000372, 0.000463, "dark")
    patch.facing(dress, 0.217 + 0.127 * u, 0.096 + 0.786 * t, 0.00114, "dark")
    for q in (0.223, 0.344):
        patch.seam(dress, q, 0.091 + 0.786 * x, 0.00179, 0.001412, "hem")
    for i in range(24):
        row = 0.121 + 0.735 * i / 24.0
        for j in (0, 1):
            u = np.array([0.242, 0.284, 0.301]) + 0.019 * j
            t = row + (0.013 if j else 0.0)
            patch.seam(dress, u, t, 0.002, 0.00085, "dull")
    patch.stud(dress, 0.283, 0.781, 0.00493, d=0.00269, metal="dull")
    p0 = np.array(
        [
            0.291,
            0.264,
            0.251,
            0.286,
            0.319,
            0.364,
            0.396,
            0.424,
            0.448,
            0.464,
            0.463,
            0.449,
            0.413,
            0.382,
            0.362,
        ]
    )
    t0 = np.array(
        [
            0.794,
            0.796,
            0.767,
            0.696,
            0.627,
            0.537,
            0.466,
            0.448,
            0.443,
            0.461,
            0.483,
            0.543,
            0.661,
            0.741,
            0.783,
        ]
    )
    depth = np.array(
        [
            0.0041,
            0.0056,
            0.0062,
            0.0067,
            0.007,
            0.0072,
            0.0073,
            0.0075,
            0.0074,
            0.007,
            0.0068,
            0.0066,
            0.0061,
            0.0053,
            0.0048,
        ]
    )
    patch.seam(dress, p0, t0, depth, 0.00143, "bronze")


@lru_cache(None)
def hood(level, model):
    """Side gores fall from the neckline and cant forward toward the throat.
    Through the back the lip hangs halfway down a second, deeper folded shell.
    A dark, lined cavity remains under the roll along the hood's open edge.
    """
    dress = Dress()
    # y back, y front, depth rear, depth front, width, lengthwise bias
    prof = [
        (1.472, 1.475, 0.152, 0.092, 0.116, 0.001),
        (1.418, 1.449, 0.163, 0.108, 0.142, 0.006),
        (1.335, 1.441, 0.183, 0.124, 0.16, 0.014),
        (1.291, 1.448, 0.201, 0.137, 0.178, 0.017),
        (1.264, 1.471, 0.221, 0.142, 0.174, 0.011),
        (1.257, 1.49, 0.239, 0.147, 0.165, 0.009),
        (1.269, 1.507, 0.253, 0.152, 0.151, 0.007),
        (1.29, 1.535, 0.262, 0.154, 0.14, 0.003),
        (1.34, 1.554, 0.258, 0.141, 0.143, -0.003),
        (1.364, 1.566, 0.269, 0.145, 0.154, -0.009),
        (1.392, 1.582, 0.27, 0.15, 0.152, -0.007),
        (1.418, 1.591, 0.259, 0.143, 0.144, -0.003),
        (1.426, 1.585, 0.248, 0.137, 0.139, 0.002),
        (1.422, 1.58, 0.242, 0.134, 0.137, 0.006),
        (1.405, 1.568, 0.237, 0.13, 0.133, 0.006),
        (1.366, 1.557, 0.227, 0.124, 0.13, 0.004),
        (1.325, 1.541, 0.216, 0.118, 0.123, 0.002),
        (1.311, 1.531, 0.208, 0.111, 0.117, 0.001),
        (1.392, 1.516, 0.181, 0.105, 0.106, 0.0),
        (1.452, 1.512, 0.167, 0.101, 0.109, 0.0),
        (1.503, 1.502, 0.127, 0.097, 0.097, 0.0),
    ]
    h = [26, 74, 164][level]
    w = [40, 86, 209][level]
    y0, y1, d, g, width, bias = [p[:, None] for p in loft(prof, h).T]
    u = np.linspace(0.0, 1.0, h)[:, None]
    a = np.linspace(-pi, pi, w + 1)[None, :]
    fold = f(u, 0.096, 0.631)
    theta = a + 0.121 * np.sin(5.41 * u - 0.356) * fold
    s = np.sin(theta)
    c = np.cos(theta)
    q = np.clip(c, 0.0, 1.0)
    back = q**1.37
    y = y1 + (y0 - y1) * back
    y -= 0.039 * s * s * f(u, 0.224, 0.571) * (1.0 - f(u, 0.711, 1.0))
    y += (
        0.0089 * np.sin(3.0 * a + 8.13 * u)
        + 0.0074 * np.sin(2.0 * a - 9.4 * u)
        + 0.0151 * np.sin(theta - 0.13) * fold
    )
    y += 0.0081 * bell((u - 0.641) / 0.193) * np.cos(5.0 * theta + 0.87) * back
    base = 0.011 + 0.015 * fold
    z = base + (d - base) * q + g * np.minimum(c, 0.0)
    z += 0.015 * bell((u - 0.486) / 0.133) * np.sin(2.0 * theta + 0.738)
    x = (
        bias
        + width * s * (1.0 + 0.119 * back - 0.096 * (1.0 - q) * bell((u - 0.674) / 0.114))
        + 0.009 * np.sin(2.0 * theta - 7.9 * u) * q
    )
    # The shoulders stretch the sides. Creases fan obliquely from either gore.
    pleat = 0.0037 * np.sin(6.0 * theta - 10.0 * u + 1.57) + 0.0032 * np.cos(
        9.0 * theta + 11.0 * u - 0.41
    )
    pleat += 0.00174 * np.cos(17.0 * theta - 14.9 * u + 1.3 * np.sin(6.0 * theta + 14.76 * u))
    t0 = (
        u
        + 0.081 * s
        + 0.042 * np.sin(3.0 * a - 2.67 * u + 1.45)
        + 0.023 * np.cos(7.0 * theta + 7.61 * u)
    )
    pleat += 0.0131 * roll((t0 - 0.411) / 0.051) + 0.0081 * roll((t0 - 0.514) / 0.037)
    seam = 0.116 * np.sin(4.79 * u + 0.683) - 0.039 * fold
    groove = bell((theta - seam) / 0.034)
    pleat -= 0.00314 * groove
    pleat += 0.0073 * roll((theta - 0.723 + u * 0.396) / 0.11) * f(u, 0.217, 0.43)
    pleat += 0.0061 * roll((theta + 0.931 - 0.661 * u) / 0.094)
    sel = np.clip(0.53 + 0.37 * q, 0.43, 1.0)
    x += s * pleat * sel
    z += c * pleat * sel
    weltline = 1.0 - 0.571 * bell((u - 0.801) / 0.111)
    occlusion = np.clip(weltline + 7.42 * pleat - 0.28 * groove, 0.336, 1.0)
    shell = Cloth(grid(x, y, z), pair(a / tau, u), occlusion)
    dress.add("hood", shell.mesh)
    if model == 0:
        after_rain(dress, shell, 428, 97, (0.246, 0.77), (0.211, 0.714))
    # Rim binding follows the real crest of the turned edge.
    peak = np.argmax(
        y0[:, 0] * (np.linspace(0.0, 1.0, h) > 0.5) * (np.linspace(0.0, 1.0, h) < 0.791)
    ) / (h - 1.0)
    if level:
        us = np.linspace(0.223, 0.783, [0, 88, 189][level])
        for off in (-0.023, 0.008):
            shell.seam(
                dress,
                us,
                np.clip(peak + off, 0.47, 0.77),
                0.00127,
                0.00291 if off < 0 else 0.00173,
                "hem",
            )
        if level == 2:
            shell.seam(
                dress, us, np.clip(peak - 0.042, 0.44, 0.74), 0.0011, 0.00052, "stitch", True
            )
            shell.seam(
                dress, us, np.clip(peak - 0.016, 0.44, 0.74), 0.00218, 0.00047, "thread", True
            )
        rows = np.linspace(0.193, min(0.699, peak - 0.019), 97)
        line = (
            0.5
            + (
                0.116 * np.sin(4.79 * rows + 0.683)
                - 0.039 * f(rows, 0.096, 0.631)
                - 0.121 * np.sin(5.41 * rows - 0.356) * f(rows, 0.096, 0.631)
            )
            / tau
        )
        shell.seam(dress, line, rows, 0.00031, 0.00143, "hem")
        for dir0 in (-1, 1):
            shell.seam(dress, line + dir0 * 0.0064, rows, 0.00051, 0.00047, "stitch", True)
        if level == 2:
            for dir0 in (-1, 1):
                u0 = 0.5 + dir0 * 0.16
                shell.stud(dress, u0, peak - 0.061, 0.00611, metal="dull", d=0.0041)
    return dress.finish()


def wardrobe(lead, seed):
    # A quiet, cold fabric palette. The warm edge of the stage does the gilding.
    model = 0 if lead else [1, 2, 1, 1, 2, 1, 1, 2][seed % 8]
    main = (
        "2d4261"
        if lead
        else ["44372e", "394052", "505866", "242a3b", "4a3931", "2c2d38", "283040", "393739"][
            seed % 8
        ]
    )
    sleeve = "344b6a" if lead else main
    cape = "2b4160" if lead else main
    liner = "101b30" if lead else ["2b2120", "1f2c3b", "30333e", "3a2f28"][seed % 4]
    dye = "1b2c45" if lead else ["65564a", "354667", "263552", "655541"][seed % 4]
    fabrics = {
        "bead": mat("33517b", 0.04, 0.136, 0.0, 0.0, 129),
        "yoke": mat(
            "303039" if seed % 8 == 7 else "2b3345", 0.022, 0.593, 0.0, 0.16, 120, 0.0, 1.0
        ),
        "body": mat(main, 0.023, 0.541, 0.0, 0.14, 120, 0.0, model),
        "sleeve": mat(sleeve, 0.023, 0.538, 0.0, 0.14, 120, 1.0, model),
        "hood": mat(cape, 0.026, 0.55, 0.0, 0.14, 120, 2.0, model),
        "hem": mat(liner, 0.014, 0.61, 0.0, 0.071, 121, 0.0, model),
        "stitch": mat("5b76a1" if lead else "807d83", 0.015, 0.643, 0.0, 0.081, 121, 1.0, model),
        "thread": mat("b7a374", 0.023, 0.592, 0.023, 0.081, 121, 1.0, model),
        "piping": mat("bd8b36", 0.087, 0.526, 0.063, 0.071, 121, 2.0, model),
        "gold": mat("ffce57", 0.067, 0.532, 0.131, 0.071, 121, 3.0, model),
        "insignia": mat("12398f", 0.021, 0.674, 0.083, 0.061, 121, 4.0, model),
        "dark": mat("111724", 0.046, 0.48, 0.0, 0.117, 122, 0.0, model),
        "band": mat("142445" if lead else liner, 0.021, 0.496, 0.0, 0.12, 120, 3.0, model),
        "tab": mat(cape, 0.013, 0.484, 0.0, 0.13, 120, 4.0, model),
        "dull": mat("454650", 0.74, 0.387, 0.0, 0.2),
        "bronze": mat("aa8750", 0.79, 0.366, 0.0, 0.23),
        "warm": mat(dye, 0.011, 0.762, 0.0, 0.16, 123, 0.0, model),
        "felt": mat("122139" if lead else liner, 0.013, 0.82, 0.0, 0.14, 128, 0.0, model),
    }
    return model, fabrics


def zip_up(s, size, lead, seed, pose="scarf", phase=None):
    model, fabrics = wardrobe(lead, seed)
    rest = 1 if pose == "left" else -1 if pose in ("fist", "flag") else 2 if pose == "rest" else 0
    anchor = (0.0, phase, float(lead), 120.0) if phase is not None else None
    for key, mesh in shell(size, model, rest):
        s.add(mesh, I, fabrics[key], extra=anchor)
    if model != 2:
        for key, mesh in hood(size, model):
            s.add(mesh, I, fabrics[key])
    from seam_knits import collar

    for key, mesh in collar(size, model):
        s.add(mesh, I, fabrics[key])
    return model, fabrics


def dress_arm(s, size, pose, variant, d, garment, phase=None):
    model, fabrics = garment
    bend = phase is not None and pose in ("scarf", "open", "fist")
    markers = (d, phase, 121.0, 121.0) if bend else (d, 0.0, 0.0, 0.0)
    for key, mesh in arm(size, pose, variant, d, model):
        s.add(mesh, S(d, 1.0, 1.0), fabrics[key], extra=markers)

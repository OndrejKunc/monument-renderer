"""Field harness, gilded heater, mail gussets and ash pikes. Metres."""

from armet import *
from supporters import cross_sections

hide = leather
edge = mat("cf9f52", 0.91, 0.336, 0.013, 0.21, 95, 2.0)
wool = mat("302440", 0.016, 0.87, 0.0, 0.52, 96, 0)
fustian = mat("33161f", 0.02, 0.84, 0.0, 0.41, 96, 0)
ring = mat("343740", 0.834, 0.383, 0.0, 0.34, 95, 4)
staff = mat("482f20", 0.237, 0.416, 0.0, 0.513)
azure = mat("153975", 0.45, 0.371, 0.0, 0.14, 96, 1)


def harness(s, full):
    # A ridged cuirass, covered at each side with the shoulder lames.
    a = np.linspace(-pi, pi, 248 if full else 84, endpoint=False)[None, :]
    rows = np.linspace(0.78, 1.535, 84 if full else 27)[:, None]
    profile = v(
        [
            (0.78, 0.204, 0.153),
            (0.961, 0.177, 0.125),
            (1.136, 0.207, 0.158),
            (1.304, 0.238, 0.189),
            (1.374, 0.248, 0.18),
            (1.477, 0.199, 0.122),
            (1.535, 0.12, 0.08),
        ]
    )
    rx, rz = (
        q for q in PchipInterpolator(profile[:, 0], profile[:, 1:], axis=0)(rows).transpose(2, 0, 1)
    )
    depth = np.sin(np.clip((rows - 0.92) / 0.613, 0.0, 1.0) * pi)
    crease = (0.5 + 0.5 * np.cos(41.0 * a / (1.0 + np.clip(rows - 1.11, -0.16, 0.41) * 2.1))) ** 4.3
    flutes = crease * 0.0091 * depth * np.clip(np.cos(2.4 * a), 0.0, 1.0)
    x = (rx + flutes) * np.sin(a)
    z = (rz + flutes) * np.cos(a) + 0.026 * np.exp(-((a / 0.114) ** 2)) * depth
    s.add(surface(x, rows, z, closed=True), I, ridge)
    r = np.linspace(0.0, 1.0, 36 if full else 12)[:, None]
    rr = 0.5 + 0.5 * np.cos(a)
    # A gorget of three articulated lames. Mail is applied over a padded liner.
    for i in range(3):
        t = (i + r) / 3.0
        y = 1.392 + 0.136 * t - 0.055 * rr * (1.0 - t) ** 2 + 0.013 * np.cos(a * 2.0) * t
        x = (
            0.218 - 0.112 * t**0.651 - 0.017 * np.sin(t * pi) + 0.003 * np.cos(r * pi * 1.5)
        ) * np.sin(a)
        z = (0.197 - 0.079 * t**0.713 + 0.007 * np.cos(r * pi * 1.6)) * np.cos(a)
        p = np.stack([x, y, z], axis=-1)
        s.add(surface(x, y, z, closed=True), I, mat("777f91", 0.94, 0.37, 0.0, 0.22, 95, 9))
        pipe(s, p[1], 0.004, border)
        pipe(s, p[-1], 0.0021, trim)
        caps(s, p[2, :: 9 if full else 5], 0.0034, border)
    a = np.linspace(-1.61, 1.61, 97 if full else 42)[None, :]
    t = np.linspace(0.0, 1.0, 12)[:, None]
    x = (0.214 - 0.09 * t) * np.sin(a)
    y = 1.396 - 0.091 * np.cos(a) ** 2 + 0.114 * t
    z = 0.011 + (0.201 - 0.076 * t) * np.cos(a)
    s.add(surface(x, y, z), I, ring)
    if full:
        q = np.stack([x, y, z], axis=-1)
        p = [
            T(q[j, k]) @ Y(a[0, k]) @ X(-0.82 + 0.41 * (-1) ** j) @ S(0.00576, 0.00579, 0.00573)
            for j in range(len(t))
            for k in range(j % 2, a.size, 2)
        ]
        s.add(rim(0.244, 13, 6), p, blued)
    s.add(
        cross_sections(
            [
                (0.724, 0.228, 0.186, 0.0, -0.027),
                (0.831, 0.235, 0.181, 0.0, -0.01),
                (0.966, 0.186, 0.158, 0.0, -0.004),
                (1.11, 0.211, 0.157, 0.0, 0.0),
            ],
            24,
            0.059,
        ),
        I,
        ring,
    )
    for i in range(5):
        d = 0.191 + i * 0.012
        y = 0.982 - i * 0.047
        s.add(
            cross_sections(
                [
                    (y - 0.052, d, 0.167 + i * 0.008, 0.0, 0.0),
                    (y, d - 0.009, 0.168 + i * 0.007, 0.0, 0.0),
                    (y + 0.023, d - 0.03, 0.144 + i * 0.007, 0.0, 0.0),
                ],
                42,
            ),
            I,
            blued if i % 2 else ridge,
        )
        s.add(rim(0.014, 56, 6), T(y=y - 0.052) @ S(d, 0.177, 0.167 + i * 0.008), border)
    s.add(
        cross_sections([(0.926, 0.222, 0.191, 0.0, 0.0), (0.982, 0.219, 0.192, 0.0, 0.0)], 52),
        I,
        leather,
    )
    s.box((0.012, 0.954, 0.195), (0.083, 0.068, 0.017), border, 0.059)
    s.box((0.012, 0.954, 0.202), (0.068, 0.056, 0.011), hide, 0.082)
    # Heavy gathered mantle tied at shoulder height.
    w = np.linspace(-1, 1, 86 if full else 46)[None, :]
    t = np.linspace(0, 1, 47)[:, None]
    phi = 29.0 * w + 1.23 * np.sin(4 * w) + 0.291 * t
    depth = 0.033 * np.sin(phi) + 0.021 * np.sin(2.03 * phi + 0.81)
    x = w * (0.322 + 0.113 * t) + 0.042 * t**2
    z = -0.126 - depth - 0.069 * (1.0 - w * w) - 0.239 * t * t + 0.096 * t * t * w
    y = 1.444 - 1.361 * t + 0.035 * t**3 * np.sin(3.41 * w + 1.55)
    s.add(surface(x, y, z), I, wool if full else fustian)
    for k in (-1, 1):
        a, b, d = (0.126 * k, 0.813, -0.031), (0.161 * k, 0.452, 0.092), (0.182 * k, 0.035, 0.0)
        s.link(a, b, 0.104, ring, 16)
        s.link(b, d, 0.078, blued, 16)
        s.add(ball(22, 12), T(b) @ S(0.098, 0.131, 0.114), ridge)
        s.add(ball(16, 10), T(d) @ T(z=0.071) @ S(0.096, 0.061, 0.176), hide)
        pauldron(s, k, full)


def pauldron(s, k, full):
    """Asymmetric fluted pauldrons. Lower lames overlap the arm from above."""
    u = np.linspace(-pi, pi, 237 if full else 89, endpoint=False)[None, :]
    t = np.linspace(0.0, 1.0, 51 if full else 21)[:, None]
    for i in range(5):
        # Each successive plate is thinner and rolls toward the arm.
        a = u + 0.137 * (1 - t) * k
        b = 0.5 + 0.5 * np.cos(u)
        relief = (0.5 + 0.5 * np.cos(26.0 * a)) ** 3.8
        side = 0.5 + 0.5 * k * np.sin(u)
        if i == 0:
            tilt = 1.567 * t
            r = 0.1563 * np.cos(tilt) ** 0.87 + 0.0099 * relief * np.sin(pi * t) ** 0.66
            y = (
                1.37
                + 0.178 * np.sin(tilt) ** 0.761
                - 0.025 * (1.0 - side) * (1.0 - t)
                + 0.018 * np.cos(u * 2.0) * (1.0 - t) ** 2
            )
            x = k * (0.254 - 0.023 * t + 0.018 * (1.0 - b)) + r * np.sin(u)
            z = -0.002 + 0.014 * t + (r + 0.017 * (1.0 - t)) * 1.117 * np.cos(u)
        else:
            r = 0.152 - 0.0098 * i + 0.012 * (1.0 - t) + 0.0054 * relief * np.sin(pi * t)
            x = k * (0.254 + 0.0127 * i - 0.011 * t) + r * np.sin(u)
            z = 0.005 + 1.153 * r * np.cos(u)
            y = 1.369 - 0.046 * i + 0.066 * t + 0.043 * (1.0 - side) ** 2 - 0.014 * np.cos(2.0 * u)
        p = np.stack(np.broadcast_arrays(x, y, z), axis=-1)
        s.add(
            surface(x, y, z, closed=True),
            I,
            mat("8493a4" if i % 2 == 0 else "526173", 0.94, 0.319, 0.0, 0.11, 95, 9),
        )
        pipe(s, p[0], 0.00493 if not i else 0.0035, edge if i in (0, 4) else trim)
        if i == 0 or full:
            pipe(s, p[3 if full else 2], 0.00151, trim)
            caps(s, p[2, 3 :: 11 if full else 7], 0.00373, border)
        if i == 0:
            for j in range(-4, 5):
                ii = np.argmin(abs(u - k * (0.122 + j * tau / 26)))
                pipe(
                    s,
                    p[: len(t) * 4 // 5, ii],
                    0.00163 if full else 0.0012,
                    border if j in (-4, 0, 4) else trim,
                    6,
                )
            if full:
                # The crest of the shoulder is turned up to deflect the point.
                w = np.linspace(-0.27, 1.064, 91)[None, :]
                r = np.linspace(0.0, 1.0, 14)[:, None]
                start = 1.407 + 0.071 * np.sin((w + 0.299) * pi / 1.422)
                dx = 0.027 + 0.037 * (w - 0.2) ** 2 + 0.021 * r
                x2 = k * (0.209 + dx + 0.016 * (1.0 - r) * np.cos(8.0 * w))
                y2 = start + r * 0.083 * np.sin((w + 0.288) * pi / 1.394) ** 0.733
                z2 = 0.098 - 0.165 * w + 0.026 * np.sin(0.22 + pi * r)
                s.add(surface(x2, y2, z2), I, blued)
                pipe(s, np.stack([x2[-1], y2[-1], z2[-1]], axis=-1), 0.003, border)


def pike(s, full):
    grip = T(0.342, 1.163, 0.298)
    h = 3.329 if full else 2.99
    s.cyl((0.342, h * 0.5, 0.298), 0.0187, h, staff, n=21, b=0.0)
    for y, r, t, coat in [
        (1.16, 0.0203, 0.311, leather),
        (1.318, 0.023, 0.02, border),
        (0.998, 0.023, 0.02, border),
        (h - 0.067, 0.022, 0.13, blued),
        (h - 0.13, 0.024, 0.016, border),
    ]:
        s.cyl((0.342, y, 0.298), r, t, coat, n=21)
    s.add(
        lathe([(0.023, -0.01), (0.043, 0.047), (0.031, 0.159), (0.0, 0.394)], 6),
        T(0.342, h, 0.298),
        body,
    )
    s.add(ball(21, 12), grip @ T(-0.011, 0.0, -0.03) @ S(0.068, 0.074, 0.044), leather)
    s.link((0.317, 1.039, 0.0), (0.329, 1.16, 0.283), 0.069, ring, 22)
    for i in range(4):
        m = grip @ T(0.013 - 0.002 * i, (i - 1.5) * 0.026, 0.018) @ Z(-0.07)
        s.add(cube(0.34, 3), m @ S(0.068, 0.027, 0.039), leather)
        for j in range(3):
            jaw = m @ T(0.025 - 0.024 * j, 0.0, 0.009 - 0.006 * abs(j - 1)) @ Y(0.52 * (1 - j))
            s.add(cube(0.299, 3), jaw @ S(0.032, 0.025, 0.034), ridge)
            s.add(cube(0.159, 3), jaw @ T(-0.012, 0.0, 0.014) @ S(0.006, 0.026, 0.008), trim)
            if full:
                s.add(ball(9, 6), jaw @ T(0.004, 0.0, 0.016) @ S(0.0023), border)
        s.add(cube(0.26, 3), m @ T(0.044, 0.0, -0.013) @ Y(1.38) @ S(0.057, 0.025, 0.029), ridge)
    s.add(ball(14, 9), grip @ T(-0.031, 0.035, -0.001) @ Z(-0.32) @ S(0.024, 0.048, 0.021), body)
    s.link((0.263, 1.371, 0.0), (0.317, 1.039, 0.0), 0.087, blued, 18)
    s.add(ball(20, 12), T(0.313, 1.047, 0.015) @ S(0.102, 0.105, 0.111), ridge)
    for i in range(4):
        m = T(0.006 * i + 0.313, 1.047 + 0.017 * i, 0.048 + 0.045 * i) @ X(1.169)
        s.add(drum(24, 0.075), m @ S(0.09 - 0.004 * i, 0.079, 0.085 - 0.003 * i), ridge)
        s.add(
            rim(0.036, 25, 7),
            m @ T(y=0.032) @ S(0.09 - 0.004 * i, 0.08, 0.085 - 0.003 * i),
            border if i == 3 else trim,
        )


def arc_z(x):
    return 0.0974 * (1.0 - (x / 0.355) ** 2)


def bow(mesh, m=I):
    """Bend inlaid shapes on the same form as the blank, including normals."""
    out = mesh.place(m)
    dx = out.data[:, 0]
    out.data[:, 2] += arc_z(dx)
    out.data[:, 3] += out.data[:, 5] * (0.1948 / 0.355**2) * dx
    out.data[:, 3:6] = unit(out.data[:, 3:6])
    return out


@lru_cache(None)
def heater(design=0):
    full = design == 0
    s = Scene()

    # Broad, shouldered heater with a polished stepped rim. Two layers of hide
    # are joined to the curved timber core with a rolled metal binding.
    def blank(w, t, offset=0.0, q=1.0):
        x = 0.351 * w * ((1.0 - np.maximum(0.0, 1.0 - 1.411 * t) ** 1.951) ** 0.708) * q
        x *= 0.989 + 0.018 * np.sin(t * pi - 0.12)
        y = (
            -0.592 + 1.031 * t + 0.057 * (1.0 - w * w) * t**7 + 0.014 * np.cos(2.0 * pi * w) * t**15
        ) * q
        z = arc_z(x) + offset
        return np.stack((x, y, z), axis=-1)

    w = np.linspace(-1.0, 1.0, 109 if full else 49)[None, :]
    t = np.linspace(0.0008, 1.0, 99 if full else 47)[:, None]
    p = blank(w, t)
    q = blank(w, t, -0.028)

    def plate(array, surf):
        s.add(surface(*np.moveaxis(array, 2, 0)), I, surf)

    skin = mat(
        ["122f61", "273042", "39263a", "15263e"][design], 0.51, 0.343, 0.0, 0.22, 96, 1.0, design
    )
    plate(p, skin)
    plate(q, hide)
    for edge0, edge1 in [(p[-1], q[-1]), (p[:, 0], q[:, 0]), (p[:, -1], q[:, -1])]:
        plate(np.stack([edge0, edge1]), border)
        pipe(s, edge0, 0.0073, edge)
        pipe(s, edge1, 0.0046, trim)
    for spread, dx, size, coat in [
        (0.975, 0.0, 0.0036, blued),
        (0.951, 0.001, 0.0068, border),
        (0.9, 0.002, 0.0031, edge),
        (0.889, 0.002, 0.0016, trim),
    ]:
        o = blank(w, t, dx, spread)
        line = np.vstack([o[:-1, 0], o[-1], o[-2::-1, -1]])
        pipe(s, line, size, coat)
    if full:
        e = blank(w, t, 0.005, 0.924)
        cap = np.vstack((e[:-2:4, 0], e[-1, ::4], e[-2:1:-4, -1]))
        caps(s, cap, 0.0051, trim)
    # Repoussé on the curved face. Boss, twelve stars, concentric seals and
    # feathered fluting are all registered to the same metal blank.
    cy = 0.111

    def at(mesh, tx, finish):
        s.add(bow(mesh, tx), I, finish)

    origin = T(0.0, cy, 0.001)
    for rad0, gauge, coat in [
        (0.232, 0.0036, edge),
        (0.222, 0.008, border),
        (0.209, 0.003, trim),
        (0.1265, 0.0031, border),
        (0.115, 0.0068, border),
        (0.106, 0.0031, trim),
    ]:
        at(rim(gauge / rad0, 95 if full else 55, 8), origin @ X(pi / 2) @ S(rad0), coat)
    boss = lathe(
        [
            (0.115, -0.004),
            (0.115, 0.002),
            (0.113, 0.006),
            (0.098, 0.007),
            (0.091, 0.018),
            (0.085, 0.036),
            (0.074, 0.05),
            (0.062, 0.061),
            (0.04, 0.068),
            (0.024, 0.07),
            (0.0, 0.072),
        ],
        168 if full else 56,
        24,
        0.027,
        smoothness=True,
    )
    at(boss, origin @ X(pi / 2), body if full else blued)
    at(rim(0.113, 56, 8), origin @ T(z=0.07) @ X(pi / 2) @ S(0.023), edge)
    at(star(), origin @ T(z=0.072) @ S(0.0215), edge)
    a = np.arange(36 if full else 24) * tau / (36 if full else 24)
    xx = 0.2219 * np.sin(a)
    caps(s, np.c_[xx, cy + 0.2219 * np.cos(a), 0.0076 + arc_z(xx)], 0.0067, trim)
    for k in range(12):
        a = k * tau / 12
        if full:
            pos = T(0.167 * sin(a), cy + 0.167 * cos(a), 0.0023)
            at(star(), pos @ S(0.0367, 0.0367, 0.038), edge)
        else:
            at(
                ball(10, 6),
                origin @ Z(a) @ T(y=0.166) @ S(0.0141, 0.042, 0.006),
                border if design == 3 else trim,
            )
        if full:
            at(ball(14, 7), origin @ Z(a + pi / 12) @ T(y=0.171) @ S(0.002, 0.034, 0.0028), trim)
            at(ball(10, 6), origin @ Z(a) @ T(y=0.096, z=0.012) @ S(0.006), edge)
    for k in (-1, 1):
        # Curving laurel sprays are worked into the two vacant spandrels.
        h = np.linspace(0.0, 1.0, 59)
        x = k * (0.072 + 0.209 * np.sin(1.488 * h))
        y = 0.398 - 0.218 * h**1.713
        z = arc_z(x) + 0.002
        pipe(s, np.c_[x, y, z], 0.0037, edge)
        if full:
            for i in range(4, 58, 4):
                tangent = atan2(x[i + 1] - x[i - 1], y[i + 1] - y[i - 1])
                for j in (-1, 1):
                    stem = T(x[i], y[i], 0.0018) @ Z(j * 0.671 - tangent)
                    at(ball(11, 7), stem @ T(y=0.012) @ S(0.0075, 0.019, 0.0041), edge)
                    at(ball(8, 5), stem @ T(y=0.013, z=0.0037) @ S(0.001, 0.016, 0.0012), trim)
        for j in range(4 if full else 2):
            h = np.linspace(0, 1, 51)
            a = 0.294 + 0.282 * j
            root_x = 0.238 * sin(a)
            root_y = cy - 0.237 * cos(a)
            x = k * (root_x * (1.0 - h) + (0.021 + 0.013 * j) * h + 0.052 * np.sin(pi * h))
            y = root_y * (1.0 - h) + (-0.432 + 0.042 * j) * h
            z = arc_z(x) + 0.001
            pipe(s, np.c_[x, y, z], 0.0024 if j else 0.0041, border if j in (0, 3) else blued)
        s.box((k * 0.094, 0.051, 0.035), (0.028, 0.216, 0.026), hide, 0.051)
        s.add(drum(21, 0.03), T(k * 0.094, 0.051, 0.005) @ S(0.017, 0.205, 0.017), hide)
    if full:
        at(star(), T(0.0, 0.388, 0.001) @ S(0.032), edge)
        at(star(), T(0.0, -0.436, 0.001) @ S(0.022), edge)
    # Store fixed parts by finish to keep the instance buffer and draw list small.
    groups = {}
    for mesh, m, skin, _, _ in s.items:
        groups.setdefault(tuple(skin), []).extend(mesh.place(t) for t in v(m).reshape(-1, 4, 4))
    return [(join(*pieces), skin) for skin, pieces in groups.items()]


@lru_cache(None)
def soldier(full=False):
    """Shared poses. The head and shield have their own transforms at run time."""
    s = Scene()
    harness(s, full)
    pike(s, full)
    s.link((-0.249, 1.39, 0.0), (-0.303, 1.02, 0.024), 0.089, ring, 17)
    s.link((-0.303, 1.02, 0.024), (-0.238, 1.083, 0.299), 0.082, blued, 18)
    s.add(ball(22, 12), T(-0.228, 1.089, 0.321) @ S(0.062, 0.081, 0.082), hide)
    h = Scene()
    helmet(h, full)
    return s.items, h.items


def armoured(s, design, seed, delay):
    full = design == 0
    base = s.parent
    bodyParts, head = soldier(full)
    for mesh, m, skin, _, tag in bodyParts:
        s.add(mesh, m, skin, extra=tag)

    def look(c):
        k = 0.67 if full else 1.0
        nod = 0.024 * cos(c.t * 2.0 + seed * 2.7) * k - 0.064 * smooth(16.76, 17.92, c.t)
        yaw = 0.046 * sin(c.t * 1.43 + seed * 3.1)
        if full:
            yaw += 0.121 * (1.0 - smooth(16.74, 17.9, c.t))
        else:
            yaw += 0.194 * sin(seed * 4.4)
        return T(0.0, 1.682 + 0.004 * cos(c.t * 4.4 + seed), 0.012) @ Y(yaw) @ X(nod)

    s.under(s.group(look))
    for mesh, m, skin, _, tag in head:
        s.add(mesh, m, skin, extra=tag)
    s.under(base)

    def lift(c):
        q = c.t - (17.985 + delay)
        t = smooth(0.03, 0.61, q)
        hit = max(0.0, q - 0.572)
        elastic = 0.016 * exp(-10.51 * hit) * sin(hit * 27.42)
        y = 0.818 + 0.197 * t + elastic + 0.017 * sin(seed * 4.117)
        yaw = -0.254 + 0.187 * t + 0.089 * sin(seed * 5.87)
        roll = -0.163 + 0.158 * t + 0.022 * cos(3.13 * seed) + elastic * 0.82
        return (
            T(-0.164 + 0.064 * t, y, 0.345 + 0.047 * t + 0.013 * cos(4.21 * seed))
            @ Y(yaw)
            @ Z(roll)
            @ X(0.14 - 0.173 * t)
        )

    s.under(s.group(lift))
    for mesh, skin in heater(design):
        s.add(mesh, I, skin)
    s.under(base)

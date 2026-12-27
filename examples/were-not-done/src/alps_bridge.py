"""A cast, variable-depth arch, its permanent way and tensioned overhead line."""

from form import *
from alps_train import rail_center, span, wire_y, anchor0, contact

pier = mat("a49f91", 0.051, 0.742, 0.0, 0.0, 155, 0.0)
cap = mat("c2b9ae", 0.037, 0.713, 0.0, 0.0, 155, 1.0)
girder = mat("afa998", 0.039, 0.741, 0.0, 0.0, 155, 2.0)
base = mat("777468", 0.042, 0.781, 0.0, 0.0, 155, 3.0)
sleeper = mat("a29b91", 0.11, 0.734, 0.0, 0.0, 155, 4.0)
ballast = mat("847e76", 0.031, 0.798, 0.0, 0.0, 155, 5.0)
rail = mat("b7bdc1", 0.891, 0.237, 0.0, 0.254)
web = mat("694539", 0.711, 0.478, 0.0, 0.477)
fastening = mat("4b4d51", 0.734, 0.383, 0.0, 0.294)
hard = mat("373d41", 0.726, 0.34, 0.0, 0.131)
handrail = mat("85888b", 0.613, 0.417, 0.0, 0.203)
cable = mat("493d38", 0.714, 0.381, 0.0, 0.267)
suspension = mat("343941", 0.817, 0.341, 0.0, 0.19)
post = mat("737579", 0.649, 0.437, 0.0, 0.229)
inlay = mat("344354", 0.527, 0.327, 0.0, 0.233)
copper = mat("a2774e", 0.783, 0.343, 0.0, 0.339)
polymer = mat("465e62", 0.17, 0.316, 0.0, 0.179)
foot = mat("494846", 0.113, 0.671, 0.0, 0.508)
white = mat("e5dfc7", 0.319, 0.423, 0.0, 0.223)
burnt = mat("ba5524", 0.243, 0.419, 0.0, 0.277)


def mounts(z, x=0.0, y=0.0):
    return series(np.c_[z * 0 + x, z * 0 + y, z])


def steelwork(s, m, a, b, d, material, n=7):
    s.add(drum(n, 0), m @ bar(v(a), v(b), d), material)


def rails(s):
    # The rail head, web, foot and fastening clip have separate profiles.
    z = np.arange(-566.0, 558.0, 0.636)
    t = mounts(z)
    section = [
        (-1.39, -0.384),
        (-1.383, -0.246),
        (-1.203, -0.201),
        (-0.551, -0.201),
        (-0.361, -0.253),
        (0.361, -0.253),
        (0.551, -0.201),
        (1.203, -0.201),
        (1.383, -0.246),
        (1.39, -0.384),
        (1.317, -0.422),
        (-1.317, -0.422),
    ]
    s.add(solid(section, 0.28), t, sleeper)
    bed = [
        (-2.162, -0.581),
        (-1.648, -0.342),
        (-1.419, -0.293),
        (1.419, -0.293),
        (1.648, -0.342),
        (2.162, -0.581),
    ]
    s.add(solid(bed, 1127.0), I, ballast)
    head = [
        (-0.036, -0.039),
        (-0.034, -0.009),
        (-0.027, -0.001),
        (0.0, 0.0),
        (0.027, -0.001),
        (0.034, -0.009),
        (0.036, -0.039),
        (0.021, -0.051),
        (-0.021, -0.051),
    ]
    neck = [
        (-0.077, -0.171),
        (-0.075, -0.151),
        (-0.009, -0.133),
        (-0.009, -0.052),
        (-0.031, -0.042),
        (0.031, -0.042),
        (0.009, -0.052),
        (0.009, -0.133),
        (0.075, -0.151),
        (0.077, -0.171),
    ]
    chairs = solid(neck, 1121.0)
    tread = solid(head, 1121.0)
    for k in (-1, 1):
        m = T(x=k * rail_center)
        s.add(chairs, m, web)
        s.add(tread, m, rail)
        s.add(cube(0), t @ m @ T(y=-0.181) @ S(0.311, 0.038, 0.203), hard)
        for side in (-1, 1):
            c = t @ m @ T(x=side * 0.128, y=-0.144)
            s.add(cube(0), c @ Z(-side * 0.213) @ S(0.122, 0.042, 0.107), fastening)
            # Larger bolt heads remain geometric through the high-speed pass.
            detail = c[(z > -238.0) & (z < 183.0)]
            s.add(drum(6, 0), detail @ T(y=0.037) @ S(0.034, 0.048, 0.034), copper)
        s.add(
            cube(0),
            mounts(np.arange(-515.0, 535.0, 63.47), k * rail_center, -0.091)
            @ S(0.061, 0.083, 0.664),
            hard,
        )
        # A guard rail is carried inside the running rail over the arch.
        s.add(solid(neck, 333.1), T(0.431 * k, -0.078, 0.0), web)
        s.add(solid(head, 333.1), T(0.431 * k, -0.078, 0.0), fastening)
        for end in (-1, 1):
            s.link(
                (0.431 * k, -0.102, end * 166.5), (0.094 * k, -0.19, end * 170.611), 0.04, web, 7
            )
    for z in np.arange(-481.0, 469.0, 86.5):
        s.box((0.0, -0.183, z), (0.374, 0.076, 0.723), hard, 0.071)
        s.box((0.0, -0.148, z), (0.314, 0.039, 0.614), burnt, 0.046)


def insulators(s, m, a, b):
    # Equal-sized porcelain sheds normal to the cable axis.
    u = v(a)
    v1 = v(b)
    d = unit(v1 - u) * 0.0141
    for i in np.linspace(0.0, 1.0, 7):
        pos = mix(u, v1, i)
        steelwork(s, m, pos - d, pos + d, 0.093, polymer, 12)


def catenary(s):
    j = np.arange(-11, 12, dtype=float)
    z = anchor0 + j * span
    m = mounts(z, -3.118)
    # Twin-flange masts bolted into cantilevered sockets.
    s.add(cube(0.046, 1), m @ T(y=-0.341) @ S(0.764, 0.581, 0.811), base)
    s.add(cube(0.033, 1), m @ T(y=-0.047) @ S(0.571, 0.103, 0.63), hard)
    for k in (-1, 1):
        s.add(cube(0), m @ T(y=3.843, z=k * 0.139) @ S(0.297, 7.823, 0.037), post)
        for side in (-1, 1):
            s.add(
                drum(6, 0), m @ T(0.197 * k, 0.01, 0.231 * side) @ S(0.039, 0.083, 0.039), fastening
            )
    s.add(cube(0), m @ T(y=3.843) @ S(0.039, 7.811, 0.284), post)
    for y in (1.24, 2.795, 5.162, 6.976, 7.402):
        s.add(cube(0.054, 1), m @ T(y=y) @ S(0.361, 0.136, 0.383), fastening)
    s.add(cube(0.066, 1), m @ T(x=0.168, y=2.273) @ S(0.061, 0.413, 0.264), white)
    for y in (2.171, 2.298, 2.362):
        s.add(cube(0), m @ T(x=0.205, y=y) @ S(0.021, 0.037, 0.157), hard)
    s.add(cube(0.137, 1), m @ T(y=7.767) @ S(0.302, 0.074, 0.319), post)
    # Each registration arm reaches the conductor's actual stagger.
    steelwork(s, m, (0.149, 7.38, 0.0), (3.68, 6.85, 0.0), 0.048, post)
    steelwork(s, m, (0.163, 5.17, 0.0), (3.191, 6.922, 0.0), 0.054, handrail)
    steelwork(s, m, (1.092, 5.699, 0.0), (3.703, 5.734, 0.0), 0.032, post)
    steelwork(s, m, (2.568, 6.534, 0.0), (2.537, 5.681, 0.0), 0.022, suspension)
    insulators(s, m, (0.459, 7.333, 0.0), (0.944, 7.261, 0.0))
    insulators(s, m, (0.47, 5.348, 0.0), (0.863, 5.575, 0.0))
    steelwork(s, m, (-0.104, 7.413, 0.0), (-0.936, 7.711, 0.0), 0.034, post)
    steelwork(s, m, (-0.898, 7.717, 0.0), (-0.898, 7.117, 0.0), 0.026, suspension)
    insulators(s, m, (-0.898, 7.574, 0.0), (-0.898, 7.227, 0.0))
    for k in (-1, 1):
        near = m[(np.cos(j * pi) * k) > 0.7]
        end = 3.118 + 0.219 * k
        steelwork(s, near, (1.966, 5.719, 0.0), (end, 5.543, 0.0), 0.024, suspension)
        steelwork(s, near, (end, 6.937, 0.0), (end, 6.65, 0.0), 0.027, fastening)
        s.add(cube(0.121, 1), near @ T(end, 6.623, 0.0) @ S(0.128, 0.093, 0.231), copper)
        s.add(cube(0.114, 1), near @ T(end, 5.555, 0.0) @ S(0.082, 0.059, 0.19), copper)
        steelwork(s, near, (end, 6.599, -0.03), (end - 0.086 * k, 6.352, -0.03), 0.0131, cable)
    # Gentle quadratic sag in each span, not a straight decorative stripe.
    # Droppers connect every six metres and carry small crimped shoes.
    u = np.linspace(0.0, 1.0, 25)[None, :]
    along = z[:-1, None] + span * u
    stagger, height = contact(along)
    upper_y = 6.613 - 0.656 * 4.0 * u * (1.0 - u) + 0.0 * height
    power_y = 7.119 - 0.801 * 4.0 * u * (1.0 - u) + 0.0 * height
    upper = np.stack([stagger, upper_y, along], axis=-1)
    lower = np.stack([stagger, height, along], axis=-1)
    feeder = np.stack([stagger * 0 - 4.016, power_y, along], axis=-1)
    for path, r, surf in [
        (lower, 0.0157, cable),
        (upper, 0.0183, suspension),
        (feeder, 0.021, fastening),
    ]:
        s.link(path[:, :-1].reshape(-1, 3), path[:, 1:].reshape(-1, 3), r, surf, n=7)
    a = upper[:, 3:-1:3].reshape(-1, 3)
    b = lower[:, 3:-1:3].reshape(-1, 3)
    s.link(a, b, 0.009, cable, n=6)
    for p in (a, b):
        s.add(cube(0), series(p) @ S(0.037, 0.048, 0.097), copper)


def deck(s):
    # A prestressed box girder with variable ledge thickness. The side
    # walkways have their own drainage channel and inspection cable trunk.
    half = [
        (0.0, -0.483),
        (1.796, -0.483),
        (1.918, -0.371),
        (2.393, -0.343),
        (2.447, -0.293),
        (2.681, -0.293),
        (2.687, -0.356),
        (3.464, -0.356),
        (3.543, -0.28),
        (3.553, -0.093),
        (3.839, -0.093),
        (3.886, -0.171),
        (3.85, -0.959),
        (3.704, -1.017),
        (3.601, -0.961),
        (3.352, -0.971),
        (2.63, -1.201),
        (2.49, -1.478),
        (2.263, -2.843),
        (2.091, -3.024),
        (0.0, -3.024),
    ]
    loop = half + [(-x, y) for x, y in half[-2:0:-1]]
    s.add(solid(loop, 1110.0), I, girder)
    z = np.arange(-514.0, 494.0, 2.175)
    for k in (-1, 1):
        m = mounts(z, k * 3.673)
        s.add(cube(0.028, 1), m @ T(y=-0.053) @ S(0.201, 0.1, 0.264), hard)
        s.add(cube(0), m @ T(x=0.045 * k, y=0.326) @ Z(-k * 0.128) @ S(0.052, 0.789, 0.061), post)
        # Match the slant of the posts at each rail height.
        for y, r in [(0.138, 0.0173), (0.375, 0.019), (0.718, 0.0287)]:
            x = k * (3.681 + 0.128 * y)
            s.link((x, y, -514.021), (x, y, 493.846), r, handrail, n=9)
        s.box((k * 3.865, -0.701, 0.0), (0.043, 0.061, 1094.0), hard, 0.0)
        s.box((k * 3.873, -0.613, 0.0), (0.038, 0.054, 1094.0), cap, 0.0)
        s.box((k * 2.557, -0.242, 0.0), (0.314, 0.111, 1027.0), post, 0.0)
        s.box((k * 2.571, -0.172, 0.0), (0.373, 0.042, 1027.0), handrail, 0.0)
        s.add(cube(0), m @ T(-k * 1.082, -0.222, 0.0) @ S(0.414, 0.173, 0.077), hard)
        s.add(cube(0), m @ T(0.212 * k, -0.421, 0.0) @ S(0.023, 0.289, 0.067), base)
        # Drainage pipes under the ledge. Brackets remain attached throughout.
        tool = mounts(np.arange(-179.0, 181.0, 4.35), k * 3.317, -1.08)
        s.link((k * 3.316, -1.103, -184.0), (k * 3.316, -1.103, 184.0), 0.083, fastening, n=12)
        s.add(drum(11, 0), tool @ X(pi / 2) @ S(0.112, 0.094, 0.112), handrail)
        s.add(cube(0), tool @ T(y=0.046) @ S(0.049, 0.264, 0.04), hard)
        # Parapet reflectors, alternating thermal expansion joints and marker posts.
        s.add(cube(0), m[::7] @ T(y=0.486, x=0.091 * k) @ S(0.089, 0.206, 0.11), white)
        s.add(cube(0), m[::7] @ T(y=0.541, x=0.091 * k) @ S(0.091, 0.078, 0.114), burnt)
        for z0 in (-150.0, -0.08, 150.0):
            s.add(cube(0), T(3.82 * k, -0.538, z0) @ S(0.152, 0.827, 0.112), base)
            s.add(cube(0), T(2.83 * k, -1.034, z0) @ S(1.717, 0.198, 0.132), base)


def sweep(sections):
    # Duplicating the transverse vertices holds the planar chamfers crisp
    # while normals interpolate along the length of the arch.
    panels = []
    for j in range(sections.shape[1]):
        p = sections[:, [j, (j + 1) % sections.shape[1]]]
        panels.append(surface(*p.transpose(2, 0, 1)))
    return join(*panels)


def corners():
    return [
        (-0.84, -1.0),
        (0.84, -1.0),
        (1.0, -0.84),
        (1.0, 0.84),
        (0.84, 1.0),
        (-0.84, 1.0),
        (-1.0, 0.84),
        (-1.0, -0.84),
    ]


def column(rows):
    # Rows are (x,y,z,half-width,half-depth) at the base, waist and cap.
    return sweep(
        v([[[x + dx * a, y, z + dz * b] for a, b in corners()] for x, y, z, dx, dz in rows])
    )


radius = 134.2


def arch_line(z):
    u = z / radius
    y = -2.977 - 94.76 * (0.747 * u * u + 0.253 * u**4)
    dy = -94.76 * (1.494 * u + 1.012 * u**3) / radius
    x = 1.493 + 2.139 * u * u
    width = 1.837 + 0.566 * u * u
    depth = 3.271 + 2.698 * u * u
    return x, y, dy, width, depth


def rib(k):
    z = np.linspace(-radius, radius, 242)
    x, y, slope, w, h = arch_line(z)
    local = h / np.sqrt(1.0 + slope * slope)
    section = []
    for u, f in corners():
        dy = (1.0 - f) * 0.5 * local
        section.append(np.stack([k * x + u * w * 0.5, y - dy, z + slope * dy], axis=1))
    return sweep(np.stack(section, axis=1))


def supports(s):
    # Splayed parallel ribs with a narrow crown, forked columns, mechanical
    # bearings and broad locking blocks in the rock at all four springs.
    for k in (-1, 1):
        s.add(rib(k), I, pier)
    for z in np.arange(-119.0, 121.0, 17.0):
        x, y, slope, w, h = arch_line(z)
        r = atan(slope)
        local = T(0.0, y, z) @ X(-r) @ T(y=-h * 0.514)
        s.add(cube(0.097, 2), local @ S(x * 2.0, h * 0.584, 1.467), cap)
        if abs(z) < 21.0:
            if abs(z) > 1.0:
                s.add(
                    cube(0.127, 1), T(0.0, (y - 3.117) * 0.5, z) @ S(4.491, -y - 2.648, 2.657), pier
                )
            continue
        foot_x = x
        top_x = 1.43
        # The vertical support thins through the shaft, then flares to
        # carry an independent deck bearing on each side.
        top = -3.617
        high = top - y
        for k in (-1, 1):
            x0 = k * foot_x
            x1 = k * top_x
            f = min(high * 0.211, 2.391)
            rows = [
                (x0, y - 1.947, z, 0.836, 1.091),
                (x0, y + 0.031, z, 0.833, 1.081),
                (mix(x0, x1, f / high), y + f, z, 0.681, 0.748),
                (mix(x0, x1, 1.0 - f / high), top - f, z, 0.624, 0.671),
                (x1, top - 0.313, z, 0.811, 0.934),
                (x1, top, z, 0.841, 1.043),
            ]
            s.add(column(rows), I, pier)
            s.add(cube(0.05, 1), T(x1, top + 0.138, z) @ S(1.816, 0.331, 2.229), cap)
            s.add(cube(0.049, 1), T(x1, -3.207, z) @ S(1.597, 0.397, 1.667), foot)
            if high > 35.0 and k == 1:
                # A cross-tie between the legs above the windward haunch.
                s.add(cube(0.073, 1), T(0.0, mix(y, top, 0.61), z) @ S(3.913, 1.647, 1.198), pier)
    for end in (-1, 1):
        z = radius * end
        s.add(
            column(
                [
                    (0.0, -139.0, z + end * 4.38, 7.89, 8.084),
                    (0.0, -107.0, z + end * 2.41, 7.83, 6.12),
                    (0.0, -101.0, z, 6.74, 5.6),
                    (0.0, -95.48, z, 6.47, 5.18),
                ]
            ),
            I,
            base,
        )
        s.add(column([(0.0, -96.0, z, 6.61, 5.31), (0.0, -93.91, z, 6.52, 5.14)]), I, cap)
        # Approach pylons are tapered, with recessed central webs.
        for i in range(3):
            loc = end * (139.0 + 22.83 * i)
            low = (-121.0, -77.0, -39.0)[i]
            for k in (-1, 1):
                x = k * (1.403 if i else 1.526)
                s.add(
                    column(
                        [
                            (x * 1.47, low, loc, 1.574, 2.17),
                            (x * 1.1, -16.0, loc, 1.111, 1.405),
                            (x, -6.167, loc, 0.981, 1.274),
                            (x, -3.616, loc, 1.261, 2.103),
                        ]
                    ),
                    I,
                    pier,
                )
            s.add(
                column(
                    [
                        (0.0, -7.61, loc, 2.26, 1.312),
                        (0.0, -4.47, loc, 2.827, 2.213),
                        (0.0, -3.609, loc, 2.836, 2.232),
                    ]
                ),
                I,
                cap,
            )
            s.add(cube(0.023, 1), T(0.0, -3.278, loc) @ S(4.397, 0.616, 3.717), foot)
        # A tapered plinth keys the second pair of columns into the bank.
        # Its downhill edge extends through the bedding to the abutment.
        ledge = -36.3 if end < 0.0 else -18.9
        z = end * 161.83
        s.add(
            column(
                [
                    (0.0, ledge - 49.0, z - end * 2.7, 5.51, 5.83),
                    (0.0, ledge - 3.1, z - end * 0.41, 4.79, 4.613),
                    (0.0, ledge, z, 4.53, 4.27),
                ]
            ),
            I,
            base,
        )
        s.add(
            column(
                [
                    (0.0, ledge - 0.69, z, 4.54, 4.33),
                    (0.0, ledge + 0.034, z, 4.79, 4.394),
                    (0.0, ledge + 0.437, z, 4.613, 4.161),
                ]
            ),
            I,
            cap,
        )
        # Low retaining walls on the approaches, tied into both banks.
        for k in (-1, 1):
            s.add(cube(0.022, 1), T(k * 3.071, -1.944, end * 356.5) @ S(1.13, 3.296, 331.0), base)
            s.add(cube(0.016, 1), T(k * 3.176, -0.431, end * 356.5) @ S(1.081, 0.265, 331.0), cap)


def bridge(s):
    supports(s)
    deck(s)
    rails(s)
    catenary(s)

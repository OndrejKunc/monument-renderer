"""Soft goods around the hood. Seams are sampled on the knit itself."""

from seam_cut import *


@lru_cache(None)
def collar(level, model):
    dress = Dress()
    # The cavity of the hood is lined, providing a narrow band of insulation
    # between the pleated nylon of the shell and the wrapped wool scarf.
    hooded = model != 2
    if hooded:
        lining = [
            (1.307, 0.092, 0.146, 0.0, 0.013),
            (1.366, 0.132, 0.179, -0.004, 0.016),
            (1.409, 0.143, 0.19, -0.003, 0.018),
            (1.455, 0.149, 0.181, -0.003, 0.023),
            (1.514, 0.128, 0.145, 0.0, 0.014),
            (1.537, 0.113, 0.139, 0.002, 0.013),
            (1.552, 0.092, 0.119, 0.003, 0.008),
            (1.566, 0.08, 0.107, 0.002, 0.009),
        ]
        h = [19, 36, 68][level]
        w = [40, 71, 143][level]
        y, r, d, x, z = [p[:, None] for p in loft(lining, h).T]
        a = np.linspace(-pi, pi, w + 1)[None, :]
        u = np.linspace(0.0, 1.0, h)[:, None]
        q = (
            0.006 * np.sin(6.0 * a + 2.67 * u)
            + 0.0031 * np.cos(11.0 * a + 2.174 * u)
            - 0.007 * bell((a + 0.02) / 0.121)
        )
        y = y + 0.0091 * np.sin(3.0 * a - 0.89) + 0.0117 * np.sin(a + 7.13 * u)
        shell = Cloth(grid(x + (r + q) * np.sin(a), y, z + (d + q) * np.cos(a)), pair(a / tau, u))
        dress.add("felt", shell.mesh)
    # A selvedge covered by the next turn. Let the upper loop overhang the
    # lower one, with a bias in the opposite direction over the collarbone.
    profile = [
        (1.374, 0.107, 0.13, 0.0, 0.004),
        (1.423, 0.141, 0.157, -0.012, 0.013),
        (1.467, 0.146, 0.176, -0.008, 0.016),
        (1.502, 0.149, 0.174, -0.001, 0.012),
        (1.531, 0.141, 0.159, 0.001, 0.012),
        (1.54, 0.133, 0.154, 0.002, 0.012),
        (1.546, 0.141, 0.158, 0.001, 0.013),
        (1.566, 0.141, 0.159, 0.002, 0.011),
        (1.594, 0.134, 0.15, 0.003, 0.009),
        (1.61, 0.12, 0.137, 0.004, 0.009),
        (1.619, 0.105, 0.119, 0.0, 0.008),
        (1.615, 0.092, 0.106, 0.0, 0.007),
        (1.591, 0.081, 0.099, 0.0, 0.004),
    ]
    h = [26, 51, 93][level]
    w = [40, 97, 181][level]
    y, r, d, x, z = [p[:, None] for p in loft(profile, h).T]
    a = np.linspace(-pi, pi, w + 1)[None, :]
    u = np.linspace(0.0, 1.0, h)[:, None]
    vx = 0.27 * np.sin(3.47 * u + 0.03) - 0.131 * np.sin(2.42 * u + 1.86)
    c = np.cos(a)
    s = np.sin(a)
    bias = np.sin(1.316 + 3.0 * u + a)
    if hooded:
        y = (
            y
            - 0.012 * bell((u - 0.818) / 0.27)
            + 0.013 * bell((u - 0.84) / 0.13) * np.maximum(0.0, np.cos(a + 1.173))
        )
        r = r + 0.018 * bell((u - 0.319) / 0.201)
        d = d + 0.023 * bell((u - 0.336) / 0.211)
    else:
        r = r + 0.026 * bell((u - 0.35) / 0.201) + 0.011 * f(u, 0.641, 0.879)
        d = d + 0.018 * bell((u - 0.314) / 0.214) + 0.013 * f(u, 0.711, 0.871)
        y = y + 0.0137 * bias + 0.0097 * np.sin(a + 3.99 * u)
    q = (
        0.00471 * np.sin(5.0 * a + 0.67 * u)
        + 0.0023 * np.sin(9.0 * a - 1.11 * u)
        + 0.0041 * np.cos(3.0 * a - 6.121 * u)
    )
    q += 0.0013 * np.sin(11 * a + 13.81 * u) + 0.0047 * roll(
        (u - 0.431 + 0.07 * np.cos(2.0 * a)) / 0.057
    )
    q += 0.00326 * np.cos(18.0 * a + 8.41 * u + 0.56 * np.sin(a)) * bell((u - 0.673) / 0.171)
    y = (
        y
        + 0.0121 * np.sin(2.0 * a + 0.75)
        + 0.0092 * np.sin(3.0 * a - 1.64 * u)
        + 0.008 * np.sin(11.13 * u - a)
    )
    y -= 0.053 * (1.0 - f(c, -0.96, -0.142)) * f(u, 0.216, 0.86)
    y += 0.0183 * bias * bell((u - 0.498) / 0.22)
    occlusion = np.clip(
        1.0 - 0.253 * bell((u - 0.506) / 0.037) - 0.196 * f(u, 0.881, 1.0) + 0.0 * a, 0.34, 1.0
    )
    loop = Cloth(
        grid(x + (r + q) * s, y, z + (d + q) * c),
        pair((a + vx + 0.027 * np.sin(5.0 * a + 1.81 * u)) / tau, u),
        occlusion,
    )
    dress.add("warm", loop.mesh)
    if level:
        us = np.linspace(0.224, 0.787, w)
        loop.seam(dress, us, 0.511, 0.00051, 0.0016, "felt")
        if not hooded:
            for i in (0.599, 0.624, 0.679, 0.744):
                loop.seam(
                    dress,
                    us,
                    i + 0.007 * np.sin(7.11 * us + 0.166),
                    0.00011,
                    0.00131 if i < 0.64 else 0.0008,
                    "felt",
                )
    return dress.finish()

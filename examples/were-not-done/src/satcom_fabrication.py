"""Radiation and thermal finishes. Fabricated foil blankets, radiators
and inset, gasketed service doors are built at the scale of their fixings.
"""

from satcom_frame import *
from scipy.ndimage import gaussian_filter


def creases(shape, rng, sigma):
    n = gaussian_filter(rng.normal(size=shape), sigma, mode="reflect")
    return n / max(1e-8, n.std())


@lru_cache(120)
def membrane(w, h, seed):
    # Airless crinkled MLI. Three pinned edge scales, seams and bunched
    # foil between tie-downs. Tangent texture coordinates remain metric.
    rng = np.random.default_rng(seed)
    nx = min(171, max(17, ceil(w / 0.0113)))
    ny = min(171, max(17, ceil(h / 0.0113)))
    x, y = np.meshgrid(np.linspace(-w / 2, w / 2, nx), np.linspace(-h / 2, h / 2, ny))
    d = np.minimum(w * 0.5 - np.abs(x), h * 0.5 - np.abs(y))
    f = np.clip(d / 0.037, 0.0, 1.0)
    f = f * f * (3.0 - 2.0 * f)
    g = np.minimum(np.maximum(d, 0.0) / 0.119, 1.0)
    n1 = creases(x.shape, rng, (6.4, 9.1))
    n2 = creases(x.shape, rng, (3.1, 2.4))
    n3 = creases(x.shape, rng, 1.1)
    radial = np.sqrt((x + w * 0.37) ** 2 + (y - h * 0.47) ** 2)
    a = np.arctan2(y - h * 0.47, x + w * 0.37)
    pinch = np.abs(np.sin(56.0 * a + 7.0 * radial + 3.1 * n1))
    fold = np.abs(n1 + 0.147 * n2)
    ripple = 0.0043 * np.sin((x + y + n1 * 0.014) * 173.0) * (1.0 - g)
    bulge = 0.019 + 0.011 * np.cos(x * pi / w) * np.cos(y * pi / h)
    height = 0.003 + f * (
        bulge + 0.009 * fold - 0.0043 * np.abs(n2) + 0.0017 * n3 - 0.003 * pinch + ripple
    )
    z = np.maximum(height, 0.0027)
    obj = surface(x, y, z, uv=np.stack((x, y), axis=-1))
    obj.data[:, 8] = (0.529 + 0.396 * f + 0.051 * np.tanh(n3)).ravel()
    return obj


def wrap(s, m, w, h, coat=gold_foil, seed=1, tape=brass):
    s.add(cube(0.017, 1), m @ S(w, h, 0.029), coating)
    s.add(membrane(w - 0.011, h - 0.011, seed), m @ T(0.0, 0.0, 0.013), coat)
    for k in (-1, 1):
        a = m @ T(0.0, k * 0.5 * (h - 0.026), 0.019)
        b = m @ T(k * 0.5 * (w - 0.027), 0.0, 0.019)
        s.add(cube(0.017, 1), a @ S(w - 0.013, 0.021, 0.011), tape)
        s.add(cube(0.014, 1), b @ S(0.023, h - 0.013, 0.011), tape)
        if w > 0.631:
            cap(s, a @ row(w - 0.071, max(3, int(w / 0.174))) @ T(0.0, 0.0, 0.006), 0.008, liner)
        if h > 0.531:
            cap(
                s,
                b @ Z(pi * 0.5) @ row(h - 0.106, max(2, int(h / 0.173))) @ T(0.0, 0.0, 0.006),
                0.0073,
                liner,
            )


def module(s, m, w, h, d=0.086, coat=silver):
    s.add(cube(0.047, 2), m @ S(w, h, d), liner)
    s.add(cube(0.037, 2), m @ T(0.0, 0.0, d * 0.417) @ S(w * 0.979, h * 0.954, d * 0.364), dark)
    s.add(cube(0.037, 2), m @ T(0.0, 0.0, d * 0.571) @ S(w * 0.949, h * 0.884, d * 0.274), coat)
    t = m @ T(0.0, 0.0, d * 0.713)
    if w > 0.217 and h > 0.149:
        cap(s, t @ T(0.0, h * 0.36) @ row(w * 0.819, 3), 0.0117, liner)
        cap(s, t @ T(0.0, -h * 0.36) @ row(w * 0.819, 3), 0.0117, liner)
    return t


def radiator_array(s, m, w, h, cols=4, rows=6):
    s.add(cube(0.013, 1), m @ S(w, h, 0.037), liner)
    s.add(cube(0.037, 1), m @ T(0.0, 0.0, 0.014) @ S(w - 0.031, h - 0.031, 0.016), dark)
    pitch_x = (w - 0.047) / cols
    pitch_y = (h - 0.047) / rows
    x, y = np.meshgrid(
        (np.arange(cols) - 0.5 * (cols - 1)) * pitch_x,
        (np.arange(rows) - 0.5 * (rows - 1)) * pitch_y,
    )
    group = series(np.stack((x.ravel(), y.ravel(), x.ravel() * 0.0 + 0.023), axis=-1))
    b = v(m).reshape(-1, 4, 4)[:, None] @ group[None]
    s.add(
        cube(0.011, 1), b.reshape(-1, 4, 4) @ S(pitch_x - 0.0071, pitch_y - 0.0077, 0.013), radiator
    )
    for k in (-1, 1):
        t = m @ T((w - 0.017) * 0.5 * k, 0.0, 0.024)
        s.add(cube(0.0), t @ S(0.014, h - 0.031, 0.011), silver)
        n = ceil(h / 0.163)
        f = t @ Z(pi * 0.5) @ row(h - 0.073, n) @ T(0.0, 0.0, 0.007)
        cap(s, f, 0.006, coating)


def bus(s):
    # Machined corner rails wrap the sandwich box. A matte layer behind
    # each blanket keeps all apertures and stand-offs optically sealed.
    w, h, z = 1.273, 1.267, 1.092
    bevel = 0.119
    outline = [
        (-w + bevel, -h),
        (w - bevel, -h),
        (w, -h + bevel),
        (w, h - bevel),
        (w - bevel, h),
        (-w + bevel, h),
        (-w, h - bevel),
        (-w, -h + bevel),
    ]
    s.add(solid(outline, 2.0 * z), I, coating)
    for side in (-1, 1):
        for direction in (-1, 1):
            t = T(side * 1.214, direction * 1.211) @ Z(-side * direction * pi / 4.0)
            s.add(cube(0.021, 1), t @ S(0.213, 0.079, 2.271), silver)
            s.add(cube(0.013, 1), t @ T(0.0, direction * 0.046) @ S(0.119, 0.021, 2.217), liner)
            for x in (-0.074, 0.074):
                s.add(cube(0.0), t @ T(x, direction * 0.051) @ S(0.031, 0.061, 2.247), brushed)
            a = t @ T(0.0, 0.061 * direction) @ X(-direction * pi * 0.5) @ Z(pi * 0.5)
            cap(s, a @ row(2.07, 17), 0.014, iridium)
            s.add(
                cube(0.047), T(side * 1.17, direction * 1.171) @ S(0.124, 0.124, 2.393), composite
            )
        # Z flanges are bolted at the same stations as the internal rails.
        m = T(0.0, 0.0, side * (z + 0.016)) @ Y(pi * 0.5 * (1.0 - side))
        for j in (-1, 1):
            t = m @ T(1.194 * j)
            s.add(cube(0.037, 1), t @ S(0.081, 2.263, 0.093), silver)
            s.add(cube(0.011, 1), t @ T(-j * 0.033, 0.0, 0.047) @ S(0.011, 2.194, 0.036), brass)
            cap(s, t @ T(0.0, 0.0, 0.046) @ Z(pi * 0.5) @ row(2.19, 16), 0.017, coating)
            t = m @ T(0.0, 1.207 * j)
            s.add(cube(0.029, 1), t @ S(2.281, 0.104, 0.091), liner)
            s.add(cube(0.043, 1), t @ T(0.0, -0.031 * j, 0.047) @ S(2.238, 0.023, 0.023), brushed)
            cap(s, t @ T(0.0, 0.0, 0.047) @ row(2.174, 14), 0.017, iridium)
        # Lateral foil and drive bearing mounts. These stay clear of both
        # the stowed outer edges and the no-go cylinder around the shaft.
        sidewall = T(1.294 * side) @ Y(side * pi * 0.5)
        wrap(s, sidewall @ T(0.0, 0.756, 0.0), 2.176, 0.673, gold_foil, 31 + side)
        wrap(s, sidewall @ T(0.0, -0.837, 0.0), 2.176, 0.537, silver_foil, 37 + side, silver)
        radiator_array(s, sidewall @ T(0.211 * side, -0.079, 0.0), 1.691, 0.914, 7, 5)
        support = sidewall @ T(-0.927 * side, -0.117, 0.027)
        s.add(cube(0.047), support @ S(0.447, 0.813, 0.073), iridium)
        s.add(cube(0.021), support @ T(-0.13 * side, 0.0, 0.061) @ S(0.334, 0.739, 0.134), liner)
        for j in (-1, 1):
            cap(s, support @ T(0.0, j * 0.351, 0.047) @ row(0.317, 3), 0.019, brushed, True)
        top = T(0.0, side * 1.284, 0.0) @ X(-side * pi * 0.5)
        for k in (-1, 1):
            wrap(
                s,
                top @ T(k * 0.578, 0.0),
                1.116,
                2.131,
                silver_foil if side < 0 else gold_foil,
                41 + side * 2 + k,
            )
        s.add(cube(0.034, 1), top @ T(0.0, 0.0, 0.03) @ S(0.051, 2.174, 0.071), liner)
    # Front face. Small thermal-bridge covers are bounded by service
    # hardlines and cable channels, with a large independent identity plate.
    z0 = 1.113
    wrap(s, T(-0.559, 0.597, z0), 1.137, 1.073, gold_foil, 53)
    wrap(s, T(0.579, 0.597, z0), 1.11, 1.073, gold_foil, 64)
    wrap(s, T(-0.743, -0.541, z0), 0.746, 1.149, chromate, 65)
    wrap(s, T(0.079, -0.541, z0), 0.831, 1.149, gold_foil, 66)
    wrap(s, T(0.841, -0.531, z0), 0.579, 1.143, silver_foil, 71, silver)
    for x in (-0.347, 0.536):
        s.add(cube(0.011, 1), T(x, -0.549, z0 + 0.033) @ S(0.047, 1.171, 0.054), liner)
    plaque = T(0.58, 0.607, 1.201)
    s.add(cube(0.047, 2), plaque @ S(0.979, 0.943, 0.081), liner)
    s.add(cube(0.047, 1), plaque @ T(0.0, 0.0, 0.036) @ S(0.937, 0.907, 0.031), brushed)
    s.add(cube(0.043, 1), plaque @ T(0.0, -0.001, 0.051) @ S(0.917, 0.881, 0.027), ceramic)
    insignia(s, plaque @ T(0.0, 0.101, 0.066), 0.793, 0.529)
    mark(s, "AURORA", plaque @ T(0.0, -0.276, 0.067), 0.711, 0.119, ink, 0.187, 0.0031)
    for k in (-1, 1):
        cap(s, plaque @ T(0.0, k * 0.399, 0.067) @ row(0.853, 2), 0.016, liner)
    # The outer slotted closure carries a thermal switch, a red and green
    # electric status window, service sockets and a strain relief.
    rack = module(s, T(0.831, -0.407, 1.234), 0.531, 0.957, 0.183, liner)
    for j in range(7):
        x = (j - 3) * 0.063
        s.add(cube(0.014, 1), rack @ T(x, 0.207, 0.027) @ S(0.026, 0.283, 0.071), brushed)
    t = rack @ T(0.0, 0.0, 0.023)
    s.add(cube(0.047), t @ S(0.357, 0.074, 0.044), dark)
    s.add(cube(0.047), t @ T(-0.113, 0.0, 0.021) @ S(0.081, 0.036, 0.013), green)
    s.add(cube(0.017), t @ T(0.0, 0.0, 0.023) @ S(0.081, 0.036, 0.017), orange)
    for x in (-0.103, 0.103):
        gland(s, rack @ T(x, -0.171, 0.0), 0.049)
        harness(
            s,
            I,
            [
                (0.831 + x, -0.581, 1.407),
                (0.831 + x, -0.631, 1.481),
                (0.827 + x, -0.853, 1.473),
                (0.773 + x, -1.003, 1.374),
                (0.637 + x, -1.017, 1.141),
            ],
            0.019,
            coating if x < 0 else brass,
        )
    # Backplane, thermal radiators and data harness to the antenna mast.
    for k in (-1, 1):
        b = T(k * 0.571, 0.0, -z0) @ Y(pi)
        radiator_array(s, b @ T(0.0, 0.371, 0.0), 1.086, 1.467, 5, 8)
        wrap(s, b @ T(0.0, -0.764), 1.089, 0.711, gold_foil, 83 + k)
        for x in [-0.09, -0.027, 0.049, 0.112]:
            harness(
                s,
                I,
                [
                    (k * 1.061, 0.026 + x, 1.137),
                    (k * 0.779, 0.021 + x * 0.71, 1.217),
                    (k * 0.171, 0.071 + x * 0.53, 1.194),
                    (k * 0.043, 0.247 + x, 1.181),
                ],
                0.0117,
                brass if x < 0.0 else coating,
                4,
            )
        for j in (-1, 1):
            p = T(k * 1.187, 0.0, j * 0.914)
            s.add(cube(0.039), p @ S(0.231, 0.197, 0.223), liner)
            s.add(drum(24, 0.023), p @ Z(k * pi * 0.5) @ S(0.091, 0.437, 0.091), silver)

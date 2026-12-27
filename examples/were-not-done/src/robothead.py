"""First articles from a European optics factory. Ceramic shells on silicon-bronze
housings. The shell screws, shutters and engraved witness rings are modelled in 3D.
"""

from mechatronics import *

dome = profile(
    [
        (-1.155, 0.116, 0.197, 0.35, 2.39),
        (-1.113, 0.391, 0.474, 0.355, 2.47),
        (-1.025, 0.533, 0.66, 0.309, 2.65),
        (-0.895, 0.634, 0.81, 0.21, 2.67),
        (-0.655, 0.747, 0.94, 0.096, 2.741),
        (-0.322, 0.837, 1.076, 0.012, 2.772),
        (-0.029, 0.89, 1.125, 0.001, 2.617),
        (0.31, 0.91, 1.105, -0.039, 2.49),
        (0.545, 0.869, 1.024, -0.085, 2.372),
        (0.768, 0.766, 0.935, -0.112, 2.316),
        (1.0, 0.616, 0.735, -0.107, 2.247),
        (1.134, 0.452, 0.557, -0.091, 2.12),
        (1.206, 0.271, 0.341, -0.081, 2.01),
        (1.247, 0.054, 0.072, -0.07, 2.0),
        (1.248, 0.0003, 0.0005, -0.07, 2.0),
    ]
)


def upper(a):
    return 0.489 - 0.138 * (1.0 - np.cos(a)) - 0.067 * np.sin(1.71 * a) ** 2


def lower(a):
    return -0.282 - 0.113 * np.sin(a * 1.35) ** 2 + 0.047 * (1.0 - np.cos(a))


def brow(t):
    return 1.212 + 0.086 * t - 0.118 * (1.0 - t) ** 4 - 0.045 * t**6


@lru_cache(None)
def head_cover(level=0):
    s = Scene()
    lo = level > 0
    n, h = (48, 25) if lo else (138, 70)
    s.add(skin(dome, (-pi, pi), (-1.149, 1.248), -0.032, n, h, 0), I, carbon)
    la = lambda t: -brow(t)
    ra = brow
    cut = (la, ra)
    face = (lower, upper)
    voids = (lambda t: -brow(t) - 0.019, lambda t: brow(t) + 0.019)
    s.add(
        skin(
            dome,
            voids,
            (lambda a: lower(a) - 0.05, lambda a: upper(a) + 0.045),
            0.000,
            n // 2,
            h // 2,
            0.014,
        ),
        I,
        rubber,
    )
    if not lo:
        s.add(
            skin(
                dome,
                cut,
                (lambda a: lower(a) - 0.024, lambda a: upper(a) + 0.024),
                0.014,
                94,
                34,
                0.016,
            ),
            I,
            iridium,
        )
    s.add(skin(dome, cut, face, 0.033, n, max(11, h // 2), 0.034), I, visual)
    # Continuous fore-crown, joined at the temple seam.
    s.add(
        skin(dome, (-pi, pi), (lambda a: upper(a) + 0.06, 1.2477), 0.0, n * 2, h, 0.026),
        I,
        porcelain,
    )
    for sg in (-1, 1):
        m = S(sg, 1.0, 1.0)
        s.add(
            skin(
                dome,
                (0.025, lambda t: 0.455 + 0.183 * t + 0.046 * t**5),
                (-1.077, lambda a: lower(a) - 0.066),
                0.011,
                n // 4,
                h // 2,
                0.022,
            ),
            m,
            ceramic,
        )
        s.add(
            skin(
                dome,
                (lambda t: 0.504 + 0.195 * t + 0.031 * t**4, lambda t: 1.591 - 0.12 * t),
                (lambda a: -1.061 + 0.37 * (a - 0.491), lambda a: lower(a) - 0.062),
                0.012,
                n // 4,
                h // 2,
                0.019,
            ),
            m,
            porcelain,
        )
        s.add(
            skin(
                dome,
                (1.637, 2.73),
                (lambda a: -0.612 + 0.17 * (a - 1.6), lambda a: upper(a) + 0.024),
                0.005,
                n // 4,
                h // 2,
                0.025,
            ),
            m,
            titanium,
        )
        s.add(
            skin(
                dome,
                (lambda t: 1.311 - 0.056 * (1 - t), 1.694),
                (lambda a: lower(a) - 0.047, lambda a: upper(a) + 0.018),
                0.005,
                n // 6,
                h // 2,
                0.023,
            ),
            m,
            ceramic,
        )
        # Recessive black trapezoid, offset utility cover and riveted fillet.
        s.add(
            skin(
                dome,
                (lambda t: 0.816 + 0.117 * t, lambda t: 1.215 + 0.131 * t),
                (lambda a: -0.928 + 0.331 * (a - 0.575), lambda a: -0.575 + 0.067 * a),
                0.021,
                n // 7,
                h // 4,
                0.011,
            ),
            m,
            basalt,
        )
        if level < 2:
            s.add(
                skin(
                    dome,
                    (lambda t: 0.89 + 0.079 * t, lambda t: 1.117 + 0.103 * t),
                    (lambda a: -0.884 + 0.31 * (a - 0.575), lambda a: -0.611 + 0.063 * a),
                    0.036,
                    n // 7,
                    h // 5,
                    0.009,
                ),
                m,
                matte,
            )
            # Fine witness seam separating the removable cap from the ear mould.
            trace = np.linspace(0.713, 2.822, 66)
            yy = 0.38 + 0.38 * np.sin(0.771 * (trace - 0.712))
            seam = station(dome, trace, yy, 0.001)
            s.add(ribbon(seam, 0.0052, 6), m, rubber)
            turns = np.linspace(0.757, 1.637, 43)
            stripe = station(
                dome, turns, 0.38 + 0.38 * np.sin(0.771 * (turns - 0.712)) + 0.023, 0.002
            )
            s.add(ribbon(stripe, 0.006, 7), m, chrome)
            s.add(skin(dome, (1.106, 1.311), (0.46, 0.531), 0.006, 28, 5, 0.004), m, navy)
            s.add(skin(dome, (1.269, 1.311), (0.463, 0.532), 0.011, 12, 4, 0.002), m, bronzed)
            s.add(
                skin(
                    dome,
                    (0.113, 0.583),
                    (lambda a: upper(a) + 0.075, lambda a: upper(a) + 0.096),
                    0.007,
                    n // 7,
                    3,
                    0.005,
                ),
                m,
                titanium,
            )
        # Circular gimbal transducer and its bracket.
        service(s, m @ T(0.894, 0.008, -0.146) @ Y(pi / 2), 0.389, lo, basalt, prism)
        if not lo:
            mm = m @ orient(
                dome,
                [0.68, 0.855, 1.267, 1.68, 1.784, 1.793],
                [-0.819, -0.672, -0.531, -0.477, 0.589, -0.447],
                0.019,
            )
            screw(s, mm @ S(0.023), iridium)
            # Rim colours and a laser-etched indexing ring on the wave drive.
            base = m @ T(0.894, 0.008, -0.146) @ Y(pi / 2) @ T(z=0.096)
            d = v(
                [
                    Z(tau * (i - 0.5) / 12)
                    @ T(y=0.273)
                    @ S(0.017, 0.041 if i % 3 == 0 else 0.024, 0.009)
                    for i in range(12)
                ]
            )
            s.add(cube(0.065, 1), base @ d, bronzed)
            s.add(
                skin(
                    dome,
                    (1.941, 2.405),
                    (lambda a: -0.49 + 0.21 * (a - 1.928), lambda a: 0.22 - 0.094 * (a - 1.928)),
                    0.013,
                    27,
                    19,
                    0.009,
                ),
                m,
                matte,
            )
            for i in range(3):
                s.add(
                    skin(
                        dome,
                        (1.99, 2.341),
                        (-0.321 + 0.164 * i, -0.288 + 0.164 * i),
                        0.029,
                        27,
                        3,
                        0.008,
                    ),
                    m,
                    rail,
                )
    # One front jaw piece, lower vent. The thermal sensor sits above the nose line.
    s.add(skin(dome, (-0.306, 0.306), (-1.107, -0.463), 0.019, n // 3, h // 3, 0.021), I, ceramic)
    s.add(skin(dome, (-0.139, 0.139), (-0.868, -0.46), 0.033, n // 6, h // 4, 0.017), I, basalt)
    if not lo:
        engrave(s, dome, 0.913, 0.592, "E - 103", 0.264, basalt, 0.0045)
        serial(s, dome, 0.91, 0.697, 0.258, 0.0038)
        engrave(s, dome, -0.928, 0.622, "CAL   103", 0.321, basalt, 0.0048)
        s.add(skin(dome, (-0.071, 0.071), (-0.771, -0.557), 0.036, n // 7, h // 5, 0.009), I, matte)
        u = orient(dome, 0.0, -0.469, 0.05)
        s.add(drum(48, 0.041), u @ X(pi / 2) @ S(0.06, 0.018, 0.06), titanium)
        s.add(ball(36, 12), u @ S(0.041, 0.041, 0.018), onblack)
        s.add(drum(36, 0.041), u @ X(pi / 2) @ S(0.017, 0.039, 0.017), prism)
        for k in range(5):
            s.add(
                skin(
                    dome,
                    (-0.112, 0.112),
                    (-0.827 + 0.057 * k, -0.821 + 0.057 * k),
                    0.042,
                    21,
                    2,
                    0.002,
                ),
                I,
                titanium,
            )
        s.add(skin(dome, (-0.084, 0.084), (0.629, 0.669), 0.007, 19, 7, 0.009), I, basalt)
        s.add(skin(dome, (-0.043, 0.043), (0.638, 0.659), 0.014, 19, 7, 0.005), I, helium)
    # Lock ring at the rear. Hidden from the front but seen in the process close-ups.
    s.add(
        skin(
            dome,
            (2.75, pi + 0.392),
            (-0.621, lambda a: upper(a) + 0.012),
            0.002,
            n // 4,
            h // 2,
            0.023,
        ),
        I,
        navy,
    )
    s.add(skin(dome, (2.83, pi + 0.312), (-0.51, -0.387), 0.015, n // 4, h // 6, 0.01), I, matte)
    s.add(skin(dome, (-pi, pi), (-1.152, -1.092), -0.01, n, 7, 0.005), I, carbon)
    return bake(s)


def bake(part):
    """Combine static subassembly transforms. Merge its unique surfaces by finish
    while preserving instancing for the repeated parts."""
    local = [I]
    for g, m in part.transforms[1:]:
        assert not callable(m)
        local.append(local[g] @ m)
    items = []
    by = {}
    order = {}
    for mesh, matrices, material, group, extra in part.items:
        mm = local[group] @ v(matrices)
        if mm.ndim == 2 and extra is None:
            by.setdefault(tuple(material), []).append(mesh.place(mm))
        else:
            items.append((mesh, mm, material, extra))
    for k, j in by.items():
        items.append((join(*j) if len(j) > 1 else j[0], I, k, None))
    return items


def install(s, part, m=I):
    for mesh, mm, material, extra in part:
        s.add(mesh, m @ mm, material, extra=extra)

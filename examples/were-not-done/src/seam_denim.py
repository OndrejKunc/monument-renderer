"""A tapered pair of trousers and the lower binding of the weather shell."""

from seam_cut import *


def drawcord(dress, part, level):
    # Turn the hem back on itself, with an inner facing wide enough to give
    # the shell a finished silhouette even from below the waist.
    x = np.linspace(0.0, 1.0, part.w)[None, :]
    u = np.array([0.027, 0.017, 0.007, 0.002, 0.0, 0.001, 0.004, 0.014, 0.032, 0.048])[:, None]
    height = np.array([0.0, 0.0, 0.0, -0.0002, -0.0007, -0.0012, -0.0009, -0.0001, 0.0, 0.0])[
        :, None
    ]
    bias = np.array(
        [0.00009, 0.0014, 0.0023, 0.0021, 0.0013, -0.0002, -0.0031, -0.0052, -0.0067, -0.012]
    )[:, None]
    p = part.sample(x, u, bias)
    p[:, :, 1] += height
    shade = (
        np.array([0.97, 0.94, 0.87, 0.81, 0.74, 0.71, 0.67, 0.58, 0.52, 0.52])[:, None] + 0.0 * x
    )
    v0 = np.linspace(0.0, 1.0, len(u))[:, None]
    band = Cloth(p, pair(x, v0), shade, False)
    dress.add("band", band.mesh)
    line = x.ravel()
    band.seam(dress, line, 0.083, 0.0, 0.00184, "hem")
    if level > 1:
        band.seam(dress, line, 0.21, -0.00051, 0.00047, "stitch", True)


@lru_cache(None)
def trousers(level, d):
    dress = Dress()
    # A wider seat under the coat, a bent knee and a taper to the ankle. A
    # little stagger between feet keeps the posture natural in the tall crop.
    rows = [
        (0.071, 0.061, 0.079, 0.126, 0.012),
        (0.087, 0.072, 0.089, 0.129, 0.013),
        (0.105, 0.073, 0.086, 0.129, 0.011),
        (0.144, 0.069, 0.083, 0.125, 0.009),
        (0.19, 0.069, 0.081, 0.123, 0.012),
        (0.263, 0.072, 0.086, 0.119, 0.017),
        (0.329, 0.074, 0.09, 0.116, 0.017),
        (0.412, 0.071, 0.082, 0.11, 0.004),
        (0.471, 0.076, 0.082, 0.108, -0.009),
        (0.528, 0.081, 0.09, 0.103, -0.012),
        (0.616, 0.087, 0.094, 0.1, -0.007),
        (0.689, 0.089, 0.104, 0.094, 0.0),
        (0.739, 0.093, 0.106, 0.088, 0.004),
        (0.781, 0.092, 0.109, 0.081, 0.008),
        (0.823, 0.09, 0.106, 0.078, 0.007),
        (0.884, 0.086, 0.098, 0.073, 0.002),
        (0.926, 0.083, 0.094, 0.072, 0.0),
    ]
    h = 132 if level > 1 else 62
    w = 74 if level > 1 else 33
    y, radius, depth, x, z = [q[:, None] for q in loft(rows, h).T]
    angle = np.linspace(-pi, pi, w + 1)[None, :]
    q = np.linspace(0.0, 1.0, h)[:, None]
    p = angle / tau
    # Tension folds follow the thigh into the seam. Smaller rolls collect
    # above the boot and behind the bend of the knee.
    tension = 0.0021 * np.sin(6.0 * angle + 2.35 * d + 7.13 * y) + 0.00117 * np.sin(
        12.0 * angle + 14.2 * y - 1.6 * d
    )
    for i, peak in enumerate(
        (0.119, 0.143, 0.173, 0.317, 0.407, 0.447, 0.475, 0.501, 0.563, 0.674, 0.722, 0.746)
    ):
        offset = 0.038 * np.sin(angle + 1.717 * i + 0.16 * d) + 0.0063 * np.cos(
            angle * 4.0 - 1.671 * i + d * 1.94
        )
        shift = angle - 0.741 * np.cos(1.946 * i + d * 0.571)
        strength = 0.0081 + 0.0026 * np.sin(i * 3.411)
        sharp = 0.013 + 0.0031 * np.cos(i * 1.371)
        tension += (
            strength * roll((y - peak + offset) / sharp) * np.exp((np.cos(shift) - 1.0) / 0.713)
        )
    seam = p - 0.236 - 0.017 * np.cos(6.7 * y)
    tension += 0.0031 * welt(seam / 0.013)
    tension *= 1.0 - f(y, 0.79, 0.861)
    bias = np.sin(angle)
    c = np.cos(angle)
    x0 = x + (radius + tension) * bias
    z0 = z + (depth + tension) * c * (1.0 + 0.117 * f(y, 0.612, 0.781) * bias * bias)
    z0 += d * 0.053 * (1.0 - f(y, 0.031, 0.749))
    y0 = (
        y
        + 0.0046 * np.sin(4.0 * angle + 3.26 * y + 0.67 * d)
        + 0.0023 * np.sin(11.0 * angle - 4.1 * y + d)
    )
    occlusion = np.clip(
        1.0 - 0.137 * bell(seam / 0.016) + tension * 12.0 - 0.387 * f(y, 0.738, 0.877), 0.36, 1.0
    )
    leg = Cloth(grid(x0, y0, z0), pair(p, q), occlusion)
    dress.add("denim", leg.mesh)
    line = np.linspace(0.021, 0.96, h)
    seamU = 0.736 + 0.017 * np.cos(6.7 * np.interp(line, q[:, 0], y[:, 0]))
    leg.seam(dress, seamU, line, 0.00053, 0.00176, "binding")
    if level > 1:
        leg.seam(dress, seamU - 0.009, line, 0.00051, 0.00053, "stitch", True, step=0.0041)
        u = np.linspace(0.0, 1.0, 42)[None, :]
        v0 = np.linspace(0.0, 1.0, 37)[:, None]
        hbase = 0.429 + 0.211 * u + 0.009 * (1.0 - v0)
        t = 0.722 + 0.051 * np.abs(u - 0.5) + v0 * (0.142 - 0.044 * np.abs(u - 0.5)) - 0.014 * u
        # The folded welt is cut into a gently angled back pocket.
        height = (
            0.0016 + 0.0014 * np.sin(pi * u) * np.sin(pi * v0) + 0.0021 * bell((v0 - 0.931) / 0.074)
        )
        patch = Cloth(leg.sample(hbase, t, height), pair(u, v0), closed=False)
        dress.add("denim", patch.mesh)
        x = u.ravel()
        for edge in (0.031, 0.969):
            patch.seam(dress, x, edge, 0.00023, 0.0011, "binding")
            patch.seam(dress, edge, x, 0.00023, 0.0011, "binding")
            patch.seam(
                dress, x, edge + 0.028 * np.sign(0.5 - edge), 0.00041, 0.00049, "stitch", True
            )
            patch.seam(
                dress, edge + 0.028 * np.sign(0.5 - edge), x, 0.00041, 0.00049, "stitch", True
            )
        patch.seam(dress, x, 0.802, 0.00052, 0.0005, "stitch", True)
    return dress.finish()


def dress_legs(s, level, seed):
    cloth = ["263242", "262835", "242832", "2c2d35"][seed % 4]
    fabrics = {
        "denim": mat(cloth, 0.013, 0.719, 0.0, 0.06, 132),
        "binding": mat("121923", 0.011, 0.718, 0.0, 0.084, 132),
        "stitch": mat("786554", 0.021, 0.651, 0.0, 0.092, 121, 1.0, 1.0),
    }
    for side in (-1, 1):
        for key, mesh in trousers(level, side):
            s.add(mesh, S(side, 1.0, 1.0), fabrics[key])


def shoulder_yoke(dress, part, level):
    """A two-piece raglan back cut on a shallow bias. The lower edge
    overlaps the body, while the tape is caught in the sleeve on either side.
    """
    u = np.linspace(0.0, 1.0, 129 if level == 2 else 77)[None, :]
    j = np.linspace(0.0, 1.0, 46 if level == 2 else 27)[:, None]
    edge = 0.548 + 0.123 * abs(2.0 * u - 1.0) ** 1.87 + 0.0076 * np.cos(8.4 * u + 0.713)
    t = edge + j * (0.99 - edge)
    ends = f(u, 0.0, 0.057) * (1.0 - f(u, 0.969, 1.0))
    depth = 0.0024 + 0.0027 * bell((j - 0.079) / 0.096) + 0.0016 * bell((u - 0.505) / 0.124)
    bias = np.cos(4.31 * j + 8.77 * u)
    depth += 0.00073 * np.sin(21.0 * u + 3.46 * j + 0.71 * bias)
    depth += 0.0023 * roll((j - 0.171 + 0.093 * np.sin(tau * u + 0.853)) / 0.071)
    depth = depth * (1.0 - f(j, 0.717, 1.0)) * ends
    occ = 0.86 + 0.129 * f(j, 0.0, 0.064) + 0.0 * u
    yoke = Cloth(part.sample(u, t, depth), pair(u * 0.721, j * 0.231), occ, False)
    dress.add("yoke", yoke.mesh)
    line = u.ravel()
    yoke.seam(dress, line, 0.018, 0.00026, 0.00174, "hem")
    yoke.seam(dress, line, 0.051, 0.00047, 0.00051, "stitch", True, step=0.0042)
    if level > 1:
        yoke.seam(dress, line, 0.081, 0.00041, 0.00038, "stitch", True, step=0.0042)

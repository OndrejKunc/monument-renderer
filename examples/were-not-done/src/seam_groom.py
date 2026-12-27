"""Short hair following a swept crown, close over the temple and nape."""

from seam_cut import *


# Back of the cranium, measured from the actual head profile. Continuing these
# sections over the crown keeps the roots on the scalp during a turn.
def nape(a):
    c = np.cos(a)
    ear = bell((c - 0.025) / 0.272)
    peak = 0.034 * bell((c + 0.321) / 0.18)
    fringe = 0.039 * f(-c, 0.177, 0.934)
    return (
        -0.084
        + 0.107 * (1.0 - f(c, 0.0, 0.931))
        + 0.013 * ear
        - peak
        + fringe
        + 0.0081 * np.cos(5.0 * a + 0.81)
    )


@lru_cache(None)
def cranium():
    rows = [
        (-0.143, 0.019, 0.036, -0.05),
        (-0.116, 0.053, 0.069, -0.041),
        (-0.083, 0.073, 0.088, -0.014),
        (-0.054, 0.08, 0.102, -0.003),
        (-0.025, 0.087, 0.107, -0.002),
        (0.032, 0.086, 0.108, 0.001),
        (0.081, 0.081, 0.099, 0.007),
        (0.112, 0.064, 0.072, 0.012),
        (0.128, 0.04, 0.055, 0.009),
        (0.14, 0.00001, 0.00001, 0.007),
    ]
    # Parameterise by latitude. A curve linear in angle near the vertex
    # avoids a pinched cone and allows fibres to cross the highest point.
    h, x, z, off = v(rows).T
    latitude = np.arccos(np.clip((h - 0.0) / 0.14, -1.0, 1.0))[::-1]
    latitude[0] = 0.0
    return PchipInterpolator(latitude, np.stack([x, z, off], axis=-1)[::-1])


def edge(a):
    return np.arccos(np.clip(nape(a) / 0.14, -0.99, 0.99))


def scalp(angle, beta, lift=0.0):
    width, depth, z0 = np.moveaxis(cranium()(beta), -1, 0)
    th = angle
    x = np.sin(th)
    z = np.cos(th)
    e = edge(th)
    f0 = f(beta / e, 0.52, 1.08)
    crown = 1.0 - f(beta, 0.472, 1.492)
    taper = 0.00129 + 0.0023 * (1.0 - f0) + crown * 0.01593
    flow = beta + 0.121 * x * np.sin(beta + 0.212)
    rough = 0.00157 * np.sin(8.0 * th + 4.17 * flow) + 0.00085 * np.cos(17.0 * th - 9.17 * flow)
    rough += 0.00036 * np.cos(54.0 * th + 18.19 * flow + 0.811 * np.cos(6.0 * th - 8.13 * flow))
    taper += rough * (0.45 + 0.53 * crown) * np.sin(beta)
    taper += 0.0031 * crown * x * np.sin(beta) - 0.00327 * f0 * f(beta / e, 0.864, 0.996)
    taper += lift
    wave = crown * np.maximum(0.0, 1.0 - beta / 1.53)
    return grid(
        (width + taper * np.sin(beta)) * x + 0.0073 * wave,
        (0.14 + taper) * np.cos(beta) + 0.0041 * wave + 0.0047 * crown * x * np.sin(beta),
        z0 + (depth + taper * np.sin(beta)) * z,
    )


def rooted(level, rng):
    # The guides are swept clockwise around an offset whorl. The finer strands
    # follow them, with a tighter radius around the taper and some stray tips.
    count, per, h = (1491, 7, 12) if level > 1 else (355, 5, 8)
    n = count * per

    def guide(a, b):
        return np.repeat(rng.uniform(a, b, (count, 1)), per, axis=0)

    def jitter(x):
        return rng.normal(0.0, x, (n, 1))

    u = guide(-pi, pi) + jitter(0.029)
    v0 = np.arccos(1.0 - guide(0.0001, 0.996) * (1.0 - np.cos(edge(u))))
    v0 = np.clip(v0 + jitter(0.0197), 0.002, edge(u))
    x0 = np.sin(u) * v0
    z0 = np.cos(u) * v0
    above = 1.0 - f(v0, 0.61, 1.531)
    short = f(v0 / edge(u), 0.476, 0.974)
    tuft = guide(0.73, 1.26)
    length = (0.142 + 0.419 * above) * (1.0 - 0.517 * short) * tuft * (1.0 + jitter(0.067))
    t = np.linspace(0.0, 1.0, h)[None, :]
    # The crown is swept across the head. Below the parietal ridge the flow
    # approaches the ear and falls into the neckline.
    theta = np.arctan2(x0 + 0.278, z0 - 0.24)
    ad = 0.039 * np.sin(6.0 * u + 3.46 * v0) + guide(-0.102, 0.101)
    turn = theta + 0.56 * above + 0.081 * np.sin(6.41 * v0 + 1.12 * u) + ad + jitter(0.047)
    phase = guide(0.0, tau)
    drift = 0.069 * np.sin(6.6 * t + phase) + 0.045 * np.sin(11.6 * t + phase + 0.91 * u) * t
    direction = turn + drift + (0.11 * short - 0.279 * above) * t + jitter(0.061) * t
    x = x0 + t * length * np.sin(direction)
    z = z0 + t * length * np.cos(direction)
    a = np.arctan2(x, z)
    beta = np.hypot(x, z)
    # A shallow arch holds each tip above the next layer. Each clump has a
    # centroid, a couple of translucent-width tips and a few irregular flyaways.
    fly = (rng.random((n, 1)) < 0.037) * rng.uniform(0.003, 0.0071, (n, 1))
    peak = (0.00416 + 0.00613 * above) * tuft * (1.0 - 0.321 * short)
    thickness = np.clip(peak + fly + jitter(0.000861), 0.0014, 0.0157)
    ridge = (0.936 - 0.186 * short) * np.sin(pi * t * 0.836)
    wiggle = 0.00061 * np.sin(10.3 * t + phase + 0.21) * t
    lift = thickness * ridge + wiggle + jitter(0.00032) - 0.0011
    xyz = scalp(a, beta, lift)
    forward = unit(np.gradient(xyz, axis=1))
    normal = unit(xyz - v([0.0, 0.019, 0.0]))
    side = unit(np.cross(forward, normal))
    up = unit(np.cross(side, forward))
    th = np.arange(3)[None, None, :, None] * tau / 3.0
    rot = up[:, :, None, :] * np.cos(th) + side[:, :, None, :] * np.sin(th)
    thickness = guide(0.000187, 0.000431) * (1.0 - 0.932 * t**2.21)
    radius = thickness * (1.0 + jitter(0.117))
    pts = xyz[:, :, None, :] + rot * radius[..., None, None]
    normals = unit(rot + 0.413 * up[:, :, None, :])
    index = np.arange(n)[:, None, None] * (h * 3) + gridcols(3, h, True)[None]
    shade = np.clip(guide(0.0, 1.0) + jitter(0.106), 0.0, 1.0)
    uv = pair(shade[:, None, :] + np.zeros((1, 1, 3)), t[:, :, None])
    dark = 0.61 + 0.37 * f(t, 0.047, 0.672)
    ao = np.broadcast_to(dark[:, :, None], (n, h, 3))
    return Shape(pts, index, normals, uv, ao)


@lru_cache(None)
def groom(level):
    h, w = (88, 217) if level > 1 else (41, 95)
    a = np.linspace(-pi, pi, w + 1)[None, :]
    t = np.linspace(1.0, 0.00001, h)[:, None]
    b = t * edge(a)
    pts = scalp(a, b)
    cap = panel_mesh(pts, pair(a / tau, t), 0.816 - 0.067 * t + 0.0 * a, True)
    return cap, rooted(level, np.random.default_rng(8145 + level))


@lru_cache(None)
def pinna():
    # The outer edge of the ear turns over to meet the concha. The antihelix
    # bends behind it. The lobe tapers directly into the jaw.
    rows = [
        (-0.034, 0.00021, 0.00041, -0.001, 0.005),
        (-0.031, 0.006, 0.007, -0.001, 0.004),
        (-0.023, 0.008, 0.01, 0.001, 0.004),
        (-0.014, 0.009, 0.012, 0.003, 0.003),
        (-0.006, 0.009, 0.016, 0.005, 0.002),
        (0.004, 0.01, 0.019, 0.006, 0.002),
        (0.013, 0.009, 0.02, 0.006, 0.001),
        (0.022, 0.008, 0.018, 0.006, 0.0),
        (0.029, 0.007, 0.014, 0.005, 0.0),
        (0.032, 0.004, 0.008, 0.004, 0.001),
        (0.033, 0.00037, 0.00031, 0.003, 0.001),
    ]
    h = 37
    w = 41
    y, r, d, x, z = [q[:, None] for q in loft(rows, h).T]
    t = np.linspace(0.0, 1.0, h)[:, None]
    a = np.linspace(-pi, pi, w + 1)[None, :]
    z0 = z + d * np.cos(a)
    contour = 0.006 * bell((y - 0.002) / 0.021) * bell((z0 + 0.004) / 0.009)
    edge = 0.00146 * bell((z0 - 0.013) / 0.0027) * bell((y - 0.011) / 0.021)
    y0 = y + 0.00417 * np.cos(a)
    x0 = x + (r - contour - edge) * np.sin(a) + 0.0021 * np.cos(a)
    shell = Cloth(grid(x0, y0, z0), pair(a / tau, t))
    p = shell.sample(0.61, 0.182 + np.linspace(0.0, 1.0, 33) * 0.714, 0.00052)
    inner = shell.sample(0.698, 0.25 + np.linspace(0.0, 1.0, 31) * 0.542, 0.000417)
    return join(shell.mesh, binding(p, 0.0007, 6), binding(inner, 0.00095, 6))


def dress_head(s, size, seed, skin):
    level = 2 if size > 1 or seed % 8 == 7 else 1
    base = ["503224", "593828", "443327", "493328"][seed % 4]
    tips = ["593727", "79523b", "5b4638", "694731"][seed % 4]
    cap, fibres = groom(level)
    s.add(cap, I, mat(base, 0.014, 0.739, 0.0, 0.158, 130))
    s.add(fibres, I, mat(tips, 0.021, 0.582, 0.0, 0.136, 131))
    for k in (-1, 1):
        s.add(pinna(), T(k * 0.087, -0.014, -0.002) @ S(k, 1.0, 1.0), skin)


@lru_cache(None)
def neck(level):
    """Continue the rear of the skull into the trapezius under the scarf.
    The upper sections remain in the head's frame during a look to the side.
    """
    rows = [
        (-0.257, 0.13, 0.106, 0.0, 0.062),
        (-0.222, 0.116, 0.093, 0.0, 0.06),
        (-0.197, 0.101, 0.084, 0.0, 0.057),
        (-0.175, 0.085, 0.081, 0.0, 0.053),
        (-0.151, 0.075, 0.078, 0.0, 0.046),
        (-0.134, 0.072, 0.077, 0.0, 0.041),
        (-0.118, 0.07, 0.075, 0.0, 0.036),
        (-0.102, 0.067, 0.074, 0.0, 0.032),
        (-0.088, 0.068, 0.076, 0.0, 0.028),
        (-0.073, 0.07, 0.077, 0.0, 0.023),
        (-0.065, 0.071, 0.077, 0.0, 0.019),
        (-0.058, 0.068, 0.074, 0.0, 0.015),
        (-0.052, 0.065, 0.07, 0.0, 0.009),
        (-0.036, 0.051, 0.056, 0.0, 0.004),
    ]
    h = 59 if level > 1 else 39
    w = 73 if level > 1 else 53
    y, r, d, x, z = [q[:, None] for q in loft(rows, h).T]
    a = np.linspace(-pi, pi, w + 1)[None, :]
    u = np.linspace(0.0, 1.0, h)[:, None]
    side = np.abs(np.sin(a))
    rear = f(np.cos(a), 0.017, 1.0)
    # Paired muscles twisting back toward the mastoid under each ear.
    path = np.abs(a) - 1.351 + 0.613 * f(-y, 0.066, 0.192)
    ridge = (0.0037 * bell(path / 0.131) - 0.0021 * bell((path + 0.196) / 0.17)) * bell(
        (y + 0.14) / 0.064
    )
    ridge -= 0.0017 * rear * bell(a / 0.331)
    ridge += 0.00086 * roll((y + 0.113 + 0.0089 * side - 0.002 * np.sin(3.0 * a)) / 0.0039) * rear
    ridge += 0.0011 * roll((y + 0.131 + 0.0061 * side + 0.003 * np.sin(a)) / 0.0041) * rear
    x0 = x + (r + ridge) * np.sin(a)
    z0 = z + (d + ridge) * np.cos(a)
    occ = np.clip(0.76 + 0.23 * f(y, -0.166, -0.077) + ridge * 7.61, 0.53, 1.0)
    return panel_mesh(grid(x0, y, z0), pair(a / tau, u), occ, True)

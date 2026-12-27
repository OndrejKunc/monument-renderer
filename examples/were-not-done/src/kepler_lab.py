"""Twin pressure hulls. A glass observation blister crowns the axial hull.
All azimuths are measured from local +Y toward +X round a +Z cylinder.
"""

from kepler_shop import *
from kepler_windows import observatory


def shell(m, angle, r, z):
    return m @ Z(-angle) @ T(0.0, r, z) @ X(-pi * 0.5)


@lru_cache(28)
def whipple(radius, width, length):
    # Independent secondary shields with returned edges and slight bow.
    # An open expansion joint runs between adjacent sectors.
    w = width * radius
    u0, u1 = 0.015 / w, 0.017 / length
    a = np.r_[0.0, u0, np.linspace(2 * u0, 1.0 - 2 * u0, 8), 1.0 - u0, 1.0]
    b = np.r_[0.0, u1, np.linspace(2 * u1, 1.0 - 2 * u1, 13), 1.0 - u1, 1.0]
    u, vv = np.meshgrid(a, b)
    edge = np.minimum(w * np.minimum(u, 1.0 - u), length * np.minimum(vv, 1.0 - vv))
    depth = np.minimum(1.0, edge / 0.027)
    offset = 0.007 * np.sin(u * pi) * np.sin(vv * pi) - 0.038 * (1.0 - depth) ** 2
    r = radius + offset
    angle = (u - 0.5) * width
    obj = surface(
        r * np.sin(angle),
        r * np.cos(angle),
        (vv - 0.5) * length,
        uv=np.stack((u, vv), axis=-1),
        flip=True,
    )
    obj.data[:, 8] = (0.579 + 0.421 * depth).ravel()
    return obj


def lagging(s, m, r, width, count):
    # The golden wrap follows a genuinely wrinkled cylindrical chart.
    # Bunches repeat only every fourth strip, with a folded tape at the join.
    a = tau / count
    length = a * r - 0.021
    disk(s, m, r - 0.027, width, honey, 96)
    for k in range(4):
        x, y, z = pleats(length, width, k + 24)
        theta = x / r
        obj = surface(
            (r + z) * np.sin(theta),
            (r + z) * np.cos(theta),
            y,
            uv=np.stack((x, y), axis=-1),
            flip=True,
        )
        s.add(obj, v([m @ Z(-j * a) for j in range(k, count, 4)]), kapton)
    seams = v([shell(m, (j + 0.5) * a, r, 0.0) for j in range(count)])
    box(s, seams, 0.037, width, 0.057, gilt)
    for sign in (-1, 1):
        cap = m @ T(0.0, 0.0, sign * 0.5 * (width - 0.022))
        disk(s, cap, r + 0.021, 0.047, bronze, 96)
        disk(s, cap @ T(0.0, 0.0, sign * 0.031), r + 0.019, 0.019, satin, 96)
        screws(s, seams @ T(0.0, sign * (width * 0.5 - 0.067), 0.031), 0.017, graphite)


def adapter(s, m):
    # At the node the two radial pressure hulls come very close. Neck down
    # the axial lab for the first metre so its first full-diameter shield
    # clears the roof of the transverse unit even at the lowest azimuth.
    profile = [
        (0.0, 0.0),
        (1.443, 0.0),
        (1.443, 0.471),
        (1.51, 0.611),
        (1.601, 0.837),
        (1.719, 1.019),
        (1.941, 1.233),
        (2.027, 1.371),
        (2.027, 1.507),
        (0.0, 1.507),
    ]
    s.add(lathe(profile, 72), m @ X(pi * 0.5), alloy)
    for r, z, d, coat in [
        (1.469, 0.274, 0.091, iron),
        (1.494, 0.413, 0.094, dural),
        (1.495, 0.521, 0.063, graphite),
        (1.751, 1.011, 0.073, iron),
        (1.841, 1.074, 0.039, gilt),
        (2.033, 1.32, 0.091, iron),
        (2.079, 1.419, 0.121, satin),
    ]:
        disk(s, m @ T(0.0, 0.0, z), r, d, coat, 72)
    posts = v([m @ Z(j * tau / 16) for j in range(16)])
    rod(s, posts, [0.0, 1.421, 0.419], [0.0, 2.033, 1.453], 0.027, iron)
    bolts(s, m @ T(0.0, 0.0, 0.351), 1.457, 16, 0.037, indium)


def endcap(s, m, r):
    # Shallow spun dome beyond the feed-through at the utility cylinder's
    # inboard end. It encloses the radial transfer collar on the far side.
    a = np.linspace(0.0, pi * 0.5, 17)
    spun = np.stack(((r - 0.051) * np.sin(a), 0.023 - 1.493 * np.cos(a)), axis=1)
    s.add(lathe(spun, 56, smoothness=True), m @ X(pi * 0.5), grey)
    disk(s, m @ T(0.0, 0.0, -0.091), r - 0.037, 0.127, alloy, 56)
    disk(s, m @ T(0.0, 0.0, -0.173), r - 0.031, 0.043, iron, 56)


def skin(s, m, r, length, front):
    # Pressure vessel, service plenum and outer meteoroid shields.
    if front:
        adapter(s, m)
        m = m @ T(0.0, 0.0, 1.491)
        length -= 1.491
    else:
        endcap(s, m, r)
    start = 0.251
    end = length - (0.901 if front else 0.73)
    n = 16
    pitch = tau / n
    count = 3 if front else 4
    span = (end - start) / count
    disk(s, m @ T(0.0, 0.0, 0.5 * length), r - 0.071, length, graphite, 96)
    disk(s, m @ T(0.0, 0.0, 0.131), r - 0.024, 0.237, alloy, 96)
    shield = whipple(r, pitch - 0.016, span - 0.086)
    for j in range(count):
        z = start + (j + 0.5) * span
        panels = v([m @ T(0.0, 0.0, z) @ Z(-i * pitch) for i in range(n)])
        s.add(shield, panels, porcelain if j % 3 == 1 else chalk)
    for j in range(count + 1):
        t = m @ T(0.0, 0.0, start + span * j)
        disk(s, t, r - 0.014, 0.086, iron, 96)
        disk(s, t, r + 0.017, 0.039, alloy, 96)
        if j == count or j == 0:
            disk(s, t, r + 0.034, 0.077, satin, 96)
            offsets = v([t @ Z(i * pitch) @ T(0.0, r + 0.04) for i in range(n)])
            box(s, offsets, 0.086, 0.051, 0.157, dural)
    # A packed collar up against the bolted end casting.
    z0 = length - 0.217
    lagging(s, m @ T(0.0, 0.0, 0.5 * (end + z0)), r - 0.043, z0 - end - 0.111, 16)
    for h, outer, d, col in [
        (z0, r - 0.037, 0.117, iron),
        (z0 + 0.077, r + 0.017, 0.051, satin),
        (z0 + 0.151, r - 0.007, 0.116, grey),
        (length, r - 0.086, 0.077, alloy),
    ]:
        disk(s, m @ T(0.0, 0.0, h), outer, d, col, 96)
    bolts(s, m @ T(0.0, 0.0, length + 0.041), r - 0.193, 48, 0.023, satin)
    for a0 in (0.5, 2.5, 4.5, 6.5) if front else (-0.5, -2.5, -4.5, -6.5):
        for j in range(count):
            angle = a0 * pitch
            z = start + span * (j + 0.5)
            t = shell(m, angle, r + 0.01, z)
            # Lapped blisters enclose the circumferential wiring.
            box(s, t, 0.107, span - 0.213, 0.047, grey)
            box(s, t @ T(0.0, 0.0, 0.021), 0.081, span - 0.267, 0.039, alloy)
            if not front and a0 in (-4.5, -2.5):
                continue
            for sign in (-1, 1):
                u = t @ T(0.0, sign * span * 0.213, 0.044) @ Z(pi * 0.5)
                gait(s, u, min(0.89, 0.37 * span), 0.094, 0.019, indigo)
    # A pair of uninterrupted fluid feeds with insulating collars.
    a = 1.47 * pitch if front else -5.51 * pitch
    t = shell(m, a, r + 0.081, (end + start) * 0.5)
    size = end - start - 0.127
    pair = t @ line(2, 0.097)
    rod(s, pair, [0.0, -size * 0.5, 0.0], [0.0, size * 0.5, 0.0], 0.037, dural, 12)
    clamps = chain_m(t, Z(pi * 0.5) @ line(count * 3, size / (count * 3 - 1)))
    box(s, clamps @ T(0.0, 0.0, -0.041), 0.047, 0.236, 0.127, iron)
    box(s, clamps @ T(0.0, 0.0, 0.041), 0.033, 0.207, 0.026, gilt)


def manifold(s, m, w, h):
    # External pump valve plate and service connections, mounted on bosses.
    box(s, m, w, h, 0.107, iron, 0.037)
    box(s, m @ T(0.0, 0.0, 0.064), w - 0.037, h - 0.041, 0.051, grey, 0.037)
    t = m @ T(0.0, 0.0, 0.093)
    caps = chain_m(t @ line(2, w - 0.094), Z(pi * 0.5) @ line(3, (h - 0.127) * 0.5))
    screws(s, caps, 0.017, dural)
    for side in (-1, 1):
        x = side * w * 0.197
        for sign in (-1, 1):
            feed(s, t @ T(x, sign * 0.293 * h), 0.039)
        pipe(
            s,
            t,
            [
                (x, -0.293 * h, 0.019),
                (x, -0.291 * h, 0.118),
                (x + 0.021 * side, 0.0, 0.17),
                (x, 0.29 * h, 0.119),
                (x, 0.293 * h, 0.019),
            ],
            0.023,
            bronze if side < 0 else seal,
            8,
            2,
        )


def sampling_port(s, m):
    # Radial sample transfer aperture. Keep the centre of the glazing well
    # behind the lip of the detachable pressure plate.
    disk(s, m @ T(0.0, 0.0, -0.017), 0.434, 0.209, iron, 44, 0.047)
    disk(s, m @ T(0.0, 0.0, 0.057), 0.414, 0.107, dural, 44, 0.061)
    ring(s, m @ T(0.0, 0.0, 0.127), 0.221, 0.367, 0.057, grey, 48)
    ring(s, m @ T(0.0, 0.0, 0.139), 0.214, 0.274, 0.087, graphite, 52)
    ring(s, m @ T(0.0, 0.0, 0.174), 0.216, 0.247, 0.037, indium, 48)
    disk(s, m @ T(0.0, 0.0, 0.127), 0.221, 0.021, black, 44)
    disk(s, m @ T(0.0, 0.0, 0.139), 0.193, 0.009, glass, 44)
    bolts(s, m @ T(0.0, 0.0, 0.159), 0.317, 12, 0.019, iron)
    for k in (-1, 1):
        t = m @ T(0.0, 0.381 * k, 0.093)
        box(s, t, 0.217, 0.081, 0.139, alloy, 0.073)
        rod(s, t, [-0.139, 0.0, 0.073], [0.139, 0.0, 0.073], 0.031, indium, 12)
        box(s, t @ T(0.0, -k * 0.084, 0.073), 0.047, 0.139, 0.047, dural)


def shielded_pack(s, m, n, age):
    # Freon heat rejection plate and a protected valve assembly, with
    # physical radiator blades and a standoff cradle behind the foil.
    width = 0.644
    h = n * 0.121 + 0.171
    box(s, m, width, h, 0.211, alloy, 0.047)
    box(s, m @ T(0.0, 0.0, 0.091), width - 0.039, h - 0.037, 0.143, iron, 0.041)
    t = m @ T(0.0, -0.091, 0.161)
    box(s, t, 0.579, h - 0.261, 0.117, carbon, 0.041)
    blades = t @ Z(pi * 0.5) @ line(n - 1, 0.121) @ Z(-pi * 0.5)
    box(s, blades @ T(0.0, 0.0, 0.087) @ X(-0.29), 0.526, 0.097, 0.077, grey, 0.021)
    for k in (-1, 1):
        p = t @ T(k * 0.291, 0.0, 0.079)
        box(s, p, 0.057, h - 0.261, 0.119, dural)
        screws(s, p @ T(0.0, 0.0, 0.063) @ Z(pi * 0.5) @ line(4, (h - 0.347) / 3), 0.017, iron)
    cap = m @ T(0.0, h * 0.5 - 0.093, 0.237)
    wrap(s, cap, 0.517, 0.169, kapton if age % 2 else mirrored, age)
    graft = m @ T(0.219, -h * 0.5 - 0.127, 0.071)
    box(s, graft, 0.167, 0.241, 0.179, iron)
    feed(s, graft @ T(0.0, 0.0, 0.091), 0.057)
    pipe(
        s,
        graft,
        [
            (0.0, 0.0, 0.127),
            (-0.071, -0.011, 0.211),
            (-0.219, -0.047, 0.217),
            (-0.391, -0.011, 0.179),
            (-0.417, 0.237, 0.091),
        ],
        0.03,
        graphite,
        8,
        2,
    )


def axial_bundle(s, m, r, az, z0, z1):
    # Braided feed pipes pass over each pressure ring in individual saddles.
    n = int(ceil((z1 - z0) / 0.609)) + 1
    mounts = v([shell(m, az, r + 0.043, z) for z in np.linspace(z0, z1, n)])
    box(s, mounts, 0.231, 0.081, 0.091, iron, 0.047)
    box(s, mounts @ T(0.0, 0.0, 0.114), 0.183, 0.041, 0.039, satin, 0.037)
    for j in range(3):
        q = az + 0.051 * (j - 1) / r
        pts = []
        for z, offset in [
            (z0 - 0.176, 0.0),
            (z0 - 0.074, 0.079),
            (z0, 0.121),
            (z0 + 0.241, 0.114),
            (z1 - 0.193, 0.114),
            (z1, 0.121),
            (z1 + 0.074, 0.076),
            (z1 + 0.211, 0.0),
        ]:
            p = shell(m, q, r + offset, z)
            pts.append(p[:3, 3])
        pipe(s, I, pts, 0.024, (dural, bronze, alloy)[j], 10, 5)


def clamp_belt(s, m, r, z):
    # A segmented circumferential cable. Using a real arc rather than a
    # circular decal preserves the occlusion of the pins on the underside.
    angles = np.linspace(-2.87, -0.57, 37)
    for sign in (-1, 1):
        radius = r + 0.074
        pts = np.stack(
            (radius * np.sin(angles), radius * np.cos(angles), angles * 0.0 + z + 0.049 * sign),
            axis=-1,
        )
        s.add(ribbon(pts, 0.027, 9), m, alloy if sign > 0 else gilt)
    links = v([shell(m, a, r + 0.017, z) for a in angles[::4]])
    box(s, links, 0.061, 0.191, 0.159, iron, 0.043)
    box(s, links @ T(0.0, 0.0, 0.091), 0.089, 0.227, 0.029, satin, 0.031)
    screws(s, chain_m(links @ T(0.0, 0.0, 0.109), Z(pi * 0.5) @ line(2, 0.159)), 0.013, graphite)


def utility(s):
    # Exterior bay. Leave a clear annulus around the EVA arm at x=9.451.
    m = CARRIER
    r = AIR_RADIUS
    for z in (2.107, 5.313, 10.511):
        manifold(s, shell(m, -1.513, r + 0.029, z), 0.453, 0.731)
    for azimuth, z in ((-1.397, 3.737), (-1.273, 6.733)):
        sampling_port(s, shell(m, azimuth, r + 0.013, z))
    for angle, z, count, age in [
        (-0.796, 4.291, 8, 41),
        (-2.417, 7.143, 9, 47),
        (-0.711, 8.981, 7, 48),
        (-2.371, 3.719, 7, 49),
    ]:
        shielded_pack(s, shell(m, angle, r + 0.013, z), count, age)
    axial_bundle(s, m, r, -1.903, 0.731, 8.277)
    axial_bundle(s, m, r, -0.491, 5.817, 10.637)
    for z in (2.941, 5.631, 8.337, 10.991):
        clamp_belt(s, m, r, z)
    # Smaller inspection panel immediately aft of the manipulator flange.
    p = shell(m, -1.373, r + 0.013, 7.777)
    box(s, p, 0.627, 0.713, 0.107, iron, 0.047)
    box(s, p @ T(0.0, 0.0, 0.053), 0.569, 0.631, 0.079, grey, 0.031)
    gate = p @ T(0.0, 0.0, 0.091)
    for k in (-1, 1):
        screws(s, gate @ T(k * 0.236, 0.0, 0.007) @ Z(pi * 0.5) @ line(4, 0.167), 0.013, iron)
    box(s, gate, 0.261, 0.271, 0.039, iron, 0.057)
    box(
        s,
        gate @ Z(pi * 0.5) @ line(5, 0.047) @ Z(-pi * 0.5) @ T(0.0, 0.0, 0.033),
        0.217,
        0.023,
        0.027,
        dural,
    )


def cylinders(s):
    skin(s, SCIENCE, LAB_RADIUS, LAB_LENGTH, True)
    observatory(s, SCIENCE @ T(0.0, 0.0, LAB_LENGTH), LAB_RADIUS)
    for angle, z in [(1.491, 2.637), (2.316, 6.217), (0.714, 5.391)]:
        m = shell(SCIENCE, angle, LAB_RADIUS + 0.041, z)
        manifold(s, m, 0.617, 0.794)
    skin(s, CARRIER, AIR_RADIUS, AIR_LENGTH, False)
    utility(s)
    axial_bundle(s, SCIENCE, LAB_RADIUS, 1.103, 1.827, 6.473)
    shielded_pack(s, shell(SCIENCE, 1.884, LAB_RADIUS + 0.019, 5.531), 7, 36)
    # A radial transfer tunnel and the orthogonal bulkhead under the frame.
    t = STATION @ T(0.0, -1.631, 1.67) @ X(pi * 0.5)
    disk(s, t, 0.967, 3.291, alloy)
    for j in (-1, 1):
        disk(s, t @ T(0.0, 0.0, j * 0.697), 1.057, 0.207, grey)
        disk(s, t @ T(0.0, 0.0, j * 0.849), 1.09, 0.093, dural)
    m = CARRIER @ T(0.0, 0.0, AIR_LENGTH)
    disk(s, m @ T(0.0, 0.0, 0.107), 1.357, 0.211, alloy)
    disk(s, m @ T(0.0, 0.0, 0.297), 1.181, 0.217, porcelain)
    ring(s, m @ T(0.0, 0.0, 0.431), 0.891, 1.183, 0.167, iron)
    ring(s, m @ T(0.0, 0.0, 0.611), 0.903, 1.114, 0.187, dural)
    disk(s, m @ T(0.0, 0.0, 0.563), 0.847, 0.093, graphite)
    bolts(s, m @ T(0.0, 0.0, 0.707), 1.013, 24, 0.033, alloy)

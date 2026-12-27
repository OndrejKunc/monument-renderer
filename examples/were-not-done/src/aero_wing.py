"""Double-delta wing, segmented leading edge, body flap and canted rudders."""

from aero_skin import *


# Distance to centreline, leading station, trailing station, waterline,
# section half depth and camber. The inboard chine lands within the keel.
STATIONS = v(
    [
        (0.591, 7.281, -7.991, -0.911, 0.493, 0.111),
        (1.479, 6.014, -8.006, -0.913, 0.503, 0.163),
        (1.994, 4.709, -8.071, -0.917, 0.477, 0.187),
        (2.483, 2.966, -8.117, -0.913, 0.433, 0.196),
        (3.156, 0.737, -8.141, -0.864, 0.37, 0.187),
        (3.759, -0.751, -8.151, -0.793, 0.317, 0.167),
        (4.477, -1.771, -8.144, -0.711, 0.274, 0.14),
        (5.763, -3.381, -8.124, -0.557, 0.203, 0.096),
        (6.773, -4.607, -8.063, -0.416, 0.139, 0.054),
        (7.268, -5.241, -7.997, -0.329, 0.117, 0.034),
        (7.478, -5.603, -7.893, -0.254, 0.099, 0.026),
    ]
)
SURFACE = PchipInterpolator(STATIONS[:, 0], STATIONS[:, 1:], axis=0)
ROOT_X = float(STATIONS[0, 0])
TIP_X = float(STATIONS[-1, 0])


def profile(x):
    # Closed trailing edge, elliptical nose and maximum section near 30%.
    a = np.clip(x, 0.0, 1.0)
    return 10.0 * (0.2969 * np.sqrt(a) + a * (-0.126 + a * (-0.3516 + a * (0.2843 - 0.1036 * a))))


def plan(x, z, k=1.0, face=1.0, lift=0.0):
    lead, back, cy, depth, crown = np.moveaxis(SURFACE(x), -1, 0)
    chord = (lead - z) / (lead - back)
    curve = cy + crown * 4.0 * chord * (1.0 - chord)
    section = 0.014 + depth * profile(chord)
    y = curve + face * (lift + section)
    return np.stack(np.broadcast_arrays(x * k, y, z), axis=-1)


def leading(x):
    return SURFACE(x)[..., 0]


def trailing(x):
    return SURFACE(x)[..., 1]


def breakline(x):
    return -6.446 - 0.122 * (x - 1.49)


def lip(x):
    return leading(x) - 0.187 - 0.0373 * (leading(x) - trailing(x))


def upper(s, k):
    x = np.linspace(ROOT_X, TIP_X, 184)[None, :]
    front = leading(x)
    split = lip(x)
    back = breakline(x) + 0.01391
    for side in (-1, 1):
        for start, end, coat, n in [
            (front, split, carbon, 18),
            (split, back, blanket if side > 0 else belly, 123),
        ]:
            t = np.linspace(0.0, 1.0, n)[:, None]
            if coat == carbon:
                t = t * t
                lengths = chain(np.stack((x[0], front[0]), axis=-1))[None, :]
            z = mix(start, end, t)
            pos = plan(x, z, k, side)
            s.add(patch(pos, lengths if coat == carbon else x, z), I, coat)
        path = plan(x[0], split[0], k, side, 0.0017)
        s.pipe(path, 0.0093, graphite, 8)
        # Wing skin span joints change direction at the crank. The rivet
        # line on the access strips sits directly on the loft.
        for x0 in (2.357, 3.588, 4.421, 5.697, 6.632, 7.301):
            z = np.linspace(lip(x0) - 0.014, breakline(x0) + 0.017, 72)
            path = plan(x0, z, k, side, 0.0027)
            s.pipe(path, 0.0064, graphite, 7)
            line = plan(x0 + 0.027, z[::2], k, side, 0.0033)
            s.add(ball(8, 4), series(line) @ S(0.0057, 0.0034, 0.0057), brushed)
        for j in range(2):
            z = np.linspace(-2.914 - j * 0.71, -3.117 - j * 0.913, 41)
            path = plan(np.linspace(2.381, 4.827, 41), z, k, side, 0.0026)
            s.pipe(path, 0.0059, capsule, n=7)
    # Continuous joint faces where the pressure skin meets the elevons.
    a = np.linspace(-1.0, 1.0, 7)[:, None]
    s.add(patch(plan(x, front, k, a), x, a * 0.057), I, edgecap)
    s.add(patch(plan(x, back, k, a), x, a * 0.117), I, graphite)
    for j in range(1, 19):
        t = np.linspace(0.0, 1.0, 14)
        x0 = np.interp(j * lengths.max() / 19.0, lengths[0], x[0])
        z = mix(leading(x0), lip(x0), t * t)
        p0 = plan(x0, z, k, 1.0, 0.0028)
        p1 = plan(x0, z, k, -1.0, 0.0028)
        p = np.concatenate([p0[::-1], p1])
        s.pipe(p, 0.0071, seal, n=7)
    # Smooth tip fairing and navigation light. +X is port when viewed from
    # behind along +Z in this right-handed frame.
    z = np.linspace(leading(TIP_X), breakline(TIP_X) + 0.01391, 68)[None, :]
    p = plan(TIP_X, z, k, np.linspace(-1.0, 1.0, 13)[:, None])
    s.add(patch(p, *grid_chart(p)), I, graphite)
    q = plan(TIP_X, leading(TIP_X) - 0.331, k, 0.0)
    m = T(q) @ Y(k * pi / 2.0)
    s.add(ball(40, 20), m @ S(0.364, 0.116, 0.071), edgecap)
    s.add(ball(32, 16), m @ T(0.0, 0.0, 0.036) @ S(0.253, 0.087, 0.063), seal)
    s.add(
        ball(32, 16), m @ T(0.0, 0.0, 0.061) @ S(0.153, 0.069, 0.049), port if k > 0 else starboard
    )
    # Thermal-resistant paint applied between the leading edge and the
    # hinge. The stripe follows both contours without bridging a control gap.
    u, w = rounded_uv(0.026, 0.023, 23, 39, 5)
    for lower, higher, skin in [(5.731, 6.266, naval), (6.317, 6.431, dorado)]:
        xx = mix(lower, higher, u) - 0.246 * w
        zz = mix(lip(xx) - 0.017, breakline(xx) + 0.027, w)
        s.add(patch(plan(xx, zz, k, 1.0, 0.0081), xx, zz), I, skin)
    # Four maintenance covers and their quarter-turn fasteners.
    u, vv = oval(0.093, 0.116, 14, 9)
    for pos0, z0 in ((2.73, -1.817), (2.863, -4.927), (4.923, -4.61), (6.736, -6.183)):
        for f, d, surf in [(1.0, 0.0047, graphite), (0.947, 0.0083, cowl)]:
            xx = pos0 + u * 0.36 * f
            zz = z0 + vv * 0.486 * f
            s.add(patch(plan(xx, zz, k, 1.0, d), xx, zz), I, surf)
        for sx in (-1, 1):
            for sz in (-1, 1):
                q = plan(pos0 + sx * 0.134, z0 + sz * 0.191, k, 1.0, 0.0113)
                screw(s, T(q) @ X(-pi / 2.0), 0.0097, graphite, 10)


def control_phase(c, flight):
    if flight:
        return 0.0
    return 0.29 + 0.71 * quint((c.t - 108.741) / 1.871)


def elevons(s, k, flight):
    # True control gaps. The two outboard surfaces and the inboard surface
    # rotate about independent measured hinge lines. The fin base is fixed.
    spans = [
        (ROOT_X, 1.932, 0.0),
        (1.953, 3.604, 0.117),
        (3.623, 4.337, 0.0),
        (4.359, 6.027, 0.149),
        (6.049, 7.296, 0.136),
        (7.318, TIP_X, 0.0),
    ]
    for j, (lo, hi, deflection) in enumerate(spans):

        def hinge_position(x):
            return plan(x, breakline(x), k, 0.0)

        a, b = hinge_position(lo), hinge_position(hi)

        def move(c, p=a, q=b, swing=deflection):
            return hinge(p, q, -k * swing * control_phase(c, flight))

        if deflection and not flight:
            gid = s.group(move)
            s.under(gid)
        x = np.linspace(lo, hi, 57)[None, :]
        t = np.linspace(0.0, 1.0, 26)[:, None]
        z = mix(breakline(x) - 0.01389, trailing(x), t)
        for face, coat in [(-1.0, flap), (1.0, shingle)]:
            p = plan(x, z, k, face)
            s.add(patch(p, x, z), I, coat)
            s.pipe(p[-1], 0.017, edgecap, 8)
            s.pipe(p[0], 0.011, graphite, 8)
        a0 = np.linspace(-1.0, 1.0, 7)[:, None]
        for x0 in (lo, hi):
            zz = np.linspace(breakline(x0) - 0.01389, trailing(x0), 28)[None, :]
            s.add(patch(plan(x0, zz, k, a0), zz, a0 * 0.147), I, graphite)
        for zz in (breakline(x) - 0.01389, trailing(x)):
            s.add(patch(plan(x, zz, k, a0), x, a0 * 0.117), I, edgecap)
        if deflection:
            # Hinge barrels and a low-profile fairing draped around each
            # actuator. The fixed actuator support stays on the wing.
            for x0 in np.linspace(lo + 0.196, hi - 0.196, 3):
                p = hinge_position(x0)
                metal0 = frame3(p, (1.0, 0.117, -0.123), (0.0, 1.0, 0.0))
                s.add(drum(24, 0.07), metal0 @ X(pi / 2.0) @ S(0.109, 0.246, 0.109), titanium)
                for side in (-1, 1):
                    s.add(
                        drum(24, 0.027),
                        metal0 @ T(0.0, 0.0, side * 0.091) @ X(pi / 2.0) @ S(0.118, 0.031, 0.118),
                        graphite,
                    )
            s.add(
                ball(34, 14),
                T(hinge_position(0.5 * (lo + hi)))
                @ T(0.0, -0.116, -0.317)
                @ S(0.087, 0.097, 0.482),
                edgecap,
            )
        if deflection and not flight:
            s.under(s.transforms[gid][0])
        if deflection:
            x0 = (lo + hi) * 0.5
            z0 = breakline(x0) + 0.276
            m = T(plan(x0, z0, k, -1.0))
            s.add(ball(28, 16), m @ S(0.094, 0.113, 0.44), carbon)
            s.add(
                drum(18, 0.034),
                m @ T(0.0, -0.044, -0.312) @ X(pi * 0.5) @ S(0.057, 0.317, 0.057),
                brushed,
            )


def finpos(t, z, k, face=1.0, off=0.0):
    lead = -3.867 - 3.114 * t + 0.231 * t * t
    back = -7.971 - 0.472 * t
    x = 4.014 + 1.463 * t
    y = -0.661 + 4.287 * t
    a = (lead - z) / (lead - back)
    half = (0.171 - 0.097 * t) * profile(a) + 0.008
    # The shell thickness is measured along the canted normal.
    d = face * (off + half)
    return np.stack(np.broadcast_arrays(k * (x + 0.946 * d), y - 0.323 * d, z), axis=-1)


def fin_front(t):
    return -3.867 - 3.114 * t + 0.231 * t * t


def fin_hinge(t):
    return -7.026 - 1.039 * t


def fin_back(t):
    return -7.971 - 0.472 * t


def rudder(s, k, flight):
    t = np.linspace(0.0, 1.0, 104)[:, None]
    leading = fin_front(t)
    mid = fin_hinge(t)
    metal_lip = leading - 0.164
    for side in (-1, 1):
        for start, end, coat in [(leading, metal_lip, edgecap), (metal_lip, mid + 0.014, shingle)]:
            f = np.linspace(0.0, 1.0, 33)[None, :]
            z = mix(start, end, f * f if coat == edgecap else f)
            p = finpos(t, z, k, side)
            uv = grid_chart(p) if coat == edgecap else (z, t * 4.371)
            s.add(patch(p, *uv), I, coat)
        # The blue fills the upper part of the tail. The pale ceramic heel
        # follows an oblique line above the elevon hinge.
        t0 = np.linspace(0.0, 1.0, 74)[:, None]
        u = np.linspace(0.0, 1.0, 41)[None, :]
        tt = mix(0.147 + 0.057 * u, 0.971, t0)
        zz = mix(fin_front(tt) - 0.169, fin_hinge(tt) + 0.017, u)
        s.add(patch(finpos(tt, zz, k, side, 0.0061), zz, tt * 4.371), I, naval)
        for low, high, coat in [(0.786, 0.818, dorado), (0.839, 0.847, paleprint)]:
            tt = mix(low, high, u.T)
            zz = mix(fin_front(tt) - 0.179, fin_hinge(tt) + 0.018, u)
            s.add(patch(finpos(tt, zz, k, side, 0.0113), zz, tt * 4.371), I, coat)
        # Twelve independent stars lie on the true foil, parallel to the
        # local fin chord in both views. The opposite face reads upright.
        for j in range(12):
            q = tau * j / 12.0
            zc = -6.126 - k * side * 0.531 * sin(q)
            yc = 1.409 + 0.531 * cos(q)
            a = tau * np.arange(10) / 10.0
            rr = 0.101 * np.where(np.arange(10) % 2, 0.381966, 1.0)
            z0 = np.r_[zc, zc - k * side * rr * np.sin(a)]
            t0 = (np.r_[yc, yc + rr * np.cos(a)] + 0.661) / 4.287
            pos = finpos(t0, z0, k, side, 0.0131)
            ids = [[0, i + 1, (i + 1) % 10 + 1] for i in range(10)]
            s.add(Shape(pos, ids), I, dorado)
        for z in [mid + 0.0131, metal_lip]:
            s.pipe(finpos(t, z, k, side, 0.0033)[:, 0], 0.012, graphite, n=7)
    a0 = np.linspace(-1.0, 1.0, 8)[None, :]
    for z in (leading, mid + 0.014):
        p = finpos(t, z, k, a0)
        s.add(patch(p, *grid_chart(p)), I, graphite)
    for y in (0.0, 1.0):
        zz = np.linspace(fin_front(y), fin_hinge(y) + 0.014, 42)[:, None]
        p = finpos(y, zz, k, a0)
        s.add(patch(p, *grid_chart(p)), I, graphite)
    # Root fillet with two radii and an inspection foot.
    m = T(k * 4.027, -0.579, -5.966) @ Z(-k * 0.33)
    s.add(ball(48, 22), m @ S(0.331, 0.281, 2.08), ceramic)
    s.add(ball(46, 20), m @ T(0.0, 0.101, 0.027) @ S(0.221, 0.281, 1.871), shingle)
    # Rudder, balanced horn and protected bellcrank.
    top = finpos(0.997, fin_hinge(0.997), k, 0.0)
    foot = finpos(0.012, fin_hinge(0.012), k, 0.0)
    if not flight:
        g = s.group(lambda c: hinge(foot, top, k * 0.057 * control_phase(c, False)))
        s.under(g)
    f = np.linspace(0.0, 1.0, 19)[None, :]
    z = mix(mid - 0.014, fin_back(t), f)
    for side in (-1, 1):
        p = finpos(t, z, k, side)
        s.add(patch(p, z, t * 4.371), I, graphite)
        tt = np.linspace(0.173, 0.971, 71)[:, None]
        zz = mix(fin_hinge(tt) - 0.021, fin_back(tt) + 0.051, f)
        s.add(patch(finpos(tt, zz, k, side, 0.008), zz, tt * 4.371), I, naval_dark)
        for j in range(5):
            tt = 0.091 + j * 0.207
            m = T(finpos(tt, fin_hinge(tt), k, side, 0.014)) @ Z(-k * 0.335)
            s.add(cube(0.117), m @ S(0.044, 0.144, 0.123), titanium)
    for z in (mid - 0.014, fin_back(t)):
        p = finpos(t, z, k, a0)
        s.add(patch(p, *grid_chart(p)), I, edgecap)
    for y in (0.0, 1.0):
        zz = np.linspace(fin_hinge(y) - 0.014, fin_back(y), 27)[:, None]
        p = finpos(y, zz, k, a0)
        s.add(patch(p, *grid_chart(p)), I, edgecap)
    if not flight:
        s.under(s.transforms[g][0])
    x = finpos(0.997, -7.267, k, 0.0)
    s.add(ball(32, 14), T(x) @ S(0.081, 0.059, 0.157), graphite)
    s.add(ball(28, 12), T(x) @ T(0.0, 0.039) @ S(0.051, 0.053, 0.1), beacon)


def wing(s, k, flight):
    upper(s, k)
    elevons(s, k, flight)
    rudder(s, k, flight)

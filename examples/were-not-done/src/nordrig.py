"""The frigate's loose-footed canvas, yards, stays and blocks.
All lengths are in metres. The sails are lofted statically in their pressure
state; gusts only animate the unrestrained part of each cloth in the shader.
"""

from form import *

TAR = mat("231912", 0.032, 0.816, 0.0, 0.277)
ROPE = mat("765238", 0.041, 0.741, 0.0, 0.26)
FLAX = mat("b6925e", 0.0, 0.782, 0.0, 0.27)
TIMBER = mat("6b4025", 0.041, 0.621, 0.0, 0.45, 21)
PAINT = mat("232529", 0.097, 0.583, 0.0, 0.363, 21)
LINEN = mat("e0d1b3", 0.01, 0.851, 0.0, 0.36, 21)
BRASS = mat("c79147", 0.846, 0.381, 0.0, 0.371)
STOCK = mat("9b6b32", 0.147, 0.534, 0.0, 0.351, 21)
WAX = mat("e9c682", 0.019, 0.847, 0.0, 0.235)
# z, height of the topgallant yard, span of the lower yard, height of its foot.
MASTS = (
    (-13.17, 29.904, 14.61, 10.181),
    (0.61, 36.718, 19.614, 7.584),
    (14.128, 32.965, 17.716, 7.413),
)


def line(s, p, q, r=0.023, sag=0.071, hue=TAR, lod=True):
    if lod:
        f = np.linspace(0.0, 1.0, 11)
        u = mix(v(p), v(q), f[:, None])
        u[:, 1] -= 4.0 * sag * f * (1.0 - f)
        s.pipe(u, r, hue, 6)
    else:
        s.link(p, q, r, hue, 4)


def block(s, p, r=0.117):
    m = T(p)
    s.add(ball(11, 7), m @ S(r, 1.31 * r, r * 0.79), TIMBER)
    s.add(rim(0.113, 13, 5), m @ S(1.09 * r, 1.41 * r, 0.913 * r) @ X(pi / 2), TAR)
    s.add(drum(9, 0.0), m @ X(pi / 2.0) @ S(r * 0.31, 1.71 * r, r * 0.31), BRASS)


@lru_cache(None)
def stiff_hem(span, drop, flare, detail):
    # A catenary foot rises strongly over the deck. Reinforced corners at
    # either clew are pinned to the same point that the sheet uses.
    nx, ny = (131, 49) if detail else (41, 17)
    xx, yy = np.meshgrid(np.linspace(-1.0, 1.0, nx), np.linspace(0.0, 1.0, ny))
    d = 1.0 - yy
    belly = 1.0 - xx * xx
    top = np.sin(pi * d)
    diag = np.sin(47.0 * xx + 1.79 * np.cos(5.18 * d) + 3.71 * d)
    x = span * xx * (0.5 + flare * d - 0.017 * top)
    y = -drop * (d - 0.157 * d * belly)
    bias = np.sin(pi * d * (0.93 + 0.036 * xx))
    z = drop * (0.203 * bias * (0.521 + 0.479 * belly) + 0.121 * d * belly)
    z += drop * top * (0.0047 * diag + 0.0031 * np.cos(76.0 * xx - 5.184 * d))
    mesh = surface(x, y, z)
    xyz = np.stack([x, y, z], axis=-1)
    return mesh, xyz


def canvas(s, top, span, drop, flare, yaw, phase, detail, j, mode=0):
    root = s.parent
    m = Y(yaw) @ T(0.0, top, 0.348)
    # A lightly tapered spar and its black tarred tips.
    w = span * 0.591
    r = 0.077 + 0.0049 * span
    profile = [
        (0.0, -w),
        (0.48 * r, -w),
        (0.61 * r, -0.63 * w),
        (r, 0.0),
        (0.61 * r, 0.63 * w),
        (0.48 * r, w),
        (0.0, w),
    ]
    s.add(lathe(profile, 12 if detail else 7, smoothness=True), m @ Z(pi / 2.0), PAINT)
    mesh, p = stiff_hem(span, drop, flare, detail)
    # 111 uses the UV pressure fields. The mesh remains useful on its own
    # when viewing an unlit geometry prepass.
    s.add(
        mesh,
        m,
        mat("e7d5bb", 0.0, 0.828, 0.0, 0.0, 111, float(j), phase),
        extra=(span, drop, flare, mode),
    )

    def frame0(v0):
        return m[:3, :3] @ v(v0) + m[:3, 3]

    foot = p[0]
    if detail:
        ringpos = np.linspace(-0.493, 0.493, round(2.411 * span))
        x = ringpos * span
        radii = np.interp(np.abs(x), [0.0, w * 0.63, w], [1.09, 0.72, 0.56]) * r
        anchors = series(np.c_[x, 0.0 * x, 0.0 * x], radii)
        s.add(rim(0.122, 10, 5), m @ anchors @ Z(pi / 2.0), FLAX)
        s.add(ribbon(foot, 0.027, 6), m, ROPE)
        for k in (0, -1):
            s.add(ribbon(p[:, k, :], 0.029, 6), m, ROPE)
    arm = frame0((0.0, 0.0, 0.0))
    tips = []
    for side, k in ((-1, 0), (1, -1)):
        high = frame0((side * w, 0.0, 0.0))
        clew = frame0(foot[k])
        tips.append((high, clew))
        if detail:
            block(s, clew, 0.106)
            block(s, high, 0.091)
            s.add(
                drum(11, 0.0),
                m @ T(x=side * 0.937 * w) @ Z(pi / 2) @ S(0.743 * r, 0.185, 0.743 * r),
                STOCK,
            )
            s.add(
                drum(9, 0.0),
                m @ T(x=side * 0.91 * w) @ Z(pi / 2) @ S(0.721 * r, 0.12, 0.721 * r),
                TAR,
            )
    s.under(root)
    return tips


def running(s, location, h, width, low, preset, phase, detail):
    rat = (h - low) / 29.1
    # Top and bottom of each panel, with air showing between all three.
    tiers = [
        (low + 10.617 * rat, 10.617 * rat, width, 0.043),
        (low + 21.361 * rat, 8.739 * rat, width * 0.791, 0.084),
        (h, 5.493 * rat, width * 0.586, 0.081),
    ]
    lower = None
    for j, (top, drop, span, flare) in enumerate(tiers):
        yaw = -0.126 + 0.019 * j + 0.017 * preset
        here = canvas(s, top, span, drop, flare, yaw, phase + j * 0.671, detail, j)
        for k, (tip, clew) in enumerate(here):
            sign = 2 * k - 1
            if j == 0:
                dst = (sign * (3.92 - 0.433 * abs(preset - 1)), 5.077, -4.73)
                if preset == 0:
                    dst = (sign * 3.679, 6.351, -4.24)
                line(s, clew, dst, 0.037, 0.179, ROPE, detail)
                line(s, clew, (dst[0], dst[1] + 0.11, 4.316), 0.027, 0.149, TAR, detail)
            else:
                dst = lower[k][0]
                line(s, clew, dst, 0.029, 0.033, TAR, detail)
                if detail:
                    line(s, clew, v(dst) - v([0.161 * sign, 0.048, 0.0]), 0.022, 0.052, ROPE)
            # Lifts and braces go from a yardarm to the mast cap or to the
            # yard behind. Alternate light and dark rope for legible layers.
            lift = (0.0, min(h + 2.67, top + 3.1), -0.061)
            line(s, tip, lift, 0.031, 0.072, TAR, detail)
            if detail:
                line(s, tip, (0.0, lift[1] - 0.42, 0.0), 0.017, 0.128, ROPE)
            if preset:
                aft = MASTS[preset - 1]
                upper = min(aft[1] + 1.62, top + 1.758)
                dst = (0.0, upper, aft[0] - location)
            else:
                dst = (sign * 2.612, 6.407, -8.07)
            line(s, tip, dst, 0.023, 0.264, ROPE, detail)
        lower = here


def rig(s, preset, phase, detail):
    position, h, w, low = MASTS[preset]
    par = s.parent
    s.under(s.group(T(z=position)))
    root = s.parent
    cap = h + 3.117
    profile = [
        (0.421, 4.1),
        (0.381, 0.416 * h),
        (0.308, 0.668 * h),
        (0.261, 0.677 * h),
        (0.187, 0.911 * h),
        (0.12, h + 0.319),
        (0.076, cap),
        (0.0, cap + 0.19),
    ]
    s.add(lathe(profile, 18 if detail else 9, smoothness=True), I, TIMBER)
    for t in (0.281, 0.336, 0.387, 0.442, 0.492, 0.543, 0.616, 0.686, 0.739, 0.829, 0.931):
        rr = np.interp(t * h, [p[1] for p in profile], [p[0] for p in profile])
        s.cyl((0.0, t * h, 0.0), rr + 0.023, 0.171, PAINT, n=11, b=0.0)
    # Fighting tops and trestletrees, with actual shrouds, ratlines and
    # deadeyes terminating below the sheer.
    for t, r in ((0.565, 1.604), (0.829, 0.873)):
        y = h * t
        s.cyl((0.0, y, 0.0), r, 0.194, PAINT, n=15, b=0.012)
        s.cyl((0.0, y + 0.067, 0.0), r + 0.052, 0.036, STOCK, n=15, b=0.0)
        if detail:
            for a in range(10):
                end = (r * 0.953 * sin(a * tau / 10.0), y - 0.048, r * 0.953 * cos(a * tau / 10.0))
                s.link((0.0, y - 0.974, 0.0), end, 0.041, TAR, 5)
    for sign in (-1, 1):
        p = v([sign * 0.191, h * 0.578, 0.0])
        x = sign * (4.887 if preset == 1 else 4.131)
        deck = 4.26 if preset == 1 else (6.242 if preset == 0 else 4.85)
        stern = v([x, deck, -2.841])
        bow = v([x, deck, -0.036])
        for a in np.linspace(0.0, 1.0, 7):
            end = mix(stern, bow, a)
            s.link(p, end, 0.045, TAR, 6)
            if detail:
                block(s, end + v([0.0, 0.238, 0.0]))
                s.link(end, end + v([0.0, 0.713, 0.0]), 0.075, TIMBER, 6)
        for a in np.linspace(0.236, 0.967, 36 if detail else 13):
            s.link(mix(p, stern, a), mix(p, bow, a), 0.021, ROPE, 4)
        l0 = v([sign * 1.35, h * 0.565, 0.0])
        l1 = v([sign * 0.177, h * 0.857, 0.0])
        for dz in (-0.631, 0.0, 0.63):
            s.link(l1, l0 + v([0.0, 0.0, dz]), 0.027, TAR, 5)
        if detail:
            for a in np.linspace(0.117, 0.927, 21):
                base = mix(l1, l0, a)
                s.link(
                    base - v([0.0, 0.0, 0.63 * a]), base + v([0.0, 0.0, 0.63 * a]), 0.016, ROPE, 4
                )
        for y, dx, z in [(h, 0.81, -4.751), (h * 0.862, 1.0, -3.837), (h * 0.688, 0.93, -3.287)]:
            line(s, (0.0, y, 0.0), (x * dx, deck, z), 0.033, 0.031, TAR, detail)
    running(s, position, h, w, low, preset, phase, detail)
    if preset < 2:
        fwd = MASTS[preset + 1]
        for t in (0.917, 0.682):
            a = (0.0, t * h, 0.0)
            b = (0.0, 0.821 * t * fwd[1], fwd[0] - position)
            line(s, a, b, 0.032, 0.141, TAR, detail)
    if preset == 1:
        # A narrow, attached signal pennant.
        s.add(
            panel(53, 11),
            T(y=cap - 0.489) @ Y(-1.798) @ S(4.967, 0.932, 1.057),
            mat("8a2318", 0.0, 0.812, 0.0, 0.237, 107, 0.0, phase),
        )
    s.under(par)


def headsails(s, detail):
    # Two distinct triangles attached to independent stays. The tack, head
    # and clew are lofted in hull space, including the sheets at the clews.
    post = MASTS[-1][0]
    for j, (h, z0, z1, h0, h1) in enumerate(
        [(33.856, 34.561, 25.315, 11.031, 14.431), (28.861, 28.733, 19.732, 9.041, 11.914)]
    ):
        a = v([0.0, h, post])
        b = v([0.0, h0, z0])
        c = v([0.0, h1, z1])
        u, w = np.meshgrid(
            np.linspace(0.0, 1.0, 64 if detail else 17), np.linspace(0.0, 1.0, 88 if detail else 27)
        )
        m = u * (1.0 - w)
        bary = 1.0 - m - w
        p = m[:, :, None] * c + bary[:, :, None] * b + w[:, :, None] * a
        p[:, :, 0] += (m * bary * (1.0 - 0.461 * w)) * 8.36 + 1.86 * w * m
        p[:, :, 1] += 1.861 * bary * m
        s.add(
            surface(*np.moveaxis(p, -1, 0)),
            I,
            mat("e8dfc7", 0.011, 0.86, 0.0, 0.0, 111, 3.0, j * 0.37),
            extra=(z0 - z1, h - h0, 0.0, 1.0),
        )
        line(s, a, b, 0.039, 0.0, TAR, detail)
        line(s, c, (-3.71, 5.123, 18.16), 0.037, 0.169, ROPE, detail)
        if detail:
            s.pipe(p[:, -1, :], 0.033, TAR, 6)
            s.pipe(p[0], 0.029, ROPE, 6)
            block(s, c, 0.093)
            for x in np.linspace(0.0, 0.941, 24):
                anchor = mix(a, b, x)
                s.add(ball(7, 4), T(anchor) @ S(0.066, 0.077, 0.066), FLAX)


def hull_face(z):
    t = z / 23.58
    a = np.abs(t)
    top = 4.34 + 2.17 * a**3 + 0.47 * np.maximum(0.0, t) + 0.42 * np.maximum(0.0, -t)
    width = 5.443 * np.maximum(0.0, 1.0 - t**2) ** 0.668 + 0.13
    return width, top


def flank(s, z, side, detail):
    # The gunport lintels and iron straps lie tangent to the hull. A dark
    # return and the raised covers give each opening a physical depth.
    w, high = hull_face(z)
    t = 0.797
    r = w * sin(0.438 + 0.81 * t) ** 0.732
    y = -3.93 + (3.93 + high) * t
    dw = (hull_face(z + 0.061)[0] - hull_face(z - 0.061)[0]) / 0.122
    frames = series(np.c_[r * side, y, z], 1.0, side * (0.5 * pi + np.arctan(dw))) @ X(-0.172)
    s.add(cube(0.017, 1), frames @ T(z=0.073) @ S(0.906, 0.729, 0.203), PAINT)
    s.add(cube(0), frames @ T(z=0.18) @ S(0.734, 0.583, 0.016), mat("0c0b09", 0.017, 0.847))
    s.add(cube(0), frames @ T(0.0, 0.357, 0.33) @ X(-0.19) @ S(0.876, 0.071, 0.541), TIMBER)
    if detail:
        for x in (-0.359, 0.359):
            s.add(cube(0), frames @ T(x, 0.406, 0.33) @ X(-0.19) @ S(0.051, 0.031, 0.541), TAR)
            s.add(cube(0), frames @ T(x, -0.049, 0.216) @ S(0.031, 0.614, 0.071), STOCK)
        s.add(
            drum(11, 0),
            frames @ T(0.0, -0.055, 0.292) @ X(pi / 2.0) @ S(0.097, 0.234, 0.097),
            PAINT,
        )
        s.add(rim(0.141, 15, 7), frames @ T(0.0, -0.055, 0.412) @ X(pi / 2.0) @ S(0.104), TAR)


def bow_gear(s, detail):
    # Knee of the head, beakhead rails and gammoning. The two jibs land at
    # the outer end of the sprit and the band below the cap respectively.
    p = v([0.0, 4.96, 15.07])
    q = v([0.0, 11.154, 34.951])
    s.link(p, q, 0.218, TIMBER, 14)
    s.link(p - v([0.0, 0.173, 0.0]), mix(p, q, 0.81) - v([0.0, 0.173, 0.0]), 0.189, PAINT, 13)
    for k in (0.274, 0.311, 0.416, 0.474, 0.58, 0.699, 0.811, 0.844, 0.92, 0.986):
        s.link(mix(p, q, k - 0.007), mix(p, q, k + 0.007), 0.237, FLAX, 11)
    for side in (-1.0, 1.0):
        a = v([side * 1.41, 6.213, 21.32])
        up = v([side * 0.167, 8.314, 26.197])
        down = v([side * 0.167, 3.682, 23.171])
        f = np.linspace(0.0, 1.0, 32)[:, None]
        pt = (
            (1.0 - f) ** 2 * down
            + 2.0 * f * (1.0 - f) * v([side * 0.251, 6.41, 23.738])
            + f * f * up
        )
        s.pipe(pt, 0.157, STOCK, 9)
        for k, r in ((0.0, 0.073), (0.391, 0.067), (0.821, 0.091)):
            root = a + v([0.0, k, 0.0])
            end = up + v([0.0, -(1.0 - k) * 0.36, 0.0])
            rail = mix(root, end, f)
            rail[:, 1] -= 0.43 * np.sin(pi * f[:, 0])
            s.pipe(rail, r, BRASS, 8)
            if k == 0.0:
                s.link(rail[::4], rail[::4] + v([0.0, 0.859, 0.0]), 0.052, PAINT, 7)
        line(s, (side * 3.082, 5.928, 18.447), q, 0.037, 0.14, TAR, detail)
        line(s, (side * 2.761, 5.756, 19.53), mix(p, q, 0.866), 0.029, 0.073, ROPE, detail)
        if detail:
            # Fished anchor and two cathead tackles on each bow.
            upper = v([side * 4.76, 6.689, 16.05])
            s.beam((side * 2.43, 5.716, 15.296), upper, 0.263, 0.318, TIMBER)
            ring = upper - v([-0.062 * side, 0.747, 0.119])
            s.link(upper, ring, 0.054, ROPE)
            s.hoop(ring, 0.217, 0.048, TAR, Y(-side * 0.321) @ X(pi / 2), n=21)
            base = ring + v([side * 0.071, -2.476, -1.27])
            s.link(ring, base, 0.077, PAINT, n=9)
            x = np.linspace(-1.0, 1.0, 21)
            arch = np.tile(base, (len(x), 1))
            arch[:, 1] += x * x * 0.557
            arch[:, 2] += x * 1.144
            s.pipe(arch, 0.089, PAINT, n=9)
            for k in (0, -1):
                s.add(
                    ball(7, 4), T(arch[k]) @ X(0.69 if k else -0.69) @ S(0.119, 0.303, 0.163), TAR
                )
    for h, z, t in ((1.81, 22.68, 0.994), (2.39, 22.83, 0.819), (2.09, 23.09, 0.732)):
        line(s, (0.0, h, z), mix(p, q, t), 0.059, 0.063, TAR, detail)


def rail_coils(s, sign):
    """Belaying pins, tied figure-eights and the remaining fall of each line."""
    pegs = lathe(
        [
            (0.0, -0.181),
            (0.017, -0.181),
            (0.023, -0.163),
            (0.025, 0.073),
            (0.039, 0.086),
            (0.041, 0.121),
            (0.028, 0.171),
            (0.0, 0.184),
        ],
        16,
        smoothness=True,
    )
    s.box((2.816 * sign, 6.853, -16.332), (0.267, 0.096, 2.214), TIMBER)
    for k in (0, 4, 7):
        s.box((2.876 * sign, 6.623, -15.473 - 0.247 * k), (0.114, 0.466, 0.147), TIMBER)
    for k in range(8):
        x = 2.761 * sign
        z = -15.473 - 0.247 * k
        parent = T(x, 6.873, z)
        s.add(pegs, parent, STOCK)
        if k in (2, 6):
            continue
        color = FLAX if k in (1, 4, 7) else ROPE
        side = -sign
        top = v([x, 6.98, z])
        # First turn to the pin from the mizzen shrouds.
        heel = v([sign * 4.131, 6.242, MASTS[0][0] - 2.841])
        head = v([sign * 0.191, MASTS[0][1] * 0.578, MASTS[0][0]])
        lock = mix(heel, head, 0.162 + 0.054 * k)
        block(s, lock, 0.051)
        line(s, lock, top, 0.012, 0.037, ROPE, True)
        a = np.linspace(0.0, tau * 2.7, 66)
        sx = -sign * (0.063 - 0.039 * np.cos(2.0 * a) + 0.0047 * a)
        elem = np.c_[x + sx, 6.843 + 0.132 * np.cos(a), z + 0.066 * np.sin(2.0 * a)]
        s.pipe(elem, 0.012, color, 7)
        # Hanging fall, multiple turns sharing the top hitch.
        rg = np.random.default_rng(411 + k)
        d = rg.uniform(0.193, 0.292)
        a = np.linspace(0.0, tau * 4.0, 108)
        x0 = x + side * (0.139 + 0.0115 * a / tau + 0.039 * np.sin(0.43 * a))
        drop = 0.978 + 0.189 * np.sin(a * 0.317)
        pts = np.c_[
            x0,
            6.897 - d * (1.0 - np.cos(a)) * drop,
            z + 0.081 * np.sin(a) + 0.013 * np.sin(a * 0.313),
        ]
        pts[0] = elem[-1]
        s.pipe(pts, 0.011, color, 7)
        a = np.linspace(0.0, tau * 2.75, 60)
        s.pipe(
            np.c_[x + side * 0.176 + 0.064 * np.cos(a), 6.783 + 0.002 * a, z + 0.065 * np.sin(a)],
            0.009,
            ROPE,
            7,
        )


def deck_fall(s):
    # A Flemish coil at the foot of the rack, flat against the planks.
    a = np.linspace(0.0, tau * 7.0, 296)
    rr = 0.064 + 0.039 * a / tau
    pts = np.c_[-2.143 + rr * np.cos(a), 6.277 + 0.0016 * np.cos(5.41 * a), -16.0 + rr * np.sin(a)]
    pts = np.vstack(
        [
            pts,
            [-1.758, 6.277, -15.742],
            [-1.861, 6.277, -15.516],
            [-2.167, 6.277, -15.413],
            [-2.57, 6.301, -15.502],
            [-2.739, 6.819, -15.477],
        ]
    )
    s.pipe(pts, 0.018, ROPE, 9)


def signal_gear(s, detail):
    if not detail:
        return
    # Tackle leads to the tiller below the quarterdeck, rather than vanishing
    # behind a turning wheel.
    for sign in (-1.0, 1.0):
        v0 = (0.172 * sign, 7.564, -15.474)
        v1 = (0.41 * sign, 6.541, -15.376)
        v2 = (1.174 * sign, 6.345, -16.169)
        s.link(v0, v1, 0.038, ROPE, n=8)
        block(s, v1, 0.128)
        s.link(v1, v2, 0.032, TAR, n=8)
        block(s, v2, 0.105)
        s.link(v2, (1.187 * sign, 5.33, -16.173), 0.039, ROPE, n=9)
        rail_coils(s, sign)
        # Apertures edged with a chafe plate where the tiller line dives below.
        m = T(1.184 * sign, 6.262, -16.161)
        s.add(drum(24, 0.07), m @ S(0.142, 0.017, 0.142), TAR)
        s.add(wheel(0.819, 36), m @ S(0.163, 0.023, 0.163), BRASS)
    deck_fall(s)
    # The brass binnacle and glazed compass are set a little forward of the wheel.
    root = s.parent
    s.under(s.group(T(1.785, 6.252, -14.944) @ Y(-0.311)))
    s.add(
        lathe(
            [
                (0.336, 0.0),
                (0.337, 0.091),
                (0.243, 0.12),
                (0.221, 0.231),
                (0.18, 0.793),
                (0.21, 0.923),
                (0.326, 0.967),
                (0.326, 1.116),
                (0.294, 1.187),
            ],
            34,
        ),
        I,
        TIMBER,
    )
    for r, y in ((0.337, 0.098), (0.234, 0.211), (0.21, 0.914), (0.34, 1.031), (0.317, 1.141)):
        s.hoop((0.0, y, 0.0), r, 0.019, BRASS, n=36)
    s.cyl((0.0, 1.137, 0.0), 0.306, 0.061, BRASS, n=38)
    s.cyl((0.0, 1.17, 0.0), 0.28, 0.031, WAX, n=37)
    for j in range(32):
        m = T(y=1.189) @ Y(tau * j / 32.0) @ T(z=0.241)
        s.add(cube(0), m @ S(0.013, 0.006, 0.076 if j % 4 else 0.108), TAR)
    s.add(
        solid([(-0.027, 0.0), (0.0, 0.213), (0.027, 0.0), (0.0, -0.213)], 0.013),
        T(y=1.198) @ Y(-0.321) @ X(pi / 2.0),
        PAINT,
    )
    s.add(ball(13, 6), T(y=1.207) @ S(0.036), BRASS)
    s.under(root)


def boatswains(s):
    """The deck watch is partly sheltered by the high bulwarks."""
    # The central sightline from the wheel is open, as are both capstan leads.
    rg = np.random.default_rng(349)
    hull = mat("76482c", 0.0, 0.613, 0.0, 0.291, 21)
    skin = mat("b7825c", 0.0, 0.716, 0.0, 0.359)
    linen = mat("c2b297", 0.0, 0.871, 0.0, 0.381)
    jackets = [
        mat(t, 0.0, 0.867, 0.0, 0.291) for t in ("293341", "881f14", "66452f", "494a41", "313b52")
    ]
    stations = [(-1.0, z) for z in (-8.4, -5.7, -2.36, 3.54, 10.181, 14.33, 17.2)]
    stations += [
        (1.0, z) for z in (-8.91, -8.13, -5.51, -3.1, -0.38, 1.34, 6.1, 9.351, 11.842, 15.46, 18.05)
    ]
    for j, (d, z) in enumerate(stations):
        width, top = hull_face(z)
        h = rg.uniform(0.927, 1.08)
        x = d * (width - rg.uniform(0.792, 1.439))
        face = d * (rg.uniform(0.46, 2.1) if j % 3 else -0.513)
        m = T(x, top - 0.436, z) @ Y(face) @ S(h)
        cloth = jackets[j % len(jackets)]
        for sign in (-1.0, 1.0):
            s.add(
                ball(7, 4), m @ T(sign * 0.096, 0.417, 0.031 * sign) @ S(0.118, 0.459, 0.113), PAINT
            )
        front = m @ T(y=0.784) @ X(rg.uniform(0.018, 0.28))
        jacket = lathe(
            [(0.261, 0.0), (0.194, 0.247), (0.239, 0.474), (0.279, 0.539), (0.093, 0.661)],
            8,
            smoothness=True,
        )
        s.add(jacket, front @ S(1.0, 1.0, 0.693), cloth)
        s.add(drum(8, 0.0), front @ T(y=0.207) @ S(0.218, 0.091, 0.143), TAR)
        for sign in (-1.0, 1.0):
            offset = rg.uniform(-1.3, -0.24)
            arm = front @ T(0.252 * sign, 0.501, 0.0) @ X(offset)
            s.add(ball(8, 5), arm @ T(y=-0.162) @ S(0.079, 0.217, 0.087), cloth)
            limb = arm @ T(y=-0.333) @ X(-0.72)
            s.add(ball(8, 4), limb @ T(y=-0.134) @ S(0.066, 0.187, 0.068), linen)
            s.add(ball(7, 4), limb @ T(y=-0.311) @ S(0.048, 0.067, 0.053), skin)
        head = front @ T(0.0, 0.741, 0.018) @ Y(rg.uniform(-0.292, 0.292))
        s.add(ball(8, 6), head @ S(0.096, 0.153, 0.113), skin)
        s.add(ball(9, 5), head @ T(0.0, 0.027, -0.063) @ S(0.114, 0.129, 0.117), TAR)
        s.add(ball(9, 5), head @ T(y=0.113) @ S(0.138, 0.083, 0.149), PAINT if j % 2 else cloth)
        if j % 3 != 1:
            s.add(drum(11, 0), head @ T(y=0.093) @ S(0.191, 0.024, 0.193), PAINT)
    # Hatches, capped coamings, capstan, cordage and provisions.
    for z in (-6.89, 5.27, 8.61):
        width, top = hull_face(z)
        m = T(0.0, top - 0.276, z)
        s.add(cube(0.017, 1), m @ S(2.086, 0.352, 2.316), TIMBER)
        for k in range(-5, 6):
            s.add(cube(0), m @ T(x=k * 0.177, y=0.193) @ S(0.059, 0.057, 2.01), STOCK)
            s.add(cube(0), m @ T(z=k * 0.187, y=0.154) @ S(1.894, 0.091, 0.044), PAINT)
    barrel = lathe(
        [(0.0, 0.0), (0.339, 0.0), (0.417, 0.416), (0.34, 0.956), (0.0, 0.956)], 13, smoothness=True
    )
    for x, z in [
        (-2.486, 4.114),
        (-2.218, 5.007),
        (-3.1, 5.321),
        (2.941, 2.04),
        (2.601, 2.944),
        (-1.776, -6.727),
    ]:
        _, top = hull_face(z)
        m = T(x, top - 0.463, z)
        s.add(barrel, m, hull)
        for h, r in ((0.127, 0.37), (0.409, 0.417), (0.798, 0.364)):
            s.add(rim(0.043, 16, 5), m @ T(y=h) @ S(r), PAINT)

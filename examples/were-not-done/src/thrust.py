"""First-stage hardware for the fictional European carrier. Metres.
The exit diameter and centre planes are the same ones used for the volume pass.
"""

from form import *
from launch_path import MAIN_BELL, BOOSTER_BELL
from scipy.interpolate import CubicSpline, PchipInterpolator

ceramic = mat("efece6", 0.121, 0.397, 0.0, 0.126, 440)
chalk = mat("fffdf6", 0.091, 0.461, 0.0, 0.138, 440)
ivory = mat("c9cac9", 0.227, 0.38, 0.0, 0.166, 440)
marine = mat("103593", 0.314, 0.323, 0.0, 0.143, 440)
river = mat("092567", 0.221, 0.341, 0.0, 0.124, 440)
charcoal = mat("19212c", 0.744, 0.359, 0.0, 0.177, 441)
composite = mat("343c46", 0.67, 0.323, 0.0, 0.168, 441)
rubber = mat("1b1b1b", 0.09, 0.57, 0.0, 0.174, 442)
insulation = mat("c49a6c", 0.157, 0.513, 0.0, 0.226, 443)
softgold = mat("dfa441", 0.716, 0.313, 0.0, 0.227, 444)
heat = mat("342626", 0.611, 0.479, 0.0, 0.327, 446)
unlit = mat("08090b", 0.07, 0.639, 0.0, 0.123)
nozzle = mat("5e6671", 0.886, 0.259, 0.0, 0.284, 447)
charred = mat("2b2424", 0.629, 0.447, 0.0, 0.183, 448)
hotspot = mat("291b19", 0.117, 0.611, 0.0, 0.02, 449)
nickel = mat("aeb4b8", 0.934, 0.227, 0.0, 0.124, 444)
inox = mat("9ea8b1", 0.872, 0.296, 0.0, 0.183, 444)
billet = mat("697889", 0.859, 0.343, 0.0, 0.123, 444)
zinc = mat("bfc4bd", 0.713, 0.399, 0.0, 0.148, 444)
loam = mat("6b5749", 0.823, 0.337, 0.0, 0.317, 444)
shield = mat("847565", 0.919, 0.279, 0.0, 0.297, 450)
clamp = mat("434b54", 0.889, 0.298, 0.0, 0.146, 444)
cork = mat("c59d73", 0.153, 0.519, 0.0, 0.176, 443)
ice = mat("d6d3bf", 0.191, 0.59, 0.0, 0.117, 443)
daygold = mat("efb72e", 0.224, 0.387, 0.0, 0.137, 440)
ink = mat("061536", 0.111, 0.497, 0.0, 0.037)
steel_blue = mat("5278bd", 0.32, 0.302, 0.0, 0.121, 440)
copper = mat("bc7352", 0.921, 0.246, 0.0, 0.239, 444)


def radial(n, r, y, phase=0.0):
    return v([Y((i + phase) * tau / n) @ T(0.0, y, r) for i in range(n)])


def pin(s, ms, r=0.02, co=inox, vertical=False):
    """Bolted heads on the outward normal of a skirt."""
    m = v(ms) @ S(r)
    if not vertical:
        m = m @ X(pi / 2)
    s.add(drum(6, 0.076), m @ S(1.0, 0.844, 1.0), co)
    s.add(drum(12, 0.0), m @ T(y=-0.349) @ S(1.37, 0.174, 1.37), clamp)


def plumbing(s, path, width, skin=inox, sub=26, fineness=9, wrap=I):
    x = v(path)
    d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(x, axis=0), axis=-1))]
    fit = CubicSpline(d, x, bc_type="natural")
    loc = fit(np.linspace(0.0, d[-1], sub))
    obj = ribbon(loc, width, fineness)
    obj.data[:, 6] = np.repeat(np.arange(sub) / sub, fineness)
    obj.data[:, 7] = np.tile(np.arange(fineness) / fineness, sub)
    s.add(obj, wrap, skin)


def sleeve(s, p, r, h, co=nickel, n=64):
    s.add(wheel(0.978, n), T(p) @ S(r, h, r), co)


def bell(s, main=True, fine=True):
    """Cooled nozzle extension with rolled rings. The inner profile is a
    separate, inward-facing shell so the hot flow exits through the opening.
    """
    r = MAIN_BELL if main else BOOSTER_BELL
    scale = r / MAIN_BELL
    n = 160 if fine else 72
    prior = s.parent
    s.under(s.group(S(scale)))
    root = s.parent
    shape = [
        (0.0, 1.171),
        (0.094, 1.159),
        (0.34, 1.118),
        (0.801, 0.999),
        (1.312, 0.797),
        (1.785, 0.537),
        (1.987, 0.361),
        (2.117, 0.318),
        (2.236, 0.361),
        (2.411, 0.521),
        (2.847, 0.542),
    ]
    prof = PchipInterpolator(*np.array(shape).T)
    y = np.linspace(0.0, 2.846, 47 if fine else 26)
    r = prof(y)
    s.add(lathe(np.c_[r, y], n, smoothness=True), I, nozzle)
    s.add(
        lathe(np.c_[(r - 0.044)[::-1], y[::-1]], n, smoothness=True),
        I,
        (*charred[:8], float(main), 1.0 / scale, 0.0, 0.0),
    )
    s.cyl((0.0, 2.236, 0.0), 0.339, 0.033, (*hotspot[:8], float(main), 0.0, 0.0, 0.0), n=n)
    s.add(wheel(0.937, n), T(y=0.036) @ S(1.189, 0.071, 1.189), billet)
    s.hoop((0, 0.019, 0.0), 1.184, 0.011, nickel, n=n)
    s.hoop((0, 0.066, 0.0), 1.188, 0.013, loam, n=n)
    for k, y0 in enumerate(
        [
            0.118,
            0.269,
            0.391,
            0.572,
            0.842,
            1.169,
            1.459,
            1.774,
            1.924,
            2.177,
            2.286,
            2.361,
            2.537,
            2.737,
        ]
    ):
        rho = prof(y0)
        s.add(
            wheel(0.957, 88 if fine else 48),
            T(y=y0) @ S(rho + 0.031, 0.036, rho + 0.031),
            [inox, billet, loam][k % 3],
        )
        if fine:
            s.hoop((0.0, y0 - 0.021, 0.0), rho + 0.024, 0.0097, nickel, n=83)
    if fine:
        # Longitudinal cooling passages follow the curvature, with one service tap
        # and a visible tee in every sixth bay.
        a = np.linspace(0.091, 1.886, 21)
        cr = prof(a) + 0.0027
        s.add(ribbon(np.c_[np.zeros(len(a)), a, cr], 0.012, 5), radial(157, 0.0, 0.0), clamp)
        for t in [0.166, 0.44, 1.159]:
            pin(s, radial(32, float(prof(t)) + 0.018, t, phase=0.5), 0.016, zinc)
        ms = radial(8, 0.0, 0.0, 0.42)
        plumbing(
            s,
            [
                (0.0, 0.111, 1.159),
                (0.0, 0.227, 1.201),
                (0.0, 0.5, 1.159),
                (0.0, 0.879, 1.031),
                (0.0, 1.34, 0.901),
                (0.0, 1.86, 0.689),
                (0.0, 2.08, 0.693),
                (0.183, 2.317, 0.749),
                (0.37, 2.5, 0.834),
            ],
            0.033,
            loam,
            31,
            9,
            ms,
        )
        s.add(cube(0.061, 1), ms @ T(0.0, 0.387, 1.171) @ X(-0.204) @ S(0.11, 0.143, 0.118), billet)
        s.add(cube(0.061, 1), ms @ T(0.0, 1.441, 0.813) @ X(-0.442) @ S(0.119, 0.177, 0.131), clamp)
    # Gimbal, heat bellows and throat reinforcement.
    s.add(
        lathe(
            [
                (0.651, 2.411),
                (0.721, 2.487),
                (0.699, 2.789),
                (0.741, 2.91),
                (0.814, 3.131),
                (0.973, 3.217),
                (1.017, 3.812),
                (0.0, 3.812),
            ],
            n // 2,
        ),
        I,
        composite,
    )
    for i in range(7):
        s.hoop(
            (0, 2.619 + 0.079 * i, 0.0), 0.736 + 0.032 * i, 0.047, heat if i % 2 else clamp, n=56
        )
    s.add(wheel(0.711, 66), T(y=2.723) @ S(1.034, 0.137, 1.034), billet)
    s.add(wheel(0.735, 56), T(y=3.491) @ S(1.194, 0.197, 1.194), clamp)
    count = 6
    m = radial(count, 0.0, 0.0, 0.147)
    a = (0.0, 2.69, 0.881)
    b = (0.0, 3.187, 1.096)
    p = (0.0, 4.47, 1.854)
    s.add(drum(13), m @ bar(a, p, 0.058), nickel)
    s.add(drum(21), m @ bar(b, p, 0.117), inox)
    s.add(drum(18), m @ bar(b, (0.0, 3.37, 1.209), 0.136), copper)
    s.add(cube(0.063, 1), m @ T(a) @ S(0.294, 0.236, 0.311), billet)
    s.add(drum(7), m @ T(a) @ Z(pi / 2) @ S(0.081, 0.371, 0.081), inox)
    if fine:
        s.add(drum(12), m @ bar((0.141, 2.786, 0.844), (0.446, 4.677, 1.53), 0.063), composite)
        s.add(drum(12), m @ bar((-0.141, 2.786, 0.844), (-0.446, 4.677, 1.53), 0.063), composite)
        stages = radial(13, 0.0, 0.0, 0.71)
        plumbing(
            s,
            [
                (0.0, 2.617, 0.701),
                (0.0, 2.817, 0.96),
                (0.0, 3.216, 1.261),
                (0.112, 3.575, 1.327),
                (0.213, 3.76, 1.079),
                (0.197, 4.611, 1.263),
            ],
            0.038,
            nickel,
            26,
            10,
            stages,
        )
    # Flexible thermal shroud rises into the aft cavity.
    s.add(
        lathe(
            [
                (1.117, 3.524),
                (1.317, 3.857),
                (1.443, 3.957),
                (1.671, 4.274),
                (1.886, 4.417),
                (1.961, 4.726),
                (1.971, 5.6),
            ],
            100 if fine else 48,
            19,
            0.028,
            True,
        ),
        I,
        shield,
    )
    s.under(prior)

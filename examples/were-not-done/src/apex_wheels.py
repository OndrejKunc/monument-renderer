"""Loaded slicks, wheel covers, brake ducts, steering knuckles and suspension."""

from apex_shop import *
from apex_drive import AXLES, WIDTH, RADIUS, TRACK_HALF, wheel_pose, steering, suspension, body_pose


@lru_cache(None)
def tyre_shape(axle, lod):
    half = WIDTH[axle] * 0.5
    # The radial loaded section is flattened against the road by apex_geo.
    # A shoulder and a sidewall bead are modelled on both sides of the slick.
    section = [
        (0.222, half - 0.015),
        (0.229, half - 0.006),
        (0.238, half - 0.0018),
        (0.249, half + 0.0014),
        (0.263, half + 0.0031),
        (0.291, half + 0.0049),
        (0.312, half + 0.0036),
        (0.325, half + 0.0011),
        (0.336, half - 0.003),
        (0.347, half - 0.012),
        (0.356, half - 0.025),
        (0.362, half - 0.039),
        (0.365, half - 0.051),
        (0.366, half - 0.064),
        (0.3665, half - 0.087),
    ]
    if not lod:
        section = section[::2]
    profile = [(r, -h) for r, h in section] + [(0.3668, 0.0)] + section[::-1]
    result = lathe(profile, 148 if lod else 64, smoothness=True)
    y = result.data[:, 1]
    result.data[:, 8] = np.clip(0.862 + 0.139 * y / half, 0.64, 1.0)
    return result


@lru_cache(None)
def markings(axle):
    h = WIDTH[axle] * 0.5

    def curved(label, angle, radius, width, height):
        def stamp(x, y):
            a = angle - x / radius
            r = radius + y
            pos = h + 0.00543 - (r - 0.289) ** 2 * 2.347
            return np.stack((r * np.sin(a), pos, r * np.cos(a)), axis=-1)

        return transfer(label, width, stamp, height, 0.087, 0.014, 0.026)

    return join(
        curved("MEDIUM", 0.0, 0.285, 0.294, 0.031),
        curved("315/720 R18" if not axle else "395/720 R18", pi, 0.286, 0.314, 0.024),
        curved("M2", pi * 0.5, 0.286, 0.076, 0.022),
        curved("FRONT" if not axle else "REAR", -pi * 0.5, 0.286, 0.126, 0.016),
    )


@lru_cache(None)
def ceramic_ring():
    return lathe(
        [
            (0.086, -0.113),
            (0.163, -0.113),
            (0.168, -0.117),
            (0.168, -0.135),
            (0.162, -0.14),
            (0.083, -0.14),
        ],
        72,
    )


@lru_cache(None)
def cover():
    return lathe(
        [
            (0.059, 0.0013),
            (0.068, 0.004),
            (0.112, 0.0078),
            (0.177, 0.004),
            (0.189, 0.002),
            (0.202, -0.003),
            (0.216, -0.0083),
        ],
        108,
        smoothness=True,
    )


def rolling(s, axle, side, team):
    h = WIDTH[axle] * 0.5
    detail = team < 2
    s.add(
        tyre_shape(axle, detail),
        I,
        mat("1b1b1d", 0.077, 0.492, 0.0, 0.049, 192, 0.0, h),
        extra=(0.0, 1.0, 0.0, team),
    )
    if detail:
        s.add(
            markings(axle),
            I,
            mat("efbc2a", 0.107, 0.534, 0.0, 0.071, 192, 2.0, h),
            extra=(0.0, 1.0, 0.0, team),
        )
    # Internal rim, rolled lip, carbon blank and four circumferential steps.
    s.add(wheel(0.932, 60), T(y=0.0) @ S(0.232, h * 2.0, 0.232), darkmetal)
    s.add(cover(), T(y=h - 0.0117), mat("303643", 0.463, 0.294, 0.0, 0.037, 193, 3.0))
    for r, offset, w, d, color in [
        (0.237, -0.006, 0.005, 0.009, metal),
        (0.222, -0.003, 0.009, 0.012, darkmetal),
        (0.212, -0.011, 0.005, 0.009, metal),
        (0.201, -0.013, 0.003, 0.006, gun),
        (0.064, 0.001, 0.005, 0.011, ceramic),
    ]:
        s.add(wheel(1.0 - w / r, 80), T(y=h + offset) @ S(r, d, r), color)
    s.cyl((0.0, h - 0.008, 0.0), 0.059, 0.024, darkmetal, n=64)
    s.cyl((0.0, h + 0.004, 0.0), 0.051, 0.019, bronzed, n=48)
    s.cyl((0.0, h + 0.013, 0.0), 0.047, 0.024, lock if side > 0.0 else night, n=12)
    s.cyl((0.0, h + 0.026, 0.0), 0.031, 0.011, titanium, n=28)
    s.cyl((0.0, h + 0.032, 0.0), 0.024, 0.007, inlet, n=20)
    s.cyl((0.0, h + 0.037, 0.0), 0.016, 0.005, metal, n=14)
    s.cyl((0.0, h + 0.04, 0.0), 0.009, 0.003, inlet, n=10)
    if team > 1:
        return
    s.add(ceramic_ring(), I, ceramic)
    s.add(wheel(0.923, 64), T(y=-h + 0.026) @ S(0.193, 0.074, 0.193), darkmetal)
    s.add(wheel(0.943, 64), T(y=-h + 0.006) @ S(0.173, 0.063, 0.173), ceramic)
    s.cyl((0.0, -h + 0.024, 0.0), 0.151, 0.027, darkmetal, n=61)
    slots = v([Y(i * tau / 44) @ T(x=0.193, y=h - 0.0176) @ Y(0.49) for i in range(44)])
    s.add(cube(0.016, 1), slots @ S(0.016, 0.01, 0.004), gloss)
    s.add(wheel(0.981, 80), T(y=h - 0.006) @ S(0.179, 0.0038, 0.179), carbon)
    s.add(wheel(0.981, 92), T(y=h - 0.0041) @ S(0.172, 0.0038, 0.172), darkmetal)
    s.add(wheel(0.978, 92), T(y=h - 0.0021) @ S(0.091, 0.0033, 0.091), ceramic)
    s.add(wheel(0.973, 72), T(y=h + 0.0001) @ S(0.076, 0.0031, 0.076), metal)
    screws = v(
        [Y(i * tau / 12) @ T(0.056, h + 0.003, 0.0) @ S(0.0036, 0.003, 0.0036) for i in range(12)]
    )
    s.add(drum(6, 0), screws, chrome)


def upright(s, side, axle, detail):
    h = WIDTH[axle] * 0.5
    pos = -(h + 0.014) * side
    s.cyl((pos, 0.0, 0.0), 0.171, 0.041, carbon, Z(pi / 2), n=46)
    s.cyl((pos, 0.0, 0.0), 0.109, 0.079, metal, Z(pi / 2), n=43)
    s.cyl((pos - 0.031 * side, 0.0, 0.0), 0.074, 0.108, darkmetal, Z(pi / 2), n=27)
    # Brake pod with a raised intake lip and a recessed opening.
    p = (pos - 0.034 * side, 0.0, 0.072)
    s.box(p, (0.098, 0.298, 0.257), carbon, 0.171)
    s.box((p[0], 0.014, 0.197), (0.088, 0.171, 0.025), metal, 0.091)
    s.box((p[0], 0.014, 0.205), (0.077, 0.162, 0.026), inlet, 0.086)
    if not detail:
        return
    for i in range(6):
        s.box((p[0], -0.053 + i * 0.026, 0.221), (0.077, 0.004, 0.012), carbon, 0.0, X(-0.26))
    for y in (-0.127, 0.106):
        s.cyl((pos - 0.072 * side, y, 0.023), 0.019, 0.034, metal, Z(pi / 2), n=14)
        s.cyl((pos - 0.092 * side, y, 0.023), 0.011, 0.016, bronzed, Z(pi / 2), n=6)
    if axle:
        return
    # Clipped crescent above the inside shoulder. This assembly steers with
    # the upright but never spins with the wheel cover.
    arc0 = arch(0.382, 0.394, 0.033, start=0.41, end=2.11, n=44)
    s.add(arc0, T(x=pos + 0.013 * side) @ Y(-pi / 2), carbon)
    fair = solid(
        [
            (-0.222, 0.205),
            (-0.137, 0.177),
            (-0.064, 0.243),
            (0.071, 0.221),
            (0.109, 0.13),
            (0.193, 0.146),
            (0.17, 0.288),
            (0.107, 0.346),
            (0.009, 0.384),
            (-0.121, 0.376),
            (-0.215, 0.281),
        ],
        0.013,
    )
    s.add(fair, T(x=pos - 0.019 * side) @ Y(-pi / 2), satin)
    s.link(
        (pos - 0.007 * side, 0.113, 0.131), (pos - 0.023 * side, 0.264, 0.039), 0.022, carbon, n=11
    )
    s.link(
        (pos - 0.017 * side, 0.081, -0.103),
        (pos - 0.023 * side, 0.284, -0.167),
        0.018,
        carbon,
        n=11,
    )
    s.add(
        arch(0.384, 0.391, 0.106, start=0.774, end=1.881, n=38),
        T(x=pos + 0.046 * side) @ Y(-pi / 2),
        carbon,
    )


def links(s, side, axle, detail):
    # The airfoil blades converge on the machined top and bottom ball joints.
    z = AXLES[axle]
    root = 0.138 if not axle else 0.131
    x = TRACK_HALF[axle] - 0.5 * WIDTH[axle] - 0.062
    for y, h, front, back in ((0.233, 0.264, 0.292, -0.443), (0.469, 0.537, 0.266, -0.547)):
        ball_joint = (side * x, y, z - 0.013)
        for travel in (front, back):
            part = (side * (root + 0.076 * int(travel < 0)), h, z + travel)
            s.add(aero_link(part, ball_joint, 0.056, 0.0137), I, carbon)
            if detail:
                s.add(ball(11, 7), T(part) @ S(0.049, 0.021, 0.043), gloss)
        if detail:
            s.cyl(ball_joint, 0.02, 0.034, darkmetal, n=12)
            s.cyl((side * x, y + 0.021, z - 0.013), 0.011, 0.009, bronzed, n=8)
    s.add(
        aero_link((0.179 * side, 0.209, z - 0.297), (x * side, 0.452, z + 0.01), 0.036, 0.013),
        I,
        carbon,
    )
    s.add(
        aero_link((root * side, 0.403, z + 0.171), (x * side, 0.387, z + 0.134), 0.031, 0.011),
        I,
        satin,
    )
    if detail:
        trace(
            s,
            [
                (0.166 * side, 0.254, z - 0.34),
                (0.353 * side, 0.226, z - 0.263),
                (x * side, 0.239, z - 0.018),
                (x * side, 0.334, z + 0.03),
            ],
            0.0061,
            rubber,
            16,
            6,
        )
    if axle:
        s.link((0.057 * side, 0.349, z), (x * side, 0.359, z), 0.026, metal, n=14)
        s.cyl((side * (x - 0.077), 0.356, z), 0.041, 0.113, carbon, Z(pi / 2), n=14)


def armature(c, team, side, axle):
    # Average pivot line of the inboard wishbones and its matching
    # ball-joint line on the upright. Their differential motion shears
    # the wishbone pair a fraction of a degree under brake and steering load.
    root = 0.173 * side
    end = (TRACK_HALF[axle] - 0.5 * WIDTH[axle] - 0.062) * side
    z = AXLES[axle]
    p = v([root, 0.371, z, 1.0])
    q = v([end, 0.361, z - 0.013, 1.0])
    upstream = suspension(c, team) @ p - p
    downstream = (
        steering(c, team, side, axle)[0]
        @ v([end - side * TRACK_HALF[axle], 0.361 - RADIUS, -0.013, 1.0])
        - q
    )
    delta = (downstream - upstream) / (end - root)
    m = I.copy()
    m[:, 0] += delta
    m[:, 3] += upstream - root * delta
    return m


def rolling_load(s):
    # Preserve the axle's road normal in wheel-local coordinates. Both
    # lettering and rubber are deformed by it, even on a bank or a crest.
    index = None

    def load(c, b, base):
        nonlocal index
        if index is None:
            index = np.flatnonzero(base[:, 5, 3] == 192.0)
        if not len(index):
            return
        team = base[index, 7, 3].astype(int)
        up = np.array([body_pose(c, i)[:3, 1] for i in range(team.max() + 1)])
        b[index, 7, :3] = np.einsum("ijk,ik->ij", b[index, :3, :3], up[team])

    s.events.append(load)


def corner(s, team, side, axle):
    pivot = s.parent
    s.under(s.group(lambda c: wheel_pose(c, team, side, axle)))
    rolling(s, axle, side, team)
    s.under(s.group(lambda c: steering(c, team, side, axle)[0], pivot))
    upright(s, side, axle, team < 2)
    s.under(s.group(lambda c: armature(c, team, side, axle), pivot))
    links(s, side, axle, team < 2)
    s.under(pivot)

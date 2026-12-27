"""Number 12. Bespoke European open-wheel car, +Z forwards, +Y up, metres."""

from apex_shop import *
from apex_drive import FRONT, REAR, RADIUS, suspension, SKIDS
from apex_wheels import corner
from apex_driver import cockpit


@lru_cache(None)
def cell():
    return Loft(
        [
            (-2.541, 0.0, 0.316, 0.034, 0.067),
            (-2.353, 0.0, 0.31, 0.122, 0.161),
            (-1.991, 0.0, 0.314, 0.181, 0.227),
            (-1.261, 0.0, 0.347, 0.247, 0.278),
            (-0.749, 0.0, 0.367, 0.319, 0.29),
            (-0.384, 0.0, 0.341, 0.375, 0.264),
            (-0.019, 0.0, 0.326, 0.383, 0.252),
            (0.287, 0.0, 0.341, 0.364, 0.279),
            (0.481, 0.0, 0.368, 0.333, 0.304),
            (0.772, 0.0, 0.392, 0.279, 0.277),
            (1.139, 0.0, 0.427, 0.212, 0.211),
            (1.386, 0.0, 0.449, 0.184, 0.174),
            (1.709, 0.0, 0.446, 0.173, 0.147),
            (2.073, 0.0, 0.391, 0.163, 0.131),
            (2.399, 0.0, 0.328, 0.13, 0.106),
            (2.634, 0.0, 0.248, 0.111, 0.091),
            (2.749, 0.0, 0.218, 0.088, 0.068),
            (2.797, 0.0, 0.214, 0.047, 0.049),
            (2.811, 0.0, 0.214, 0.001, 0.001),
        ],
        0.696,
    )


@lru_cache(None)
def intake():
    return Loft(
        [
            (-1.826, 0.186, 0.266, 0.031, 0.023),
            (-1.489, 0.232, 0.247, 0.101, 0.084),
            (-1.246, 0.342, 0.259, 0.183, 0.107),
            (-0.923, 0.447, 0.295, 0.286, 0.147),
            (-0.634, 0.518, 0.346, 0.303, 0.183),
            (-0.381, 0.538, 0.381, 0.301, 0.207),
            (-0.149, 0.544, 0.412, 0.303, 0.21),
            (0.063, 0.553, 0.442, 0.293, 0.177),
            (0.183, 0.553, 0.462, 0.283, 0.132),
            (0.327, 0.534, 0.474, 0.256, 0.094),
        ],
        0.636,
    )


@lru_cache(None)
def shoulders():
    return Loft(
        [
            (-2.391, 0.0, 0.331, 0.017, 0.031),
            (-2.107, 0.0, 0.416, 0.161, 0.173),
            (-1.706, 0.0, 0.461, 0.187, 0.246),
            (-1.289, 0.0, 0.541, 0.218, 0.299),
            (-0.988, 0.0, 0.604, 0.237, 0.326),
            (-0.739, 0.0, 0.699, 0.233, 0.343),
            (-0.571, 0.0, 0.816, 0.188, 0.243),
            (-0.456, 0.0, 0.891, 0.173, 0.157),
            (-0.427, 0.0, 0.922, 0.168, 0.126),
        ],
        0.901,
    )


def survival_cell(s, team):
    detail = team < 2
    spine = cell()
    s.add(spine.mould(80 if detail else 44, 128 if detail else 52), I, enamel(team, 1))
    # Nose numbering, sky-facing and therefore legible on the overhead shot.
    # A supporting carrier is not needed: the stencil follows every former.
    number = TEAMS[team][2]
    s.add(
        transfer(number, 0.244, lambda x, y: spine.top(x, 1.653 - y, 0.00091), 0.384, 0.096, 0.014),
        I,
        cream if team != 3 else night,
    )
    if team == 0:
        s.add(
            transfer("*", 0.21, lambda x, y: spine.top(x, 2.284 - y * 1.437), scale=0.011),
            I,
            yellow,
        )
    for sign in (-1.0, 1.0):
        if detail:
            # Pitot tubes, redundant pressure ports and the steering access
            # cover forward of the titanium halo.
            trace(
                s,
                [
                    (sign * 0.027, 0.639, 0.957),
                    (sign * 0.027, 0.698, 0.953),
                    (sign * 0.027, 0.732, 0.973),
                    (sign * 0.027, 0.731, 1.031),
                ],
                0.0046,
                titanium,
                14,
                7,
            )
            s.cyl((sign * 0.027, 0.731, 1.031), 0.0056, 0.011, darkmetal, X(pi / 2), n=10)
            s.cyl((sign * 0.121, 0.646, 0.787), 0.012, 0.011, metal, n=12)
        s.add(ball(18, 9), T(sign * 0.141, 0.266, 2.091) @ S(0.012, 0.009, 0.021), gloss)
    s.link((0.0, 0.625, 1.146), (0.0, 0.771, 1.106), 0.0041, carbon, n=7)
    s.cyl((0.0, 0.642, 1.147), 0.011, 0.023, metal, n=14)
    s.box((0.0, 0.126, 0.041), (0.573, 0.132, 3.396), carbon, 0.179)
    s.box((0.0, 0.048, -0.12), (0.341, 0.03, 3.923), ceramic, 0.037)
    for z, h in SKIDS:
        s.box((0.0, h + 0.0045, z), (0.247, 0.009, 0.276), titanium, 0.093)


def radiators(s, team):
    pod = intake()
    detail = team < 2
    side = pod.mould(68 if detail else 34, 72 if detail else 37)
    for sign in (-1.0, 1.0):
        s.add(side, S(sign, 1.0, 1.0), enamel(team, 2))
        # A rounded return on the intake leads into a dark, recessed matrix.
        lip = Loft(
            [
                (0.221, 0.536, 0.474, 0.221, 0.067),
                (0.319, 0.534, 0.474, 0.238, 0.078),
                (0.359, 0.535, 0.474, 0.24, 0.079),
                (0.372, 0.535, 0.474, 0.243, 0.082),
            ],
            0.636,
        )
        s.add(lip.mould(42, 8), S(sign, 1.0, 1.0), satin)
        x = sign * 0.535
        shell = Loft(
            [
                (0.326, 0.534, 0.474, 0.256, 0.094),
                (0.351, 0.534, 0.474, 0.256, 0.094),
                (0.373, 0.535, 0.474, 0.249, 0.087),
                (0.379, 0.535, 0.474, 0.241, 0.077),
            ],
            0.636,
        )
        s.add(shell.mould(44, 8), S(sign, 1.0, 1.0), enamel(team, 4))
        s.add(ball(28, 14), T(x, 0.474, 0.33) @ S(0.245, 0.078, 0.024), inlet)
        s.add(cube(0.059, 2), T(x, 0.559, 0.376) @ S(0.414, 0.013, 0.067), accent(team))
        if detail:
            for i in range(-10, 11):
                s.box(
                    (x + 0.021 * i, 0.475, 0.354),
                    (0.004, 0.124 if abs(i) < 9 else 0.083, 0.008),
                    satin,
                    0.0,
                )
            s.box((x, 0.47, 0.357), (0.458, 0.008, 0.013), carbon, 0.0)
        # A shell-mounted mirror on two aero-section stalks.
        trace(
            s,
            [
                (0.291 * sign, 0.565, 0.369),
                (0.352 * sign, 0.631, 0.345),
                (0.416 * sign, 0.711, 0.336),
                (0.625 * sign, 0.699, 0.331),
            ],
            0.0121,
            carbon,
            18,
        )
        trace(
            s,
            [
                (0.707 * sign, 0.536, 0.297),
                (0.731 * sign, 0.639, 0.281),
                (0.741 * sign, 0.693, 0.276),
                (0.703 * sign, 0.707, 0.314),
            ],
            0.009,
            carbon,
            17,
        )
        m = T(0.633 * sign, 0.718, 0.321) @ Y(-0.151 * sign)
        s.add(cube(0.247, 4), m @ S(0.218, 0.091, 0.119), enamel(team))
        s.add(cube(0.189, 2), m @ T(z=-0.053) @ S(0.216, 0.084, 0.026), carbon)
        s.add(cube(0.113, 2), m @ T(z=-0.067) @ S(0.197, 0.068, 0.011), dielectric)
        s.add(cube(0.109, 2), m @ T(y=0.036, z=0.028) @ S(0.207, 0.008, 0.04), accent(team))
        # The gill louvers sit on the sloping cover, facing aft.
        for j in range(7 if detail else 3):
            z = -0.132 - j * 0.083
            px = 0.449 + 0.007 * j
            tip = pod.top(px, z)
            down = atan((pod.top(px, z + 0.02)[1] - pod.top(px, z - 0.02)[1]) / 0.04)
            pose = T(tip[0] * sign, tip[1], z) @ X(-down) @ Y(0.149 * sign)
            s.add(cube(0.171, 2), pose @ S(0.189, 0.013, 0.047), inlet)
            s.add(
                cube(0.076, 1),
                pose @ T(y=0.007, z=0.014) @ X(0.177) @ S(0.191, 0.009, 0.024),
                carbon,
            )
        if team == 0:
            s.add(
                transfer(
                    "*",
                    0.194,
                    lambda a, b: pod.top(0.684 + sign * a, -0.141 - b, 0.0017) * v([sign, 1, 1]),
                    scale=0.009,
                ),
                I,
                yellow,
            )
        if detail:
            # A second race number on the roll-hoop fin remains upright on
            # both sides when the outside car draws level.
            label = transfer(
                TEAMS[team][2],
                0.247,
                lambda a, b: pod.side(0.427 + b, 0.018 - sign * a, sign, 0.00211),
                0.126,
                0.21,
                0.012,
            )
            s.add(label, I, cream)


def engine_cover(s, team):
    s.add(shoulders().mould(64, 68), I, enamel(team, 3))
    # Intake lip and internal splitter above the roll structure.
    s.add(
        Loft(
            [
                (-0.431, 0.0, 0.922, 0.168, 0.127),
                (-0.406, 0.0, 0.922, 0.169, 0.128),
                (-0.387, 0.0, 0.922, 0.159, 0.117),
                (-0.38, 0.0, 0.923, 0.149, 0.106),
            ],
            0.901,
        ).mould(49, 9),
        I,
        accent(team),
    )
    s.add(ball(44, 23), T(0.0, 0.921, -0.408) @ S(0.156, 0.109, 0.024), inlet)
    s.box((0.0, 0.916, -0.379), (0.016, 0.219, 0.061), carbon, 0.116)
    s.box((0.0, 0.926, -0.381), (0.312, 0.013, 0.049), carbon, 0.121)
    fin = [
        (-2.237, 0.549),
        (-2.101, 0.753),
        (-1.829, 0.847),
        (-0.714, 1.011),
        (-0.577, 0.987),
        (-0.817, 0.676),
        (-1.759, 0.439),
        (-2.168, 0.449),
    ]
    if team in (1, 4):
        # A cropped dorsal fin and a split shoulder intake on the red car.
        fin = [
            (-2.217, 0.531),
            (-1.966, 0.662),
            (-1.811, 0.687),
            (-1.444, 0.88),
            (-1.162, 0.963),
            (-0.727, 1.019),
            (-0.546, 0.982),
            (-0.823, 0.657),
            (-1.929, 0.401),
        ]
        s.add(solid(fin, 0.039), Y(-pi / 2), carbon)
        s.add(
            solid(
                [
                    (-1.863, 0.657),
                    (-1.401, 0.879),
                    (-0.867, 0.969),
                    (-0.924, 0.871),
                    (-1.574, 0.711),
                ],
                0.041,
            ),
            Y(-pi / 2),
            accent(team),
        )
        for sign in (-1.0, 1.0):
            for j in range(3):
                pose = (
                    T(0.173 * sign, 0.763 - 0.023 * j, -0.986 - 0.103 * j)
                    @ Y(0.19 * sign)
                    @ Z(-sign * 0.369)
                )
                s.add(cube(0.119, 3), pose @ S(0.073, 0.121, 0.037), carbon)
                s.add(cube(0.091, 3), pose @ T(z=0.018) @ S(0.071, 0.109, 0.016), enamel(team))
    else:
        s.add(solid(fin, 0.031), Y(-pi / 2), enamel(team, 6))
        s.add(
            solid(
                [
                    (-2.083, 0.742),
                    (-1.775, 0.828),
                    (-1.19, 0.921),
                    (-1.151, 0.887),
                    (-1.853, 0.782),
                    (-2.081, 0.706),
                ],
                0.035,
            ),
            Y(-pi / 2),
            accent(team),
        )
    for sign in (-1.0, 1.0):
        if team < 2:
            s.add(
                transfer(
                    TEAMS[team][2],
                    0.244,
                    lambda a, b: shoulders().side(0.611 + b, -1.412 - sign * a, sign, 0.00154),
                    0.142,
                    0.179,
                    0.014,
                ),
                I,
                cream,
            )
        s.cyl((sign * 0.092, 1.113, -0.531), 0.019, 0.073, gloss, X(pi / 2), n=11)
        s.box((sign * 0.131, 1.123, -0.556), (0.028, 0.057, 0.127), accent(team), 0.116)
    s.box((0.0, 1.065, -0.547), (0.084, 0.086, 0.091), carbon, 0.133)
    s.box((0.0, 1.122, -0.551), (0.271, 0.057, 0.128), carbon, 0.147)
    s.box((0.0, 1.153, -0.566), (0.223, 0.011, 0.086), accent(team), 0.125)


def tunnels(s, team):
    # The outsides of the underfloor rise at inlet and diffuser. A central
    # skid plank runs between two venturi tunnels.
    for sign in (-1.0, 1.0):
        z = np.linspace(-2.394, 0.913, 68)[:, None]
        widths = np.interp(
            z,
            [-2.394, -1.831, -1.363, -0.981, 0.071, 0.413, 0.913],
            [0.482, 0.573, 0.827, 0.863, 0.866, 0.831, 0.371],
        )
        u = np.linspace(0.0, 1.0, 24)
        x = 0.121 + (widths - 0.121) * u
        exit_rise = 0.173 * np.clip((-z - 1.026) / 1.368, 0.0, 1.0) ** 1.59
        throat = 0.063 * np.clip((z + 0.39) / 1.303, 0.0, 1.0) ** 1.27
        y = 0.079 + exit_rise + throat + 0.042 * np.sin(pi * u) ** 2
        floor = surface(sign * x, y, z, flip=sign > 0.0)
        s.add(floor, I, carbon)
        s.add(floor, T(y=-0.019), satin)
        s.add(surface(sign * widths, np.stack([y[:, -1], y[:, -1] - 0.02], axis=1), z), I, carbon)
        for j in range(4):
            q = 0.276 + 0.148 * j
            s.add(
                solid(
                    [
                        (-0.73, 0.107),
                        (-0.263, 0.084),
                        (0.788 - j * 0.107, 0.056),
                        (0.788 - j * 0.107, 0.143),
                        (0.561 - j * 0.081, 0.189),
                        (0.144, 0.146),
                    ],
                    0.012,
                ),
                T(sign * q, 0.0, 0.0) @ Y(-pi / 2),
                carbon,
            )
        # Floor-edge wings, outer ski and paired small stays.
        s.add(
            foil(0.112, 1.454, 0.019, 0.027, 0.014, 0.028, -0.004, 0.0, 13),
            T(sign * 0.801, 0.112, -0.311),
            carbon,
        )
        trace(
            s,
            [
                (sign * 0.754, 0.16, 0.283),
                (sign * 0.848, 0.142, 0.083),
                (sign * 0.864, 0.113, -0.61),
                (sign * 0.796, 0.107, -1.174),
            ],
            0.0087,
            accent(team),
            21,
            7,
        )
        for j in range(3):
            z = -0.361 - 0.217 * j
            s.link((0.796 * sign, 0.091, z), (0.695 * sign, 0.257, z), 0.0046, titanium, n=6)


@lru_cache(None)
def wing_end():
    loop = [
        (-0.411, -0.091),
        (0.301, -0.086),
        (0.329, -0.051),
        (0.303, 0.039),
        (0.209, 0.104),
        (-0.161, 0.171),
        (-0.347, 0.253),
        (-0.426, 0.251),
        (-0.396, 0.179),
        (-0.39, 0.031),
    ]
    return solid(loop, 0.021)


def frontwing(s, team):
    mats = (
        (carbon, enamel(team, 6), satin, accent(team))
        if team != 1
        else (cream, carbon, enamel(team, 6), satin)
    )
    for i, (z, y, ch, w, a, rise) in enumerate(
        [
            (2.741, 0.121, 0.323, 1.921, 0.104, 0.051),
            (2.54, 0.146, 0.191, 1.901, 0.184, 0.091),
            (2.397, 0.182, 0.147, 1.904, 0.311, 0.126),
            (2.289, 0.218, 0.097, 1.897, 0.471, 0.152),
        ]
    ):
        wing = foil(
            w,
            ch,
            0.028 - i * 0.003,
            0.101 + i * 0.006,
            rise * 0.46,
            a,
            -0.013,
            0.028 + i * 0.029,
            47,
        )
        s.add(wing, T(0.0, y, z), mats[i])
    for sign in (-1.0, 1.0):
        m = T(0.951 * sign, 0.173, 2.477) @ Y(-pi / 2)
        s.add(wing_end(), m, carbon)
        stripe = [
            (-0.389, 0.132),
            (-0.209, 0.101),
            (0.201, 0.001),
            (0.277, 0.036),
            (0.233, 0.076),
            (0.097, 0.108),
            (-0.272, 0.199),
            (-0.396, 0.209),
        ]
        s.add(solid(stripe, 0.025), m, enamel(team))
        s.add(
            solid([(-0.392, 0.166), (0.216, 0.022), (0.233, 0.056), (-0.381, 0.194)], 0.028),
            m,
            accent(team),
        )
        trace(
            s,
            [
                (sign * 0.926, 0.095, 2.791),
                (sign * 0.933, 0.101, 2.631),
                (sign * 0.973, 0.074, 2.398),
                (sign * 0.997, 0.071, 2.109),
            ],
            0.0091,
            carbon,
            27,
            8,
        )
        for j in range(3):
            x = 0.169 + 0.197 * j
            y = 0.147 + j * 0.011
            s.beam(
                (x * sign, y - 0.026, 2.637),
                ((x + 0.014) * sign, y + 0.075 + 0.049 * j, 2.307 - 0.031 * j),
                0.0091,
                0.021,
                carbon,
            )
        s.add(
            solid([(-0.136, -0.019), (0.087, -0.023), (0.071, 0.061), (-0.061, 0.132)], 0.041),
            T(sign * 0.079, 0.147, 2.661) @ Y(-pi / 2),
            carbon,
        )
        s.add(
            foil(0.037, 0.339, 0.011, 0.01, 0.0, 0.184),
            T(0.742 * sign, 0.149, 2.417) @ Z(0.774 * sign),
            carbon,
        )


def rearwing(s, team):
    # The top flap turns down into each endplate. A centre-mounted actuator
    # straddles the slot. The two beam elements sit above the diffuser.
    for sign in (-1.0, 1.0):
        mount = T(0.505 * sign, 0.691, -2.371) @ Y(-pi / 2)
        end = solid(
            [
                (-0.287, -0.216),
                (-0.282, 0.141),
                (-0.211, 0.219),
                (0.101, 0.147),
                (0.213, 0.087),
                (0.189, -0.163),
                (0.059, -0.299),
                (-0.171, -0.316),
            ],
            0.023,
        )
        if team in (1, 4):
            end = solid(
                [
                    (-0.287, -0.216),
                    (-0.282, 0.151),
                    (-0.268, 0.181),
                    (-0.211, 0.219),
                    (-0.109, 0.201),
                    (0.177, 0.103),
                    (0.213, 0.087),
                    (0.201, -0.047),
                    (0.113, -0.196),
                    (-0.063, -0.276),
                    (-0.167, -0.237),
                ],
                0.023,
            )
        s.add(end, mount, carbon)
        s.add(
            solid(
                [
                    (-0.277, -0.024),
                    (-0.26, 0.146),
                    (-0.201, 0.207),
                    (0.093, 0.14),
                    (0.177, 0.083),
                    (0.171, 0.034),
                    (0.081, 0.054),
                ],
                0.028,
            ),
            mount,
            enamel(team),
        )
        s.add(
            solid([(-0.278, 0.037), (-0.271, 0.073), (0.151, 0.073), (0.166, 0.04)], 0.031),
            mount,
            accent(team),
        )
        if team in (1, 4):
            trace(
                s,
                [
                    (0.149 * sign, 0.251, -2.221),
                    (0.147 * sign, 0.427, -2.321),
                    (0.119 * sign, 0.574, -2.346),
                    (0.037 * sign, 0.697, -2.421),
                ],
                0.0211,
                carbon,
                27,
                12,
            )
        else:
            trace(
                s,
                [
                    (0.107 * sign, 0.251, -2.221),
                    (0.103 * sign, 0.42, -2.336),
                    (0.086 * sign, 0.693, -2.482),
                    (0.077 * sign, 0.779, -2.431),
                ],
                0.0271,
                carbon,
                27,
                12,
            )
        # Each rear corner has its own LED rain strip.
        s.box((sign * 0.506, 0.61, -2.657), (0.032, 0.184, 0.023), inlet, 0.097)
        for j in range(6):
            s.box(
                (sign * 0.506, 0.538 + j * 0.027, -2.671),
                (0.021, 0.017, 0.007),
                mat("fc3117", 0.14, 0.28, 0.66, 0.0, 198, 7.0, team),
                0.041,
            )
    if team in (1, 4):
        s.add(
            solid(
                [
                    (-2.421, 0.589),
                    (-2.336, 0.701),
                    (-2.263, 0.77),
                    (-2.517, 0.81),
                    (-2.569, 0.769),
                    (-2.474, 0.726),
                ],
                0.077,
            ),
            Y(-pi / 2),
            carbon,
        )
    bow = -0.086 if not team else (-0.041 if team in (1, 4) else -0.071)
    s.add(
        foil(1.034, 0.367, 0.046, 0.017, -0.049, 0.276, -0.023, 0.014, 46),
        T(0.0, 0.806, -2.391),
        enamel(team, 6),
    )
    s.add(
        foil(1.029, 0.213, 0.041, 0.013, bow, 0.874, -0.017, 0.009, 46),
        T(0.0, 0.923, -2.567),
        carbon if not team else enamel(team, 9),
    )
    s.add(
        foil(1.022, 0.03, 0.017, 0.013, bow, 0.836, 0.0, 0.009, 46),
        T(0.0, 1.0, -2.628),
        accent(team),
    )
    if team <= 1:

        def lettering(x, y):
            u = x / 0.515
            arch = bow * abs(u) ** 2.1 + 0.009 * np.exp(-(((abs(u) - 0.571) / 0.31) ** 2))
            chord = 0.213 * (1.0 - 0.14 * u * u)
            # Follow the concave lower skin of the flap, not a tangent plane.
            lo = np.zeros_like(x)
            hi = lo + 1.0
            for _ in range(14):
                r = 0.5 * (lo + hi)
                dz = -0.205 * (
                    0.2969 * np.sqrt(r)
                    - 0.1260 * r
                    - 0.3516 * r * r
                    + 0.2843 * r**3
                    - 0.1015 * r**4
                ) - 0.068 * r * (1.0 - r)
                d = (0.5 - r) * chord
                q = -d * sin(0.874) + dz * cos(0.874)
                lo, hi = np.where(q < y, r, lo), np.where(q < y, hi, r)
            z = -2.569 + d * cos(0.874) + dz * sin(0.874) - 0.013 * abs(u) ** 2.3
            return np.stack([-x, 0.923 + y + arch, z], axis=-1)

        if not team:
            s.add(transfer("EUROPE", 0.728, lettering, 0.083, 0.086, 0.013, 0.121), I, cream)
        else:
            s.add(transfer(TEAMS[team][2], 0.161, lettering, 0.086, 0.163, 0.012, 0.046), I, cream)
    s.box((0.0, 0.933, -2.421), (0.041, 0.12, 0.133), carbon, 0.087)
    s.link((0.0, 0.988, -2.431), (0.0, 0.981, -2.597), 0.0091, metal, n=9)
    for j in range(2):
        s.add(
            foil(0.995, 0.204, 0.031, 0.0, 0.011, 0.317, 0.011),
            T(0.0, 0.274 + 0.081 * j, -2.441),
            carbon,
        )


def tail(s, team):
    # The upper ceiling closes the diffuser. Curved fences align the exit
    # stream with the top beam wing rather than ending in exposed spikes.
    count = 9 if team % 2 == 0 else 7
    z = np.linspace(-2.553, -1.637, 43)[:, None]
    x = np.linspace(-0.527, 0.527, 17)[None, :]
    ceiling = 0.081 + 0.172 * ((-z - 1.637) / 0.916) ** 1.99
    ceiling = ceiling - 0.023 * (x / 0.527) ** 4
    diffuser = mat("07090f", 0.119, 0.61, 0.0, 0.076, 191, 4.0)
    core = surface(x, ceiling, z)
    core.data[:, 8] = 0.367
    s.add(core, I, diffuser)
    for i in range(count):
        u = i / (count - 1) - 0.5
        z = np.linspace(-2.553 + 0.029 * u * u, -1.643, 41)[:, None]
        boundary = 0.081 + 0.172 * ((-z - 1.637) / 0.916) ** 1.99 - 0.023 * (u * 2.0) ** 4
        x = u * (0.931 + 0.099 * ((-z - 1.637) / 0.916) ** 2)
        q = np.array([0.0, 0.049, 0.913, 0.996, 1.0, 0.959, 0.044, 0.0])
        x = x + 0.0061 * v([-0.61, -1.0, -1.0, -0.53, 0.51, 1.0, 1.0, 0.61])
        y = 0.06 + 0.014 * u * u + q * (boundary - 0.057 - 0.014 * u * u)
        vane = surface(x, y, z, closed=True)
        vane.data[:, 8] = np.clip(0.39 - 0.16 * (vane.data[:, 2] + 2.553), 0.19, 0.47)
        s.add(vane, I, diffuser)
        xy = np.c_[x[0], y[0]]
        cap = Shape(
            np.c_[xy, np.full(8, z[0, 0])],
            [0, 2, 1, 0, 3, 2, 0, 4, 3, 0, 5, 4, 0, 6, 5, 0, 7, 6],
            ambient=0.71,
        )
        s.add(cap, I, diffuser)
    s.box((0.0, 0.319, -2.492), (0.161, 0.253, 0.241), satin, 0.137)
    s.box((0.0, 0.323, -2.615), (0.119, 0.188, 0.011), metal, 0.091)
    s.box((0.0, 0.323, -2.621), (0.106, 0.173, 0.009), inlet, 0.093)
    for i in range(5):
        for j in range(3):
            s.add(
                ball(9, 5),
                T((j - 1) * 0.031, 0.259 + i * 0.032, -2.629) @ S(0.012, 0.012, 0.008),
                mat("ff2115", 0.19, 0.173, 0.84, 0.0, 198, 7.0, team),
            )
    # Heat-tinted exhaust, inner bore, ventilation vanes and turbo outlet.
    s.cyl((0.0, 0.544, -2.284), 0.091, 0.391, titanium, X(pi / 2))
    s.add(wheel(0.913, 62), T(0.0, 0.544, -2.494) @ X(pi / 2) @ S(0.086, 0.181, 0.086), titanium)
    s.cyl((0.0, 0.544, -2.472), 0.073, 0.028, inlet, X(pi / 2), n=56)
    s.hoop((0.0, 0.544, -2.582), 0.082, 0.0047, metal, X(pi / 2), n=58)
    for sign in (-1.0, 1.0):
        s.cyl((sign * 0.096, 0.433, -2.428), 0.027, 0.164, titanium, X(pi / 2), n=16)
        s.cyl((sign * 0.096, 0.433, -2.513), 0.023, 0.012, inlet, X(pi / 2), n=16)


def vehicle(s, team=0, probe=False):
    root = s.parent
    s.under(s.group(lambda c: suspension(c, team)))
    survival_cell(s, team)
    radiators(s, team)
    engine_cover(s, team)
    tunnels(s, team)
    frontwing(s, team)
    rearwing(s, team)
    tail(s, team)
    cockpit(s, team, probe)
    s.under(root)
    for side in (-1.0, 1.0):
        for axle in (0, 1):
            corner(s, team, side, axle)

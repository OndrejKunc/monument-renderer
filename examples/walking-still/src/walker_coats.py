"""Walking Still • a stoneworker, the last officer, a deckhand and a pilot."""

from math import cos, sin, tau, pi

import numpy as np

from monument.geometry import Shape, gridcols, ribbon, join, drum, ball, cube
from monument.space import I, T, S, X, Y, Z, unit, v
from walker_face import face
from walker_cloth import dressed, waist, cuffs, collar, scarf, trunk, loop, edge
from walker_weave import gown, tunic, band, sash, trail, lapels
from walker_history import cap
from walker_boots import boots
from walker_mesh import rings, strands, tube
from walker_gear import Fittings
from walker_form import ARM, FOREARM, SHIN, COLLAR, CHEST, PELVIS, HEAD, OTHER, ramp
from walker_pose import xyz, pose


def sculptor(actor):
    dressed(actor, "ddd0b6", "6a513e", roll=1.054, shoes=True, skirt_hem=0.597)
    face(actor, "nomad")
    boots(actor, "field")
    cuffs(actor, "dfc8a9", "a69775", sleeve=1.023, legs=False)
    band(actor, 0.286, SHIN, "583926", 0.191, 0.006, "b28e56", 0.0032)
    collar(actor, "c9b99b", "806549", 0.013)
    # Thick oil-tanned hide stained with chalk. The apron starts as a narrow
    # bib, flares over the hip and is tied behind the back.
    top = np.linspace(0, 1, 39)[:, None]
    t = np.linspace(-1, 1, 67)[None, :]
    z = (0.181 - 0.057 * top) * t
    y = 0.883 + 0.392 * top - 0.023 * t * t + 0.0043 * np.sin(t * 7.0 - top * 5)
    x = 0.182 + 0.009 * np.sin(top * pi) - 0.069 * abs(t) ** 3 * (1 - top * 0.36)
    x += 0.0054 * np.sin(18 * t + top * 3.1) + 0.0031 * np.sin(top * 21 + t * 3)
    q = np.stack((x, y, z), axis=-1)
    leather = actor.material(146, "8d4e34", rough=0.668, wear=0.342)
    dark = actor.material(106, "664433", rough=0.621, wear=0.27)
    thread = actor.material(109, "c1955d", 0.44, 0.423)
    trunk(actor, Shape(q, gridcols(len(t[0]), len(top))), leather)
    for line in (q[:, 0], q[:, -1], q[-1]):
        edge(actor, line, 0.0031, dark)
    for k in (-1, 1):
        a = q[-1, 0 if k < 0 else -1]
        b = a * v([1.0, 1.0, 0.92])
        path = [
            b,
            [0.13, 1.33, 0.124 * k],
            [0.063, 1.388, 0.115 * k],
            [-0.012, 1.412, 0.124 * k],
            [-0.098, 1.357, 0.106 * k],
            [-0.152, 1.244, 0.076 * k],
            [-0.151, 1.14, 0.0],
            [-0.15, 1.026, -0.074 * k],
            [-0.137, 0.94, -0.103 * k],
        ]
        edge(actor, v(path), 0.0121, dark)
        trunk(actor, ball(16, 8).place(T(b + [0.003, 0, 0]) @ S(0.008)), thread)
    gown(actor, 0.379, "804931", "4e3026", pleats=6, asym=0.036)
    waist(actor, "492e23", "987043", True, coat=True)
    # Narrow pointed irons and a wooden mallet in the diagonal belt pocket.
    g = Fittings(actor, PELVIS, T(0.148, 0.95, 0.161) @ Y(-0.923))
    g.box([0, 0, 0], [0.072, 0.111, 0.123], dark)
    g.box([0.023, 0.033, 0], [0.049, 0.039, 0.127], leather)
    steel = actor.material(109, "adb1aa", 0.81, 0.354, wear=0.36)
    hickory = actor.material(110, "ad8250", rough=0.587, wear=0.247)
    for j in range(3):
        at = 0.036 * (j - 1)
        g.disk([0.0, 0.068, at], 0.013, 0.11, hickory, X(at * 4.0))
        g.disk([0.0, 0.121, at * 1.16], 0.015, 0.009, steel)
        g.stud([0.042, 0.022, at], 0.005, thread)
    g.send()
    cap(
        actor,
        [
            (0.023, 1.59, 0.111, 0.105),
            (0.023, 1.606, 0.125, 0.11),
            (0.021, 1.617, 0.132, 0.119),
            (0.006, 1.618, 0.183, 0.154),
            (-0.011, 1.641, 0.194, 0.166),
            (-0.019, 1.684, 0.16, 0.126),
            (-0.021, 1.71, 0.102, 0.083),
            (-0.019, 1.729, 0.001, 0.001),
        ],
        actor.material(105, "8d3725", rough=0.781, wear=0.172),
        dark,
        [1, 3],
        ripple=0.0087,
        angle=0.134,
    )

    from history_irons import carry

    carry(actor)


def lost_hat(actor, metal):
    """The bicorne is an independent rigid assembly once the squall hits."""
    black = actor.material(105, "191e27", rough=0.686, wear=0.151)
    velvet = actor.material(105, "2c2026", rough=0.751, wear=0.134)
    stone = actor.material(109, "b7332b", 0.48, 0.287)
    white = actor.material(105, "e4dbbd", rough=0.717, wear=0.173)
    g = Fittings(actor, HEAD)
    g.mesh(
        rings(
            tube(
                [
                    (0.015, 1.6, 0.121, 0.112),
                    (0.015, 1.617, 0.13, 0.117),
                    (0.011, 1.664, 0.117, 0.11),
                    (0.008, 1.717, 0.081, 0.082),
                    (0.005, 1.73, 0.001, 0.001),
                ]
            )
        ),
        black,
    )
    u = np.linspace(0, 1, 16)[:, None]
    t = np.linspace(-1, 1, 123)[None, :]
    for k in (-1, 1):
        x = 0.012 + 0.324 * t - 0.016 * u
        base = 1.595 + 0.037 * t * t + 0.014 * t
        crest = 1.641 + 0.185 * np.maximum(0, 1.0 - abs(t) ** 1.831) ** 2 + 0.02 * t
        y = base + u * (crest - base)
        z = k * np.maximum(0.0, 1 - t * t) ** 0.521 * (0.131 - 0.078 * u + 0.01 * np.sin(pi * u))
        p = np.stack([x, y, z], axis=2)
        g.mesh(Shape(p, gridcols(len(t[0]), len(u))), black)
        for i, col, r in [(0, velvet, 0.009), (-1, metal, 0.005), (-3, metal, 0.0026)]:
            g.cable(p[i], r, col)
        g.cable([p[-1, 44], p[-6, 46], p[0, 50]], 0.009, metal)
    # A bronze sun and a cockade, with a wind-bent tuft.
    g.disk([-0.027, 1.697, 0.101], 0.045, 0.013, white, X(pi / 2), 44)
    g.disk([-0.027, 1.697, 0.112], 0.034, 0.009, stone, X(pi / 2), 44)
    g.disk([-0.027, 1.697, 0.118], 0.019, 0.005, metal, X(pi / 2))
    g.stud([-0.027, 1.697, 0.125], 0.013, black)
    rng = np.random.default_rng(413)
    for n, color, h in [(46, white, 0.271), (33, stone, 0.19)]:
        u = np.linspace(0, 1, 11)[None, :]
        y = h * u * rng.uniform(0.77, 1.082, (n, 1))
        x = -0.04 - 0.76 * y - 0.13 * u * u + rng.uniform(-0.041, 0.051, (n, 1)) * u
        z = 0.086 - 0.031 * u + rng.uniform(-0.034, 0.024, (n, 1)) * u
        p = np.stack([x, 1.692 + y - 0.086 * u * u, z], axis=-1)
        g.mesh(strands(p, rng.uniform(0.003, 0.006, (n, 1)) * (1.021 - u) ** 0.68, 4), color)
    origin = v([0.012, 1.634, 0])
    from score import step

    key = 80.70
    anchor = pose(key, step(key)).bones[HEAD]
    centre = xyz(anchor, origin)

    def flight(p, c):
        if c.t <= key:
            return p.bones[HEAD]
        t = c.t - key
        shift = v([-1.891 * t - 0.73 * t * t, 1.696 * t - 1.583 * t * t, 0.392 * t])
        return T(centre + shift) @ X(4.13 * t) @ Y(-3.74 * t) @ Z(5.35 * t) @ T(-centre) @ anchor

    # Start slightly sideways to show the horns from the road.
    for material, pieces in g.parts.items():
        actor.rigid(join(*pieces).place(T(origin) @ Y(0.361) @ T(-origin)), material, flight)


def officer(actor):
    blue = "1b2a41"
    mustard = "d1a153"
    dressed(actor, blue, "e1d8b8", shoes=True, skirt_hem=0.682)
    boots(actor, "officer")
    face(actor, "city")
    tunic(actor, blue, mustard, button=True)
    gown(actor, 0.266, blue, mustard, pleats=7, asym=0.007)
    band(actor, 0.95, FOREARM, "8e2629", 0.101, 0.007, mustard, 0.0012)
    sash(actor, "9c3133", "c69555", width=0.141)
    waist(actor, "321e18", mustard, False, 0.932, 0.081, True)
    collar(actor, "87252b", mustard, 0.028)
    trail(actor, "223047", "a47745", length=0.943, reach=0.385, pattern=0)
    metal = actor.material(109, "dcb364", 0.88, 0.313)
    braid = actor.material(109, "b68236", 0.59, 0.421)
    silver = actor.material(109, "e0d5bb", 0.84, 0.336)
    crimson = actor.material(105, "942e35", rough=0.713)
    # Epaulettes. A separate forest of bouillon fringe hangs from each cord.
    for k, j in [(1, 0), (-1, OTHER)]:
        g = Fittings(actor, COLLAR + j, T(-0.007, 1.395, 0.208 * k) @ X(-0.184 * k))
        g.box([0.0, 0.0, 0.0], [0.129, 0.026, 0.153], crimson)
        g.box([0.004, 0.012, 0.0], [0.123, 0.013, 0.149], braid)
        g.disk([0.0, 0.006, 0.04 * k], 0.072, 0.026, metal)
        g.hoop([0, 0.021, 0.04 * k], 0.061, 0.005, braid)
        g.stud([0, 0.023, 0.04 * k], 0.014, metal)
        for idx, a in enumerate(np.linspace(-0.11, pi + 0.11, 29)):
            x = 0.071 * cos(a)
            z = k * (0.039 + 0.071 * sin(a))
            u = np.linspace(0, 1, 9)
            x1 = x * (1.0 + 0.11 * u) + 0.0017 * np.sin(17 * u + idx)
            y1 = -0.101 * u + 0.013 * cos(a * 3) * u
            z1 = z + 0.018 * k * u + 0.0017 * np.cos(17 * u + idx)
            g.cable(np.stack([x1, y1, z1], axis=1), 0.0042, braid if idx % 2 else metal, 6)
        g.send()
    g = Fittings(actor, CHEST)
    for i in range(3):
        u = np.linspace(0, 1, 23)
        wire = np.stack(
            [
                0.076 + 0.114 * np.sin(0.663 * pi * u),
                1.419 - 0.233 * u - (0.066 + 0.026 * i) * np.sin(pi * u),
                0.218 - 0.177 * u + 0.033 * np.sin(pi * u),
            ],
            axis=1,
        )
        g.cable(wire, 0.0034, braid)
        g.cable(wire + 0.0022 * np.sin(41 * u[:, None]), 0.0028, metal)
    for i in range(3):
        at = [0.191 - 0.01 * i, 1.225 - 0.022 * i, -0.039 - 0.027 * i]
        g.disk(at, 0.017, 0.008, silver if i == 1 else metal, Z(pi / 2))
        g.disk(v(at) + v([0.005, 0, 0]), 0.009, 0.006, crimson, Z(pi / 2))
    g.send()
    g = Fittings(actor, PELVIS)
    g.box([0.19, 0.943, 0.004], [0.016, 0.057, 0.089], metal)
    g.box([0.199, 0.943, 0.004], [0.006, 0.043, 0.073], braid)
    g.stud([0.211, 0.943, 0.004], 0.012, metal)
    # Scabbard hangs from two straps on the left hip.
    dark = actor.material(106, "382e26", rough=0.477)
    for i in range(2):
        g.cable(
            [
                [0.054 - i * 0.147, 0.941, -0.199],
                [0.048 - i * 0.158, 0.812, -0.224],
                [0.029 - i * 0.162, 0.793 - i * 0.078, -0.229],
            ],
            0.013,
            dark,
        )
    g.bar([0.029, 0.792, -0.229], [-0.613, 0.451, -0.228], 0.021, dark)
    for i in [0, 0.16, 0.98]:
        p = v([0.029, 0.792, -0.229]) + v([-0.642, -0.341, 0]) * i
        g.bar(p, p + v([-0.023, -0.012, 0]), 0.023, metal)
    g.bar([0.027, 0.79, -0.23], [0.153, 0.864, -0.23], 0.014, braid)
    g.cable(
        [
            [0.024, 0.848, -0.224],
            [0.102, 0.879, -0.229],
            [0.174, 0.843, -0.234],
            [0.13, 0.783, -0.23],
            [0.056, 0.744, -0.23],
            [0.036, 0.763, -0.23],
            [0.024, 0.848, -0.224],
        ],
        0.006,
        metal,
    )
    g.send()
    lost_hat(actor, metal)


def sailor(actor):
    black = "1e2d3d"
    dressed(actor, black, "252d39", shoes=True, bulky=1.16)
    boots(actor, "field")
    face(actor, "cap")
    tunic(actor, "25364a", "c3a472", drop=0.129, button=True)
    collar(actor, "f1e3be", wide=0.016)
    lapels(actor, "1f2c3d", "798284", 0.058)
    band(actor, 0.945, FOREARM, black, 0.107, 0.008, "b3985a")
    cap(
        actor,
        [
            (0.013, 1.601, 0.123, 0.114),
            (0.012, 1.633, 0.131, 0.115),
            (0.016, 1.651, 0.144, 0.139),
            (0.025, 1.683, 0.165, 0.144),
            (0.021, 1.703, 0.157, 0.137),
            (0.012, 1.712, 0.097, 0.083),
            (0.021, 1.714, 0.001, 0.001),
        ],
        actor.material(105, "e7dfc8", rough=0.739, wear=0.197),
        actor.material(105, black, rough=0.672),
        [2, 4],
        ripple=0.0031,
        angle=0.039,
    )
    trim = actor.material(106, "17212e", rough=0.453)
    metal = actor.material(109, "c8a35a", 0.78, 0.355)
    cap(
        actor,
        [(0.013, 1.601, 0.129, 0.117), (0.012, 1.641, 0.137, 0.126)],
        trim,
        metal,
        [0, 1],
        angle=0.039,
    )
    g = Fittings(actor, HEAD)
    g.mesh(ball(36, 14), trim, T(0.14, 1.605, 0.0) @ Z(-0.22) @ S(0.071, 0.0061, 0.098))
    g.disk([0.147, 1.634, 0], 0.017, 0.009, metal, Z(pi / 2))
    g.stud([0.151, 1.634, 0], 0.011, trim)
    g.send()
    # Coiled hawser, with independent laid strands.
    g = Fittings(actor, CHEST)
    rope = actor.material(106, "b58e5a", rough=0.766, wear=0.41)
    end = actor.material(106, "9d5834", rough=0.681, wear=0.296)
    for i in range(9):
        t = np.linspace(0, tau, 139)
        x = 0.019 + (0.19 + 0.004 * i) * np.cos(t)
        y = 1.198 + 0.237 * np.sin(t) + 0.008 * np.sin(3 * t) - 0.003 * i
        z = 0.129 + 0.007 * i - 0.036 * np.cos(t * 2) - 0.018 * np.sin(t)
        loop = np.stack([x, y, z], axis=1)
        g.cable(loop, 0.0074, rope)
        perturb = 0.0067 * np.stack(
            [np.cos(47 * t) * np.cos(t), np.cos(47 * t) * np.sin(t), np.sin(47 * t)], axis=1
        )
        g.cable(loop + perturb, 0.0023, end, 5)
    g.send()
    windward(actor, "ac4429", "d5a862", 0.516, 0.093, 0.076)


def windward(actor, tint, trim, length, width, fall):
    """Two cut tails, free of the jacket. Folds run from the throat to the tip."""
    # The tucked wrap joins the loose ends to the collar.
    u = np.linspace(0, 1, 24)[:, None]
    t = np.linspace(0, tau, 123, endpoint=False)[None, :]
    co, si = np.cos(t), np.sin(t)
    h = 1.343 + 0.102 * u - 0.042 * co * co - 0.026 * co
    r = 0.107 + 0.076 * (1 - u) ** 1.37 + 0.0052 * np.sin(15 * u + 3 * t)
    width0 = 0.098 + 0.079 * (1 - u) ** 1.36 + 0.0037 * np.sin(9 * u + 3 * si)
    wrap = np.stack((0.017 + r * np.sign(co) * abs(co) ** 0.701, h, width0 * si), axis=2)
    trunk(actor, rings(wrap), actor.material(105, tint, rough=0.723))
    edge(actor, wrap[-2], 0.0024, actor.material(105, trim, rough=0.604), True)
    cloth = actor.material(107, tint, rough=0.71, wear=0.247, arg=1.4)
    cord = actor.material(107, trim, rough=0.536, wear=0.126, arg=1.4)
    for j in range(2):
        t = np.linspace(0, 1, 73)[:, None]
        s = np.linspace(-1, 1, 23)[None, :]
        x = -0.067 - (length - 0.137 * j) * t - 0.009 * s + 0.017 * np.sin(9 * t + 2 * s + j)
        y = (
            1.414
            - fall * t
            - 0.031 * j
            + 0.087 * t * np.sin(6.23 * t + 1.57 * j)
            + 0.53 * width * s
        )
        z = 0.028 + 0.034 * j - 0.022 * s + (0.04 + 0.079 * t) * np.sin(9 * t + s * 1.6 + 2.17 * j)
        p = np.stack([x, y, z], axis=2)
        trunk(actor, Shape(p, gridcols(len(s[0]), len(t))), cloth)
        for i in [0, -1]:
            edge(actor, p[:, i], 0.0023, cord)


def pilot(actor):
    leather = "5e3926"
    wool = "d4c195"
    dressed(actor, leather, "40312a", shoes=True, bulky=1.17)
    boots(actor, "flight")
    face(actor, "cap")
    tunic(actor, leather, "2e221d", drop=0.076, button=True)
    waist(actor, "37231e", "9f744d", False, 0.904, 0.069, True)
    collar(actor, wool, wide=0.045)
    lapels(actor, wool, "76553b", 0.075)
    band(actor, 0.946, FOREARM, wool, 0.071, 0.011, "8d7256", 0.0026)
    sash(actor, "392821", "99836a", sign=-1, width=0.067)
    windward(actor, "d7c6a9", "ab7646", 0.987, 0.129, 0.114)
    leather = actor.material(106, "503020", rough=0.48, wear=0.261)
    brown = actor.material(106, "35211a", rough=0.551, wear=0.274)
    steel = actor.material(109, "a19371", 0.833, 0.331)
    velvet = actor.material(105, "d5bea1", rough=0.724)
    glass = actor.material(147, "6f4330", 0.72, 0.133, wear=0.034)
    cap(
        actor,
        [
            (0.011, 1.598, 0.126, 0.112),
            (0.011, 1.61, 0.132, 0.113),
            (0.011, 1.64, 0.132, 0.109),
            (0.008, 1.681, 0.107, 0.093),
            (0.011, 1.71, 0.06, 0.053),
            (0.01, 1.723, 0.001, 0.001),
        ],
        leather,
        brown,
        [0, 1, 2],
        ripple=0.0021,
    )
    g = Fittings(actor, HEAD)
    for k in (-1, 1):
        # Soft ear, two thicknesses of fleece and a radio cup.
        g.mesh(
            ball(34, 21), leather, T(0.009, 1.548, 0.081 * k) @ Z(-0.14) @ S(0.079, 0.118, 0.024)
        )
        g.mesh(ball(32, 18), velvet, T(0.01, 1.549, 0.087 * k) @ S(0.076, 0.108, 0.023))
        g.disk([0.019, 1.543, 0.103 * k], 0.048, 0.019, leather, X(pi / 2))
        g.disk([0.019, 1.543, 0.114 * k], 0.039, 0.014, brown, X(pi / 2))
        g.hoop([0.019, 1.543, 0.124 * k], 0.034, 0.003, steel, X(pi / 2))
        g.cable(
            [
                [0.027, 1.513, 0.088 * k],
                [0.066, 1.451, 0.071 * k],
                [0.102, 1.433, 0.034 * k],
                [0.118, 1.429, 0],
            ],
            0.009,
            brown,
        )
        g.cable(
            [
                [-0.113, 1.589, 0],
                [-0.083, 1.594, 0.079 * k],
                [0.011, 1.594, 0.11 * k],
                [0.093, 1.588, 0.089 * k],
                [0.148, 1.581, 0.061 * k],
            ],
            0.013,
            brown,
        )
        g.box([0.039, 1.594, 0.114 * k], [0.033, 0.032, 0.006], steel)
        g.box([0.039, 1.594, 0.119 * k], [0.021, 0.021, 0.006], brown)
        at = v([0.149, 1.581, 0.041 * k])
        frame = Y(-k * 0.34) @ Z(-pi / 2)
        normal = frame[:3, 1]
        g.disk(at, 0.035, 0.025, brown, frame)
        g.disk(at + normal * 0.013, 0.031, 0.009, steel, frame)
        g.disk(at + normal * 0.018, 0.028, 0.004, glass, frame)
        g.hoop(at + normal * 0.02, 0.028, 0.0027, steel, frame)
        g.mesh(ball(22, 14), glass, T(at + normal * 0.019) @ frame @ S(0.027, 0.006, 0.027))
    g.cable([[0.159, 1.588, 0.019], [0.167, 1.598, 0], [0.159, 1.588, -0.019]], 0.005, steel)
    g.send()


def outfit(actor):
    {"marble": sculptor, "empire": officer, "voyage": sailor, "flight": pilot}[actor.name](actor)

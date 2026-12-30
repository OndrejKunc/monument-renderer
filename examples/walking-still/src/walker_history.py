"""Walking Still • the first farmers, courts of the two rivers and a pilgrim.

The props follow the same primary grip throughout. Stalks, tassels, beads,
and folds are dimensional and cast into the moving cloth beneath them.
"""

from math import pi, tau

import numpy as np
from monument.geometry import ball, join, ribbon
from monument.space import S, T, X, Z, unit, v

from walker_boots import boots
from walker_cloth import (
    collar,
    cuffs,
    dressed,
    leg_wrap,
    loop,
    trunk,
    waist,
    weights,
)
from walker_face import face
from walker_form import ARM, CHEST, FOREARM, HEAD, OTHER, PELVIS, SHIN, ramp
from walker_gear import Fittings
from walker_mesh import rings, strands, tube
from walker_props import staff
from walker_weave import band, gown, sash, trail, tunic


def cap(actor, profile, material, trim=None, levels=(), *, ripple=0.0, angle=0.0, n=128):
    ring = tube(profile, n)
    t = np.linspace(0, tau, n, endpoint=False)[None, :]
    u = np.linspace(0, 1, len(profile))[:, None]
    ring[:, :, 1] += ripple * (np.sin(2 * t + 3 * u) + 0.281 * np.sin(7 * t + 2 * u))
    ring[:, :, 1] += angle * ring[:, :, 0]
    actor.sew(rings(ring), material, HEAD)
    if trim:
        for i in levels:
            actor.sew(loop(ring[i], 0.0023), trim, HEAD)
    return ring


def farming(actor):
    dressed(actor, "bea280", "8a6041", bare=True, roll=1.077, skirt_hem=0.562)
    face(actor, "cap")
    tunic(actor, "b59064", "634a39", drop=0.004)
    gown(actor, 0.378, "927250", "c59d62", pleats=12, asym=0.036)
    collar(actor, "b59064", wide=0.034)
    cuffs(actor, "bd9775", "684338", sleeve=1.056, legs=False)
    waist(actor, dark="4e3527", braid="b88c57", width=0.067, coat=True)
    sash(actor, "6a6960", "d9bf85", width=0.071, sign=-1)
    band(actor, 0.412, SHIN, "42372b", 0.089, 0.005, "907157", 0.003)
    band(actor, 1.012, FOREARM, "634337", 0.066, 0.001, "be975c", 0.002)
    straw = actor.material(144, "bc8e50", rough=0.769, wear=0.372)
    gold = actor.material(105, "d7ba78", rough=0.69, wear=0.177)
    trim = actor.material(106, "5b432c", rough=0.737, wear=0.247)
    brim = cap(
        actor,
        [
            (0.012, 1.564, 0.218, 0.193),
            (0.012, 1.564, 0.244, 0.223),
            (0.012, 1.569, 0.242, 0.221),
            (0.012, 1.578, 0.212, 0.193),
            (0.012, 1.596, 0.145, 0.132),
            (0.012, 1.605, 0.14, 0.125),
            (0.012, 1.615, 0.137, 0.121),
            (0.012, 1.632, 0.135, 0.119),
            (0.012, 1.651, 0.129, 0.114),
            (0.009, 1.696, 0.113, 0.108),
            (0.006, 1.707, 0.064, 0.053),
            (0.006, 1.711, 0.002, 0.001),
        ],
        straw,
        gold,
        [1, 5, 8, 10],
        ripple=0.0058,
        angle=0.105,
        n=164,
    )
    for i in [6, 7]:
        actor.sew(loop(brim[i], 0.006), trim, HEAD)
    rng = np.random.default_rng(945)
    t = np.linspace(0, tau, 211, endpoint=False)[:, None]
    n = len(t)
    u = np.linspace(0, 1, 7)[None, :]
    centre = brim[1, rng.integers(0, len(brim[0]), n)]
    out = unit(centre * v([1.0, 0.0, 1.0]))[:, None]
    length = rng.uniform(0.006, 0.034, (n, 1))
    path = centre[:, None] + out * length[:, :, None] * u[:, :, None]
    path[:, :, 1] -= length * u * (0.25 + 0.41 * u) + 0.003 * np.cos(t * 9) * u
    path[:, :, 2] -= 0.004 * np.sin(t + u) * u
    actor.sew(strands(path, rng.uniform(0.00046, 0.00135, (n, 1)) * (1.021 - u), 3), gold, HEAD)
    p = Fittings(actor, HEAD)
    for k in (-1, 1):
        p.cable(
            [
                [0.075, 1.587, 0.107 * k],
                [0.071, 1.526, 0.081 * k],
                [0.088, 1.439, 0.056 * k],
                [0.091, 1.408, 0.017 * k],
                [0.092, 1.392, 0],
            ],
            0.0029,
            trim,
        )
    p.stud((0.092, 1.392, 0), 0.007, gold)
    p.send()
    staff(actor, True)


def mantle(actor, color, metal):
    """Four courses of overlapping gold and enamel petals below the gorget."""
    u = np.linspace(0, 1, 33)[:, None]
    t = np.linspace(0, tau, 169, endpoint=False)[None, :]
    r = 0.099 + 0.087 * u
    z = (0.117 + 0.143 * u) * np.sign(np.sin(t)) * abs(np.sin(t)) ** 0.724
    y = 1.442 - 0.119 * u - 0.043 * u * (1 + np.cos(t)) + 0.092 * np.sin(t) ** 2 * u
    x = 0.018 + (r + 0.013) * np.sign(np.cos(t)) * abs(np.cos(t)) ** 0.687
    p = np.stack((x, y, z), axis=-1)
    trunk(actor, rings(p, flip=False), color)
    for j in (0, 8, 16, 24, 32):
        trunk(actor, loop(p[j], 0.0042), metal)
    bead = actor.material(109, "3d9d9c", 0.42, 0.253)
    coral = actor.material(109, "b24323", 0.21, 0.346)
    for row, count in enumerate((47, 58, 68, 79)):
        pieces = [[], [], []]
        ring = p[4 + 8 * row]
        steps = np.linalg.norm(np.roll(ring, -1, axis=0) - ring, axis=1)
        distance = np.r_[0.0, np.cumsum(steps)] / steps.sum()
        for j in range(count):
            arc = np.interp((j + 0.5 * (row % 2)) / count, distance, np.arange(len(distance)))
            i = int(arc)
            # Interpolate along the collar instead of snapping two
            # neighbouring stones to the same fold.
            strand = p[:, i] + (p[:, (i + 1) % 169] - p[:, i]) * (arc - i)
            path = strand[1 + 8 * row : 8 + 8 * row]
            sizes = [0.0008, 0.0043, 0.0057, 0.0064, 0.0058, 0.0043, 0.0009]
            pieces[(row + (2 if j % 4 else 0)) % 3].append(ribbon(path, sizes, 7))
        for mesh, mat in zip(pieces, (metal, bead, coral)):
            if mesh:
                trunk(actor, join(*mesh), mat)


def nile(actor):
    from history_regalia import bracelets, uraeus

    dressed(actor, "d1b993", "ddd5bf", bare=True, roll=1.16, skirt_hem=0.558)
    face(actor, "crown")
    tunic(actor, "cead7d", "cc9e54", pattern=1, drop=0.015)
    gown(actor, 0.383, "e3d6ba", "c8a05b", 1, pleats=37, asym=0.024)
    waist(actor, "193750", "c99b54", False, 0.934, 0.097, coat=True)
    band(actor, 0.149, SHIN, "ad7f35", 0.054, 0.003, "367677", 0.0014)
    gold = actor.material(109, "e1ac55", 0.874, 0.353, wear=0.145)
    enamel = actor.material(109, "113e65", 0.391, 0.261, wear=0.141)
    stone = actor.material(109, "5ba698", 0.39, 0.24)
    bracelets(actor, gold, enamel, stone)
    mantle(actor, enamel, gold)
    # Nemes. Real wavy stripes around the bias-cut linen panel and two lappets.
    striped = actor.material(145, "214775", 0.116, 0.494, wear=0.14)
    still = actor.material(106, "645337", 0.126, 0.641, wear=0.16)
    cap(
        actor,
        [
            (-0.07, 1.513, 0.051, 0.056),
            (-0.012, 1.563, 0.108, 0.122),
            (0.009, 1.606, 0.144, 0.149),
            (0.012, 1.618, 0.143, 0.148),
            (0.009, 1.652, 0.134, 0.127),
            (0.01, 1.692, 0.114, 0.111),
            (0.012, 1.716, 0.049, 0.043),
            (0.012, 1.72, 0.001, 0.001),
        ],
        striped,
        gold,
        [2, 3, 5],
        ripple=0.0015,
        angle=0.018,
    )
    u = np.linspace(0, 1, 49)[:, None]
    t = np.linspace(0, tau, 68, endpoint=False)[None, :]
    g = Fittings(actor, HEAD)
    for k in (-1, 1):
        # The flared edge curves over the ear. Tuck both lappets inside
        # the collar, out of the way of the strands below the throat.
        cx = np.interp(u, [0, 0.15, 0.39, 0.61, 0.79, 1], [0.045, 0.01, 0.006, 0.038, 0.057, 0.062])
        half = np.interp(
            u,
            [0, 0.13, 0.25, 0.48, 0.65, 0.82, 1],
            [0.056, 0.112, 0.127, 0.123, 0.093, 0.058, 0.032],
        )
        flare = np.interp(
            u, [0, 0.143, 0.323, 0.5, 0.715, 1], [0.085, 0.136, 0.154, 0.149, 0.106, 0.067]
        )
        thick = np.interp(u, [0, 0.19, 0.42, 0.71, 1], [0.026, 0.036, 0.038, 0.034, 0.026])
        x = cx + half * np.cos(t)
        y = (
            1.664
            - 0.334 * u
            - 0.047 * np.maximum(0, -np.cos(t)) * np.sin(pi * u)
            + 0.0038 * np.sin(4 * t + u)
        )
        z = k * (flare + thick * np.sin(t) - 0.048 * np.cos(t) * np.sin(pi * u) ** 2)
        q = np.stack((x, y, z), axis=2)
        actor.sew(rings(q, flip=k < 0), striped, HEAD)
        for i in [1, -1, -3]:
            g.mesh(loop(q[i], 0.0028), gold)
        g.cable(q[:, 15], 0.0025, gold)
        g.cable(q[:, 20], 0.002, gold)
        # Border ledge under each flap.
        g.cable(q[:, 51], 0.0024, still)
        g.stud(q[-3, 14], 0.009, stone)
        g.hoop([0.056, 1.511, 0.104 * k], 0.023, 0.0037, gold, X(pi / 2), 24)
    uraeus(g, gold, enamel, actor.material(109, "b94124", 0.21, 0.26))
    g.send()
    p = Fittings(actor, CHEST)
    for k in (-1, 1):
        p.cable(
            [[0.204, 1.258, 0.037 * k], [0.204, 1.242, 0.029 * k], [0.199, 1.222, 0.018 * k]],
            0.0036,
            gold,
        )
    p.disk((0.197, 1.208, 0), 0.041, 0.012, gold, Z(pi / 2))
    p.disk((0.205, 1.208, 0), 0.031, 0.007, enamel, Z(pi / 2))
    p.mesh(ball(18, 12), stone, T(0.211, 1.208, 0) @ S(0.009, 0.021, 0.021))
    p.send()
    for j in range(3):
        q = v(
            [
                [0.181, 0.952, 0.045 * (j - 1)],
                [0.199, 0.882, 0.042 * (j - 1)],
                [0.191, 0.79, 0.039 * (j - 1)],
                [0.214, 0.734, 0.039 * (j - 1)],
            ]
        )
        leg_wrap(actor, ribbon(q, 0.009, 8), enamel if j == 1 else gold, 0.42)


def court_sleeves(actor):
    """Lacquered wrist facing over a broad hanging robe sleeve."""
    a = actor.form
    textile = actor.material(143, "732626", rough=0.583, wear=0.154, arg=1, opt=2)
    dark = actor.material(105, "2c2028", rough=0.642, wear=0.17)
    metal = actor.material(109, "cea35d", 0.61, 0.39)
    from walker_form import COLLAR

    for k, j in [(1, 0), (-1, OTHER)]:
        u = np.linspace(0.0, 1.0, 45)[:, None]
        t = np.linspace(0, tau, 81, endpoint=False)[None, :]
        # Bend through the actual elbow centre, without a second duplicate joint.
        h = np.column_stack(
            [
                np.interp(u[:, 0], [0, 0.562, 1], [c, m, d])
                for c, m, d in zip(a.shoulder, a.elbow, a.wrist)
            ]
        )
        r = 0.102 + 0.034 * u + 0.0051 * np.sin(10 * t + 4.5 * u)
        x = h[:, 0:1] + r * np.cos(t) - 0.108 * u * u * (1.0 - np.cos(t))
        y = h[:, 1:2] - 0.041 * np.sin(t) * u + 0.038 * np.cos(t) * u + 0.005 * np.sin(5 * t)
        z = k * (h[:, 2:3] + r * np.sin(t))
        q = np.stack([x, y, z], axis=2)
        # The sleeve head and facing share the same shoulder gather.
        # A soft cap hides the under-robe as the arm swings back.
        crown = np.linspace(1.0, 0.04, 12)[:, None]
        profile = 0.103 - 0.012 * crown - 0.059 * crown**3 + 0.003 * np.sin(t * 10)
        x0 = -0.009 + profile * np.cos(t)
        y0 = 1.31 + 0.092 * crown + 0.005 * np.sin(5 * t) * (1.0 - crown)
        z0 = k * (0.178 + profile * np.sin(t) - 0.062 * crown**3)
        q = np.concatenate((np.stack([x0, y0, z0], axis=2), q))

        def sleeve(mesh, material, j=j):
            r = ramp(0.989, 1.14, mesh.data[:, 1])
            cap = ramp(1.281, 1.389, mesh.data[:, 1])
            actor.sew(
                mesh,
                material,
                weights(len(r), {ARM + j: r - cap, FOREARM + j: 1 - r, COLLAR + j: cap}),
            )

        sleeve(rings(q[:-6], flip=k < 0), textile)
        sleeve(rings(q[-7:], flip=k < 0), dark)
        for i in (-8, -6, -2):
            sleeve(loop(q[i], 0.0042), metal)
        for i, d in ((10, 0.003), (13, 0.0019)):
            sleeve(loop(q[i], d), metal)


def silk(actor):
    dressed(actor, "69202a", "252024", shoes=True, skirt_hem=0.148, bulky=0.219)
    boots(actor, "field")
    face(actor, "crown")
    tunic(actor, "772228", "dcad62", pattern=2)
    from walker_pilgrim import lower
    from walker_drape import DAMASK

    lower(actor, DAMASK)
    court_sleeves(actor)
    trail(actor, "752327", "dfb05a", length=1.079, reach=0.47, pattern=2)
    sash(actor, "202128", "ba8a46", sign=1, pattern=2, width=0.094)
    waist(actor, "191d27", "dbab55", False, 0.944, 0.108, coat=True)
    collar(actor, "231d25", "d4ad62", 0.047)
    black = actor.material(106, "1e1620", 0.213, 0.42)
    gold = actor.material(109, "dab26a", 0.827, 0.314)
    garnet = actor.material(109, "972327", 0.347, 0.264)
    jade = actor.material(109, "428a78", 0.37, 0.247)
    ivory = actor.material(109, "ede3c3", 0.16, 0.31)
    cap(
        actor,
        [
            (0.022, 1.588, 0.108, 0.089),
            (0.022, 1.61, 0.121, 0.106),
            (0.021, 1.628, 0.118, 0.104),
            (0.019, 1.711, 0.107, 0.094),
            (0.015, 1.73, 0.086, 0.084),
            (0.016, 1.779, 0.079, 0.077),
        ],
        black,
        gold,
        [1, 2, 4, 5],
        angle=0.048,
    )
    g = Fittings(actor, HEAD)
    # Flat lacquerboard, red underside, hand-threaded drops.
    g.box([0.023, 1.769, 0], [0.387, 0.021, 0.245], black, Z(-0.061), 0.036)
    g.box([0.023, 1.762, 0], [0.39, 0.006, 0.247], gold, Z(-0.061), 0.027)
    g.box([0.023, 1.757, 0], [0.375, 0.006, 0.233], garnet, Z(-0.061), 0.027)
    for k in (-1, 1):
        g.bar([0.041, 1.671, 0.081 * k], [0.042, 1.67, 0.142 * k], 0.006, gold)
        g.stud([0.042, 1.67, 0.142 * k], 0.011, garnet)
        for i in range(-4, 5):
            n = 8 + ((i + k) % 2) + 2 * (k == -1)
            t = np.arange(n)
            x = 0.023 + 0.188 * k - 0.021 * t / n + 0.007 * np.sin(2.42 * i + 0.6 * t)
            y = 1.748 - 0.011 * k - 0.0177 * t
            z = 0.026 * i + 0.0041 * np.sin(i + 0.37 * t)
            pts = np.stack([x, y, z], axis=1)
            g.cable(pts, 0.00138, gold, 5)
            for j, p in enumerate(pts):
                g.stud(
                    p, 0.006 if j < n - 1 else 0.008, [jade, ivory, garnet, gold][(i + j) % 4], 9
                )
    g.disk([0.137, 1.646, 0], 0.02, 0.014, gold, Z(pi / 2))
    g.stud([0.145, 1.646, 0], 0.012, jade)
    g.send()
    g = Fittings(actor, PELVIS)
    g.box([0.181, 0.94, 0.0], [0.016, 0.087, 0.121], gold)
    g.box([0.19, 0.94, 0.0], [0.011, 0.07, 0.092], black)
    g.hoop([0.199, 0.94, 0], 0.029, 0.006, jade, Z(pi / 2))
    g.stud([0.198, 0.94, 0], 0.017, gold)
    g.send()


def pilgrim(actor):
    from walker_pilgrim import lower, waistcoat, cloak

    dressed(actor, "d7bf98", "ac9676", bare=True, roll=0.978, skirt_hem=0.22)
    face(actor, "pilgrim")
    lower(actor)
    waistcoat(actor)
    cuffs(actor, "dcc59f", "996744", sleeve=0.969, legs=False)
    cloak(actor)


def outfit(actor):
    {"fields": farming, "nile": nile, "silk": silk, "palms": pilgrim}[actor.name](actor)

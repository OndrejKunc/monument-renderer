"""Medal of Europe. Relief, engraving, hour markers, die-struck stars and sunburst cuts."""

import json
from typefoundry import *
from embers import spray
from look import *


@lru_cache(None)
def mapmesh():
    data = json.loads((ASSETS / "coast.json").read_text())
    return join(*[solid(loops[0], 0.195, loops[1:]) for loops in data])


@lru_cache(None)
def star():
    xy = []
    for k in range(10):
        a = k * tau / 10
        r = 0.386 if k % 2 else 1.0
        xy.append((r * sin(a), r * cos(a)))
    body = solid(xy, 0.074)
    faces = []
    for i in range(10):
        a = v([*xy[i], 0.037])
        b = v([*xy[(i + 1) % 10], 0.037])
        faces.append(Shape([b, a, (0, 0, 0.224)], [[0, 1, 2]]))
    return join(body, *faces)


def medallion(variant, small=False):
    s = Scene(small)
    zinc = mat("4e5565", 0.86, 0.34, 0, 0.59)
    edge = mat("c88a35", 0.89, 0.32, 0, 0.43)
    old = mat("b0884b", 0.8, 0.42, 0, 0.56)
    s.cyl((0, 0, -0.46), 7.8, 0.65, gun, X(pi / 2), 256)
    s.cyl((0, 0, -0.155), 4.45, 0.31, mat("122b53", 0.63, 0.32, 0, 0.4, 3), X(pi / 2), 256, 0.008)
    # A constellation of concentric steel bezels.
    for i, (r, w, z, d, skin) in enumerate(
        [
            (6.88, 0.6, -0.21, 0.32, gun),
            (6.12, 0.1, -0.06, 0.08, old),
            (5.95, 0.35, -0.06, 0.21, zinc),
            (5.6, 0.184, -0.04, 0.28, gun),
            (5.51, 0.06, 0.12, 0.08, edge),
            (5.43, 0.97, -0.04, 0.142, mat("0c244e", 0.51, 0.29, 0, 0.44, 3)),
            (4.44, 0.076, 0.02, 0.15, old),
            (4.34, 0.049, 0.01, 0.14, edge),
            (4.221, 0.015, 0.013, 0.028, bronze),
            (4.182, 0.01, 0.014, 0.028, old),
            (5.302, 0.02, 0.045, 0.02, gold),
            (5.332, 0.01, 0.045, 0.02, gold),
        ]
    ):
        s.add(wheel(1.0 - w / r, 360), T(z=z) @ X(pi / 2) @ S(r, d, r), skin)
    for r, w, z, col in [
        (4.26, 0.012, 0.044, lit("ffc773", 4)),
        (5.47, 0.012, 0.084, lit("ffae39", 7)),
        (6.64, 0.034, -0.047, lit("ff8d16", 2)),
        (7.08, 0.015, -0.047, lit("ff9e26", 2)),
    ]:
        s.hoop((0, 0, z), r, w, col, X(pi / 2), 256)
    for i, (num, rr, l, w, z, surf) in enumerate(
        [
            (360, 5.723, 0.14, 0.026, 0.057, silver),
            (180, 6.51, 0.69, 0.096, -0.054, gun),
            (36, 6.29, 0.19, 0.102, 0.018, edge),
            (144, 4.118, 0.038, 0.006, 0.02, old),
        ]
    ):
        s.add(
            cube(0.035, 1),
            [
                Z(j * tau / num) @ T(rr, 0, z) @ S(l * (1 if j % 5 else 1.64), w, 0.019)
                for j in range(num)
            ],
            surf,
        )
    # Each raised five-pointed star seats against its own die. All crowns stay upright.
    for i in range(12):
        a = i * tau / 12
        pos = 4.885 * v([sin(a), cos(a), 0])
        base = T(*pos)
        s.add(star(), base @ T(z=0.04) @ S(0.455, 0.455, 0.14), bronze)
        s.add(
            star(),
            base @ T(z=0.10) @ S(0.423, 0.423, 0.96),
            mat("ffbf55", 0.93, 0.302, 0, 0.29, 4, i),
        )
    from continent import relief

    if variant != "punch":
        s.add(
            relief(),
            T(0.31, -0.128, 0.128) @ S(0.887, 0.887, 1.0),
            mat("d19844", 0.92, 0.417, 0.0, 0.47, 5),
        )
    engine_turn(s)
    # Longitude arcs are actually engraved in the die.
    theta = np.arange(360) * tau / 360
    for radius in [1.035, 2.067, 3.072, 3.971]:
        s.hoop((0, 0, 0.009), radius, 0.005, bronze, X(pi / 2), 160)
    spokes = np.stack((np.sin(theta[::15]), np.cos(theta[::15]), theta[::15] * 0), axis=-1)
    s.beam(spokes * 0.25, spokes * 4.143, 0.007, 0.012, bronze)
    if variant in ("europa", "title"):
        s.box((0, -0.12, 0.387), (7.81, 1.44, 0.127), mat("050e1d", 0.54, 0.32, 0, 0.21), 0.029)
        for k in (-1, 1):
            s.box((0.0, -0.12 + 0.698 * k, 0.457), (7.58, 0.014, 0.029), gold, 0.03)
        raised_type(
            s,
            "EUROPE",
            (0, -0.135, 0.513),
            6.89,
            0.136,
            mat("ffe3a2", 0.774, 0.272, 0.218, 0.323),
            0.113,
            719,
        )
        for k in (-1, 1):
            s.box((0.0, -0.12 + 0.659 * k, 0.457), (7.46, 0.005, 0.021), bronze, 0.031)
            s.add(ball(16, 8), T(3.698 * k, -0.121, 0.451) @ S(0.044, 0.044, 0.02), gold)
    spray(
        s,
        790,
        pos=(0, 0, 0.4),
        spread=(6.1, 6.1, 0.42),
        vel=(0.06, 0.42, 0.33),
        r=0.009,
        life=3.1,
        color=(4.0, 2.0, 0.49),
    )
    for k in range(12):
        th = k * tau / 12
        x, y = sin(th), cos(th)
        spray(
            s,
            84,
            at=0.125 + k * 0.027,
            pos=(x * 4.88, y * 4.88, 0.22),
            spread=(0.22, 0.19, 0.08),
            vel=(x * 2.0, y * 2.0, 2.8),
            variation=(3.1, 3.1, 1.4),
            color=(21.0, 6.4, 0.44),
            g=(0, -6.0, -1.0),
            r=0.0075,
            life=0.85,
            mode=1,
            span=0.061,
            seed=30 + k,
        )
    return s


def minted(c):
    midnight(c)
    c.interior = 1
    c.key = (3.58, 2.56, 1.22)
    c.sun = (-0.47, 0.66, 0.54)
    c.exposure = 0.646
    c.density = 0.0081
    c.bloom = 0.79
    c.rays = 0.02
    c.env = 0.43
    c.shadow = (0.0, 4.8, 0.0, 1.58) if c.name == "strike" else (0, 0, 0, 6.441)
    c.shade(0, 0.353)
    c.shade(2, 0.33)
    c.probe = (0, 0.317, 0.196)
    c.penumbra = 0.027
    t = c.t
    u = c.u
    c.lamp(0, (-1 + 5 * sin(2 * t), 2.71, 2.17), (64.0, 38.0, 12.0), 0.93, 0.009)
    c.lamp(1, (-4.0, -4.0 + 7.0 * u, 1.61), (12.0, 34.0, 64.0), 1.32, 0.004)
    c.lamp(2, (4.1, 3.0 - 5 * u, 0.81), (38.0, 18.0, 4.7), 0.68, 0.016)
    c.lamp(3, (-0.22, -3.0, 2.0), (7.0, 10.0, 20.0), 1.38)
    c.aux[1] = [min(6.0, 4.7 * (t - 0.144)), c.pulse, c.t, 0.2]


def engine_turn(s):
    # The outer edge is milled. Two gold wires interlace inside twelve fixed stars.
    count = 624
    shader = mat("715435", 0.856, 0.447, 0.021, 0.42)
    a = np.linspace(0.0, tau, count, endpoint=False)
    m = np.stack([Z(float(t)) for t in a])
    s.add(cube(0.093, 1), m @ T(5.942, 0.0, 0.062) @ Z(0.23) @ S(0.214, 0.027, 0.059), shader)
    s.add(ball(10, 6), m[::2] @ T(4.397, 0.0, 0.116) @ S(0.017), gold)
    s.add(ball(10, 6), m[::3] @ T(5.564, 0.0, 0.171) @ S(0.024), gold)
    z = np.linspace(0, tau, 3457)
    for k in (-1, 1):
        radius = 4.902 + 0.148 * np.sin(12.0 * z + 0.23 * k) + 0.052 * np.sin(48.0 * z - 0.518 * k)
        x = radius * np.sin(z + pi / 12)
        y = radius * np.cos(z + pi / 12)
        h = 0.038 + 0.0033 * np.cos(24.0 * z + 0.714 * k)
        s.pipe(np.stack((x, y, h), axis=-1), 0.0064, shader, 6)
    # Radial engine ruling. Each lobe clears its adjacent collet.
    a = np.arange(360) * tau / 360
    pawl = solid(
        [(-0.023, -0.071), (0.024, -0.071), (0.012, 0.06), (0.0, 0.108), (-0.012, 0.067)], 0.037
    )
    settings = [Z(t) @ T(0.0, 4.533, 0.064) for t in a if abs(cos(6 * t)) < 0.84]
    s.add(pawl, settings, bronze)
    stem = np.linspace(0.0, 1.0, 17)[:, None]
    edge = np.linspace(-1.0, 1.0, 9)[None, :]
    leaf = surface(
        0.283 * stem,
        0.061 * edge * np.sin(stem * pi) ** 0.83,
        0.037 * np.sin(stem * pi) * (1.0 - np.abs(edge) * 0.639) - 0.0039 * edge**2,
    )
    mounts = []
    tips = []
    for gap in range(12):
        axis = gap * tau / 12.0 + pi / 12
        for direction in (-1, 1):
            for j in range(5):
                yaw = axis + direction * (0.014 + 0.0273 * j)
                for side in (-1, 1):
                    base = (
                        Z(-yaw)
                        @ T(0.0, 4.889, 0.044)
                        @ S(direction, 1.0, 1.0)
                        @ Z(side * (0.72 - 0.067 * j))
                        @ S(0.806, 0.804, 0.81)
                    )
                    mounts.append(base)
                    tips.append(base @ T(0.109, 0.0, 0.0265) @ S(0.105, 0.0027, 0.002))
    s.add(leaf, mounts, mat("b78345", 0.917, 0.421, 0.0, 0.474))
    s.add(ball(10, 4), tips, gold)
    ring = m[::52] @ Z(pi / 12) @ T(0.0, 4.901, 0.084)
    s.add(drum(28, 0.12), ring @ X(pi / 2) @ S(0.051, 0.07, 0.051), bronze)
    s.add(ball(16, 8), ring @ T(0.0, 0.0, 0.039) @ S(0.031), gold)
    # A finely cut raised rim on each star throws a thin oblique reflection.
    tips = np.stack(
        [T(4.885 * sin(k * tau / 12), 4.885 * cos(k * tau / 12), 0.0) for k in range(12)]
    )
    path = v(
        [
            (
                0.452 * sin(k * tau / 10) * (0.386 if k % 2 else 1.0),
                0.452 * cos(k * tau / 10) * (0.386 if k % 2 else 1.0),
                0.076,
            )
            for k in range(11)
        ]
    )
    for i in range(10):
        s.add(drum(12, 0.0), tips @ bar(path[i], path[i + 1], 0.0083), gold)
    # A buried, wider base catches the glow from the strike.
    s.add(star(), tips @ T(z=0.049) @ S(0.48, 0.48, 0.117), mat("694320", 0.84, 0.336, 0.0, 0.471))

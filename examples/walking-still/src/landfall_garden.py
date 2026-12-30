"""Salt garden of the basalt coast. Folded leaves and branching seed heads."""

from functools import lru_cache
from math import cos, sin, tau

import numpy as np
from earthwork import noise, step
from monument.geometry import Shape, ball, gridcols, join, mat, ribbon
from monument.space import S, T, series, v


def leaf(at, angle, reach, height, curl, radius, petal, rows, twist):
    """The central fold rolls as the fresh growth uncurls.

    The integer part of the second UV separates rosette, sheath and
    flower. The fraction locates the vein and the two translucent margins.
    """
    t = np.linspace(0.0, 1.0, rows)[:, None]
    u = v([-1.0, 0.0, 1.0])[None, :]
    heading = angle + twist * t
    spread = reach * t * (0.59 + 0.41 * t)
    width = radius * np.sin(0.153 + 2.921 * t) ** 0.73 * (0.86 + 0.23 * t)
    rib = width * (1.0 - np.abs(u)) * 0.497
    rise = t * (height + curl * (1.0 - t))
    x = at[0] + np.cos(heading) * spread - np.sin(heading) * width * u
    z = at[2] + np.sin(heading) * spread + np.cos(heading) * width * u
    y = at[1] + rise + rib + 0.29 * np.sin(0.83 + 3.0 * t) * u * width
    uv = np.stack(np.broadcast_arrays(t, petal + 0.5 + u * 0.48), -1)
    shade = (0.43 + 0.56 * t + 0.011 * u) if not petal else (0.71 + 0.27 * t + 0.017 * u)
    return Shape(np.stack((x, y, z), -1), gridcols(3, rows), uv=uv, ambient=shade)


def branch(points, radius):
    tube = ribbon(points, np.linspace(radius, 0.42 * radius, len(points)), 4)
    tube.data[:, 6] = np.repeat(np.linspace(0.0, 1.0, len(points)), 4)
    tube.data[:, 7] = 2.5
    return tube


@lru_cache(maxsize=24)
def plant(seed, flower):
    rng = np.random.default_rng(seed)
    parts = []
    angle = rng.uniform(-0.3, 0.3)
    count = int(rng.integers(7, 11))
    for j in range(count):
        whorl = j / count
        angle += 2.399 + rng.uniform(-0.281, 0.281)
        reach = rng.uniform(0.193, 0.276) * (1.0 - 0.81 * whorl)
        height = 0.067 + 0.178 * whorl + rng.uniform(-0.031, 0.057)
        curl = rng.uniform(0.19, 0.331) * (1.0 - 0.641 * whorl)
        at = (0.004 * cos(angle), -0.003, 0.004 * sin(angle))
        parts.append(
            leaf(
                at,
                angle,
                reach,
                height,
                curl,
                rng.uniform(0.023, 0.042),
                0,
                5,
                rng.uniform(-0.571, 0.571),
            )
        )
    if not flower:
        return join(*parts)
    # A bent stem carries two sprays of translucent salt. Golden sheaths
    # alternate around the stem, with a second smaller rosette at each fork.
    t = np.linspace(0.0, 1.0, 8)
    height = rng.uniform(0.46, 0.656)
    theta = angle + 0.73 * np.sin(2.7 * t)
    splay = rng.uniform(0.078, 0.179) * t**1.67
    path = np.stack((splay * np.cos(theta), height * t, splay * np.sin(theta)), 1)
    parts.append(branch(path, 0.0093))
    for j in range(2, 7):
        angle += 2.399 + rng.uniform(-0.181, 0.181)
        parts.append(
            leaf(
                path[j],
                angle,
                0.14 - 0.0103 * j,
                0.061 + 0.007 * j,
                0.067,
                rng.uniform(0.013, 0.029),
                1,
                4,
                rng.uniform(-0.61, 0.61),
            )
        )
    for tier in range(2):
        radius = 1.0 - tier * 0.241
        tip = path[-1]
        if tier:
            theta = angle + 2.22
            fork = path[4] + v([0.13 * cos(theta), 0.119, 0.13 * sin(theta)])
            tip = fork + v([0.017, 0.071, -0.011])
            parts.append(branch([path[4], fork, tip], 0.0068))
        plume = seed % 3 == 2 and tier == 0
        for j in range(5 - tier):
            angle += 2.399
            wing = rng.uniform(0.048, 0.092) * radius
            rise = rng.uniform(0.046, 0.124) * radius
            if plume:
                # The long vanes echo the fan on the visitor's ear.
                angle = seed + 0.53 * j
                wing = 0.059 + 0.021 * j
                rise = 0.147 - 0.019 * j
            parts.append(leaf(tip, angle, wing, rise, 0.073, 0.0183 * radius, 3, 4, 0.361))
        if not tier and seed % 3 != 0:
            for j in (-1, 1):
                direction = angle + 0.73 * j
                arc = v([cos(direction), 0.0, sin(direction)])
                start = tip + v([0.0, 0.019, 0.0])
                joint = start + 0.033 * arc + [0.0, 0.076, 0.0]
                end = joint + 0.027 * arc + v([0.0, 0.018 + 0.017 * j, 0.0])
                parts.append(branch([start, joint, end], 0.00261))
                grain = ball(4, 2).place(T(*end) @ S(0.0057, 0.0081, 0.0057))
                grain.data[:, 6:8] = (1.0, 4.5)
                parts.append(grain)
        pearl = ball(5, 3).place(
            T(*(tip + [0.0, 0.027 * radius, 0.0]))
            @ S(0.013 * radius, 0.031 * radius, 0.013 * radius)
        )
        pearl.data[:, 6:8] = (1.0, 4.5)
        parts.append(pearl)
    return join(*parts)


def roots(floor):
    """Salt collects in furrows. Only prostrate leaves survive the wind
    on the two low passes, where the camera drops to the walkers' ankles.
    """
    rng = np.random.default_rng(537)
    x, z = np.meshgrid(np.linspace(-6.0, 51.0, 176), np.linspace(1.31, 9.81, 31))
    x = x.ravel() + rng.uniform(-0.281, 0.281, x.size)
    z = z.ravel() + rng.uniform(-0.186, 0.186, z.size)
    seam = noise(x * 0.44, z * 0.37, 377)
    tide = step(1.167, 1.961, z + 0.217 * seam)
    salt = 0.653 + 0.281 * seam + 0.178 * noise(1.41 * x, 0.916 * z, 18)
    field = step(16.0, 25.0, x)
    favor = (0.41 + 0.54 * field) * np.clip(salt, 0.073, 0.983)
    flat = np.maximum(
        step(10.0, 11.91, x) * (1.0 - step(17.0, 18.64, x)),
        step(19.8, 21.0, x) * (1.0 - step(26.0, 27.04, x)),
    )
    flat *= 1.0 - step(3.83, 4.87, z)
    ok = rng.random(x.size) < favor * tide * (1.0 - 0.80 * flat)
    x, z, tide, flat, field, salt = (q[ok] for q in (x, z, tide, flat, field, salt))
    y = floor(x, z)
    n = x.size
    size = np.clip(0.857 + 0.174 * salt + rng.normal(0.0, 0.24, n), 0.387, 1.271)
    size *= 0.41 + 0.59 * tide
    size *= 0.753 + 0.247 * step(1.57, 3.98, z)
    height = size * np.clip(0.936 + 0.323 * noise(0.581 * x, 0.583 * z, 11), 0.51, 1.23)
    height *= 0.624 + 0.376 * field
    height *= 1.0 - 0.837 * flat
    # Lower heights on the front fringe keep the stems below the horizon.
    height = np.minimum(height, 0.29 + 0.811 * step(1.311, 2.833, z))
    flower = rng.random(n) < (0.137 + 0.227 * field) * (0.511 + 0.489 * step(1.73, 2.54, z)) * (
        1.0 - flat
    )
    roots = np.stack((x, y - 0.012 * size, z), 1)
    scales = np.stack((size, height, size), 1)
    return roots, scales, rng.uniform(0.0, tau, n), flower


def garden(s, floor):
    positions, scales, rotation, flowers = roots(floor)
    for bloom in (False, True):
        cohort = np.nonzero(flowers == bloom)[0]
        if s.small:
            cohort = cohort[::2]
        for j in range(9):
            use = cohort[j::9]
            if not len(use):
                continue
            matrices = series(positions[use], scales[use], rotation[use])
            color = mat("854d34", 0.036, 0.581, 0, 0.043, 455, (0.5 + j) / 9.0)
            s.add(plant(364 + j, bloom), matrices, color)

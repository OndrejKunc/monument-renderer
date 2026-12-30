"""Light on the last ledge as the crane clears their shoulders."""

import numpy as np

from monument.space import v, mix, smooth, unit, series
from monument.geometry import Shape, mat
from earthwork import noise, step, chip
from score import travel
from coda import REST


def bank(s, x, z, size, floor, rng):
    # Small layered slabs outcrop through the last bend of the trail.
    # Bury them a little deeper against the lip of the drop.
    y = floor(x + travel(REST) - travel(191.50), z) - 0.33 * size
    col = ("372f37", "593d38", "453839", "635548", "6f5f55", "716052")
    for j, hue in enumerate(col):
        sel = slice(j, None, len(col))
        points = np.column_stack((x[sel], y[sel], z[sel]))
        if not len(points):
            continue
        r = size[sel]
        scale = np.stack(
            (r, r * rng.uniform(0.39, 1.08, len(r)), r * rng.uniform(0.46, 0.93, len(r))), 1
        )
        angle = rng.normal(0.347, 0.427, len(r))
        s.add(
            chip(789 + j, True), series(points, scale, angle), mat(hue, 0.029, 0.68, 0, 0.37, 577)
        )


def burnet(s, x, z, scale, floor, rng):
    # Fine, bent stems and long divided seed heads. A common root
    # position in local ledge space keeps the air coherent across tufts.
    n = len(x)
    count = 9 if s.small else 17
    angle = rng.uniform(-np.pi, np.pi, n * count)
    size = scale.repeat(count)
    sway = np.stack((np.sin(angle), np.zeros(len(angle)), np.cos(angle)), 1)
    side = np.stack((sway[:, 2], sway[:, 1], -sway[:, 0]), 1)
    scatter = side * (size * rng.uniform(0.043, 0.33, len(size)))[:, None]
    x = x.repeat(count) + scatter[:, 0]
    z = z.repeat(count) + scatter[:, 2]
    base = floor(x + travel(REST) - travel(191.50), z)
    points = np.column_stack((x, base - 0.009, z))
    height = size * rng.uniform(0.43, 1.44, len(size))
    blade = height[:, None] * v([0, 1, 0])
    tip = (0.537 * side + v([-0.56, 0.0, 0.11])) * height[:, None]
    width = rng.uniform(0.0026, 0.0077, (len(size), 1))
    u = np.array([0.0, 0.212, 0.48, 0.693, 0.91, 1.0])
    line = (
        points[:, None]
        + blade[:, None] * u[None, :, None]
        + tip[:, None] * u[None, :, None] ** 1.91
    )
    normal = unit(0.83 * side + v([0, 0.647, 0.0]))
    w = sway * width
    wire = w[:, None] * (1.01 - u[None, :, None]) ** 0.591
    strip = np.stack((line - wire, line + wire), axis=2)
    span = np.tile(np.repeat(u, 2), (len(size), 1))
    grain = np.broadcast_to(rng.uniform(0.0, 1.0, (len(size), 1)), span.shape)
    uv = np.stack((span, grain), 2)
    indices = 12 * np.arange(len(size))[:, None, None] + np.array(
        [[2 * i + j for j in tri] for i in range(5) for tri in ((0, 1, 2), (2, 1, 3))]
    )
    shape = Shape(strip, indices, np.repeat(normal, 12, axis=0), uv, 0.279 + 0.706 * span)
    s.add(shape, surf=mat("ae7931", 0.013, 0.751, 0, 0.1, 578))
    # The last light breaks on pale inlaid spikelets along the longest blades.
    heads = (height > 0.117) & (rng.random(len(height)) < 0.213)
    q = line[heads, -1]
    d = q - line[heads, -2]
    w = w[heads] * 1.147
    bloom = np.stack((q - 0.11 * d, q + 0.6 * d - w, q + 0.6 * d + w, q + 1.91 * d), 1)
    tr = 4 * np.arange(len(q))[:, None, None] + np.array([[0, 1, 2], [1, 2, 3]])
    uv = np.tile([[1.0, 0.51], [1.04, 0.87], [1.04, 0.87], [1.147, 0.91]], (len(q), 1))
    s.add(
        Shape(bloom, tr, np.repeat(normal[heads], 4, axis=0), uv),
        surf=mat("d3ae6d", 0, 0.66, 0, 0.12, 578),
    )


def last_ledge(s, floor):
    rng = np.random.default_rng(8644)
    for k in (-1, 1):
        # The central lanes remain smooth through the final footfalls.
        n = 604 if not s.small else 306
        x = rng.uniform(-4.3, 6.51, n)
        z = -0.395 + k * (rng.uniform(1.09, 2.833, n) + 0.147 * np.sin(3.12 * x))
        field = noise(0.81 * x, 0.47 * z, 171)
        tuft = step(-0.39, 0.53, field + 0.33 * noise(4.4 * x, 2.7 * z, 113))
        margin = step(1.08, 2.29, abs(z + 0.395))
        h = (0.058 + 0.141 * tuft) * (0.31 + 0.69 * margin) * rng.uniform(0.69, 1.27, n)
        # Leave the centre of the walking path clear on the approach
        # and on the overhead shot. Keep the thickets out on the lip.
        keep = (tuft > 0.11) & (h > 0.04) & ((abs(z + 0.395) > 1.93) | (x > 2.77) | (x < -2.29))
        burnet(s, x[keep], z[keep], h[keep], floor, rng)
        rock = (
            (tuft < 0.391)
            & (rng.random(n) < 0.44)
            & (margin > 0.124)
            & ((x > 3.0) | (abs(z + 0.395) > 2.24))
        )
        r = (0.021 + 0.383 * margin[rock]) * rng.uniform(0.28, 1.17, np.sum(rock)) ** 2
        bank(s, x[rock], z[rock], r, floor, rng)
        if k < 0:
            bank(
                s,
                np.array([3.46, 5.311, 5.98, 6.247]),
                np.array([-2.816, -2.822, -2.497, -1.993]),
                np.array([0.327, 0.811, 0.608, 0.332]),
                floor,
                rng,
            )


def light(c):
    t = c.t
    f = smooth(221.87, 223.94, t)
    c.sun = mix(v(c.sun), v([1.0, 0.073, -0.16]), f)
    c.key = mix(v(c.key), v([4.71, 2.1, 1.04]), f)
    c.sky = mix(v(c.sky), v([0.046, 0.141, 0.32]), f)
    c.horizon = mix(v(c.horizon), v([1.87, 0.854, 0.376]), f)
    c.fog = mix(v(c.fog), v([0.221, 0.267, 0.397]), f)
    c.density = mix(c.density, 0.00147, f)
    c.sunSize = mix(c.sunSize, 2.7, f)
    c.shadow = mix(v(c.shadow), v([0.1, 0.717, 0.1, 5.2]), f)
    c.bloom = mix(c.bloom, 1.142, f)
    c.env = mix(c.env, 0.437, f)
    c.glow = mix(c.glow, 1.23, f)
    c.ambient = mix(c.ambient, 0.556, f)
    c.exposure = mix(c.exposure, 0.648, f)
    c.rays = mix(c.rays, 0.137, f)
    c.lens_grade = mix(c.lens_grade, 0.062, f)
    c.vignette = mix(c.vignette, 0.94, f)
    c.aperture = mix(c.aperture, 0.004, f)

"""Fell path, short grass on the sunward side, long grass to windward.

The metal boot, shadow and mountain are all in the same centimetre-scale
surface. Track colour, displaced stones and flattened grass follow a common
erosion field. None of their coordinates depend on the position of the lens.
"""

from functools import lru_cache
from math import tau, pi
import numpy as np
from scipy.ndimage import gaussian_filter

from monument.geometry import Shape, ball, gridcols, mat, surface
from monument.space import v, unit, series
from earthwork import chip, land_height, noise, reeds, step


def turf_height(x, z):
    # The outer bank curves away from the boot. Leave the cliff itself
    # untouched at the far end of the walk where he steps into the sky.
    bend = step(-0.73, 1.31, x) * step(9.97, 7.11, x)
    roll = np.maximum(0.0, z - 2.29) * bend
    edge = z - 0.87 * roll
    return land_height(x, edge, "meadow") - 0.079 * roll * roll


def trample(x, z):
    bends = 0.059 * noise(0.8 * x, 0.57 * z, 9) + 0.041 * np.sin(x * 3.1)
    erosion = 0.096 * noise(x * 1.76, z * 2.7, 27) + 0.044 * noise(x * 8.6, z * 4.3, 717)
    dist = abs(z + bends) + erosion
    path = step(0.73, 0.19, dist)
    rut = step(0.41, 0.164, abs(z))
    return np.maximum(path, rut)


@lru_cache(2)
def hillock(low):
    u = np.linspace(-1, 1, 307 if low else 453)
    x = np.linspace(-8.0, 18.0, 366 if low else 567)
    x = np.r_[np.linspace(-88.0, -8.0, 39)[:-1], x, np.linspace(18.0, 101.0, 57)[1:]]
    x, z = np.meshgrid(x, u * 4.51 + 37.1 * u**5)
    y = turf_height(x, z)
    wear = trample(x, z)
    moss = step(-0.91, 0.54, noise(x * 1.1, z * 1.83, 96) + 0.62 * noise(x * 3.0, z * 7.4, 277))
    tread = step(0.16, 0.47, abs(z))
    rough = noise(9.73 * x, 11.67 * z, 217) + 0.43 * noise(17.27 * x, 18.3 * z, 418)
    y += tread * (0.0047 * rough + 0.006 * moss)
    s = surface(x, y, z, uv=np.stack((wear, moss), -1), flip=True)
    pits = gaussian_filter(y, 3) - y
    s.data[:, 8] = np.clip(0.95 - 3.68 * pits, 0.42, 1.0).ravel()
    return s


def scree(s):
    """Sedimentary fragments washed down into little shingle runs."""
    rng = np.random.default_rng(8149)
    for i, colour in enumerate(("645246", "715640", "96846b", "896b58", "78634b")):
        for j, count in enumerate((1580, 311, 44)):
            x = rng.uniform(-2.77, 16.3, count)
            z = rng.uniform(-1.69, 2.77, count)
            tint = noise(0.91 * x, 2.711 * z, 27)
            seam = abs(noise(0.347 * x, 3.713 * z, 26) + 0.33 * noise(3.43 * x, 2.18 * z, 41))
            width = step(0.12, 0.48, abs(z))
            q = (0.32 + 0.81 * step(0.61, 0.07, seam) + 0.23 * tint) * (0.173 + 0.827 * width)
            r = (0.019, 0.051, 0.137)[j] * rng.uniform(0.13, 1.22, count) * q
            r *= 1.0 - 0.591 * step(0.79, 1.91, z) * step(8.81, 6.1, x)
            ok = (r > 0.0041) & (width > 0.0)
            x, z, r = x[ok], z[ok], r[ok]
            h = turf_height(x, z)
            scales = np.column_stack(
                (r, r * rng.uniform(0.37, 0.84, len(r)), r * rng.uniform(0.46, 1.71, len(r)))
            )
            positions = np.column_stack((x, h - r * 0.097, z))
            s.add(
                chip(i + 155, j == 2),
                series(positions, scales, rng.uniform(0, tau, len(r))),
                mat(colour, 0.01, 0.67, 0.0, 0.31, 411),
            )


def sward(s):
    """Tiny clumps of bent sedge. Material occlusion deepens towards a root."""
    rng = np.random.default_rng(5315)
    n = 9406 if s.small else 16351
    # Long leaf blades recede on the lee side of the path, where the
    # camera looks almost straight down at the three metre cast shadow.
    x = rng.uniform(-1.87, 15.0, n)
    z = rng.uniform(-1.47, 3.39, n)
    # The strip exposed beneath his moving shadow has a second layer of
    # silver-green tufts. Densest near the rolled lip of the bank.
    extra = n // 2
    ex = rng.uniform(1.13, 7.64, extra)
    ez = rng.uniform(1.13, 4.87, extra)
    x = np.r_[x, ex]
    z = np.r_[z, ez]
    turf = 0.37 + 0.63 * step(
        -0.6, 0.4, noise(x * 3.0, z * 5.0, 1146) + 0.47 * noise(x * 9.0, z * 9.0, 37)
    )
    mask = (1.0 - trample(x, z)) * turf
    keep = (mask > 0.139) & (turf_height(x, z) > -0.44)
    x, z, b = x[keep], z[keep], mask[keep]
    tuft = 6
    vigor = rng.uniform(0.37, 1.3, len(x)) * b
    h = np.repeat(vigor, tuft)
    n = len(h)
    x = np.repeat(x, tuft) + rng.normal(0.0, 0.016, n)
    z = np.repeat(z, tuft) + rng.normal(0.0, 0.016, n)
    y = turf_height(x, z) - 0.009
    a = rng.uniform(0.0, tau, n)
    bend = 0.58 * h + 0.24
    bank = step(2.44, 3.98, z) * step(0.81, 1.9, x) * step(8.0, 6.83, x)
    vigor = (0.041 + 0.169 * bank) * rng.uniform(0.57, 2.13, n) * bend
    width = rng.uniform(0.0029, 0.0081, n) * (1.0 + 0.47 * bank)
    edge = np.column_stack((np.cos(a) * width, np.zeros(n), np.sin(a) * width))
    direction = (
        np.column_stack(
            (0.48 + np.sin(a) * 0.67, 0.53 + np.minimum(0.47, vigor * 5.1), -0.67 * np.cos(a))
        )
        * vigor[:, None]
    )
    root = np.column_stack((x, y, z))
    head = root + direction
    front = root + direction * 0.51 + np.column_stack((np.zeros(n), vigor * 0.28, np.zeros(n)))
    verts = np.stack((root + edge, root - edge, front - 0.69 * edge, front + 0.69 * edge, head), 1)
    triangles = np.arange(n)[:, None, None] * 5 + np.array([[0, 1, 2], [0, 2, 3], [2, 3, 4]])
    normals = unit(np.cross(direction, edge) + np.array([0.0, 0.000273, 0.0]))
    hue = np.repeat(rng.random(n // tuft), tuft)
    uv = np.empty((n, 5, 2), "f")
    uv[:, :, 0] = np.array([0.0, 0.0, 0.61, 0.61, 1.0])
    uv[:, :, 1] = hue[:, None]
    shade = np.array([0.23, 0.23, 0.69, 0.69, 1.0])[None, :] * rng.uniform(0.67, 1.0, n)[:, None]
    s.add(
        Shape(verts, triangles, np.repeat(normals, 5, axis=0), uv, shade),
        surf=mat("709928", 0.0, 0.74, 0.0, 0.0, 532),
    )


@lru_cache(4)
def petals(species):
    """Three rows from the stamen to the curled lip, five or eight petals."""
    count = (5, 8, 6, 5)[species]
    phase = np.arange(count)[:, None, None] * tau / count
    # A different, imperfect boundary on every petal of the corolla.
    rim = np.linspace(-1.0, 1.0, 4)[None, None, :]
    u = v([0.0, 0.49, 0.94, 1.0])[None, :, None]
    arc = (0.453 + 0.109 * np.sin(u * pi)) * rim * tau / count
    tip = (0.21 + 0.79 * u) * (1.0 + 0.093 * np.sin(phase * 3.0 + 0.81)) * (1.0 - 0.197 * rim * rim)
    h = (0.19 + 0.23 * u) * u + 0.16 * u**4 + 0.131 * rim * rim
    h += (0.0 if species != 1 else -0.56) * u**2
    h = h + 0.17 * u * np.cos(phase + 2.69 * rim)
    h += 0.273 * u * np.cos(phase + 1.23)
    ang = phase + arc
    x = tip * np.cos(ang)
    z = tip * np.sin(ang)
    p = np.stack((x, h, z), -1)
    uv = np.stack(np.broadcast_arrays(u + phase * 0.0, rim), -1)
    idx = gridcols(4, 4)[None] + 16 * np.arange(count)[:, None, None]
    return Shape(p, idx, uv=uv, ambient=0.41 + 0.59 * uv[:, :, :, 0])


def flowers(s):
    rng = np.random.default_rng(821100)
    for species, (tint, bud) in enumerate(
        (("e95623", "3f241c"), ("ffeec3", "efa630"), ("ffb01c", "a8400c"), ("8688da", "eaaa34"))
    ):
        # Clusters of poppies, daisies, buttercups and mountain bells.
        n = (69, 113, 102, 38)[species]
        cx = rng.uniform(-0.91, 15.2, n)
        cz = rng.choice((-1.0, 1.0), n, p=[0.59, 0.41]) * rng.uniform(0.674, 2.91, n)
        x = np.repeat(cx, 6) + rng.normal(0.0, 0.194, 6 * n)
        z = np.repeat(cz, 6) + rng.normal(0.0, 0.159, 6 * n)
        z += 1.36 * step(0.27, 1.24, z) * step(0.0, 1.46, x) * step(9.34, 6.11, x)
        y = turf_height(x, z)
        keep = (abs(z) > 0.574) & (y > -0.55)
        x, y, z = x[keep], y[keep], z[keep]
        n = len(x)
        h = rng.uniform(0.193, 0.477, n) * step(0.33, 0.86, abs(z))
        r = rng.uniform(0.014, 0.036, n) * (1.119, 0.84, 0.87, 0.91)[species]
        angle = rng.uniform(0.0, tau, n)
        lean = 0.41 + 0.153 * np.sin(1.84 * x)
        reach = h[:, None] * np.column_stack((lean, np.ones(n), rng.normal(0.0, 0.126, n)))
        p = np.column_stack((x, y - 0.017, z))
        root = p
        head = p + reach
        # The same wind vector travels through both the petals and stem.
        mot = np.column_stack((head[:, 0], h, head[:, 2], angle))
        p0 = root
        p1 = p + 0.57 * reach * np.array([0.416, 1.0, 0.51])
        w = np.array([0.0021, 0.0, 0.0013])
        stem = np.stack((p0 + w, p0 - w, p1 + w, p1 - w, head + 0.61 * w, head - 0.61 * w), 1)
        uv = np.zeros((n, 6, 2), "f")
        uv[:, :, 0] = [0.0, 0.0, 0.57, 0.57, 1.0, 1.0]
        uv[:, :, 1] = h[:, None]
        ids = gridcols(2, 3)[None] + 6 * np.arange(n)[:, None, None]
        # Batch per-plant bend coordinates in the vertex normal-independent
        # UV and one tangent at each cap. The head matrices carry exact scale.
        s.add(Shape(stem, ids, uv=uv), surf=mat("486823", 0.0, 0.69, 0, 0.0, 533))
        m = series(head, r, angle)
        s.add(petals(species), m, mat(tint, 0.0, 0.61, 0.067, 0.0, 534), extra=mot)
        b = np.column_stack((r * 0.297, r * 0.281, r * 0.297))
        s.add(
            ball(7, 4),
            series(head + np.array([0.0, 0.11, 0.0]) * r[:, None], b, angle),
            mat(bud, 0.0, 0.81, 0.0, 0.0, 535),
            extra=mot,
        )


def alpine(s):
    s.add(hillock(s.small), surf=mat("705235", 0.0, 0.72, 0.0, 0.0, 531))
    scree(s)
    reeds(s, "meadow", -7.0, 17.0, 92406)
    sward(s)
    flowers(s)

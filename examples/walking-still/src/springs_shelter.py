"""Ochre herd at the ford. The drawing is pigment *in* the baked rock mesh.

Two scalar fields in UV store hematite and soot. No floating transparent
surface, alpha-test, or texture sliding relative to the lit stone. A human
handprint gives the scale, the painted herds run out through the opening.
"""

from functools import lru_cache

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

from earthwork import chip, noise, step
from monument.geometry import mat, surface
from monument.space import series


def wall_paint(width, height):
    """Pressure strokes, negative hand stencils and a few hunting marks."""
    k = 3
    w, h = width * k, height * k
    red, black = (Image.new("L", (w, h)) for _ in range(2))
    r, b = ImageDraw.Draw(red), ImageDraw.Draw(black)
    rng = np.random.default_rng(5514)

    def xy(x, y):
        return (int((x + 0.25) * w / 6.5), int((y + 0.22) * h / 2.95))

    def stroke(brush, p, weight, shade):
        pts = [xy(x, y) for x, y in p]
        brush.line(pts, fill=shade, width=max(1, int(weight * w / 6.5)), joint="curve")

    def mark(x, y, size, tilt):
        # The palm is bare rock. Soft spray falls off unequally between fingers.
        stencil = Image.new("L", (w, h))
        s = ImageDraw.Draw(stencil)

        def local(dx, dy):
            return x + size * (dx + dy * tilt), y + size * (dy - dx * tilt)

        def path(p):
            return [local(px, py) for px, py in p]

        wrist = path(
            [
                (-0.021, -0.131),
                (-0.035, -0.054),
                (-0.05, -0.011),
                (-0.041, 0.039),
                (0.044, 0.04),
                (0.056, -0.014),
                (0.029, -0.069),
                (0.024, -0.122),
            ]
        )
        s.polygon([xy(*p) for p in wrist], fill=240)
        for i, (dx, dy) in enumerate(
            [(-0.101, 0.031), (-0.059, 0.124), (-0.008, 0.141), (0.04, 0.119), (0.087, 0.083)]
        ):
            a, c = local(-0.033 + 0.019 * i, 0.015 if i else -0.033)
            u, v = local(dx, dy)
            stroke(
                s,
                [(a, c), (0.58 * a + 0.42 * u - 0.002, 0.49 * c + 0.51 * v), (u, v)],
                (0.025 - 0.0014 * i) * size,
                255,
            )
            rad = 0.009 * size
            s.ellipse((xy(u - rad, v - rad), xy(u + rad, v + rad)), fill=251)
        mist = stencil.filter(ImageFilter.GaussianBlur(radius=0.025 * size * w / 6.5))
        spray = mist.point(lambda d: min(249, d * 2.9))
        spray.paste(0, mask=stencil.filter(ImageFilter.GaussianBlur(radius=0.0045 * w / 6.5)))
        red.paste(248, mask=spray)

    def aurochs(x, y, size, tilt, phase):
        # Broad red palm of the brush, then a swept contour in lampblack.
        # The far legs are stained red. Fore and hind pairs oppose in flight.
        def line(*points):
            return [(x + size * (u - v * tilt), y + size * (v + u * tilt)) for u, v in points]

        spine = line(
            (-0.57, 0.132),
            (-0.49, 0.203),
            (-0.35, 0.221),
            (-0.19, 0.224),
            (0.01, 0.28),
            (0.124, 0.328),
            (0.197, 0.322),
            (0.319, 0.22),
            (0.407, 0.183),
            (0.483, 0.18),
        )
        outline = spine + line(
            (0.533, 0.134),
            (0.611, 0.055),
            (0.576, 0.008),
            (0.469, 0.051),
            (0.423, 0.043),
            (0.411, -0.018),
            (0.37, 0.017),
            (0.33, -0.074),
            (0.157, -0.059),
            (-0.094, -0.093),
            (-0.254, -0.047),
            (-0.346, -0.088),
            (-0.462, -0.067),
            (-0.556, 0.02),
        )
        r.polygon([xy(*p) for p in outline], fill=int(rng.integers(134, 219)))
        stroke(b, spine, 0.029 * size, 225)
        stroke(b, outline[9:17], 0.016 * size, 206)
        stroke(b, outline[17:], 0.011 * size, 137)
        stroke(
            b,
            line((-0.563, 0.15), (-0.607, 0.042), (-0.681, 0.019), (-0.717, 0.107)),
            0.019 * size,
            217,
        )
        stroke(
            b,
            line((0.455, 0.171), (0.486, 0.226), (0.473, 0.277), (0.435, 0.326)),
            0.022 * size,
            231,
        )
        stroke(
            b, line((0.468, 0.16), (0.555, 0.186), (0.62, 0.226), (0.651, 0.275)), 0.014 * size, 248
        )
        stroke(b, line((0.49, 0.117), (0.515, 0.108)), 0.023 * size, 251)
        for i in range(12):
            dx = 0.38 - i * 0.014
            stroke(
                b,
                line((dx, 0.143), (dx - 0.065, 0.045), (dx - 0.076, -0.073 - 0.042 * rng.random())),
                0.012 * size,
                int(rng.integers(37, 156)),
            )
        for j in (1, -1):
            for m in (-1, 1):
                u = 0.292 if j == 1 else -0.421
                k = m * phase * j
                joint = u + 0.112 * k - 0.036
                ankle = joint + 0.157 * k + 0.061 * j
                foot = ankle + 0.063 * k
                p = line(
                    (u - 0.078 * m, -0.008),
                    (u - 0.014 * m, -0.055),
                    (joint, -0.174),
                    (ankle, -0.311 - 0.055 * (1.0 - abs(k))),
                    (foot, -0.33 - 0.061 * (1.0 - abs(k))),
                )
                pigment = b if m > 0 else r
                stroke(pigment, p[:3], 0.046 * size, 196)
                stroke(pigment, p[2:], 0.022 * size, 232)
                stroke(pigment, p[3:], 0.033 * size, 174)

    for x, y, scale, angle, run in (
        (0.81, 0.57, 0.663, -0.03, 0.82),
        (1.54, 0.71, 0.611, 0.15, 0.17),
        (2.31, 0.84, 0.83, 0.03, 0.69),
        (3.36, 0.98, 0.89, 0.113, 0.92),
        (4.72, 1.08, 1.049, 0.059, 0.61),
        (5.642, 1.34, 0.527, 0.19, 0.276),
        (2.61, 1.39, 0.507, 0.064, 0.7),
        (3.27, 1.55, 0.483, -0.03, 0.28),
    ):
        aurochs(x, y, scale, angle, run)
    for x, y, size, angle in (
        (2.794, 0.49, 1.03, -0.31),
        (3.864, 0.714, 1.18, 0.342),
        (4.17, 1.654, 1.31, -0.34),
        (2.178, 1.392, 0.94, 0.327),
    ):
        mark(x, y, size, angle)
    for x, y in [(2.27, 0.39), (3.61, 1.52), (4.158, 0.623)]:
        for i in range(5):
            u, v = x + i * 0.053, y + 0.027 * i + 0.023 * rng.random()
            r.ellipse((xy(u - 0.014, v - 0.018), xy(u + 0.014, v + 0.018)), fill=215)
    return (
        np.dstack(
            [
                np.asarray(tex.resize((width, height), Image.Resampling.LANCZOS))
                for tex in (red, black)
            ]
        ).astype("f")
        / 255.0
    )


@lru_cache(maxsize=1)
def cliff():
    # Coarsen away from the mineral wash. Rolling overhang bends toward
    # camera at the top. Its scalloped mouth casts a real moving penumbra
    # across the traveller as he rises past the lip.
    w, h = 1041, 473
    u = np.r_[np.linspace(-13.0, -0.25, 121)[:-1], np.linspace(-0.25, 6.25, w)]
    v = np.r_[np.linspace(-0.22, 2.73, h), np.linspace(2.76, 6.3, 101)]
    a, b = np.meshgrid(u, v)
    x = a.copy()
    vein = noise(a * 0.88, b * 1.52, 57)
    planes = noise(a * 0.45, b * 1.84, 8)
    chipper = noise(a * 5.26, b * 9.93, 731)
    chalk = noise(a * 22.4, b * 33.0, 71)
    split = np.abs(noise(a * 1.47, b * 2.59, 703))
    drystone = (
        0.041 * vein
        + 0.078 * planes
        + 0.061 * np.minimum(split, 0.781)
        + 0.013 * chipper
        + 0.0028 * chalk
    )
    z = -1.227 + drystone
    lip = step(4.794, 6.25, a)
    # Turn the bed into the dark return, exposing a weathered bevel.
    strata = b + 0.12 * vein + 0.18 * a + 0.019 * chipper
    cut = step(5.33, 6.17, a)
    crack = 0.107 * np.minimum(1.3, np.abs(noise(a * 0.57, strata * 5.36, 131)))
    x -= lip * (0.567 + 0.333 * np.sin(1.65 * b - 0.433) + 0.146 * vein + 0.027 * chipper)
    x += cut * (crack + 0.125 * planes - 0.18 * step(6.08, 6.25, a))
    z += cut * (0.088 * planes + 0.146 * vein - 0.681 * step(5.853, 6.25, a))
    ceiling = step(1.753, 3.682, b)
    x += 0.389 * ceiling
    z += ceiling * (3.816 + 0.263 * planes + 0.421 * vein)
    y = b - 0.247 * ceiling + 0.042 * ceiling * chipper
    pigments = np.zeros((*x.shape, 2), "f")
    pigments[:h, -w:] = wall_paint(w, h)
    pigments *= (step(0.011, 0.081, split) * (1.0 - step(5.43, 5.992, a)))[:, :, None]
    return surface(x, y, z, uv=pigments)


def shelter(s):
    s.add(cliff(), surf=mat("675143", 0.01, 0.71, 0, 0.0, 448))
    # Stone talus half-submerged below the narrowing. Nothing in the
    # stepping lane. Bigger fallen blocks framing the opening.
    rng = np.random.default_rng(5267)
    for i in range(8):
        n = 27
        x = rng.uniform(-2.77, 5.84, n)
        z = rng.uniform(-1.11, -0.612, n)
        r = 0.014 + 0.209 * rng.random(n) ** 2
        y = -r * rng.uniform(0.093, 0.474, n)
        if i < 4:
            x[0], y[0], z[0], r[0] = 5.43 + 0.146 * i, 0.053, -1.23, 0.487 - 0.059 * i
        matrix = series(np.stack((x, y, z), 1), np.stack((r * 1.316, r, r * 0.788), 1))
        s.add(chip(203 + i, True), matrix, mat("544842", 0.01, 0.686, 0, 0.28, 411))

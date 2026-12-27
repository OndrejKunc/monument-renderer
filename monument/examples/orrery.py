"""A clockwork armillary sphere in a dim observatory. No external assets."""

from argparse import ArgumentParser
from math import sin, cos, pi, tau
from pathlib import Path

import numpy as np

from monument import Program, Projector, Scene, Take, Timeline, lit, mat
from monument.geometry import ball, cube
from monument.space import T, S, X, Y, v, mix, ease

BRASS = mat("c48444", 0.88, 0.27, kind=1)
GOLD = mat("f5bd68", 0.92, 0.17, kind=1)
STEEL = mat("d2e1f1", 0.9, 0.26, kind=1)
BLUE = mat("0c5394", 0.53, 0.22, kind=2)
INK = mat("0c182f", 0.67, 0.37)
RADIUS = 1.48
CENTRE = T(0, 0.29, 0)


def pedestal(scene):
    scene.box((0, -1.69, 0), (42, 0.2, 42), mat("0c151d", 0.12, 0.76, kind=3))
    scene.cyl((0, -1.563, 0), 1.105, 0.056, INK, n=144)
    for height, radius, y, material in [
        (0.071, 1.14, -1.545, BRASS),
        (0.092, 1.095, -1.465, INK),
        (0.031, 1.10, -1.408, GOLD),
        (0.085, 1.05, -1.35, INK),
        (0.05, 0.58, -1.30, BRASS),
        (0.22, 0.142, -1.18, BRASS),
        (0.041, 0.257, -1.247, GOLD),
        (0.08, 0.209, -1.217, INK),
        (0.027, 0.174, -1.113, GOLD),
    ]:
        scene.cyl((0, y, 0), radius, height, material, n=144)
    for r in (0.69, 0.723, 0.954, 0.97):
        scene.hoop((0, -1.306, 0), r, 0.006, GOLD)
    for i in range(16):
        theta = Y(i * tau / 16)
        bolt = theta @ T(0, -1.3, 1.017)
        scene.add(ball(16, 8), bolt @ S(0.022, 0.014, 0.022), BRASS)
        scene.add(cube(0), bolt @ Y(i) @ T(0, 0.014, 0) @ S(0.006, 0.002, 0.025), INK)
    for i in range(72):
        scene.add(
            cube(0),
            Y(i * tau / 72) @ T(0, -1.303, 0.837) @ S(0.012, 0.009, 0.196 if i % 6 == 0 else 0.058),
            GOLD,
        )
    # The polar bearings remain fixed while the carriage rotates.
    for sign in (-1, 1):
        scene.cyl((0, 0.29 + sign * 1.325, 0), 0.033, 0.341, STEEL)
        for y, r, h in [(1.27, 0.065, 0.09), (1.327, 0.055, 0.034), (1.42, 0.082, 0.064)]:
            scene.cyl((0, 0.29 + sign * y, 0), r, h, BRASS)
    scene.add(ball(), T(0, 1.793, 0) @ S(0.075), GOLD)


def instrument(scene):
    with scene.scope(CENTRE @ X(pi / 2)):
        for r, w, m in [(RADIUS, 0.026, BRASS), (1.428, 0.012, GOLD), (1.351, 0.010, BRASS)]:
            scene.hoop((0, 0, 0), r, w, m, n=192)
        for i in range(120):
            azimuth = Y(i * tau / 120)
            major = i % 10 == 0
            tick = S(0.023 if major else 0.009, 0.019, 0.083 if major else 0.033)
            scene.add(
                cube(0.088),
                azimuth @ T(0, 0, 1.393) @ tick,
                lit("ffc268", 1.56) if major else BRASS,
            )
            if major:
                scene.add(ball(24, 12), azimuth @ T(0, 0, RADIUS) @ S(0.049), GOLD)

    with scene.scope(lambda f: CENTRE @ Y(-1.03 + 1.25 * pi * f.u)):
        for r, w, m in [(1.182, 0.035, BRASS), (1.13, 0.009, GOLD)]:
            scene.hoop((0, 0, 0), r, w, m, rot=X(pi / 2), n=192)
        for sign in (-1, 1):
            scene.link((sign * 0.837, 0, 0), (sign * 1.186, 0, 0), 0.022, GOLD, n=32)
            scene.add(ball(), T(sign * 1.173, 0, 0) @ S(0.082), BLUE)
            scene.hoop((sign * 1.173, 0, 0), 0.083, 0.009, GOLD, rot=X(pi / 2))
            scene.add(ball(), T(0, sign * 1.182, 0) @ S(0.068), BRASS)

        # The second gimbal pivots about the horizontal bronze spindle.
        with scene.scope(lambda f: X(0.74 + 0.80 * f.u)):
            for sign in (-1, 1):
                scene.hoop((0, sign * 0.028, 0), 0.892, 0.016, GOLD, n=144)
                scene.add(
                    ball(48, 24), T(0, 0, sign * 0.892) @ S(0.118 if sign < 0 else 0.076), STEEL
                )
                scene.add(ball(), T(sign * 0.892, 0, 0) @ S(0.059), BRASS)
            scene.link((-0.897, 0, 0), (0.897, 0, 0), 0.015, GOLD, n=24)
            with scene.scope(lambda f: Y(-tau * f.u + 0.45)):
                scene.add(ball(96, 48), S(0.478), BLUE)
                for i in range(18):
                    scene.hoop((0, 0, 0), 0.48, 0.0036, BRASS, rot=Y(pi * i / 18) @ X(pi / 2))
                for i in range(-5, 6):
                    a = i * pi / 12
                    scene.hoop(
                        (0, 0.48 * sin(a), 0), 0.48 * cos(a), 0.011 if i == 0 else 0.0045, GOLD
                    )


def observatory(scene):
    # An open half-drum keeps both dolly paths outside the set geometry.
    wall = mat("101c2a", 0.32, 0.66)
    glow = lit("ffc878", 1.3)
    for i in range(-10, 11):
        with scene.scope(Y(i * 0.153) @ T(0, 0, -8)):
            scene.box((0, 1.81, -0.19), (1.26, 6.8, 0.14), wall)
            scene.cyl((-0.61, 1.81, 0), 0.136, 6.8, INK)
            for y in (-1.26, 0.1, 3.98):
                scene.cyl((-0.61, y, 0), 0.159, 0.063, BRASS)
            if abs(i) % 4 == 2:
                scene.cyl((-0.61, 2.04, 0.131), 0.004, 2.85, glow)
    rng = np.random.default_rng(108)
    for azimuth, y, r in rng.uniform((-1.4, -1.3, 0.005), (1.4, 4.4, 0.026), (475, 3)):
        scene.add(ball(8, 4), Y(azimuth) @ T(0, y, -7.87) @ S(r), lit("b4d7ff", 0.05 + 95 * r))


def build():
    scene = Scene()
    pedestal(scene)
    instrument(scene)
    observatory(scene)
    return scene


def camera(f):
    t = ease(f.u)
    f.key = (2.0, 1.4, 0.78)
    f.sun = v([-0.38, 0.69, -0.35])
    f.sky = (0.047, 0.096, 0.27)
    f.horizon = (0.118, 0.066, 0.052)
    f.fog = (0.008, 0.013, 0.028)
    f.shadow = (0, 0, 0, 3.8)
    f.density = 0.007
    f.penumbra = 0.027
    f.grit = 0.40
    f.contrast = 1.075
    f.lamp(0, (-1.7, 2.3, 1.5), (9.0, 5.5, 2.4), 0.35)
    f.shade(0, 0.42, (0, 0.07, 0), 2.7)
    f.lamp(1, (2.3, 1.0, -1.6), (1.9, 5.8, 14.0), 0.44)
    f.lamp(2, (0.25, -0.68, 1.1), (1.25, 0.48, 0.12), 0.23)
    f.lamp(3, (-2.2, -0.08, -2.0), (13.0, 6.05, 1.24), 0.32)
    angle = mix(-0.43, 0.57, t)
    radius = 10.35 if f.tall else 7.24
    f.camera(
        (radius * sin(angle), 1.43 - 0.87 * t, radius * cos(angle)),
        (0, 0.025, 0),
        35.0 - 1.3 * sin(pi * t),
        roll=1.5 - 3.0 * t,
        aperture=0.082,
        focus=radius - 0.21,
    )


def programme():
    return Program(
        folder=Path(__file__).with_name("shaders"),
        modules=("machining",),
        inserts=(("SURFACE_FINISH", "foot"),),
    )


def main(argv=None):
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("output", nargs="?", type=Path, default=Path("out/orrery.png"))
    parser.add_argument("--size", type=int, default=960, help="Long edge, a multiple of 32")
    parser.add_argument("--vertical", action="store_true")
    parser.add_argument("--frames", type=int, default=144)
    parser.add_argument("--fps", type=int, default=48)
    parser.add_argument("--samples", type=int, default=8)
    parser.add_argument("--still", type=int, help="Zero-based frame for a PNG")
    opts = parser.parse_args(argv)
    if opts.size < 128 or opts.size % 32:
        parser.error("--size must be a multiple of 32 at least 128")
    w, h = opts.size, opts.size * 9 // 16
    if opts.vertical:
        w, h = h, w
    try:
        edit = Timeline(
            [Take("observatory", opts.frames, build, camera, opts.samples)], fps=opts.fps
        )
        with Projector(w, h, shadow=max(1024, opts.size), program=programme()) as projector:
            print(edit.render(projector, opts.output, still=opts.still))
    except (ValueError, IndexError, FileNotFoundError) as error:
        parser.error(str(error))


if __name__ == "__main__":
    main()

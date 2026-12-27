"""Three brass rings. Run python examples/rings.py from the repo root, adding --movie for MP4."""

import argparse
from functools import partial
from math import pi, tau
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

from monument import Projector, Scene, Take, Timeline, lit, mat
from monument.geometry import ball, cube, lathe
from monument.space import S, T, X, Y, Z, v

OUT = Path("out/rings")
FRAMES = (0, 36, 71)
SAMPLES = 24
BRASS = mat("e3ac56", 0.86, 0.32, bright=0.042)
INLAY = mat("492410", 0.74, 0.44)
BLUE = mat("0766cf", 0.36, 0.20, bright=0.055)
GOLD = mat("ffd48a", 0.80, 0.21, bright=0.16)


def spin(f, i):
    # Constant angular velocity, followed by a smooth slowdown and a short hold.
    t = min(1.0, f.t / (2.38, 2.71, 2.52)[i])
    rest = 1 - t / 0.8 if t < 0.6 else (1 - t) ** 2 / 0.64
    axis = (0.64, -0.69, 1.24)[i]
    turn = (tau + 1.15, -tau - 0.93, pi + 0.82)[i]
    return Z(axis) @ X(pi / 2 + turn * rest) @ Y(-axis + (i - 1.4) * pi * rest)


def build():
    scene = Scene()
    scene.add(ball(120, 60), S(0.54), BLUE)
    for i, radius in enumerate((0.83, 1.20, 1.57)):
        # A brass section with bevels on both faces and a polished outer lip.
        section = [
            (-0.075, -0.037),
            (-0.055, -0.060),
            (0.055, -0.060),
            (0.075, -0.037),
            (0.075, 0.037),
            (0.055, 0.060),
            (-0.055, 0.060),
            (-0.075, 0.037),
            (-0.075, -0.037),
        ]
        with scene.scope(partial(spin, i=i)):
            scene.add(lathe([(radius + r, y) for r, y in section], 192), surf=BRASS)
            for side in (-1, 1):
                scene.hoop((0, side * 0.054, 0), radius + 0.053, 0.012, GOLD, n=192)
                for j in range(24 * (i + 1)):
                    major = j % (3 * (i + 1)) == 0
                    tick = S(0.025 if major else 0.011, 0.005, 0.081 if major else 0.034)
                    angle = j * tau / (24 * (i + 1))
                    scene.add(cube(0), Y(angle) @ T(0, side * 0.06, radius - 0.009) @ tick, INLAY)
    stars = np.random.default_rng(42)
    for x, y, z, r in stars.uniform((-8, -8, -7, 0.003), (8, 8, -3, 0.017), (370, 4)):
        scene.add(ball(8, 4), T(x, y, z) @ S(r), lit("8eb9e6", 0.12 + 19 * r))
    return scene


def camera(f, pull):
    distance = 10.45 * pull if f.tall else 6.10
    f.camera((0, 0, distance), (0, 0, 0), 36)
    f.key = (1.45, 1.0, 0.66)
    f.sun = v([-0.41, 0.81, 0.45])
    f.shadow = (0, 0, 0, 2.2)
    f.sky, f.horizon = (0.014, 0.042, 0.085), (0.001, 0.003, 0.010)
    f.fog, f.density = (0.001, 0.005, 0.021), 0.004
    f.grit, f.bloom, f.vignette = 0.37, 0.65, 1.8
    f.lamp(0, (-2.5, 2.5, 2.9), (24.0, 17.0, 11.0), 0.66)
    f.lamp(1, (2.4, 1.2, -1.6), (3.4, 10.0, 26.0), 0.52)
    f.lamp(2, (1.1, -2.6, 1.5), (9.0, 5.0, 2.4), 0.66)
    f.lamp(3, (-1.9, -0.54, -1.1), (12.0, 5.2, 1.6), 0.38)


def timeline(pull):
    take = Take("rings", 72, build, partial(camera, pull=pull), samples=SAMPLES, shutter=0.38)
    return Timeline([take], fps=24)


def render(movie=False):
    OUT.mkdir(parents=True, exist_ok=True)
    sheet = Image.new("RGB", (1488, 1196), "#070e19")
    draw = ImageDraw.Draw(sheet)
    font = ImageFont.load_default(size=20)
    for i, frame in enumerate(FRAMES):
        draw.text((12 + i * 492, 12), f"FRAME {frame:02d}", font=font, fill="#efd099")

    # Review the same instants after moving just the portrait camera back 10%.
    before, revised = timeline(1.0), timeline(1.1)
    for view, size in (("wide", (960, 540)), ("portrait", (540, 960))):
        with Projector(*size, shadow=1024) as device:
            originals = list(before.expose(device, FRAMES))
            for i, pixels in enumerate(revised.expose(device, FRAMES)):
                changed = not np.array_equal(originals[i], pixels)
                if changed != (view == "portrait"):
                    raise RuntimeError(f"Unexpected camera result for {view}, frame {FRAMES[i]}")
                image = Image.fromarray(pixels)
                image.save(OUT / f"{view}-{FRAMES[i]:02d}.png")
                y, height = (48, 270) if view == "wide" else (330, 854)
                sheet.paste(
                    image.resize((480, height), Image.Resampling.LANCZOS), (12 + i * 492, y)
                )
            if movie:
                print(revised.render(device, OUT / f"{view}.mp4"))

    sheet.save(OUT / "frames.png")
    print(OUT / "frames.png")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--movie", action="store_true", help="Also render both silent movies")
    render(parser.parse_args().movie)

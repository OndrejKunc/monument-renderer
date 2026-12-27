"""Two camera angles on the same pendulum. Copy this file to start a new project."""

from math import cos, sin, sqrt
from pathlib import Path
import sys

from monument import Frame, Projector, Scene, Take, Timeline, mat
from monument.geometry import ball
from monument.space import S, T, Z

BRASS = mat("e4a568", metal=0.86, rough=0.21)
INK = mat("112237", metal=0.32, rough=0.48)
LENGTH = 1.0  # metres from pivot to bob centre


def angle(t):
    # Small-angle approximation for an 11.5 degree swing.
    return 0.2 * cos(sqrt(9.81 / LENGTH) * t)


def workshop():
    s = Scene()
    s.box((0, -0.55, -0.25), (6, 4, 0.2), INK)
    s.link((0, 0, -0.18), (0, 0, 0.06), 0.039, BRASS)
    for i in range(-12, 13):
        a = i * 0.02
        s.link(
            (0.79 * sin(a), -0.79 * cos(a), -0.15),
            (0.79 * sin(a), -0.79 * cos(a), -0.14),
            0.008 if i % 5 == 0 else 0.004,
            BRASS,
        )
    with s.scope(lambda f: Z(angle(f.t))):
        s.cyl((0, -0.5 * LENGTH, 0), 0.009, LENGTH, BRASS)
        s.add(ball(96, 48), T(0, -LENGTH, 0) @ S(0.105), BRASS)
    return s


def camera(f: Frame):
    f.shadow = (0, -0.55, 0, 1.8)
    f.lamp(0, (-0.85, 0.22, 1.36), (4.0, 3.1, 2.1), radius=0.26)
    f.lamp(1, (0.58, -0.78, 0.11), (0.26, 0.64, 1.52), radius=0.12)
    if f.name == "wide":
        f.camera((0.47, -0.45, 2.1 - 0.24 * f.u), (0, -0.54, 0), fov=37)
    else:
        f.camera(
            (0.51 + sin(angle(f.t)), -0.71, 0.69),
            (0.64 * sin(angle(f.t)), -0.953, 0),
            fov=29,
            aperture=0.014,
        )


def main():
    edit = Timeline(
        [
            Take("wide", 36, workshop, camera),
            Take("detail", 36, workshop, camera),
        ],
        fps=36,
    )
    output = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("out/pendulum.mp4")
    with Projector(960, 540, shadow=1536) as device:
        print(edit.render(device, output))


if __name__ == "__main__":
    main()

"""Publicity stills. Re-light the actual street, with the opening supporter in the crowd.
The two lens setups share scenery and cloth geometry but have their own camera
positions and firework paths. All exposures use zero shutter travel.
"""

import argparse
import os
import subprocess
from render import FF, OUT, FPS, Projector, video_raw, encoder, exe, awaken, timeline
from form import T, S, X, Y, Z, np, pi, cube, v, mat
from etoile_gala import rally
from etoile_boulevard import PAVE
from supporters import lift
from etoile_pyro import fireflower


def celebration(s, tall=False):
    # Ground-based shells on the far side of the arch, with silver afterglow.
    close = (
        [
            (-25.3, 112.3, -52.0, 81.597, 27.0, (19.3, 11.3, 6.1)),
            (22.0, 108.0, -38.0, 81.78, 22.17, (10.13, 13.61, 18.3)),
        ]
        if tall
        else []
    )
    for j, (x, y, z, at, velocity, colour) in enumerate(
        [
            (-92.0, 57.7, -35.0, 81.827, 26.31, (27.73, 15.0, 5.03)),
            (91.13, 61.0, -51.0, 81.643, 31.7, (9.91, 12.113, 16.3)),
        ]
        + close
    ):
        fireflower(s, (x, y, z), at, velocity, 5391 + j, colour, 0.103, 113 + j * 9)
    # Thin gold-leaf confetti from the barriers on both sides of the street.
    rng = np.random.default_rng(411)
    paper = []
    for i in range(1207):
        gap = rng.uniform(1.6, 17.0)
        x = rng.choice([-1.0, 1.0]) * rng.uniform(0.206, 1.02) * gap
        y = rng.uniform(-0.15, 0.84) * gap + 2.01
        if y < 1.6 or abs(x) < 0.32 * gap and rng.uniform() < 0.77:
            continue
        width = rng.uniform(0.009, 0.027)
        m = (
            T(x, y, 88.18 - gap)
            @ Z(rng.uniform(-pi, pi))
            @ Y(rng.uniform(0.0, pi))
            @ X(rng.uniform(0.0, pi))
        )
        paper.append(m @ S(width, 1.91 * width, 0.00057))
    s.add(cube(0.0), np.stack(paper), mat("ffbd57", 0.781, 0.279, 0.419, 0.03))


def plaza(tall):
    s = rally(False, "people")
    s.under(0)
    celebration(s, tall)
    for x, z, h, seed, pose in [
        (-0.745, 86.39, 0.971, 12, "open"),
        (0.761, 86.537, 1.021, 17, "fist"),
        (-1.763, 85.953, 1.021, 29, "left"),
        (1.69, 86.191, 0.991, 11, "open"),
    ]:
        lift(
            s,
            T(x, PAVE - 0.003, z) @ Y(x * 0.127) @ S(h),
            pose,
            seed=seed,
            force_hat=x < -0.7,
            size=1,
        )
    lift(s, T(0.0, PAVE - 0.003, 86.84), "scarf", 4, True)
    return s


def overlook(shot, last, ar):
    # Keep the gold stars clear of the leading edge of the scarf.
    if ar < 1.0:
        when, height, gap, tilt, angle, iris = 82.216, 2.177, 1.806, 0.145, 74.29, 0.00864
    else:
        when, height, gap, tilt, angle, iris = 82.237, 2.018, 1.044, 0.126, 61.21, 0.00598
    c = shot.frame(when * FPS - 0.5, last, ar)
    y = PAVE + height
    z = 86.84 + gap
    c.camera(
        (0.0, y, z), (0.0, y + tilt, z - 1.0), angle, near=0.047, aperture=iris, focus=gap + 0.04
    )
    c.spots = []
    c.shadow = (0.0, 1.81, 86.84, 2.1)
    c.lamp(2, (-1.26, 2.971, 85.53), v([6.7, 14.6, 39.6]), 0.527, 0.0)
    c.lamp(3, (1.287, 3.737, 85.977), v([37.7, 22.0, 10.0]), 0.617, 0.0)
    c.lamp(5, (-0.367, 3.377, 88.9), v([10.81, 10.17, 10.73]), 0.471, 0.003)
    c.shade(2, 0.27, (0.0, 1.71, 86.84), 2.57)
    c.shade(3, 0.19, (0.0, 1.71, 86.84), 2.57)
    c.env = 0.411
    c.contrast = 1.137
    c.exposure = 0.615
    c.bloom = 0.817
    c.vignette = 0.679
    c.grit = 0.683
    return c


def photograph(file, rgba, thumbnail=False):
    """Write the full-resolution exposure and prove the RGB round trip."""
    file.parent.mkdir(parents=True, exist_ok=True)
    h, w, _ = rgba.shape
    common = encoder() + video_raw(w, h) + ["-frames:v", "1", "-update", "1", "-threads:v", "3"]
    target = file.with_suffix(".part.png")
    subprocess.run(
        common + ["-vf", "format=rgb24", "-compression_level", "5", str(target)],
        check=True,
        input=memoryview(rgba),
    )
    pixels = subprocess.check_output(
        exe(FF)
        + [
            "-nostdin",
            "-xerror",
            "-i",
            str(target),
            "-frames:v",
            "1",
            "-pix_fmt",
            "rgb24",
            "-f",
            "rawvideo",
            "-",
        ]
    )
    if pixels != rgba[:, :, :3].tobytes():
        raise ValueError(f"Colour mismatch in {file.name}")
    os.replace(target, file)
    if thumbnail:
        small = file.with_suffix(".part.jpg")
        vf = "scale=1920:1080" if w > h else "scale=1080:1920"
        vf += ":flags=lanczos+accurate_rnd+full_chroma_int:in_range=pc:out_range=pc,format=yuvj444p"
        subprocess.run(
            common + ["-vf", vf, "-q:v", "2", str(small)], check=True, input=memoryview(rgba)
        )
        os.replace(small, file.with_suffix(".jpg"))
    print(file.name, w, h, file.stat().st_size, flush=True)


def develop(tall=False, folder=OUT / "Cinema" / "Covers", choices=None):
    label = "Vertical" if tall else "Wide"
    w, h = (2160, 3840) if tall else (3840, 2160)
    projector = Projector(w, h, 5632)
    shots = {q.name: (q, end) for q, end in timeline()}
    for key, source, phase in [
        ("Europe", "pride", None),
        ("Home", "goldglass", 0.883 if tall else 0.95),
        ("Title", "coda", 0.587),
    ]:
        if choices and key not in choices:
            continue
        shot, end = shots[source]
        if phase is None:
            projector.use(plaza(tall))
            plate = overlook(shot, end, projector.aspect)
        else:
            projector.use(shot.builder())
            i = shot.first + round((end - shot.first - 1) * phase)
            plate = shot.frame(i, end, projector.aspect)
        # Keep optical sampling, but freeze the pose of the people and the camera.
        picture = projector.expose(lambda tau: plate, 96 if key == "Europe" else 64)
        photograph(folder / f"{key}-{label}.png", picture, key == "Europe")


if __name__ == "__main__":
    cli = argparse.ArgumentParser()
    cli.add_argument("--vertical", action="store_true")
    cli.add_argument("--choices", nargs="+", choices=["Europe", "Home", "Title"])
    args = cli.parse_args()
    with awaken():
        develop(tall=args.vertical, choices=args.choices)

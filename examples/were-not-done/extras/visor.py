"""An inspection of the orbital camera. All passes are rendered from the moving scene."""

import argparse
from contextlib import ExitStack
from functools import lru_cache
from pathlib import Path
import sys
import time

import numpy as np

HERE = Path(__file__).resolve().parent
PROJECT = HERE.parent
sys.path.insert(0, str(PROJECT / "src"))
from space import CACHE, FPS
import engine
from edit import splice
import spacewalk
from monument import Program, Projector
from monument.output import write

DURATION = 10
CLOCK = 30
SHOTS = splice([spacewalk.cut_ad])[:2]


def ease(t):
    x = min(max(t, 0.0), 1.0)
    return x * x * (3.0 - 2.0 * x)


def shot_time(seconds):
    """Pull back in real time, then retrace the same path for a closer look."""
    start, stop = 168.52, 170.715
    if seconds < 2.85:
        t = seconds / 2.85
        u = t * t * (3.0 - 2.0 * t)
    else:
        u = 1.0 - ease((seconds - 2.85) / (DURATION - 2.85))
    return start + (stop - start) * u


def state(seconds, aspect, look, phase):
    # Evaluate the physical rig again at every shutter sample, even in reverse.
    t = shot_time((seconds + phase * 0.47 / CLOCK) % DURATION)
    shot, last = next((shot, last) for shot, last in SHOTS if t * FPS < last)
    f = shot.frame(t * FPS - 0.5, last, aspect, 0.0)
    if look in ("geometry", "normals"):
        f.aux[1, 3] = float(look == "normals")
        f.sun = f.aux[1, :3] * 0.72 - f.aux[0, :3] * 0.59 + f.aux[2, :3] * 0.51
        f.sun /= np.linalg.norm(f.sun)
        f.sky = (0.013, 0.028, 0.051)
        f.horizon = (0.003, 0.006, 0.011)
        f.grit = 0.34
        f.aperture *= 0.28
        f.warm = f.lens_grade = 0.0
        f.bloom = 0.09
        f.exposure = 1.0
        f.contrast = 1.04
    elif look == "night":
        f.aux[5, 1] = 0.0
    return f


# A screen wipe only reveals two renders taken at the identical camera instant.
# Geometry, light transport and the city-light contribution change in 3D.
CHANGES = ((2.05, "geometry"), (3.96, "normals"), (5.77, "night"), (7.43, "final"))
WIPE = 0.72


def layers(seconds):
    old = "final"
    for start, new in CHANGES:
        if seconds < start:
            break
        if seconds < start + WIPE:
            return old, new, ease((seconds - start) / WIPE)
        old = new
    return old, old, 0.0


def composite(a, b, t):
    edge = round(t * a.shape[1])
    out = a.copy()
    out[:, :edge] = b[:, :edge]
    if 1 < edge < a.shape[1] - 1:
        out[:, edge - 1 : edge + 1, :3] = (244, 202, 134)
    return out


HEADINGS = ("Geometry", "Surface normals", "Visor reflection", "City lights")
CREDITS = (
    "Earth data   NASA   /   GEBCO   /   Natural Earth   /   Adapted from © ESA WorldCover project 2021",
    "Contains modified Copernicus Sentinel data (2021) processed by ESA WorldCover consortium",
    "CC BY 4.0   creativecommons.org/licenses/by/4.0/",
)


@lru_cache(maxsize=12)
def card(width, height, step):
    """Render the typography once, at 3x size, with a transparent falloff."""
    from PIL import Image, ImageDraw, ImageFont

    scale = 3
    portrait = height > width
    unit = scale * max(width, height) / 1920
    w = width * scale
    h = round((265 if portrait else 240) * unit)
    canvas = Image.new("RGBA", (w, h))
    draw = ImageDraw.Draw(canvas)
    x = round((59 if portrait else 76) * unit)
    base = h - round((103 if portrait else 70) * unit)

    def font(n):
        return ImageFont.truetype(
            str(PROJECT / "assets/type/BarlowCondensed-Bold.ttf"), max(1, round(unit * n))
        )

    if step == 4:
        size = 20 if portrait else 23
        while size > 1 and max(font(size).getlength(s) for s in CREDITS) > w - 2 * x:
            size -= 1
        face = font(size)
        for i, line in enumerate(CREDITS):
            draw.text(
                (w / 2, base + (i - 1) * unit * (size + 4)),
                line,
                anchor="ms",
                font=face,
                fill=(229, 226, 217),
            )
    else:
        draw.text(
            (x, base - 54 * unit),
            f"M O N U M E N T     /     0{step + 1}",
            anchor="ls",
            font=font(23),
            fill=(255, 203, 123),
        )
        draw.text((x, base), HEADINGS[step], anchor="ls", font=font(56), fill=(255, 251, 242))
    mask = np.array(canvas.resize((width, h // scale), Image.Resampling.LANCZOS), dtype="f")
    vertical = np.linspace(0, 1, len(mask), dtype="f")[:, None]
    horizontal = np.linspace(0, 1, width, dtype="f")[None, :]
    field = 0.88 * np.sin(vertical * np.pi / 2) ** 2
    if step < 4:
        field = field * np.exp(-((horizontal / (0.59 if portrait else 0.29)) ** 3))
    alpha = mask[:, :, 3:4] / 255.0
    return mask[:, :, :3] * alpha, (1.0 - alpha) * (1.0 - field[:, :, None])


def label(image, seconds):
    steps = (2.21, 4.12, 5.93, 7.59, 8.65, 10.0)
    for index, (begin, end) in enumerate(zip(steps, steps[1:])):
        if begin <= seconds < end:
            weight = ease((seconds - begin) / 0.114) * ease((end - seconds) / 0.114)
            foreground, background = card(image.shape[1], image.shape[0], index)
            result = image.copy()
            area = result[-len(foreground) :, :, :3]
            area[:] = np.clip(
                0.5 + foreground * weight + area * (background * weight + 1.0 - weight), 0, 255
            )
            return result
    return image


class Studio(ExitStack):
    def __init__(self, width, height, samples, shadow):
        super().__init__()
        self.view = {}
        self.size = width, height
        self.shadow = shadow
        self.samples = samples

    def expose(self, seconds, look):
        studio = look in ("geometry", "normals")
        if studio not in self.view:
            program = (
                Program(folder=HERE, inserts=(("SURFACE_FINISH", "ceramic"),))
                if studio
                else engine.film_program()
            )
            view = self.enter_context(
                Projector(*self.size, self.shadow, program=program, cache=CACHE)
            )
            view.set_iris(max(self.size) >= 1920)
            view.use(spacewalk.build(earth=not studio))
            self.view[studio] = view
        view = self.view[studio]

        def frame(phase):
            return state(seconds, view.aspect, look, phase)

        return view.expose(frame, self.samples)

    def render(self, seconds, look):
        if look != "breakdown":
            return self.expose(seconds, look)
        old, new, t = layers(seconds)
        image = self.expose(seconds, old)
        if old != new:
            image = composite(image, self.expose(seconds, new), t)
        return label(image, seconds)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    parser.add_argument("--size", type=int, default=960)
    parser.add_argument("--samples", type=int, default=6)
    parser.add_argument(
        "--time", type=float, default=2.85, help="Time in the ten-second breakdown, for PNG only"
    )
    parser.add_argument(
        "--look",
        choices=("geometry", "normals", "night", "final", "breakdown"),
        default="breakdown",
    )
    parser.add_argument("--vertical", action="store_true")
    a = parser.parse_args()
    if a.size < 128 or a.size % 32 or a.samples < 1 or not 0 <= a.time < DURATION:
        parser.error(
            "Use a long edge divisible by 32, at least 128, positive samples and a time in [0,10)"
        )
    w, h = a.size, a.size * 9 // 16
    if a.vertical:
        w, h = h, w
    still = a.output.suffix.lower() == ".png"
    n = 1 if still else DURATION * CLOCK
    with Studio(w, h, a.samples, max(1024, 2 * a.size)) as studio:

        def animation():
            start = time.perf_counter()
            for i in range(n):
                yield studio.render(a.time if still else (i + 0.5) / CLOCK, a.look)
                if (i + 1) % CLOCK == 0:
                    print(f"{i + 1}/{n} frames in {time.perf_counter() - start:.1f}s", flush=True)

        print(write(a.output, animation(), size=(w, h), fps=CLOCK, count=n))


if __name__ == "__main__":
    main()

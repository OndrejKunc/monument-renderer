"""Star to Star. Follow the first wave of lights across a spiral galaxy."""

import argparse
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parent
sys.path[:0] = [str(ROOT / "src"), str(ROOT.parent)]

from monument import Frame, Program, Projector, Take, Timeline
from voyage_sky import revelation, starfield

FPS = 60
START = round(161.21 * FPS)
COUNT = round(165.57 * FPS) - START


def camera(frame: Frame):
    # The particle births use the full film clock. The camera uses local progress.
    frame.t += START / FPS
    frame.density = 0.0  # No atmospheric fog between the stars and the lens.
    frame.bloom = 0.617
    frame.exposure = 0.887
    frame.contrast = 1.097
    frame.grit = 0.791
    frame.lens_grade = 0.411
    frame.vignette = 0.813
    revelation(frame)


def program():
    return Program(light=(0, 5, 8, 9, 10, 11)).with_modules(
        [
            ROOT / "src/shaders/voyage_galaxy_lens.wgsl",
            ROOT / "preview/orbit_lens.wgsl",
        ]
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--frame", type=int, help=f"shot frame, 0 to {COUNT - 1}")
    mode.add_argument(
        "--movie", action="store_true", help="write the full silent orbit using FFmpeg"
    )
    parser.add_argument(
        "--size", type=int, nargs=2, default=(640, 360), metavar=("WIDTH", "HEIGHT")
    )
    parser.add_argument("--samples", type=int, default=4)
    args = parser.parse_args()
    w, h = args.size
    if min(w, h, args.samples) < 1 or (args.movie and (w % 2 or h % 2)):
        parser.error("Use positive sizes and samples, with even dimensions for movies")
    index = COUNT // 2 if args.frame is None else args.frame
    if not 0 <= index < COUNT:
        parser.error(f"Choose a frame between 0 and {COUNT - 1}")

    shot = Take("revelation", COUNT, starfield, camera, samples=args.samples, shutter=0.441)
    edit = Timeline([shot], fps=FPS)
    path = ROOT / "out" / f"{w}x{h}" / ("orbit.mp4" if args.movie else f"orbit-{index:03d}.png")
    with Projector(w, h, shadow=512, program=program(), cache=ROOT / ".cache") as view:
        print(edit.render(view, path, still=None if args.movie else index))


if __name__ == "__main__":
    main()

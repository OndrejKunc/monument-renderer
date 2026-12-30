"""Render Walking Still as numbered frames or a silent 60 fps excerpt."""

import argparse
from bisect import bisect_left
from pathlib import Path
import sys
from tempfile import SpooledTemporaryFile

sys.path.insert(0, str(Path(__file__).resolve().parent / "src"))
from score import FPS, N, ROOT, SETS


def cuts():
    """Nominal cuts for the shot picker and the full overlap at each cut."""
    for i, stage in enumerate(SETS):
        first = round(stage.time * FPS)
        stop = round(SETS[i + 1].time * FPS) if i + 1 < len(SETS) else N
        left = round((stage.time - stage.handle) * FPS)
        right = round((stage.time + stage.handle) * FPS)
        yield stage.name, (first, stop, left, right)


SHOTS = dict(cuts())


def images(indices, size, shadow, samples, small=False):
    """Stream ordered frames. Load each set once, even across a moving transition."""
    import numpy as np
    from film import Camera
    from filmkit import preview
    from transition import join

    w, h = size
    # Keep only the outgoing frames needed for the next overlap. Large frames
    # spill to a temporary file so a long transition doesn't exhaust RAM.
    with (
        Camera(w, h, shadow, small=small, library=preview) as camera,
        SpooledTemporaryFile(64 << 20) as held,
    ):
        for i, stage in enumerate(SETS):
            name = stage.name
            _, _, left, right = SHOTS[name]
            outgoing, end = SHOTS[SETS[i + 1].name][2:] if i + 1 < len(SETS) else (N, N)
            selected = indices[bisect_left(indices, left) : bisect_left(indices, end)]
            if not selected:
                continue
            print(f"Loading {name}", flush=True)
            camera.load(name)
            held.seek(0)
            split = bisect_left(selected, outgoing)
            for index in selected[:split]:
                frame = camera.shoot(index / FPS, samples, layers=True)
                label = name
                if index < right:
                    prior = np.frombuffer(held.read(w * h * 4), dtype=np.uint8).reshape(h, w, 4)
                    phase = (index - left + 0.5) / (right - left)
                    frame[:, :, :3] = join(prior, frame, name, phase)
                    label = f"{SETS[i - 1].name}-{name}"
                # The fourth channel carried depth ordering for the compositor.
                frame[:, :, 3] = 255
                yield index, label, frame
            held.seek(0)
            held.truncate()
            for index in selected[split:]:
                held.write(memoryview(camera.shoot(index / FPS, samples, layers=True)))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument(
        "--list", action="store_true", help="show sets and frame numbers without a GPU"
    )
    mode.add_argument("--frames", type=int, nargs="+", help="absolute frame numbers")
    mode.add_argument("--shot", choices=SHOTS, help="middle frame or a movie of one set")
    mode.add_argument(
        "--range",
        dest="interval",
        type=int,
        nargs=2,
        metavar=("START", "STOP"),
        help="inclusive start, exclusive stop",
    )
    parser.add_argument("--movie", action="store_true", help="encode a silent MP4 using FFmpeg")
    parser.add_argument(
        "--size", type=int, nargs=2, default=(640, 360), metavar=("WIDTH", "HEIGHT")
    )
    parser.add_argument("--samples", type=int, default=2, help="shutter samples per frame")
    parser.add_argument("--shadow", type=int, default=1280, help="shadow map resolution")
    parser.add_argument("--small", action="store_true", help="use draft geometry where available")
    parser.add_argument("--out", type=Path, default=ROOT / "out")
    args = parser.parse_args()
    if args.movie and not (args.interval or args.shot):
        parser.error("--movie requires --range or --shot")
    if args.list:
        for name, (first, stop, left, right) in SHOTS.items():
            overlap = f"overlap {left:05d}..{right - 1:05d}" if right > left else ""
            print(f"{first:05d}..{stop - 1:05d}  {name:12s} {overlap}")
        return
    if min(*args.size, args.samples, args.shadow) < 1:
        parser.error("Dimensions, shadow resolution and sample count must be positive")
    if args.movie and any(d % 2 for d in args.size):
        parser.error("MP4 requires even dimensions")
    if args.interval or args.shot:
        a, b = args.interval or SHOTS[args.shot][:2]
        if not 0 <= a < b <= N:
            parser.error(f"Expected 0 <= START < STOP <= {N}")
        indices = range(a, b) if args.interval or args.movie else [(a + b) // 2]
    else:
        indices = sorted(set(args.frames or [1814]))
        if indices[0] < 0 or indices[-1] >= N:
            parser.error(f"Frame must be in 0..{N - 1}")

    from monument.output import write

    size = tuple(args.size)
    dest = args.out / f"{size[0]}x{size[1]}"
    frames = images(indices, size, args.shadow, args.samples, args.small)
    if args.movie:
        path = dest / f"{indices[0]:05d}-{indices[-1]:05d}.mp4"
        stream = (frame for _, _, frame in frames)
        print(write(path, stream, size=size, fps=FPS, count=len(indices)))
    else:
        for index, name, frame in frames:
            path = dest / f"{index:05d}-{name}.png"
            print(write(path, [frame], size=size, fps=FPS, count=1), flush=True)


if __name__ == "__main__":
    main()

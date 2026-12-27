"""Measure complete exposures including GPU readback, with optional pixel verification."""

import argparse
import hashlib
import json
from pathlib import Path
from statistics import median
import sys
from time import perf_counter

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from edit import timeline
from engine import Projector

SAMPLE = ("wisdom", "supporters", "iron", "via", "fleet", "freedom", "goldglass", "floors")


def all_rows(frame, rows, base):
    """The event contract forces a full parented pose and a full instance upload."""


def measure(projector, shot, last, steps, samples, reference):
    scene = shot.builder()
    projector.bundles = not reference
    if reference and len(scene.transforms) > 1:
        scene.events.append(all_rows)
    projector.use(scene)
    times = []
    hash_stream = hashlib.sha256()
    for i in range(-2, steps):
        # Warm the shaders and immutable draw list with two full exposures.
        u = 0.50 + max(0, i) * 0.41 / steps
        index = int(shot.first + u * (last - shot.first))

        def frame(phase):
            return shot.frame(index, last, projector.aspect, phase)

        before = perf_counter()
        image = projector.expose(frame, samples)
        elapsed = perf_counter() - before
        if i >= 0:
            times.append(elapsed * 1000)
            if not image[:, :, :3].any():
                raise RuntimeError(f"Empty frame {shot.name} at {index}")
            hash_stream.update(memoryview(image))
    rows = sum(r.stop - r.start for r in scene.updates)
    return dict(
        median_ms=round(median(times), 3),
        frames_ms=[round(t, 3) for t in times],
        sha256=hash_stream.hexdigest(),
        instances=len(scene.base),
        parented=len(scene.used),
        written_rows=rows,
        bytes_per_sample=rows * scene.base.strides[0],
        writes=len(scene.updates),
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--shots", nargs="+", default=SAMPLE)
    parser.add_argument("--width", type=int, default=640)
    parser.add_argument("--frames", type=int, default=15)
    parser.add_argument("--samples", type=int, default=2)
    parser.add_argument(
        "--compare",
        action="store_true",
        help="Also run full uploads and direct draws. Require matching RGBA bytes.",
    )
    parser.add_argument("--json", type=Path, metavar="REPORT")
    args = parser.parse_args()
    if args.width < 128 or args.width % 32 or min(args.frames, args.samples) < 1:
        parser.error("Use a width divisible by 32, at least 128, and positive counts")
    index = {s.name: (s, last) for s, last in timeline()}
    if bad := set(args.shots) - index.keys():
        parser.error("Unknown shots " + ", ".join(sorted(bad)))
    rows = {}
    with Projector(args.width, args.width * 9 // 16, shadow=max(1024, args.width)) as view:
        adapter = view.adapter.info
        result = dict(
            device=adapter["device"],
            backend=adapter["backend_type"],
            gate=[view.width, view.height],
            frames=args.frames,
            samples=args.samples,
            shots=rows,
        )
        print(
            result["device"], result["backend"], result["gate"], args.samples, "samples per frame"
        )
        for j, key in enumerate(args.shots):
            shot, last = index[key]
            modes = [False, True] if args.compare else [False]
            if j % 2:
                modes.reverse()
            rows[key] = {}
            for ref in modes:
                stats = measure(view, shot, last, args.frames, args.samples, ref)
                mode = "reference" if ref else "optimized"
                rows[key][mode] = stats
                print(
                    f"{key:14s} {mode:10s} {stats['median_ms']:8.3f} ms  "
                    f"{stats['bytes_per_sample']:10d} B/sample  {stats['sha256'][:12]}",
                    flush=True,
                )
            if (
                args.compare
                and rows[key]["reference"]["sha256"] != rows[key]["optimized"]["sha256"]
            ):
                raise RuntimeError(f"Pixel mismatch in {key}")
    if args.json:
        args.json.parent.mkdir(exist_ok=True, parents=True)
        args.json.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    if args.compare:
        print(f"Matched {args.frames * len(args.shots)} RGBA frames.")


if __name__ == "__main__":
    main()

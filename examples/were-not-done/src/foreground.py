"""Profile the moving foreground in scene space for the two shutter layouts.

Focus and far clip give a bound for background discs. The near clip alone
overestimates foreground defocus: the lens may have clear air in front.
Project the geometry and measure the closest overlapping discs instead.
"""

import csv
from functools import lru_cache
import math

import cv2
import numpy as np

from space import SCORE

FILE = SCORE / "foreground.tsv"
FIELDS = ["shot", "first", "end", "wide", "tall"]
DIMENSIONS = ((512, 288), (288, 512))


@lru_cache(maxsize=1)
def readings():
    with FILE.open(encoding="utf-8-sig", newline="") as source:
        rows = csv.DictReader(source, delimiter="\t")
        if rows.fieldnames != FIELDS:
            raise ValueError(f"Check {FILE.name} header")
        return {
            (r["shot"], int(r["first"]), int(r["end"])): (float(r["wide"]), float(r["tall"]))
            for r in rows
        }


def near_radius(shot, last, w, h):
    # Both gates were measured on a virtual 3840-pixel long edge.
    data = readings().get((shot.name, shot.first, last))
    if data is None:  # Use a safe upper bound for a new or retimed shot.
        return 0.033 * h
    return data[int(h > w)] * max(w, h) / 3840.0


def broadest_circle(state, z, height):
    # The projection stores zero-to-one depth. Inverse metres are affine
    # in that value. Match the cap and focal length in shaders/dof.wgsl.
    inv_z = (state.far - z * (state.far - state.near)) / (state.near * state.far)
    f = state.aperture * height * 0.5 / math.tan(math.radians(state.fov * 0.5))
    radii = 7.5 * np.clip(f * (inv_z - 1.0 / state.focus), 0.0, 0.033 * height)
    # A thin wire cannot produce the same accumulation as a broad panel.
    return float(cv2.boxFilter(radii.astype("f"), -1, (11, 11)).max())


def measure(projector, depth, state, w, h):
    from engine import scheduler, zbuffer

    state.aux[5, 3] = 1
    state.blades = 2
    uniform = state.uniform(w, h)
    batch = projector.batch
    poses = batch.scene.pose(state) if batch.active else None
    slot = scheduler()
    with slot():
        queue = projector.queue
        queue.write_buffer(projector.uniform, 0, uniform)
        if batch.active:
            queue.write_buffer(batch.buf, 0, poses)
        enc = projector.device.create_command_encoder()
        render = enc.begin_render_pass(
            color_attachments=[], depth_stencil_attachment=zbuffer(depth.create_view())
        )
        batch.draw(render, projector.early, batch.early)
        queue.submit([enc.finish()])
        raw = queue.read_texture(
            dict(texture=depth, aspect="depth-only"),
            dict(bytes_per_row=w * 4, rows_per_image=h),
            (w, h, 1),
        )
    return broadest_circle(state, np.frombuffer(raw, "f").reshape(h, w), h)


def probe():
    from engine import DEP, RT, Projector, g
    from edit import timeline

    p = Projector(512, 288, 512)
    targets = [
        p.device.create_texture(
            label="foreground depth", size=(w, h, 1), format=DEP, usage=RT | g.TextureUsage.COPY_SRC
        )
        for w, h in DIMENSIONS
    ]
    current = None
    for shot, last in timeline():
        key = shot.key or shot.builder
        if key != current:
            p.use(shot.builder())
            current = key
        frames = np.rint(np.linspace(shot.first, last - 1, 15)).astype(int)
        row = [shot.name, shot.first, last]
        for (w, h), target in zip(DIMENSIONS, targets):
            peak = 0.0
            for i in frames:
                state = shot.frame(i, last, w / h)
                if state.aperture > 0.0:
                    peak = max(peak, measure(p, target, state, w, h))
            row.append(f"{peak:.2f}")
        print(*row, flush=True)
        yield row


def write(rows, destination=FILE):
    temp = destination.with_suffix(".part.tsv")
    with temp.open("w", encoding="utf8", newline="") as output:
        data = csv.writer(output, delimiter="\t", lineterminator="\n")
        data.writerow(FIELDS)
        data.writerows(rows)
    temp.replace(destination)
    readings.cache_clear()


if __name__ == "__main__":
    write(probe())

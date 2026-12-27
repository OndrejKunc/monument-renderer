"""Inspect the actual chroma of the sung text after 4:2:0 encoding.

Each sample is inside the solid part of a printed stroke. Infer when it
should go gold from the spatial baseline and the score. The decoded blue
difference channel distinguishes the two inks, including on bright shots.
This is a check of the print against the cue sheet, not speech recognition.
"""

from render import exe, info
from words import *
import subprocess, sys


def targets(cue, w, h, shorts=False):
    title = Title(cue, w, h, shorts=shorts)
    r = max(2, round(title.em * 0.037))
    mask = cv2.erode(title.mask, np.ones((r * 2 + 1, r * 2 + 1), "u1")) > 0.975
    row, column = np.nonzero(mask)
    even = ((row + title.y0) % 2 == 0) & ((column + title.x0) % 2 == 0)
    y = row[even]
    x = column[even]
    when = np.full(len(y), np.nan)
    for lower, upper, ts, xx in title.runs:
        assert np.all(np.diff(xx) > 0) and np.all(np.diff(ts) > 0)
        line = (y >= lower) & (y < upper)
        when[line] = np.interp(x[line] + 0.5, xx, ts)
    assert np.isfinite(when).all() and len(when) > 100, (cue.i, len(when))
    return (y + title.y0) // 2, (x + title.x0) // 2, when


def resampled_targets(cue, w, h, original, shorts=False):
    """For a transcode, measure the original printed glyphs at their scaled
    locations. A fresh typesetting at the smaller size would round glyph
    advances differently and shift probes out of narrow strokes."""
    if original is None or original == (w, h):
        return targets(cue, w, h, shorts=shorts)
    ow, oh = original
    assert w <= ow and h <= oh and w * oh == h * ow
    rows, cols, time = targets(cue, ow, oh, shorts=shorts)
    y = ((2 * rows + 1) * h) // (2 * oh)
    x = ((2 * cols + 1) * w) // (2 * ow)
    cell = y * (w // 2) + x
    addr, inverse = np.unique(cell, return_inverse=True)
    redist = np.bincount(inverse, weights=time) / np.bincount(inverse)
    return addr // (w // 2), addr % (w // 2), redist


def verify(file, offset=0, rate=FPS, original=None, shorts=False):
    stream = next(s for s in info(file)["streams"] if s["codec_type"] == "video")
    assert stream["pix_fmt"] == "yuv420p" and stream["color_space"] == "bt709"
    w, h, n = map(int, (stream["width"], stream["height"], stream["nb_frames"]))
    assert stream["avg_frame_rate"] == f"{rate}/1"
    f0 = round(rate * offset)
    f1 = f0 + n
    # Crop only the subtitle band of the original encoded plane. No resizing.
    start = round(h * (0.298 if shorts else 0.312 if h > w else 0.382))
    end = round(h * (0.418 if h > w else 0.47))
    size = (end - start) * (w // 2)
    command = exe(FF) + [
        "-xerror",
        "-nostdin",
        "-threads",
        "5",
        "-i",
        str(file),
        "-an",
        "-vf",
        f"extractplanes=u,crop=iw:{end - start}:0:{start}",
        "-pix_fmt",
        "gray",
        "-fps_mode",
        "passthrough",
        "-f",
        "rawvideo",
        "-",
    ]
    window = [q for q in CUES if q.b > f0 / rate and q.a < f1 / rate]
    marks = iter(window)
    active = next(marks, None)
    report = []
    span = None
    with subprocess.Popen(command, stdout=subprocess.PIPE) as dec:
        for i in range(f0, f1):
            t = (i + 0.5) / rate
            raw = dec.stdout.read(size)
            if len(raw) != size:
                raise EOFError(f"Caption scan ends at {i}")
            if active and t >= active.b:
                active = next(marks, None)
                span = None
            if not active or t < active.a:
                continue
            if span is None:
                rows, cols, time = resampled_targets(active, w, h, original, shorts=shorts)
                assert rows.min() >= start and rows.max() < end
                locations = (rows - start) * (w // 2) + cols
                order = np.argsort(time)
                time = time[order]
                locations = locations[order]
                span = dict(
                    cue=active.i,
                    frames=0,
                    probes=0,
                    wrong=0,
                    abs_error=0,
                    peak=0,
                    peak_at=i,
                    delta=0,
                )
                report.append(span)
            # BT.709 video range: ivory Cb ~124, gold Cb ~55. Ignore the narrow
            # boundary at the moving wipe when measuring the ink in each stroke.
            cb = np.frombuffer(raw, "u1")[locations]
            lo, edge, hi = np.searchsorted(time, [t - 0.009, t, t + 0.009])
            wrong = np.count_nonzero(cb[:lo] >= 90) + np.count_nonzero(cb[hi:] < 90)
            probed = lo + len(time) - hi
            fill = int(np.count_nonzero(cb < 90))
            dev = abs(fill - edge) / len(time)
            span["frames"] += 1
            span["probes"] += int(probed)
            span["wrong"] += int(wrong)
            span["abs_error"] += abs(fill - int(edge))
            span["delta"] += fill - int(edge)
            if dev > span["peak"]:
                span["peak"] = round(float(dev), 6)
                span["peak_at"] = i
        assert not dec.stdout.read(1)
    if dec.returncode:
        raise RuntimeError("Subtitle decode failed")
    assert len(report) == len(window) and len(report) > 0
    count = sum(q["probes"] for q in report)
    result = dict(
        file=file.name,
        frames=sum(q["frames"] for q in report),
        phrases=len(report),
        words=sum(len(q.syllables) for q in window),
        probes=count,
        match=round(1.0 - sum(q["wrong"] for q in report) / count, 7),
        error=round(sum(q["abs_error"] for q in report) / count, 7),
        max_coverage_difference=max(q["peak"] for q in report),
    )
    print(json.dumps(result))
    (CACHE / (file.stem + "-ink.json")).write_text(
        json.dumps(dict(**result, cues=report), indent=2), encoding="utf8"
    )
    assert result["match"] > 0.995 and result["max_coverage_difference"] < 0.06, (
        "Inspect caption colour report"
    )
    return result


if __name__ == "__main__":
    verify(Path(sys.argv[1]), float(sys.argv[2]) if len(sys.argv) > 2 else 0)

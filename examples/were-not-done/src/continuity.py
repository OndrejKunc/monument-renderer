"""Check the conformed picture against a clean editing copy, shot by shot.

Compare low-frequency luminance outside the subtitle band, then measure local
temporal discontinuities within each take. Unexpected spikes are review flags.
"""

from render import exe, FF, info, CACHE, N, np, json, subprocess
from edit import timeline
import argparse


def scan(path, shape, frames):
    w, h = shape
    video = next(s for s in info(path)["streams"] if s["codec_type"] == "video")
    assert int(video["nb_frames"]) == frames
    assert (video["width"] > video["height"]) == (w > h)
    f = f"scale={w}:{h}:flags=area,format=gray"
    cmd = exe(FF) + [
        "-xerror",
        "-nostdin",
        "-threads",
        "6",
        "-i",
        str(path),
        "-an",
        "-vf",
        f,
        "-pix_fmt",
        "gray",
        "-fps_mode",
        "passthrough",
        "-f",
        "rawvideo",
        "-",
    ]
    values = np.empty((frames, h, w), "u1")
    with subprocess.Popen(cmd, stdout=subprocess.PIPE) as dec:
        size = dec.stdout.readinto(memoryview(values))
        assert not dec.stdout.read(1)
    if dec.returncode or size != values.nbytes:
        raise RuntimeError("Incomplete luma scan")
    return values


def delta(a, b):
    return np.abs(a.astype("i2") - b).mean(axis=(1, 2))


def check(file, clean, decisions=None, shorts=False):
    if decisions is None:
        cuts = [
            dict(frame=q.first, frames=end - q.first, source=q.first, shot=q.name)
            for q, end in timeline()
        ]
    else:
        cuts = json.loads(decisions.read_text(encoding="utf8"))
    frames = sum(q["frames"] for q in cuts)
    v = info(file)["streams"][0]
    tall = v["height"] > v["width"]
    shape = (135, 240) if tall else (240, 135)
    x = scan(clean, shape, N)
    y = scan(file, shape, frames)
    return compare(file, clean, cuts, x, y, shorts=shorts)


def compare(file, clean, cuts, x, y, shorts=False):
    frames, h, w = y.shape
    tall = h > w
    assert x.shape[1:] == (h, w)
    assert sum(q["frames"] for q in cuts) == frames
    # Ignore ink and its feather. Verification of that area is in legibility.py.
    roi = np.ones(h, dtype=bool)
    low, high = (0.59, 0.79) if shorts else (0.63, 0.842) if tall else (0.783, 0.94)
    roi[int(low * h) : int(high * h)] = False
    errors = np.zeros(frames)
    steps = np.zeros(frames)
    outliers = []
    soft = []
    anomalies = []
    for shot in cuts:
        a = shot["frame"]
        n = shot["frames"]
        b = a + n
        s = shot["source"]
        src = x[s : s + n]
        dst = y[a:b]
        nom = delta(src[:, roi], dst[:, roi])
        errors[a:b] = nom
        # A non-identical neighbouring frame cannot match better than its source
        # except for small differences due to compression or temporal filtering.
        late = delta(src[:-1, roi], dst[1:, roi])
        early = delta(src[1:, roi], dst[:-1, roi])
        for track, offset in [(late, 1), (early, 0)]:
            for j in np.flatnonzero(track + 0.06 < nom[offset : offset + n - 1]):
                anomalies.append([shot["shot"], a + offset + int(j)])
        motion = delta(src[:-1], src[1:])
        steps[a + 1 : b] = motion
        flags = []
        for i, m in enumerate(motion):
            sample = motion[max(0, i - 5) : i + 6]
            base = np.median(sample)
            ratio = m / (0.12 + base)
            if (m > 4 and ratio > 2.9) or m > 51:
                flags.append(
                    [round(float(ratio), 2), round(float(m), 2), shot["shot"], int(a + i + 1)]
                )
            if m < 0.28:
                soft.append([shot["shot"], int(a + i + 1)])
        if flags:
            outliers.append(max(flags))
    summary = dict(
        plate=clean.name,
        print=file.name,
        frames=frames,
        shots=len(cuts),
        mean_luma_error=round(float(errors.mean()), 5),
        peak_luma_error=round(float(errors.max()), 5),
        peak_at=int(np.argmax(errors)),
        neighbour_count=len(anomalies),
        neighbours=anomalies[:40],
        jumps=sorted(outliers, reverse=True),
        quiet_count=len(soft),
        quiet=soft[:15],
    )
    print(json.dumps(summary)[:1600])
    (CACHE / (file.stem + "-continuity.json")).write_text(
        json.dumps(summary, indent=2), encoding="utf8"
    )
    return summary


if __name__ == "__main__":
    from pathlib import Path

    cli = argparse.ArgumentParser()
    cli.add_argument("file", type=Path)
    cli.add_argument("clean", type=Path)
    cli.add_argument("--edl", type=Path)
    args = cli.parse_args()
    check(args.file, args.clean, args.edl)

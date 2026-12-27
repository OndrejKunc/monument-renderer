"""Verify every video timestamp and compare the decoded stereo track to the studio master."""

import subprocess, json, sys
import wave
from scipy.signal import correlate
from render import info, exe
from words import *
from edit import timeline, reels


def decode(file, size, ss, limit):
    cmd = exe(FF) + [
        "-nostdin",
        "-xerror",
        "-ss",
        str(ss),
        "-i",
        str(file),
        "-an",
        "-vf",
        f"scale={size}:-2:flags=area,format=gray",
        "-pix_fmt",
        "gray",
        "-fps_mode",
        "passthrough",
        "-frames:v",
        str(limit),
        "-f",
        "rawvideo",
        "pipe:1",
    ]
    return np.frombuffer(subprocess.check_output(cmd), dtype="u1")


def check(
    file,
    offset=0.0,
    seconds=175.0,
    width=1920,
    height=1080,
    reel=None,
    reference=AUDIO,
    units=None,
    rate=FPS,
):
    data = info(file)
    video = next(s for s in data["streams"] if s["codec_type"] == "video")
    audio = next(s for s in data["streams"] if s["codec_type"] == "audio")
    frames = int(video["nb_frames"])
    assert (video["width"], video["height"]) == (width, height)
    assert (
        video["pix_fmt"] == "yuv420p"
        and video["color_space"] == "bt709"
        and video["codec_name"] == "h264"
    )
    assert frames == round(seconds * rate) and video["avg_frame_rate"] == f"{rate}/1"
    assert (
        abs(float(video["duration"]) - seconds) < 0.017
        and abs(float(audio["duration"]) - seconds) < 0.026
    )
    assert int(audio["sample_rate"]) == 48000 and audio["channels"] == 2
    pts = np.array(
        [
            float(x.split(b",")[0])
            for x in subprocess.check_output(
                exe(PROBE)
                + [
                    "-select_streams",
                    "v",
                    "-of",
                    "csv=p=0",
                    "-show_packets",
                    "-show_entries",
                    "packet=pts_time",
                    str(file),
                ]
            ).splitlines()
            if x.strip()
        ]
    )
    timing = max(abs(np.sort(pts) - np.arange(frames) / rate))
    assert timing < 0.000002 and len(pts) == frames
    raw = decode(file, 192 if width >= height else 108, 0, frames)
    assert raw.size == frames * 192 * 108
    vals = raw.reshape(frames, -1)
    mean = vals.mean(axis=1)
    deltas = np.zeros(frames)
    for i in range(1, frames, 240):
        j = min(frames, i + 240)
        deltas[i:j] = np.abs(vals[i:j].astype("i2") - vals[i - 1 : j - 1]).mean(axis=1)
    track = subprocess.check_output(
        exe(FF) + ["-xerror", "-i", str(file), "-vn", "-f", "f32le", "pipe:1"]
    )
    track = np.frombuffer(track, "f").reshape(-1, 2)
    with wave.open(str(reference), "rb") as wav:
        sr = wav.getframerate()
        assert (sr, wav.getnchannels(), wav.getsampwidth()) == (48000, 2, 2)
        start = round(sr * offset)
        end = round(sr * (offset + seconds))
        assert start >= 0 and end <= wav.getnframes()
        wav.setpos(start)
        master = np.frombuffer(wav.readframes(end - start), "<i2").reshape(-1, 2)
    n = min(len(track), len(master))
    assert abs(n - len(master)) <= 1100
    history = []
    for i in range(0, n, sr * 3):
        j = min(i + sr * 3, n)
        if j - i < 4096:
            continue
        hi = track[i:j].astype("float64")
        ref = master[i:j].astype("float64") / 32768.0
        rho = float((hi * ref).sum() / max(1e-14, np.sqrt((hi * hi).sum() * (ref * ref).sum())))
        cross = correlate(hi[:, 0], ref[:, 0], mode="full", method="fft")
        lag = int(np.argmax(cross) - len(ref) + 1)
        history.append([round(i / sr, 3), round(rho, 7), lag])
    assert min(h[1] for h in history) > 0.98 and max(abs(h[2]) for h in history) < 12
    seq = []
    if units is None:
        units = reels(reel) if reel else timeline()

    def position(tick):
        # The nearest deliverable frame to a 60 Hz editorial boundary.
        return (tick * rate + FPS // 2) // FPS - round(offset * rate)

    for shot, last in units:
        a = max(position(shot.first), 0)
        b = min(position(last), frames)
        if b <= a:
            continue
        seq.append(
            dict(
                shot=shot.name,
                frame=a,
                duration=round((b - a) / rate, 4),
                luminance=round(float(mean[a:b].mean()), 2),
                contrast=round(float(vals[a:b].std()), 2),
                speed=round(float(np.median(deltas[a + 1 : b])), 3) if b > a + 1 else 0.0,
            )
        )
    report = dict(
        file=file.name,
        dimensions=[width, height],
        megabytes=round(file.stat().st_size / 1e6, 3),
        length=seconds,
        frames=frames,
        max_pts_error_us=round(timing * 1e6, 3),
        shots=len(seq),
        duration_median=round(float(np.median([s["duration"] for s in seq])), 4),
        min_lag=min(h[2] for h in history),
        max_lag=max(h[2] for h in history),
        min_correlation=min(h[1] for h in history),
        black_frames=np.flatnonzero(mean < 3.0).tolist(),
        frozen=np.flatnonzero(deltas == 0.0)[1:].tolist(),
    )
    print(json.dumps(report, ensure_ascii=False)[:820])
    report.update(track=history, edit=seq)
    (CACHE / (file.stem + "-qa.json")).write_text(
        json.dumps(report, ensure_ascii=False, indent=2), encoding="utf8"
    )
    return report


if __name__ == "__main__":
    check(
        Path(sys.argv[1]),
        float(sys.argv[2]),
        float(sys.argv[3]),
        int(sys.argv[4]),
        int(sys.argv[5]),
        sys.argv[6] if len(sys.argv) > 6 else None,
    )

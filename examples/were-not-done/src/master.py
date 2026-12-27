"""Assemble the clean 4:4:4 editing copies without another image encode."""

import os, argparse, json, subprocess, wave
from hashlib import sha256
from render import FF, PROBE, CACHE, OUT, AUDIO, info, exe, encoder, awaken, timeline, N, FPS, np


def payload(args):
    # Parameter sets may move from in-band headers to the container on remux.
    # Compare every picture slice, independent of those changes.
    bitstream = "h264_mp4toannexb,filter_units=pass_types=1-5"
    raw = subprocess.check_output(
        exe(FF)
        + ["-xerror", "-nostdin"]
        + args
        + [
            "-map",
            "0:v:0",
            "-c:v",
            "copy",
            "-bsf:v",
            bitstream,
            "-f",
            "hash",
            "-hash",
            "sha256",
            "-",
        ]
    )
    return raw.decode().strip().split("=")[-1]


def verify(name, source, gate):
    data = info(name)
    video, audio = data["streams"]
    assert video["pix_fmt"] == "yuv444p" and video["codec_name"] == "h264"
    assert video["color_space"] == video["color_transfer"] == video["color_primaries"] == "bt709"
    assert video["avg_frame_rate"] == "60/1" and video["has_b_frames"] == 0
    assert (video["width"], video["height"]) == gate
    assert int(video["nb_frames"]) == N and video["time_base"] == "1/60000"
    assert int(video["duration_ts"]) == N * 1000
    assert (
        audio["codec_name"] == "pcm_s16le"
        and audio["channels"] == 2
        and int(audio["sample_rate"]) == 48000
    )
    stamps = subprocess.check_output(
        exe(PROBE)
        + [
            "-select_streams",
            "v",
            "-of",
            "csv=p=0",
            "-show_entries",
            "packet=pts,dts,duration",
            str(name),
        ]
    ).splitlines()
    pts, dts, duration = np.loadtxt(stamps, delimiter=",", dtype="int64").T
    assert (
        np.array_equal(pts, 1000 * np.arange(N))
        and np.array_equal(pts, dts)
        and np.all(duration == 1000)
    )
    with wave.open(str(AUDIO), "rb") as wav:
        assert wav.getparams()[:4] == (2, 2, 48000, N * 800)
        wav_hash = sha256(wav.readframes(N * 800)).hexdigest()
    result = subprocess.check_output(
        exe(FF)
        + ["-xerror", "-nostdin", "-i", str(name), "-vn", "-c:a", "pcm_s16le", "-f", "s16le", "-"]
    )
    assert len(result) == N * 800 * 4 and sha256(result).hexdigest() == wav_hash
    h = payload(source)
    assert h == payload(["-i", str(name)])
    print("Every packet checked. Decoding the complete file.", flush=True)
    subprocess.run(
        exe(FF)
        + [
            "-xerror",
            "-nostdin",
            "-threads",
            "6",
            "-i",
            str(name),
            "-map",
            "0:v:0",
            "-an",
            "-fps_mode",
            "passthrough",
            "-f",
            "null",
            "-",
        ],
        check=True,
    )
    return dict(
        picture_slice_sha256=h,
        pcm_sha256=wav_hash,
        frames=N,
        gate=gate,
        samples=N * 800,
        bytes=name.stat().st_size,
        seconds=N / FPS,
    )


def assemble(gate, cache="cinema", output=None):
    w, h = gate
    label = {
        (1920, 1080): "HD",
        (1080, 1920): "Vertical",
        (3840, 2160): "4K",
        (2160, 3840): "Vertical-4K",
    }[gate]
    name = OUT / (output or ("Cinema/Edit/Were-Not-Done-V2-" + label + "-Clean.mov"))
    name.parent.mkdir(parents=True, exist_ok=True)
    temp = name.with_suffix(".part.mov")
    folder = CACHE / cache / f"{w}x{h}"
    concat = folder / (name.stem + ".ffconcat")
    shots = timeline()
    playlist = ["ffconcat version 1.0"]
    for q, last in shots:
        p = folder / (q.name + ".mp4")
        stream = info(p)["streams"][0]
        assert int(stream["nb_frames"]) == last - q.first and not stream["has_b_frames"], q.name
        assert stream["pix_fmt"] == "yuv444p" and (stream["width"], stream["height"]) == gate, (
            q.name
        )
        playlist.append("file '" + p.name + "'")
    concat.write_text("\n".join(playlist) + "\n", encoding="utf8")
    source = ["-f", "concat", "-safe", "1", "-i", str(concat)]
    # Set packet timing from the frame ordinal, so container rounding of
    # individual end times cannot accumulate over the 155 joins.
    command = (
        encoder()
        + source
        + [
            "-i",
            str(AUDIO),
            "-map",
            "0:v:0",
            "-map",
            "1:a:0",
            "-c:v",
            "copy",
            "-bsf:v",
            "setts=pts=N*1000:dts=N*1000:duration=1000:time_base=1/60000",
            "-c:a",
            "pcm_s16le",
            "-video_track_timescale",
            "60000",
            "-movie_timescale",
            "60000",
            "-movflags",
            "+faststart+write_colr",
            "-metadata",
            "title=We’re Not Done   /   Europe   /   II   /   Clean",
            "-metadata:s:a:0",
            "language=eng",
            str(temp),
        ]
    )
    subprocess.run(command, check=True)
    print("Verifying clean video and audio", temp, flush=True)
    report = verify(temp, source, gate)
    os.replace(temp, name)
    print(name, json.dumps(report))
    (CACHE / (name.stem + "-qa.json")).write_text(json.dumps(report, indent=2), encoding="utf8")
    return report


if __name__ == "__main__":
    cli = argparse.ArgumentParser()
    cli.add_argument("gate", choices=["4k", "vertical", "vertical4k", "hd"])
    cli.add_argument("--cache", default="cinema")
    cli.add_argument("--output")
    args = cli.parse_args()
    from render import validate_media

    validate_media(clean=True)
    gate = {
        "4k": (3840, 2160),
        "vertical4k": (2160, 3840),
        "vertical": (1080, 1920),
        "hd": (1920, 1080),
    }[args.gate]
    with awaken():
        assemble(gate, args.cache, args.output)

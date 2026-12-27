"""YouTube Studio deliverables. Local sources and files only."""

from argparse import ArgumentParser, Namespace
import json
import shutil
import subprocess
from pathlib import Path
import numpy as np
from render import (
    AUDIO,
    OUT,
    CACHE,
    FF,
    PROBE,
    FPS,
    N,
    exe,
    encoder,
    cvopts,
    info,
    video_raw,
    print_film,
    complete,
    awaken,
    timeline,
)
from words import Title, CUES
import signature
import audit, continuity, legibility, single
from release import digest

CINEMA = OUT / "Cinema"
DEST = OUT / "YouTube"
MOVIE = DEST / "Were-Not-Done-YouTube-4K.mp4"
SHORT = DEST / "Stand-As-One-Short.mp4"
LAB = CACHE / "youtube"
TALL = (2160, 3840)
WIDE = (3840, 2160)
PORTRAIT = (1080, 1920)


def encoding(dest, w, h, start, n, rate, draft, track, press):
    """High profile, closed half-second groups and no container edit lists."""
    if draft or not press:
        raise ValueError("The upload encoder expects clean 4:4:4 frames")
    big = max(w, h) == 3840
    return (
        encoder()
        + video_raw(w, h, "yuv444p")
        + [
            "-ss",
            str(start / FPS),
            "-t",
            str(n / FPS),
            "-i",
            str(track),
            "-map",
            "0:v:0",
            "-map",
            "1:a:0",
            "-vf",
            "scale=iw:ih:in_color_matrix=bt709:out_color_matrix=bt709:in_range=tv:out_range=tv:flags=lanczos+accurate_rnd,format=yuv420p",
            "-c:v",
            "libx264",
            "-preset",
            "slow",
            "-tune",
            "film",
            "-threads:v",
            "10",
            "-x264-params",
            "b-pyramid=none:open-gop=0:cabac=1:force-cfr=1:aq-mode=3:aq-strength=0.73",
            "-crf",
            str(rate),
            "-pix_fmt",
            "yuv420p",
            "-bf",
            "2",
            "-g",
            str(FPS // 2),
            "-keyint_min",
            "1",
            "-profile:v",
            "high",
            "-level:v",
            "5.2" if big else "4.2",
            "-refs:v",
            "5" if big else "4",
            "-maxrate",
            "232M" if big else "58M",
            "-bufsize",
            "258M" if big else "65M",
            *cvopts,
            "-video_track_timescale",
            "60000",
            "-c:a",
            "aac",
            "-profile:a",
            "aac_low",
            "-b:a",
            "384k",
            "-ac",
            "2",
            "-ar",
            "48000",
            # Only the negative AAC priming packet precedes the source WAV.
            # Remove it before muxing. Signed composition offsets retain PTS 0
            # through H.264 reordering without an edit list on either track.
            "-bsf:a",
            "noise=drop='lt(pts,0)'",
            "-use_editlist",
            "0",
            "-avoid_negative_ts",
            "disabled",
            "-movflags",
            "+faststart+negative_cts_offsets",
            "-metadata:s:a:0",
            "language=eng",
            "-metadata",
            "title=" + (FILM_TITLE if big else SHORT_TITLE),
            str(dest),
        ]
    )


def validate(file, gate, n):
    spec = info(file)
    v, a = spec["streams"]
    assert [v["codec_name"], a["codec_name"]] == ["h264", "aac"]
    assert (v["width"], v["height"]) == gate and v["pix_fmt"] == "yuv420p"
    assert v["profile"] == "High" and v["level"] == (52 if max(gate) == 3840 else 42)
    assert v["avg_frame_rate"] == "60/1" and int(v["nb_frames"]) == n
    assert (
        v["color_space"] == v["color_primaries"] == v["color_transfer"] == "bt709"
        and v["color_range"] == "tv"
    )
    assert int(a["sample_rate"]) == 48000 and a["channels"] == 2 and a["profile"] == "LC"
    assert int(v["start_pts"]) == int(a["start_pts"]) == 0
    assert (
        abs(float(v["duration"]) * FPS - n) < 0.0001 and abs(float(a["duration"]) * FPS - n) < 0.002
    )
    # Look only at MP4 boxes in the movie header, never random bytes of video.
    with file.open("rb") as f:

        def boxes(end):
            while f.tell() < end:
                pos = f.tell()
                head = f.read(8)
                assert len(head) == 8
                size = int.from_bytes(head[:4], "big")
                if size == 1:
                    size = int.from_bytes(f.read(8), "big")
                assert f.tell() <= pos + size <= end
                yield head[4:], pos + size
                f.seek(pos + size)

        tracks = 0
        for tag, end in boxes(file.stat().st_size):
            if tag == b"mdat":
                break
            if tag == b"moov":
                for child, l in boxes(end):
                    if child == b"trak":
                        tracks += 1
                        assert b"edts" not in dict(boxes(l))
        assert tag == b"mdat" and tracks == 2
    # Signed offsets must resolve to a continuous clock even across the first
    # and final B frames of each group. Count the independently decodable cuts.
    packets = json.loads(
        subprocess.check_output(
            exe(PROBE)
            + [
                "-select_streams",
                "v",
                "-of",
                "json",
                "-show_packets",
                "-show_entries",
                "packet=pts,flags",
                str(file),
            ]
        )
    )["packets"]
    assert v["time_base"] == "1/60000"
    assert sorted(int(p["pts"]) for p in packets) == list(range(0, n * 1000, 1000))
    keys = sorted(int(p["pts"]) // 1000 for p in packets if "K" in p["flags"])
    max_gop = max(np.diff([*keys, n]))
    assert keys[0] == 0 and max_gop <= FPS // 2
    print(
        "MP4 OK",
        file.name,
        "picture",
        n,
        "AAC kb/s",
        int(a["bit_rate"]) // 1000,
        "max GOP",
        max_gop,
        "edit lists",
        0,
        "size MB",
        round(file.stat().st_size / 1e6, 1),
        flush=True,
    )


def build(short=False, proof=False, begin=0, stop=N, rate=13):
    """Print directly from camera negatives. Reuse the master score and EDL."""
    folder = LAB if proof else DEST
    folder.mkdir(exist_ok=True, parents=True)
    file = folder / (SHORT.name if short else MOVIE.name)
    if short:
        gate = PORTRAIT
        source, filt, _ = single.conform_source(file, PORTRAIT if proof else TALL)
        if not proof:
            filt += (
                ",scale=1080:1920:in_color_matrix=bt709:out_color_matrix=bt709:"
                "in_range=tv:out_range=tv:flags=lanczos+accurate_rnd+full_chroma_int"
            )
        track = CINEMA / "Edit/Stand-As-One-30s.wav"
        track.parent.mkdir(parents=True, exist_ok=True)
        single.edit_sound(track)
        audio_start = 0
        begin = single.START
        stop = begin + single.FRAMES
    else:
        gate = WIDE
        if not proof:
            assert begin == 0 and stop == N
        track = AUDIO
        audio_start = begin
        work = CACHE / "cinema" / "3840x2160"
        shots = [(q, l) for q, l in timeline() if q.first >= begin and l <= stop]
        assert shots[0][0].first == begin and shots[-1][1] == stop
        lines = ["ffconcat version 1.0"]
        for q, l in shots:
            path = work / (q.name + ".mp4")
            if not complete(path, l - q.first):
                raise ValueError(q.name)
            lines.append("file '" + path.name + "'")
        source = work / (file.stem + ("-test" if proof else "") + ".ffconcat")
        source.write_text("\n".join(lines) + "\n", encoding="utf8")
        filt = f"trim=start_frame=0:end_frame={stop - begin}"
    w, h = gate
    args = Namespace(
        begin=begin, stop=stop, w=w, h=h, rate=rate, clean=False, draft=False, press=True
    )
    print_film(
        args,
        file,
        source,
        filt,
        track,
        audio_start,
        encoding=encoding,
        lettering=signature.UploadLettering(w, h, shorts=short),
    )
    return check(short, proof, begin, stop)


def check(short=False, proof=False, begin=0, stop=N):
    file = (LAB if proof else DEST) / (SHORT.name if short else MOVIE.name)
    w, h = PORTRAIT if short else WIDE
    if short:
        begin = single.START
        stop = begin + single.FRAMES
    n = stop - begin
    validate(file, (w, h), n)
    if short:
        roll = single.resolve()
        units = [
            (Namespace(first=a["frame"], name=a["shot"]), a["frame"] + a["frames"]) for a in roll
        ]
        track = CINEMA / "Edit/Stand-As-One-30s.wav"
        qa = audit.check(file, 0.0, n / FPS, w, h, reference=track, units=units)
        clean = (
            CINEMA
            / "Edit"
            / ("Were-Not-Done-V2-Vertical" + ("" if proof else "-4K") + "-Clean.mov")
        )
        edl = CACHE / (file.stem + "-edl.json")
        edl.write_text(json.dumps(roll, indent=2), encoding="utf8")
    else:
        qa = audit.check(file, begin / FPS, n / FPS, w, h)
        clean = CINEMA / "Edit/Were-Not-Done-V2-4K-Clean.mov"
        edl = None
    assert not qa["frozen"] and not qa["black_frames"]
    assert qa["min_lag"] == qa["max_lag"] == 0 and qa["min_correlation"] > 0.995
    ink = legibility.verify(file, begin / FPS, shorts=short)
    if short or not proof:
        assert ink["words"] == (35 if short else 258) and ink["phrases"] == (9 if short else 53)
        assert qa["shots"] == (35 if short else 155)
        report = continuity.check(file, clean, edl, shorts=short)
        assert report["neighbour_count"] == 0, report
        assert report["mean_luma_error"] < 0.85 and report["peak_luma_error"] < 3.0
    author = signature.verify(file, (w, h), FPS) if short or (stop == N and n >= FPS * 2) else None
    result = dict(
        file=file.name,
        sha256=digest(file),
        duration=n / FPS,
        fps=FPS,
        gate=[w, h],
        frames=n,
        signature=author,
        audio_lag=qa["max_lag"],
        ink_match=ink["match"],
        words=ink["words"],
        shots=qa["shots"],
        proof=proof,
        bytes=file.stat().st_size,
    )
    (CACHE / (file.stem + "-studio.json")).write_text(json.dumps(result, indent=2), encoding="utf8")
    print("Validated", file.name, json.dumps(result), flush=True)
    return result


FILM_TITLE = "We’re Not Done (An Anthem for Europe) 🇪🇺"
SHORT_TITLE = "Europe, Stand as One 🇪🇺 #Shorts"

if __name__ == "__main__":
    cli = ArgumentParser()
    cli.add_argument("action", choices=["film", "short", "check-film", "check-short"])
    cli.add_argument("--proof", action="store_true")
    cli.add_argument("--begin", type=int, default=0)
    cli.add_argument("--stop", type=int, default=N)
    cli.add_argument("--rate", type=int, default=13)
    args = cli.parse_args()
    from render import validate_media

    validate_media(clean=False)
    with awaken():
        if args.action.startswith("check-"):
            check(args.action.endswith("short"), args.proof, args.begin, args.stop)
        else:
            build(args.action == "short", args.proof, args.begin, args.stop, args.rate)

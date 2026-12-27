"""X full song. Same cut, speed and studio track, with an independent 30 Hz shutter."""

import argparse, json, os, subprocess, time
import numpy as np
from render import (
    N,
    FPS,
    FF,
    PROBE,
    OUT,
    AUDIO,
    CACHE,
    Projector,
    timeline,
    production_rates,
    exe,
    encoder,
    cvopts,
    info,
    conversion,
    awaken,
    extended_iris,
)
from words import Lettering
import audit, legibility, endnote, signature

RATE = 30
LENGTH = N // FPS
COUNT = RATE * LENGTH
W, H = 1920, 1080
DW, DH = 2560, 1440
DEST = OUT / "X"
MOVIE = DEST / "Were-Not-Done-X.mp4"
LAB = CACHE / "xweb"
RAW = LAB / "30hz"
PROOF = OUT / "Proofs" / "X-First-Pass.mp4"
assert FPS == 2 * RATE and N == COUNT * 2

# At the stadium pullback the handset lights cross the sampling limit.
# Integrate the four paths of a weak optical low-pass filter in scene
# space. No operation on finished pixels or the later typography.
STADIUM_GATES = {"ascend": (0.34, 48), "unison": (0.34, 48)}


def ray_offset(sample, count):
    # Every consecutive quartet covers all four lobes. Mirrored quartets
    # cancel first-order correlation between ray position and shutter time.
    phase = min(count - 1, max(0, int((sample + 0.5) * count)))
    group, k = divmod(phase, 4)
    if group % 2:
        k = 3 - k
    k ^= (group // 2) % 4
    return (1.0 if k in (0, 3) else -1.0), (1.0 if k < 2 else -1.0)


def exposed_frame(shot, last, i, aspect, sample, count):
    state = scene_frame(shot, last, i, aspect, sample)
    if shot.name in STADIUM_GATES:
        separation = STADIUM_GATES[shot.name][0]
        dx, dy = ray_offset(sample, count)
        sx, sy = state.shift
        state.shift = (sx + 2.0 * dx * separation / W, sy + 2.0 * dy * separation / H)
    return state


def frame(k):
    return (k + 1) // 2


def takes():
    rates = production_rates(W, H)
    large = production_rates(3840, 2160)
    # Keep the more demanding of the two wide exposures. The shutter
    # spans two studio ticks, each sampled continuously, without blending frames.
    return [
        (
            shot,
            last,
            frame(shot.first),
            frame(last),
            max(rates[shot.name], large[shot.name], STADIUM_GATES.get(shot.name, (0.0, 0))[1]),
        )
        for shot, last in timeline()
    ]


def scene_frame(shot, last, i, aspect, sample):
    # Quantize the cut once, never a camera or a physical animation. At
    # an odd boundary centre the exposure in the remaining half-frame.
    lo = max(2 * i, shot.first)
    hi = min(2 * i + 2, last)
    assert lo < hi
    centre = (lo + hi) * 0.5
    width = min(hi - lo, 2.0 * min(0.651, shot.shutter * 1.065))
    return shot.frame(centre - 0.5, last, aspect, sample * width / shot.shutter)


def pixels(w, h, pix):
    return [
        "-f",
        "rawvideo",
        "-s",
        f"{w}x{h}",
        "-pix_fmt",
        pix,
        "-framerate",
        str(RATE),
        "-i",
        "pipe:0",
    ]


def check_raw(path, n):
    if not path.is_file():
        return False
    try:
        vs = info(path)["streams"][0]
        return (
            int(vs["nb_frames"]) == n
            and vs["avg_frame_rate"] == "30/1"
            and (vs["width"], vs["height"], vs["pix_fmt"]) == (DW, DH, "yuv444p")
        )
    except (ValueError, KeyError, subprocess.CalledProcessError):
        return False


def expose(selected=(), force=False):
    RAW.mkdir(exist_ok=True, parents=True)
    view = None
    key = None
    data = takes()
    unknown = set(selected) - {q.name for q, *_ in data}
    if unknown:
        raise ValueError(unknown)
    started = time.perf_counter()
    for shot, last, a, b, spp in data:
        if selected and shot.name not in selected:
            continue
        output = RAW / (shot.name + ".mp4")
        if not force and check_raw(output, b - a):
            continue
        if not view:
            view = Projector(DW, DH, 3584)
        if key != (shot.key or shot.builder):
            key = shot.key or shot.builder
            view.use(shot.builder())
        fmt = view.set_iris(extended_iris(shot, last, DW, DH))
        temp = output.with_suffix(".part.mp4")
        cmd = (
            encoder()
            + pixels(DW, DH, "rgba")
            + conversion("yuv444p")
            + [
                "-an",
                "-c:v",
                "libx264",
                "-preset",
                "veryfast",
                "-threads:v",
                "6",
                "-crf",
                "10",
                "-g",
                "60",
                "-bf",
                "0",
            ]
            + cvopts
            + ["-video_track_timescale", "60000", str(temp)]
        )
        print(shot.name, "|", a, b, spp, "spp | camera", DW, DH, "iris", fmt, flush=True)
        ts = time.perf_counter()
        with subprocess.Popen(cmd, stdin=subprocess.PIPE) as writer:
            for i in range(a, b):
                picture = view.expose(
                    lambda tau: exposed_frame(shot, last, i, view.aspect, tau, spp), spp
                )
                writer.stdin.write(memoryview(picture))
            writer.stdin.close()
        if writer.returncode or not check_raw(temp, b - a):
            raise RuntimeError(f"Check {temp.name}")
        os.replace(temp, output)
        print(
            "  done",
            b - a,
            "frames",
            round(time.perf_counter() - ts, 1),
            "s |",
            round(time.perf_counter() - started, 1),
            "elapsed",
            flush=True,
        )


def reader(proof):
    if proof:
        # Temporary optical comparison against the delivered 60 Hz clean print.
        master = OUT / "Cinema/Edit/Were-Not-Done-V2-HD-Clean.mov"
        source = ["-i", str(master)]
        vf = r"select=not(mod(n\,2)),setpts=N/(30*TB)"
    else:
        playlist = RAW / "cuts.ffconcat"
        lines = ["ffconcat version 1.0"]
        for q, _, a, b, _ in takes():
            file = RAW / (q.name + ".mp4")
            if not check_raw(file, b - a):
                raise ValueError(f"Check {q.name}")
            lines.append(f"file '{file.name}'")
        playlist.write_text("\n".join(lines) + "\n", encoding="utf8")
        source = ["-f", "concat", "-safe", "1", "-i", str(playlist)]
        vf = (
            "setpts=N/(30*TB),scale=1920:1080:in_color_matrix=bt709:out_color_matrix=bt709:"
            "in_range=tv:out_range=tv:flags=lanczos+accurate_rnd+full_chroma_int"
        )
    return (
        exe(FF)
        + ["-nostdin", "-xerror", "-threads", "4", "-filter_threads", "3"]
        + source
        + [
            "-an",
            "-vf",
            vf,
            "-fps_mode",
            "passthrough",
            "-pix_fmt",
            "yuv444p",
            "-f",
            "rawvideo",
            "-",
        ]
    )


def web_encoding(temp, proof):
    # A thin, fast VBV maintains room for the audio and mux overhead.
    quality, peak, buffer, aq = (
        ("12", "19500k", "3600k", "0.85") if proof else ("11", "21800k", "3300k", "0.45")
    )
    return (
        encoder()
        + pixels(W, H, "yuv444p")
        + [
            "-i",
            str(AUDIO),
            "-map",
            "0:v:0",
            "-map",
            "1:a:0",
            "-vf",
            "scale=iw:ih:in_color_matrix=bt709:out_color_matrix=bt709:in_range=tv:out_range=tv:flags=lanczos+accurate_rnd,format=yuv420p",
            "-pix_fmt",
            "yuv420p",
            "-c:v",
            "libx264",
            "-preset",
            "slow" if proof else "veryslow",
            "-threads:v",
            "10",
            "-tune",
            "film",
            "-crf",
            quality,
            "-refs:v",
            "4",
            "-profile:v",
            "high",
            "-level:v",
            "4.1",
            "-x264-params",
            f"aq-mode=3:aq-strength={aq}:b-pyramid=none:nal-hrd=vbr:force-cfr=1",
            "-maxrate",
            peak,
            "-bufsize",
            buffer,
            "-bf",
            "2",
            "-g",
            "60",
            "-keyint_min",
            "3",
            *cvopts,
            "-c:a",
            "aac",
            "-profile:a",
            "aac_low",
            "-b:a",
            "320k",
            "-ar",
            "48000",
            "-ac",
            "2",
            "-movflags",
            "+faststart",
            "-metadata",
            "title=We’re Not Done • Europe",
            "-metadata:s:a:0",
            "language=eng",
            "-video_track_timescale",
            "60000",
            str(temp),
        ]
    )


def rates(path):
    # Bound one-second intervals in decoding and presentation order, including audio.
    packets = json.loads(
        subprocess.check_output(
            exe(PROBE)
            + [
                "-show_packets",
                "-show_entries",
                "packet=dts_time,pts_time,size",
                "-of",
                "json",
                str(path),
            ]
        )
    )["packets"]

    def highest(key):
        tx = sorted((int(round(float(p[key]) * 1e6)), int(p["size"])) for p in packets)
        total = peak = lo = 0
        for t, size in tx:
            total += size
            while tx[lo][0] <= t - 1_000_000:
                total -= tx[lo][1]
                lo += 1
            peak = max(total, peak)
        return peak * 8

    return {"dts": highest("dts_time"), "pts": highest("pts_time")}


def conform(path):
    """Compare every printed picture with its correct clean 30 Hz source."""
    from continuity import compare, scan

    proof = path == PROOF
    w, h = 240, 135
    clean = OUT / "Cinema/Edit/Were-Not-Done-V2-HD-Clean.mov" if proof else RAW / "cuts.ffconcat"
    cuts = [dict(shot=q.name, frame=a, source=a, frames=b - a) for q, _, a, b, _ in takes()]
    x = np.empty((COUNT, h, w), "u1")
    cmd = reader(proof)
    index = cmd.index("-vf") + 1
    cmd[index] += f",scale={w}:{h}:flags=area,format=gray"
    cmd[cmd.index("-pix_fmt") + 1] = "gray"
    with subprocess.Popen(cmd, stdout=subprocess.PIPE) as dec:
        size = dec.stdout.readinto(memoryview(x))
        assert not dec.stdout.read(1)
    if dec.returncode or size != x.nbytes:
        raise RuntimeError("Incomplete 30 Hz reference")
    y = scan(path, (w, h), COUNT)
    report = compare(path, clean, cuts, x, y)
    assert report["neighbour_count"] == 0, report["neighbours"]
    assert report["mean_luma_error"] < 0.85 and report["peak_luma_error"] < 3.0
    (CACHE / "X-post-edl.json").write_text(json.dumps(cuts, indent=2), encoding="utf8")
    return report


def check(path):
    from release import digest

    vs, a = info(path)["streams"]
    assert vs["profile"] == "High" and vs["level"] == 41 and vs["avg_frame_rate"] == "30/1"
    assert (
        vs["color_primaries"] == vs["color_transfer"] == vs["color_space"] == "bt709"
        and vs["color_range"] == "tv"
    )
    assert a["codec_name"] == "aac" and a["profile"] == "LC"
    assert (
        int(vs["start_pts"]) == int(a["start_pts"]) == 0
        and float(vs["duration"]) == float(a["duration"]) == LENGTH
    )
    # Some bundled probes omit field_order on the stream. Decode every
    # picture and directly check its repeat and interlace flags.
    flags = subprocess.check_output(
        exe(PROBE)
        + [
            "-threads",
            "4",
            "-select_streams",
            "v",
            "-show_entries",
            "frame=interlaced_frame,repeat_pict",
            "-of",
            "csv=p=0",
            str(path),
        ]
    ).splitlines()
    assert len(flags) == COUNT and set(flags) == {b"0,0"}, (len(flags), list(set(flags))[:3])
    assert path.stat().st_size < 512_000_000
    with path.open("rb") as mov:
        header = mov.read(1024)
        assert b"moov" in header and b"mdat" not in header
    peak = rates(path)
    assert max(peak.values()) < 25_000_000, peak
    print("Peak over 1 s with audio", peak, flush=True)
    qa = audit.check(path, rate=RATE)
    assert [(item["shot"], item["frame"]) for item in qa["edit"]] == [
        (s.name, a) for s, _, a, b, k in takes()
    ]
    assert not qa["black_frames"] and not qa["frozen"] and qa["min_lag"] == qa["max_lag"] == 0
    assert qa["min_correlation"] > 0.995 and qa["frames"] == COUNT
    ink = legibility.verify(path, rate=RATE)
    assert ink["phrases"] == 53 and ink["words"] == 258
    frames = conform(path)
    credits = endnote.verify(path) if path != PROOF else []
    author = signature.verify(path, (W, H), RATE) if path != PROOF else None
    result = dict(
        gate=[W, H],
        fps=RATE,
        peak=peak,
        credit_contrast=credits,
        signature=author,
        file=path.name,
        bytes=path.stat().st_size,
        sha256=digest(path),
        duration=LENGTH,
        frames=COUNT,
        shots=qa["shots"],
        lag_samples=qa["max_lag"],
        min_correlation=qa["min_correlation"],
        mean_luma_error=frames["mean_luma_error"],
        peak_luma_error=frames["peak_luma_error"],
        neighbours=frames["neighbour_count"],
        ink_match=ink["match"],
        words=ink["words"],
        phrases=ink["phrases"],
    )
    (CACHE / (path.stem + "-web.json")).write_text(json.dumps(result, indent=2), encoding="utf8")
    print("Checked", json.dumps(result), flush=True)
    return result


def make(proof=False):
    target = PROOF if proof else MOVIE
    target.parent.mkdir(exist_ok=True, parents=True)
    temp = target.with_suffix(".part.mp4")
    size = W * H * 3
    lettering = Lettering(W, H)
    begin = time.perf_counter()
    LAB.mkdir(exist_ok=True, parents=True)
    with (
        subprocess.Popen(reader(proof), stdout=subprocess.PIPE) as dec,
        subprocess.Popen(web_encoding(temp, proof), stdin=subprocess.PIPE) as enc,
    ):
        try:
            raw = bytearray(size)
            img = np.frombuffer(raw, "u1").reshape(3, H, W).transpose(1, 2, 0)
            for i in range(COUNT):
                if dec.stdout.readinto(raw) != size:
                    raise EOFError(f"Input ends on X frame {i}")
                lettering.add(img, (i + 0.5) / RATE, yuv=True)
                if not proof:
                    endnote.add(img, (i + 0.5) / RATE)
                    signature.add(img, (i + 0.5) / RATE)
                enc.stdin.write(raw)
                if (i + 1) % 350 == 0:
                    print(
                        i + 1,
                        "/",
                        COUNT,
                        round(time.perf_counter() - begin, 1),
                        "s elapsed",
                        flush=True,
                    )
            assert not dec.stdout.read(1)
        finally:
            enc.stdin.close()
            dec.stdout.close()
    if enc.returncode or dec.returncode:
        raise RuntimeError("Check X render")
    assert int(info(temp)["streams"][0]["nb_frames"]) == COUNT
    os.replace(temp, target)
    check(target)


if __name__ == "__main__":
    cli = argparse.ArgumentParser()
    cli.add_argument("action", choices=["expose", "proof", "print", "check", "check-proof"])
    cli.add_argument("--shots", nargs="*")
    cli.add_argument("--force", action="store_true")
    args = cli.parse_args()
    from render import validate_media

    if args.action != "expose":
        validate_media()
    with awaken():
        if args.action == "expose":
            expose(args.shots, args.force)
        elif args.action == "check":
            check(MOVIE)
        elif args.action == "check-proof":
            check(PROOF)
        else:
            make(args.action == "proof")

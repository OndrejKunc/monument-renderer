"""Frame-accurate, resumable negative. No variable time step or cross-shot shutter samples."""

import argparse, subprocess, sys, ctypes, os, time, contextlib, json, math
from edit import *
from engine import Projector
from words import Lettering, publish

cvopts = [
    "-color_range",
    "tv",
    "-colorspace",
    "bt709",
    "-color_primaries",
    "bt709",
    "-color_trc",
    "bt709",
]


def exe(prog):
    return [str(prog), "-hide_banner", "-v", "error"]


def encoder():
    return exe(FF) + ["-y", "-nostdin"]


def video_raw(w, h, pix="rgba"):
    return [
        "-f",
        "rawvideo",
        "-s",
        f"{w}x{h}",
        "-pix_fmt",
        pix,
        "-framerate",
        str(FPS),
        "-i",
        "pipe:0",
    ]


def conversion(outpix):
    return [
        "-vf",
        "scale=iw:ih:in_range=pc:out_range=tv:out_color_matrix=bt709:flags=bicubic+accurate_rnd+full_chroma_int,format="
        + outpix,
    ]


def intermediate(name, w, h):
    return (
        encoder()
        + video_raw(w, h)
        + conversion("yuv444p")
        + ["-an", "-c:v", "libx264", "-preset", "veryfast", "-crf", "11", "-g", "120", "-bf", "0"]
        + cvopts
        + ["-video_track_timescale", "60000", str(name)]
    )


def deliver(name, w, h, start, n, rate=16, draft=False, audio=AUDIO, press=False):
    hd = max(w, h) <= 1920
    if press:
        # Keep the 4:4:4 luma and range until the final AVC encode. Chroma
        # is subsampled once, after compositing the gold and ivory lettering.
        inputs = video_raw(w, h, "yuv444p")
        convert = [
            "-vf",
            "scale=iw:ih:in_color_matrix=bt709:out_color_matrix=bt709:in_range=tv:out_range=tv:flags=lanczos+accurate_rnd,format=yuv420p",
        ]
        settings = [
            "-preset",
            "slow",
            "-tune",
            "film",
            "-threads:v",
            "11",
            "-x264-params",
            "aq-mode=3:aq-strength=0.85",
            "-refs:v",
            "4" if hd else "5",
            "-level:v",
            "4.2" if hd else "5.2",
            "-maxrate",
            "56M" if hd else "158M",
            "-bufsize",
            "62M" if hd else "220M",
        ]
    else:
        inputs = video_raw(w, h)
        convert = conversion("yuv420p")
        settings = [
            "-preset",
            "veryfast" if draft else "fast",
            "-maxrate",
            "48M" if hd else "115M",
            "-bufsize",
            "90M" if hd else "180M",
        ]
    return (
        encoder()
        + inputs
        + [
            "-ss",
            str(start / FPS),
            "-t",
            str(n / FPS),
            "-i",
            str(audio),
            "-map",
            "0:v:0",
            "-map",
            "1:a:0",
        ]
        + convert
        + [
            "-c:v",
            "libx264",
            "-pix_fmt",
            "yuv420p",
            *settings,
            "-crf",
            str(rate),
            "-profile:v",
            "high",
            "-bf",
            "3",
            "-g",
            "120",
            *cvopts,
            "-c:a",
            "aac",
            "-b:a",
            "320k",
            "-ar",
            "48000",
            "-movflags",
            "+faststart",
            "-metadata",
            "title=We’re Not Done   /   Europe   /   II",
            "-metadata:s:a:0",
            "language=eng",
            "-video_track_timescale",
            "60000",
            str(name),
        ]
    )


def info(file):
    return json.loads(
        subprocess.check_output(
            [
                str(PROBE),
                "-loglevel",
                "error",
                "-show_format",
                "-show_streams",
                "-of",
                "json",
                str(file),
            ]
        )
    )


@contextlib.contextmanager
def awaken():
    if os.name == "nt":
        power = ctypes.windll.kernel32.SetThreadExecutionState
        power.argtypes = [ctypes.c_uint32]
        power.restype = ctypes.c_uint32
        previous = power(0x80000001)
    try:
        yield
    finally:
        if os.name == "nt" and previous:
            power(previous | 0x80000000)


def complete(path, n):
    if not path.exists():
        return False
    try:
        vs = next(s for s in info(path)["streams"] if s["codec_type"] == "video")
        return int(vs["nb_frames"]) == n and vs["r_frame_rate"] == "60/1"
    except Exception:
        return False


def production_rates(w, h):
    """Keep the per-shot supersampling decisions tied to the exact edit."""
    import csv

    gate = f"{w}x{h}"
    if gate not in ("1920x1080", "1080x1920", "3840x2160", "2160x3840"):
        raise ValueError(f"No cinema exposure sheet for {gate}")
    with (SCORE / "negative.tsv").open(encoding="utf-8-sig", newline="") as source:
        rows = list(csv.DictReader(source, delimiter="\t"))
    order = [(r["shot"], int(r["first"]), int(r["end"])) for r in rows]
    if order != [(shot.name, shot.first, last) for shot, last in timeline()]:
        raise ValueError("Resync score/negative.tsv to this edit before exposing")
    rates = {r["shot"]: int(r[gate]) for r in rows}
    if len(rates) != len(rows) or min(rates.values()) < 1:
        raise ValueError("Invalid exposure sheet")
    return rates


def extended_iris(shot, last, w, h):
    """Estimate foreground and background disc sizes for an entire take.

    At radius 35 a two-pixel grid already has about 960 samples per disc.
    Half-float accumulation starts losing low-level colour separation on
    larger discs. Keep one format across focus pulls to avoid switching.
    """
    if max(w, h) < 1920:
        return False
    from foreground import near_radius

    if near_radius(shot, last, w, h) > 35:
        return True
    for i in np.linspace(shot.first, last - 1, 15):
        c = shot.frame(i, last, w / h)
        f = c.aperture * h * 0.5 / math.tan(math.radians(c.fov * 0.5))
        if f * (1 / c.focus - 1 / c.far) > 35:
            return True
    return False


def recipe_sources():
    """Fingerprint the authored inputs once. No user paths go into a receipt."""
    import monument
    from monument.cache import fingerprint

    files = {}
    for label, base in [
        ("film", ROOT / "src"),
        ("engine", Path(monument.__file__).parent),
        ("model", ASSETS),
        ("edit", SCORE),
    ]:
        for path in base.rglob("*"):
            if path.suffix in {".wgsl", ".py", ".npz", ".tsv", ".ttf", ".json"} and path.is_file():
                files[label + "/" + path.relative_to(base).as_posix()] = path
    return fingerprint(files)


def plan(args, units):
    """Check all matching takes before allocating a device or replacing a negative."""
    from monument.cache import matches

    sheet = production_rates(args.w, args.h) if args.edition else {}
    selected = set(args.shots or ())
    missing = selected - {q.name for q, last in units if last > args.begin and q.first < args.stop}
    if missing:
        raise ValueError("Shots absent from this range: " + ", ".join(sorted(missing)))
    sources = recipe_sources()
    jobs = []
    for shot, last in units:
        a = shot.first
        if last <= args.begin or a >= args.stop or (selected and shot.name not in selected):
            continue
        rate = sheet[shot.name] if sheet else round(args.spp or shot.samples * args.quality)
        if rate < 1:
            raise ValueError(f"Increase --quality for {shot.name} or supply --spp")
        dest = args.work / (shot.name + ".mp4")
        settings = dict(
            shot=shot.name,
            first=a,
            end=last,
            fps=FPS,
            gate=[args.w, args.h],
            samples=rate,
            shutter=shot.shutter,
            shadow=args.shadow,
            edition=args.edition,
            source=sources,
            materials=os.getenv("PBR_SIZE"),
            modules=os.getenv("MONUMENT_LABS"),
        )
        if not args.force and dest.exists():
            if matches(dest, settings) and complete(dest, last - a):
                continue
            raise ValueError(
                f"{dest.name} has different settings, no receipt or damaged content. "
                "Choose a new --cache name or explicitly use --force to replace it."
            )
        jobs.append((shot, last, rate, dest, settings))
    return jobs


def run_neg(args):
    from monument.cache import record

    units = args.units if hasattr(args, "units") else timeline()
    jobs = plan(args, units)
    if not jobs:
        print("All selected exposures verified.")
        return
    args.work.mkdir(parents=True, exist_ok=True)
    key = None
    before = time.monotonic()
    total = 0
    with Projector(args.w, args.h, args.shadow) as view:
        print("Monument /", args.w, args.h, "adapter", view.adapter.info["device"], flush=True)
        for shot, last, rate, dest, settings in jobs:
            a = shot.first
            n = last - a
            if key != (shot.key or shot.builder):
                key = shot.key or shot.builder
                view.use(shot.builder())
            fmt = view.set_iris(extended_iris(shot, last, args.w, args.h))
            print(
                shot.name,
                "|",
                a,
                last,
                rate,
                "spp, geometry",
                view.batch.cost,
                "iris",
                fmt,
                flush=True,
            )
            temp = dest.with_suffix(f".{os.getpid()}.part.mp4")
            start = time.monotonic()
            try:
                with subprocess.Popen(
                    intermediate(temp, args.w, args.h), stdin=subprocess.PIPE
                ) as process:
                    with process.stdin as stream:
                        for i in range(a, last):
                            frame = view.expose(
                                lambda tau: shot.frame(i, last, view.aspect, tau), rate
                            )
                            stream.write(memoryview(frame))
                            if (i - a) % 120 == 119:
                                print(
                                    "  ",
                                    i + 1 - a,
                                    "/",
                                    n,
                                    "|",
                                    round(time.monotonic() - start, 1),
                                    "sec",
                                    flush=True,
                                )
                if process.returncode or not complete(temp, n):
                    raise RuntimeError("frame count or encoder failure, " + shot.name)
                os.replace(temp, dest)
            finally:
                temp.unlink(missing_ok=True)
            record(dest, settings)
            total += n
            t = time.monotonic() - start
            print(
                "  done",
                round(n / t, 2),
                "fps |",
                round(t, 1),
                "s |",
                total,
                "frames |",
                round(time.monotonic() - before, 1),
                "seconds elapsed",
                flush=True,
            )


def validate_media(clean=False):
    """Reject incomplete final-print inputs before the first exposure."""
    import wave

    if not AUDIO.is_file():
        raise ValueError(f"Missing PCM master {AUDIO}. Use expose for silent shots.")
    try:
        with wave.open(str(AUDIO), "rb") as wav:
            header = (wav.getnchannels(), wav.getsampwidth(), wav.getframerate(), wav.getnframes())
    except (wave.Error, EOFError) as error:
        raise ValueError("Invalid PCM master") from error
    if header != (2, 2, 48000, N * 48000 // FPS):
        raise ValueError(f"Expected {N / FPS:g} seconds of 48 kHz, stereo, 16-bit PCM")
    if not clean and not LYRICS.is_file():
        raise ValueError(f"Missing lyric sheet {LYRICS}. Use --clean to omit titles.")


def compose(args):
    units = args.units if hasattr(args, "units") else timeline()
    name = OUT / args.output
    name.parent.mkdir(exist_ok=True, parents=True)
    playlist = []
    for shot, last in units:
        if last <= args.begin or shot.first >= args.stop:
            continue
        dest = args.work / (shot.name + ".mp4")
        if not complete(dest, last - shot.first):
            raise ValueError(f"No finished print {shot.name}")
        if not playlist:
            anchor = shot.first
        playlist += ["file '" + dest.name + "'"]
    assert playlist and units[-1][1] >= args.stop
    source = args.work / (name.stem + ".ffconcat")
    source.write_text("ffconcat version 1.0\n" + "\n".join(playlist) + "\n", encoding="utf8")
    take = f"trim=start_frame={args.begin - anchor}:end_frame={args.stop - anchor}"
    print_film(args, name, source, take)


def print_film(
    args,
    name,
    source,
    take,
    soundtrack=AUDIO,
    audio_start=None,
    *,
    encoding=deliver,
    lettering=None,
):
    """Conform full plates or a frame selection with one uninterrupted subtitle clock."""
    frames = args.stop - args.begin
    temp = name.with_suffix(".part.mp4")
    if audio_start is None:
        audio_start = args.begin
    # Number each decoded image consecutively. No variable frame-rate rounding at shot boundaries.
    press = getattr(args, "press", False)
    viz = (
        take
        if press
        else take + ",scale=iw:ih:in_color_matrix=bt709:in_range=tv:out_range=pc,format=rgba"
    )
    read = exe(FF) + [
        "-nostdin",
        "-threads",
        "5",
        "-f",
        "concat",
        "-safe",
        "1",
        "-i",
        str(source),
        "-an",
        "-fps_mode",
        "passthrough",
        "-vf",
        viz,
        "-pix_fmt",
        "yuv444p" if press else "rgba",
        "-f",
        "rawvideo",
        "pipe:1",
    ]
    dec = subprocess.Popen(read, stdout=subprocess.PIPE)
    enc = subprocess.Popen(
        encoding(
            temp, args.w, args.h, audio_start, frames, args.rate, args.draft, soundtrack, press
        ),
        stdin=subprocess.PIPE,
    )
    if lettering is None:
        lettering = Lettering(args.w, args.h)
    start = time.monotonic()
    size = args.w * args.h * (3 if press else 4)
    try:
        for i in range(args.begin, args.stop):
            raw = bytearray(size)
            if dec.stdout.readinto(raw) != size:
                raise EOFError(f"Premature end of film at {i}")
            if not args.clean:
                values = np.frombuffer(raw, "u1")
                img = (
                    values.reshape(3, args.h, args.w).transpose(1, 2, 0)
                    if press
                    else values.reshape(args.h, args.w, 4)
                )
                lettering.add(img, (i + 0.5) / FPS, yuv=press)
            enc.stdin.write(raw)
            if (i - args.begin) % 600 == 599:
                print(
                    i + 1 - args.begin,
                    "/",
                    frames,
                    round(time.monotonic() - start, 1),
                    "s",
                    flush=True,
                )
    finally:
        enc.stdin.close()
        dec.stdout.close()
        rc = enc.wait()
        rd = dec.wait()
    assert rd == rc == 0 and complete(temp, frames), (rd, rc)
    inf = info(temp)
    assert abs(float(inf["streams"][1]["duration"]) - frames / FPS) < 0.026
    os.replace(temp, name)
    print(
        name,
        frames,
        "frames",
        round(name.stat().st_size / 1e6, 1),
        "MB",
        round(time.monotonic() - start, 1),
        "seconds to conform",
    )


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("action", choices=["expose", "compose", "build"])
    parser.add_argument("-s", "--size", type=int, default=1920, help="long edge")
    parser.add_argument("--vertical", action="store_true")
    parser.add_argument("--cache", default="master")
    parser.add_argument("--spp", type=int, default=0)
    parser.add_argument("--quality", type=float, default=1.0)
    parser.add_argument("--shadow", type=int, default=2816)
    parser.add_argument(
        "--edition",
        action="store_true",
        help="Use the released exposure sheet and shadow resolution.",
    )
    parser.add_argument("--force", action="store_true")
    parser.add_argument(
        "--shots", nargs="+", help="Only with expose. Restrict rendering to named shots."
    )
    parser.add_argument(
        "--reel",
        metavar="module.cut_a",
        help="Print adjacent episodes on the song clock. Separate names with commas.",
    )
    parser.add_argument("--start", type=float, default=0.0)
    parser.add_argument("--end", type=float)
    parser.add_argument("--output", default="Were-Not-Done-V2-HD.mp4")
    parser.add_argument("--rate", default=16, type=int)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--draft", action="store_true")
    mode.add_argument(
        "--press",
        action="store_true",
        help="Composite in native 4:4:4 and use a slow final encode.",
    )
    parser.add_argument("--clean", action="store_true")
    a = parser.parse_args()
    import re, shutil

    if not re.fullmatch(r"[A-Za-z0-9_-]+", a.cache):
        parser.error("--cache must be a name, not a path")
    if a.shots and a.action != "expose":
        parser.error(
            "--shots selects silent takes for expose. Use --start and --end to print a range."
        )
    if a.force and a.action == "compose":
        parser.error("--force is only for new exposures")
    if (
        a.size < 128
        or a.size % 32
        or a.shadow < 1
        or a.spp < 0
        or a.quality <= 0
        or not all(map(math.isfinite, (a.quality, a.start, a.end or 0)))
    ):
        parser.error("Use a long edge divisible by 32, at least 128, and positive render settings")
    if a.action != "expose":
        try:
            validate_media(a.clean)
        except ValueError as exc:
            parser.error(str(exc))
    for tool in (FF, PROBE):
        if not shutil.which(str(tool)):
            parser.error(f"Missing encoder tool {tool}")
    a.w, a.h = (a.size * 9 // 16, a.size) if a.vertical else (a.size, a.size * 9 // 16)
    if a.edition:
        if a.spp or a.quality != 1.0:
            parser.error("Use either --edition or manual sample counts")
        a.shadow = 5632 if a.size == 3840 else 4096
    a.work = CACHE / a.cache / (str(a.w) + "x" + str(a.h))
    a.units = reels(a.reel) if a.reel else timeline()
    a.begin = max(a.units[0][0].first, round(a.start * FPS))
    a.stop = min(a.units[-1][1], round(a.end * FPS)) if a.end is not None else a.units[-1][1]
    if not 0 <= a.begin < a.stop <= N:
        parser.error("Empty or invalid frame range")
    with awaken():
        if a.action in ["expose", "build"]:
            try:
                run_neg(a)
            except ValueError as exc:
                parser.error(str(exc))
        if a.action in ["compose", "build"]:
            compose(a)


if __name__ == "__main__":
    main()

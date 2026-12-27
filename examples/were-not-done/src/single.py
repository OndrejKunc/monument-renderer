"""The last refrain as a 30-second single with its own picture edit.

Both shots and cuts are integer frame intervals. Keep the 60 Hz camera speed,
the performed lyric, and the actual final strike from the studio recording.
"""

from argparse import ArgumentParser, Namespace
import wave
import audit, legibility
from render import print_film, complete, awaken
from edit import timeline
from words import CUES, timestamp
from space import *
import json

FRAMES = 30 * FPS
START = 7758  # 2:09.300 as recorded
SR = 48000
assert SR % FPS == 0
SPF = SR // FPS
# (first frame of shot in this edit, shot, location within unused handles)
CUTS = [
    (0, "supporters", 0.0),  # We are
    (70, "wisdom", 0.62),  # the Old World
    (114, "via", 0.5),
    (166, "fleet", 0.39),
    (219, "iron", 0.81),  # and we stand
    (254, "voices", 0.67),
    (290, "pride", 0.66),  # as one
    (338, "spark", 0.48),  # We sparked
    (379, "steel", 0.17),
    (430, "driver", 0.57),
    (466, "pacific", 0.16),
    (500, "plasma", 0.0),  # lead another one
    (535, "presshead", 1.0),
    (563, "alive", 0.25),
    (639, "helmet", 1.0),  # robot visor to driver visor
    (674, "dash", 0.0),
    (709, "pass", 0.52),
    (742, "hub", 0.0),
    (777, "fan", 0.0),  # tyre to compressor
    (814, "summit", 0.4),
    (871, "flight", 0.36),
    (907, "chorus", 0.61),  # Europe, stand as one
    (953, "circle", 1.0),
    (990, "salute", 1.0),
    (1023, "pilotlight", 0.0),  # keep actual ignition in sync
    (1107, "deflect", 0.0),
    (1196, "clear", 1.0),
    (1267, "ascentcam", 0.85),
    (1302, "castoff", 0.75),
    (1338, "relay", 0.28),
    (1372, "nightflight", 1.0),
    (1406, "goldglass", 0.0),  # keep the optically matched last four cuts intact
    (1476, "outpost", 0.0),
    (1546, "insignia", 0.0),
    (1616, "coda", 0.0),
]


def resolve():
    src = {q.name: (q.first, end - q.first) for q, end in timeline()}
    units = []
    for i, (frame, name, phase) in enumerate(CUTS):
        anchor, available = src[name]
        count = (CUTS[i + 1][0] if i + 1 < len(CUTS) else FRAMES) - frame
        assert 0 < count <= available and 0 <= phase <= 1, (frame, name, count, available)
        head = round((available - count) * phase)
        units.append(
            dict(
                shot=name,
                frame=frame,
                frames=count,
                source=anchor + head,
                head=head,
                source_length=available,
            )
        )
    assert sum(u["frames"] for u in units) == FRAMES
    return units


def edit_sound(dest):
    # The instrumental pickup and the ending are separated by exactly
    # 753600 samples here. Their bass transients line up very closely.
    with wave.open(str(AUDIO), "rb") as src:
        assert (src.getnchannels(), src.getsampwidth(), src.getframerate()) == (2, 2, SR)
        assert src.getnframes() == N * SPF

        def read(frame):
            src.setpos(frame * SPF)
            return np.frombuffer(src.readframes(FRAMES * SPF), "<i2").reshape(-1, 2).astype("d")

        a = read(START)
        b = read(N - FRAMES)
    # A short raised-cosine splice under the final matching drum decay.
    # No time stretching or pitch shift. Blend with one coefficient per
    # stereo pair to keep the image stable and endpoints sample-continuous.
    lo = round(156.313 * SR) - START * SPF
    hi = round(156.409 * SR) - START * SPF
    assert (START / FPS + lo / SR) > CUES[50].b and (N - FRAMES) / FPS + lo / SR > CUES[-1].b
    u = a[lo:hi]
    v0 = b[lo:hi]
    rho = np.sum(u * v0) / np.sqrt(np.sum(u * u) * np.sum(v0 * v0))
    assert rho > 0.70, ("Different performance at the music cut", rho)
    t = 0.5 - 0.5 * np.cos(np.linspace(0.0, pi, hi - lo))[:, None]
    mix0 = (1.0 - t) * u + t * v0
    # Compensate only for decorrelation during the 96 ms overlap.
    a[lo:hi] = mix0 / np.sqrt(1.0 - 2.0 * (1.0 - rho) * t * (1.0 - t))
    a[hi:] = b[hi:]
    fade = round(0.061 * SR)
    a[:fade] *= (0.5 - 0.5 * np.cos(np.linspace(0.0, pi, fade)))[:, None]
    assert len(a) == FRAMES * SPF and np.abs(a).max() < 32767
    with wave.open(str(dest), "wb") as out:
        out.setparams((2, 2, SR, 0, "NONE", "not compressed"))
        out.writeframes(a.round().astype("<i2").tobytes())
    print(
        "Stereo splice correlation",
        round(float(rho), 5),
        "peak",
        round(20 * np.log10(abs(a).max() / 32768.0), 2),
        "dBFS",
    )


def subtitles(file):
    offset = START / FPS
    cues = [q for q in CUES if offset <= q.a and q.b <= offset + FRAMES / FPS]
    assert [q.i for q in cues] == list(range(42, 51))
    txt = ""
    for i, q in enumerate(cues, 1):
        txt += f"{i}\n{timestamp(q.a - offset)} --> {timestamp(q.b - offset)}\n{q.text}\n\n"
    file.write_text(txt, encoding="utf8")


def conform_source(file, gate, cache="cinema"):
    w, h = gate
    roll = resolve()
    work = CACHE / cache / f"{w}x{h}"
    playlist = ["ffconcat version 1.0"]
    choices = []
    n = 0
    for shot in roll:
        path = work / (shot["shot"] + ".mp4")
        if not complete(path, shot["source_length"]):
            raise ValueError(f"No finished print {path.name}")
        playlist.append("file '" + path.name + "'")
        a = n + shot["head"]
        b = a + shot["frames"]
        choices.append(f"between(n,{a},{b - 1})")
        n += shot["source_length"]
    source = work / (file.stem + ".ffconcat")
    source.write_text("\n".join(playlist) + "\n", encoding="utf8")
    # index n counts decoded frames, even at subsecond concat boundaries
    filt = "select='" + "+".join(choices) + "',setpts=N/(" + str(FPS) + "*TB)"
    return source, filt, roll


def conform(file, gate, rate=14, cache="cinema", draft=False):
    w, h = gate
    source, filt, roll = conform_source(file, gate, cache)
    args = Namespace(
        begin=START,
        stop=START + FRAMES,
        w=w,
        h=h,
        rate=rate,
        clean=False,
        draft=draft,
        press=not draft,
    )
    track = CACHE / (file.stem + "-music.wav")
    edit_sound(track)
    file.parent.mkdir(parents=True, exist_ok=True)
    (CACHE / (file.stem + "-edl.json")).write_text(json.dumps(roll, indent=2), encoding="utf8")
    print_film(args, file, source, filt, track, 0)
    units = [(Namespace(first=a["frame"], name=a["shot"]), a["frame"] + a["frames"]) for a in roll]
    report = audit.check(file, 0.0, FRAMES / FPS, w, h, reference=track, units=units)
    assert not report["black_frames"] and not report["frozen"]
    legibility.verify(file, START / FPS)
    folder = file.parent / "Edit" if file.parent == OUT / "Cinema" else file.parent
    folder.mkdir(exist_ok=True, parents=True)
    subtitles(folder / (file.stem + "-EN.srt"))


if __name__ == "__main__":
    cli = ArgumentParser()
    cli.add_argument("--landscape", action="store_true")
    cli.add_argument(
        "--uhd", action="store_true", help="Use native UHD shots for the selected orientation."
    )
    cli.add_argument("--rate", type=int, default=14)
    cli.add_argument("--draft", action="store_true")
    cli.add_argument("--output")
    args = cli.parse_args()
    from render import validate_media

    validate_media(clean=False)
    default = "Cinema/Stand-As-One-" + ("Wide" if args.landscape else "Vertical") + "-30s.mp4"
    if args.uhd:
        default = default.replace("-30s.mp4", "-30s-4K.mp4")
    gate = (3840, 2160) if args.uhd else (1920, 1080)
    with awaken():
        conform(
            OUT / (args.output or default),
            gate if args.landscape else gate[::-1],
            rate=args.rate,
            draft=args.draft,
        )

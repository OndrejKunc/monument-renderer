"""The clock is the only cut list. All stages get the same pose on the same beat.

Units: seconds, metres, ordinary alternating footfalls. Handles either side of
each gate are real overlapping animation, evaluated *outside* normalized time.
"""

from bisect import bisect_right
from dataclasses import dataclass
from math import floor
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
AUDIO = ROOT / "inputs" / "score.wav"
OUT = ROOT / "out"
CACHE = ROOT / ".cache"
V2 = ROOT.parent / "were-not-done" / "src"
SHADERS = ROOT / "src" / "shaders"
# Shared by the camera, offline typography and cue verification commands.
sys.path.insert(0, str(ROOT.parent))
sys.path.append(str(V2))
FPS = 60
SAMPLES = 10_905_600
LENGTH = SAMPLES / 48000
N = SAMPLES // 800


@dataclass(frozen=True)
class Set:
    name: str
    time: float
    code: int
    unit: str
    handle: float  # seconds *each side* of start time


SETS = (
    Set("pond", 0, 11, "dawn", 0),
    Set("savanna", 7.9, 12, "dawn", 0.67),
    Set("fire", 27.8, 13, "dawn", 0.78),
    Set("ice", 37.85, 14, "dawn", 0.86),
    Set("summit", 43.1, 15, "dawn", 0.57),
    Set("fields", 51.60, 21, "history", 0.95),
    Set("nile", 60.20, 22, "history", 0.53),
    Set("silk", 64.60, 23, "history", 0.38),
    Set("palms", 68.80, 24, "history", 0.46),
    Set("marble", 73.85, 25, "history", 0.39),
    Set("empire", 78.10, 26, "history", 0.48),
    Set("voyage", 82.30, 27, "history", 0.34),
    Set("flight", 84.45, 28, "history", 0.31),
    Set("moon", 86.65, 29, "history", 0.41),
    Set("street", 90.80, 30, "future", 0.34),
    Set("city", 105.50, 31, "future", 0.80),
    Set("bridge", 115, 32, "future", 0.34),
    Set("ring", 125.70, 33, "future", 0.42),
    Set("meadow", 133.25, 41, "beyond", 0.65),
    Set("ascent", 144, 42, "beyond", 0.61),
    Set("threshold", 157, 43, "beyond", 0.49),
    Set("galaxies", 177.25, 44, "beyond", 0.81),
    Set("strand", 191.5, 45, "beyond", 1.32),
    Set("answer", 212.06, 46, "beyond", 0.16),
)
BY_NAME = {s.name: s for s in SETS}
TIMES = tuple(s.time for s in SETS)
ENDS = dict(zip(BY_NAME, (*TIMES[1:], LENGTH)))


def stage_at(t):
    return SETS[max(0, bisect_right(TIMES, t) - 1)]


# Markers laid against the low transient track. Keep heel strikes phase-locked
# through the two near-silent passages. The final rallentando belongs to her.
_MARKS = (
    (0.15, 0),
    (4.50, 8),
    (7.94, 14.5),
    (25.04, 46.5),
    (43.18, 80.5),
    (60.25, 112.5),
    (73.96, 138),
    (86.65, 162),
    (105.70, 198),
    (122.46, 230),
    (139.84, 263),
    (157.12, 295.5),
    (177.30, 333.5),
    (196.45, 369.5),
    (204.32, 384.5),
    (211.91, 399.46),
    (212.55, 400.106),
    (213.13, 400.106),
    (214.03, 400.48),
    (215.25, 402),
    (216.0, 403.08),
    (218.18, 406.1),
    (219.33, 407),
    (219.93, 407.08),
    # She chooses to go on. He stays with the look for one breath, then
    # steps into her tracks. The tail continues past the last shutter.
    (221.91, 407.08),
    (222.48, 407.56),
    (222.91, 408.19),
    (224.13, 410.1),
    (226.12, 413.42),
    (227.69, 416.1),
)
_T, _P = zip(*_MARKS)
_SPEED = [(b - a) / (e - s) for a, b, s, e in zip(_P, _P[1:], _T, _T[1:])]
_V = [_SPEED[0], *((a + b) * 0.5 for a, b in zip(_SPEED, _SPEED[1:])), 0.0]
_V[-1] = _SPEED[-1]  # Still walking at the cut to black.
_V[_T.index(219.33)] = 0.30
_V[_T.index(219.93)] = _V[_T.index(221.91)] = 0.0
# He checks his forward motion on two contacts as she touches the sand.
# The camera keeps moving. Breath, balance and eyelines follow song time.
_V[_T.index(212.55)] = _V[_T.index(213.13)] = 0.0
_V[_T.index(214.03)] = 0.81


def step(t):
    """Integer = contact, evens right. Hermite joins are C1 across sound cues."""
    i = bisect_right(_T, t) - 1
    if i < 0:
        return (t - _T[0]) * _V[0]
    if i == len(_T) - 1:
        return _P[-1]
    d = _T[i + 1] - _T[i]
    u = (t - _T[i]) / d
    return (
        _P[i]
        + (_P[i + 1] - _P[i]) * u * u * (3 - 2 * u)
        + d * u * (1 - u) * ((1 - u) * _V[i] - u * _V[i + 1])
    )


def travel(t):
    return 0.68 * step(t)


def pulse(t):
    s = step(t)
    phase = s - floor(s + 0.25)
    return max(0.0, 1 - abs(phase) * (4.8 if phase < 0 else 2.4)) ** 3 if t < 221 else 0

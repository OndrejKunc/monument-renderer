"""Film-specific frame settings and local media. Math and camera live in Monument."""

from pathlib import Path
from math import *
from functools import lru_cache, cached_property
import numpy as np
import sys as _sys

_shared = str(Path(__file__).resolve().parents[3] / "shared")
if _shared not in _sys.path:
    _sys.path.insert(0, _shared)
from monument.space import *
from monument.space import Frame as _Frame

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "out"
CACHE = ROOT / ".cache"
ASSETS = ROOT / "assets"
SHADERS = ROOT / "src" / "shaders"
SCORE = ROOT / "score"

import os as _os
import shutil as _shutil

INPUTS = ROOT / "inputs"
AUDIO = INPUTS / "score.wav"
LYRICS = INPUTS / "lyrics.tsv"


def _binary(name):
    return Path(_os.getenv("MONUMENT_" + name.upper()) or _shutil.which(name) or name)


FF = _binary("ffmpeg")
PROBE = _binary("ffprobe")
FPS = 60
LENGTH = 175
N = FPS * LENGTH
beat = 60 / 103


class Frame(_Frame):
    def profile(self):
        from optics import profile

        return profile(self)

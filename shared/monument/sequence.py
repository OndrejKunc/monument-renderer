"""Frame-accurate cuts, continuous shutter sampling and streaming output."""

from bisect import bisect_right
from collections.abc import Callable, Iterable, Iterator
from dataclasses import dataclass
from itertools import accumulate
from math import isfinite
from pathlib import Path
from typing import TYPE_CHECKING

import numpy as np

from .geometry import Scene
from .space import Frame

if TYPE_CHECKING:
    from .engine import Projector

Rig = Callable[[Frame], None]
Builder = Callable[[], Scene]


def _positive(value, label):
    if type(value) is not int or value < 1:
        raise ValueError(f"{label} must be a positive integer")


def sample_state(
    first, end, frame, phase, aspect, *, fps, shutter, name, rig, factory=Frame, pulse=None
):
    """Sample a rig inside [first, end). All scene callbacks see the same instant.

    Frame numbers and cut boundaries are absolute. Keeping the time calculation
    here lets a timeline, a saved edit decision list and a frame probe agree.
    """
    # When a delivery clock spans more than one studio tick, phase can
    # cover a wider interval. Clamp only to the actual editorial cut.
    if end <= first or not isfinite(phase) or not 0 <= shutter <= 1:
        raise ValueError("Invalid exposure interval, phase or shutter")
    x = max(first, min(end - 0.0001, frame + 0.5 + phase * shutter))
    t = x / fps
    state = factory(t, (x - first) / (end - first), aspect, pulse(t) if pulse else 0.0)
    state.shutter = shutter
    state.begin = first / fps
    state.end = end / fps
    state.local = t - state.begin
    state.name = name
    rig(state)
    return state


@dataclass(frozen=True)
class Take:
    """One named shot. A factory builds geometry and a rig sets the camera and lights."""

    name: str
    frames: int
    build: Builder
    rig: Rig
    samples: int = 8
    shutter: float = 0.5

    def __post_init__(self):
        if not isinstance(self.name, str) or not self.name.strip():
            raise ValueError("A take needs a name")
        _positive(self.frames, "frames")
        _positive(self.samples, "samples")
        if not isfinite(self.shutter) or not 0 <= self.shutter <= 1:
            raise ValueError("shutter is the fraction of a frame exposed, from zero to one")
        if not callable(self.rig) or not callable(self.build):
            raise TypeError("build and rig must be callable")


class Timeline:
    """An ordered edit with exact frame boundaries. No GPU work until exposure.

    Adjacent takes sharing the same build function reuse one scene. Geometry
    is loaded lazily, so a still never requires construction of earlier sets.
    """

    def __init__(self, takes: Iterable[Take], *, fps: int = 60, factory=Frame, pulse=None):
        _positive(fps, "fps")
        self.fps = fps
        self.takes = tuple(takes)
        if not self.takes:
            raise ValueError("An edit needs at least one take")
        if len({s.name for s in self.takes}) != len(self.takes):
            raise ValueError("Take names must be unique")
        self.cuts = tuple(accumulate((s.frames for s in self.takes), initial=0))
        self.frames = self.cuts[-1]
        self.factory = factory
        self.pulse = pulse

    def locate(self, frame: int) -> int:
        """Index of the take covering the given zero-based output frame."""
        if type(frame) is not int or not 0 <= frame < self.frames:
            raise IndexError(f"Expected a frame from 0 to {self.frames - 1}, got {frame}")
        return bisect_right(self.cuts, frame) - 1

    def state(self, frame: int, phase: float, aspect: float) -> Frame:
        if not -0.5 <= phase <= 0.5:
            raise ValueError("Shutter phase must be between -0.5 and 0.5")
        k = self.locate(frame)
        take = self.takes[k]
        return sample_state(
            self.cuts[k],
            self.cuts[k + 1],
            frame,
            phase,
            aspect,
            fps=self.fps,
            shutter=take.shutter,
            name=take.name,
            rig=take.rig,
            factory=self.factory,
            pulse=self.pulse,
        )

    def expose(
        self, projector: "Projector", indices: Iterable[int], *, samples: int | None = None
    ) -> Iterator[np.ndarray]:
        """Yield RGBA8 frames, in the requested order, with bounded memory."""
        if samples is not None:
            _positive(samples, "samples")
        previous = None
        for i in indices:
            take = self.takes[self.locate(i)]
            if previous is not take.build:
                projector.use(take.build())
                previous = take.build
            yield projector.expose(
                lambda phase, frame=i: self.state(frame, phase, projector.aspect),
                samples if samples is not None else take.samples,
            )

    def render(self, projector: "Projector", destination, *, samples=None, still=None) -> Path:
        """A PNG takes the middle frame by default. An MP4 is a silent movie."""
        from .output import write

        destination = Path(destination)
        if destination.suffix.lower() == ".png":
            frame = self.frames // 2 if still is None else still
            self.locate(frame)
            indices = [frame]
        else:
            if still is not None:
                raise ValueError("Choose .png when selecting a still")
            indices = range(self.frames)
        data = self.expose(projector, indices, samples=samples)
        return write(
            destination,
            data,
            size=(projector.width, projector.height),
            fps=self.fps,
            count=len(indices),
        )

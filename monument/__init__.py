"""Monument. Procedural, time-sampled 3D rendering for film.

Importing the package never opens an adapter. Use Projector as a context
manager to release a device when an exposure or movie has finished.
"""

from .geometry import Scene, Shape, lit, mat
from .program import Program
from .sequence import Take, Timeline
from .space import Frame

__all__ = ["Frame", "Program", "Projector", "Scene", "Shape", "Take", "Timeline", "lit", "mat"]


def __getattr__(name):
    # CPU-only geometry, camera inspection and cue tests do not require a GPU runtime.
    if name == "Projector":
        from .engine import Projector

        return Projector
    raise AttributeError(name)

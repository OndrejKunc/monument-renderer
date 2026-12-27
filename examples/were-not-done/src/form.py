"""Project mesh sources on top of the shared scene graph."""

from dataclasses import dataclass
from space import *
from monument.geometry import *
from space import Frame


@lru_cache(40)
def sculpture(n, small=False):
    f = ASSETS / f"{n}.npz"
    src = CACHE / f"{'draft' if small else 'mesh'}-{n}.npz"
    if not small and f.is_file():
        src = f
    if not src.is_file():
        src = f
    data = np.load(src)
    return Shape(data["v"], data["f"], ambient=data["ao"] if "ao" in data else 1)

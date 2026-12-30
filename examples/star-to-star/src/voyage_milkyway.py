"""Star to Star keeps its own cache of the shared barred spiral."""

from pathlib import Path
from filmkit import galaxy

CACHE = Path(__file__).resolve().parents[1] / ".cache"


def atlas():
    return galaxy.atlas(CACHE)


if __name__ == "__main__":
    print(atlas().shape, CACHE)

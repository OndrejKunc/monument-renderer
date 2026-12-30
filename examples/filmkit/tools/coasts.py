"""Regenerate the two low-resolution masks from Natural Earth vector files."""

from pathlib import Path
import sys
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
LIBRARY = ROOT.parent / "were-not-done"
sys.path.insert(0, str(LIBRARY / "src"))
import terra_map


def build(dest):
    tiles = {}
    for key, bounds, w in (("world", terra_map.WORLD, 2048), ("europe", terra_map.EUROPE, 2048)):
        field = np.zeros((w // 2, w, 4), dtype="u1")
        field[:, :, 2] = terra_map._coast((w, w // 2), bounds)
        terra_map._emission(field, bounds)
        tiles[key] = field[:, :, 1:]
    np.savez_compressed(dest, **tiles)


if __name__ == "__main__":
    if len(sys.argv) == 2:
        terra_map.CACHE = Path(sys.argv[1]).resolve()
    (ROOT / "assets").mkdir(exist_ok=True)
    build(ROOT / "assets" / "coasts.npz")

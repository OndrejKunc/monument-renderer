"""Bake small material layers from an existing, local Poly Haven library."""

from argparse import ArgumentParser
from pathlib import Path
import sys
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
LIBRARY = ROOT.parent / "were-not-done"
sys.path.insert(0, str(LIBRARY / "src"))


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("library", type=Path, help="Directory holding the PBR .jpg and .hdr assets")
    args = parser.parse_args()
    import optics

    optics.PBR = args.library.resolve()
    data = {}
    for light, names in ((False, optics.SURFACES), (True, optics.PROBES)):
        w, h = 256, (128 if light else 256)
        fn = optics.radiance if light else optics.data_map
        layers = np.stack([fn(name, w) for name in names])
        assert layers.shape == (len(names), h, w, 4)
        data["light" if light else "surface"] = layers
    (ROOT / "assets").mkdir(exist_ok=True)
    np.savez_compressed(ROOT / "assets" / "materials.npz", **data)


if __name__ == "__main__":
    main()

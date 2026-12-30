"""Film paths, shared crew and the two material resolutions."""
from functools import lru_cache
import os
from pathlib import Path
import sys

ROOT=Path(__file__).resolve().parents[1]
CACHE=ROOT/'.cache'
SOURCE=ROOT/'src'
ACTORS=ROOT/'actors'
SHADERS=SOURCE/'shaders'
SCORE=ROOT/'score'
ASSETS=ROOT/'assets'
LIBRARY=ROOT.parent/'were-not-done'
FPS=60

# Keep the package importable from a checkout or an installed wheel.
sys.path[1:1]=list(map(str,(ACTORS, LIBRARY/'src', ROOT.parent, ROOT.parents[1])))
for name in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS'):
    os.environ.setdefault(name,'1')

def studio():
    return os.environ.get('MONUMENT_STUDIO')=='1'

@lru_cache(None)
def setup():
    import cv2
    cv2.setNumThreads(1)
    CACHE.mkdir(exist_ok=True)
    import space
    import library
    data=CACHE
    if studio():
        data=Path(os.environ.get('MONUMENT_LIBRARY', LIBRARY/'.cache')).resolve()
        if not (data/'terra-atlas-v3.npy').is_file() or not (data/'pbr').is_dir():
            raise FileNotFoundError(f'Prepare the optional production maps in {data} or unset MONUMENT_STUDIO.')
    space.CACHE=data
    library.PBR=data/'pbr'
    return data

def install_earth(scene):
    if studio():
        import terra
        return terra.install(scene)
    from filmkit.preview import globe
    scene.atlas=globe()
    return scene

def surfaces(device,light=False):
    if studio():
        from optics import material_library
    else:
        from filmkit.preview import material_library
    return material_library(device,light)

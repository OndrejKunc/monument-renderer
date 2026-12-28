"""Monument material stage for the city. Inherits the common aerial camera.

The local palette uses the same multi-resolution Poly Haven surfaces and
light probes as the studio. The rest of the film avoids these allocations.
"""
from dataclasses import replace
from stage import CACHE,setup
from film import program
from monument.engine import Projector

def city_camera(w,h,shadow):
    setup()
    from stage import surfaces as material_library
    base=program('vesper')
    # The first pass shades cloth, stone, patinated metal and glass.
    # The resolve pass needs both the real shadow field and the same
    # cut stone relief beneath the film of rainwater.
    stage=replace(base, paint=base.paint+(12,13),
                  light=base.light+(2,3,12,14,15),
                  material_library=material_library)
    return Projector(w,h,shadow,program=stage,cache=CACHE)

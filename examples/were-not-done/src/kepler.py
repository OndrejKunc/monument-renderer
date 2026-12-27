"""Kepler station, complete with an articulated EVA tool cradle.

The scene owner supplies the camera, illumination, astronaut and rail.
install() inherits the current scene transform and needs no texture atlas.
"""

from form import *
from kepler_bake import pack, shadows
from kepler_lab import cylinders
from kepler_power import platform
from kepler_cradle import supports, links, arm_roll, deck, PROFILE


@lru_cache(1)
def assembly():
    s = Scene()
    platform(s)
    cylinders(s)
    supports(s)
    deck(s)
    arm = Scene()
    links(arm)
    fixed, moving = pack(s), pack(arm)
    # The arm casts its own swept penumbra on the station in the shader.
    shadows(fixed)
    shadows(moving, pitch=0.0091)
    return fixed, moving


def install(s):
    fixed, moving = assembly()
    for mesh, coat in fixed:
        s.add(mesh, I, coat, extra=PROFILE)
    g = s.group(arm_roll)
    for mesh, coat in moving:
        s.add(mesh, I, coat, parent=g)

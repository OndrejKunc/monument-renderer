"""Film pipeline. Only shader selection, binding layout and materials are specific to this edit."""

import os
import time

os.environ.setdefault("WGPU_BACKEND_TYPE", "Vulkan")

from form import *
from monument.engine import *
from monument.engine import Projector as _Projector
from monument.program import Program
from space import Frame


MODULES = (
    "alps",
    "seam",
    "forge",
    "nord",
    "antico",
    "opal",
    "abbey",
    "piston",
    "mill",
    "glen",
    "grenz",
    "apex",
    "switch",
    "lock",
    "lagoon",
    "silica",
    "quay",
    "sounder",
    "etoile",
    "terra",
    "aero",
    "robot",
    "archive",
    "assembly",
    "ignition",
    "satcom",
    "carrier",
    "choral",
    "scaffold",
    "shore",
    "orbiter",
    "daybreak",
    "evasuit",
    "kepler",
    "sunshade",
    "coda",
)


def film_program():
    from optics import material_library

    extra = tuple(filter(None, os.environ.get("MONUMENT_LABS", "").split(",")))
    return Program(
        folder=SHADERS,
        stages=(
            "geo",
            "surface",
            "volume",
            "vitreous",
            "boiler",
            "trail",
            "transport",
            "sacred",
            "light",
        ),
        modules=tuple(dict.fromkeys(MODULES + extra)),
        inserts=(
            ("SCENE_MATERIALS", "custom"),
            ("SURFACE_LIBRARY", "materials"),
            ("SCENE_MATERIALS", "weave"),
            ("SCENE_MATERIALS", "street"),
            ("SCENE_MATERIALS", "parcels"),
            ("SCENE_MATERIALS", "iron"),
        ),
        masked_tags=(81.0, 108.0),
        paint=(0, 1, 2, 3, 4, 5, 6, 7, 12, 13, 14, 15),
        light=(0, 2, 3, 4, 5, 8, 9, 10, 11, 13),
        material_library=material_library,
    )


def wgsl(*parts):
    return film_program().source(*parts)


class Projector(_Projector):
    def __init__(self, width=960, height=540, shadow=2048):
        super().__init__(width, height, shadow, program=film_program(), cache=CACHE)

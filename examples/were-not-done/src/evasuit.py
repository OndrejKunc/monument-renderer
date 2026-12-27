"""Station interface. Helmet at the origin, metres, looking into world +Z.

The shell and gloves have no independent pose or camera. Place this assembly
under the bay transform. The helmet can then turn on the annulus at y=-.154.
"""

from evasuit_arms import sleeves
from evasuit_hands import gloves
from evasuit_life import systems
from evasuit_patch import patch_frame, embroider
from evasuit_shell import shell

__all__ = ["patch_frame", "install"]


def install(s):
    embroider(s)
    sleeves(s)
    gloves(s)
    shell(s)
    systems(s)

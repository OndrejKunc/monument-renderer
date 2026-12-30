"""An African herd crossing the ford and its woolly echo on the ice.

Individual paths, family groups, gait, ear movement and the colour of the
hide persist as the camera travels from the shallows onto the grassland.
"""

import numpy as np
from monument.geometry import mat
from monument.space import T

from tundra_gait import Animal, animate
from tundra_hide import COAT, EYE, HIDE, LIMB, NAIL, PINNA, TRUNK, TUSK, assembly


def procession(ice):
    """Metres from the same origin on both sides of the waterline."""
    if ice:
        # Arriving from a whiteout. A calf stays close to the near flank,
        # framed by the legs and the outstretched tusks of the older animal.
        yield Animal(1.767, -6.513, 1.241, 0.907, 0.471, -0.483, 0, 2, call=0.061)
        yield Animal(-0.913, -2.012, 0.533, 0.812, 0.739, 0.132, 3, 1, call=0.387, answer=2.406)
        yield Animal(8.832, -7.863, 1.192, 0.831, 0.219, 0.237, 1, 0, call=0.351)
        yield Animal(-2.516, -9.531, 0.826, 0.824, 0.161, -0.228, 2, 3, False, 0.091)
    else:
        # The calf takes two strides to every one of its mother. Their
        # shared speed keeps the smaller animal within reach of her trunk.
        yield Animal(-5.71, -6.29, 1.426, 0.914, 0.793, -0.073, 0, 2, call=0.177)
        yield Animal(4.623, -5.027, 1.163, 0.923, 0.213, 0.148, 1, 1, call=0.451)
        yield Animal(4.187, -2.751, 0.544, 0.923, 0.427, 0.142, 3, 0, call=0.239, answer=7.116)
        # The leaders follow the bank instead of closing on the track.
        yield Animal(19.74, -10.42, 1.177, 0.781, 0.419, -0.133, 0, 3, call=0.074, answer=23.311)
        yield Animal(12.16, -11.15, 0.839, 0.841, 0.843, -0.019, 2, 0, False, 0.474)
    rng = np.random.default_rng(712)
    for row in range(2 if ice else 3):
        stride = 8.331 + 0.683 * row
        pace = rng.uniform(0.687, 0.957)
        yaw = rng.uniform(-0.328, 0.598) if ice else rng.uniform(-0.101, 0.214)
        for column in range(7 if ice else 8):
            # Lanes have slightly offset headings, with mixed ages and
            # enough longitudinal room for the entire sweep of the ivory.
            x = column * stride + rng.uniform(-0.731, 0.731) - 14.0 - row * 1.713
            z = -14.84 - row * 7.21 + rng.uniform(-1.593, 1.41)
            if not ice and row == 0:
                # Leave room for the juvenile walking between this line
                # and the leaders, even as the river bank bends inward.
                z -= 1.45
            kind = int(rng.choice([0, 1, 2], p=[0.31, 0.463, 0.227]))
            size = (1.167, 1.071, 0.81)[kind] * rng.uniform(0.934, 1.124)
            dye = int(rng.integers(4))
            yield Animal(
                x, z, size, pace, rng.random(), yaw, kind, dye, False, rng.uniform(-0.039, 0.723)
            )
            if kind == 1 and (column + row) % 3 == 1:
                yield Animal(
                    x - 0.616, z + 2.043, 0.496, pace, rng.random(), yaw, 3, 1, False, 0.279
                )


def palette(ice, a):
    cold = float(ice)
    child = float(a.variant == 3)
    skin = ("706254", "665949", "615957", "776859")[a.tint]
    wool = ("46342a", "513326", "5a3929", "684732")[a.tint]
    if ice:
        skin = ("593b31", "684b3e", "674732", "624439")[a.tint]
    return {
        "stone": mat(skin, 0.013, 0.719, 0.0, 0.137, HIDE, cold, child),
        "ear": mat(skin, 0.017, 0.687, 0.0, 0.114, PINNA, cold, child),
        "limb": mat(skin, 0.013, 0.723, 0.0, 0.147, LIMB, cold, child),
        "nose": mat(skin, 0.017, 0.641, 0.0, 0.137, TRUNK, cold, child),
        "mane": mat(wool if ice else "422e24", 0.023, 0.631, 0.0, 0.116, COAT, cold, child),
        "ivory": mat("e5cfac" if ice else "e1c49b", 0.017, 0.371, 0.0, 0.081, TUSK, cold, child),
        "claw": mat("584739", 0.027, 0.471, 0.0, 0.231, NAIL, cold, child),
        "dark": mat("180e09", 0.119, 0.099, 0.0, 0.016, EYE, cold, child),
        "light": mat("bccad7", 0.191, 0.139, 1.637, 0.01, EYE, cold, child),
    }


def herd(s, name, origin):
    ice = name == "ice"
    animals = list(procession(ice))
    animate(s, animals, name, origin)
    with s.scope(T(-origin)):
        for i, a in enumerate(animals):
            pieces = assembly(ice, a.variant, a.close, a.tracks)
            paint = palette(ice, a)
            with s.scope(lambda c, a=a: a.transform(c.local if ice else c.t)):
                for key, mesh in pieces.items():
                    s.add(mesh, surf=paint[key], extra=(i, a.phase, a.call, a.pace))

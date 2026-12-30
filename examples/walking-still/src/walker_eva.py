"""Walking Still • mount the Monument workshop EVA suit on the travelling rig.

Helmet, thermal blanket, collar, hard torso and life support are the components
built for We're Not Done v2. Both films use the same Scene and metre basis.
Only the joints, flexible limbs, gloves and ground-contact boots are new.
"""

from functools import lru_cache
from math import pi

import numpy as np

from monument.geometry import Scene, Shape, ball, cube, drum, gridcols, ribbon
from monument.space import I, T, S, X, Y, Z, v
from walker_boots import boots
from walker_cloth import dressed, cuffs, weights, loop
from walker_form import ARM, FOREARM, SHIN, THIGH, CHEST, PELVIS, HEAD, PALM, OTHER, side, along
from walker_mesh import rings


@lru_cache(maxsize=1)
def workshop():
    """Import lazily. Neither scene pays for spaceflight in any other age."""
    import eva_shell as eva
    import evasuit_shell as beta
    import evasuit_life as life

    helmet = Scene()
    eva.blanket(helmet)
    eva.visor(helmet)
    eva.pressure_mask(helmet)
    for k in (-1, 1):
        eva.dial(helmet, k)
    hard = Scene()
    beta.collar(hard)
    vest = beta.core()
    hard.add(vest.mesh, I, beta.THERMAL)
    beta.restraints(hard, vest)
    life.pack(hard)
    life.chest(hard)
    life.cooling(hard)
    belt = Scene()
    beta.waist(belt)
    return helmet, hard, belt


def outfit(actor):
    """The camera will graze the many layers under the copper-coated glass."""
    from history_overboot import overshoes

    dressed(actor, "e3e1d6", "d9dacf", bulky=1.87, shoes=True, sealed=True)
    boots(actor, "moon")
    overshoes(actor)
    textile = actor.material(105, "e9e9df", 0.08, 0.61, wear=0.118)
    cuff = actor.material(116, "26354e", 0.22, 0.44)
    rocket = actor.material(109, "c3442b", 0.28, 0.41)
    seal = actor.material(109, "a2b3c1", 0.92, 0.36)
    dark = actor.material(116, "18222b", 0.24, 0.42)
    a = actor.form
    # Tucks, bearing sleeves, pressure pleats and removable glove seals.
    for k, j in [(1, 0), (-1, OTHER)]:

        def band(at, axis, size, radius, material, bone, flute=0.0):
            u = np.linspace(0, 1, 13)[:, None]
            t = np.linspace(0, 2 * pi, 41)[:-1][None, :]
            bend = 0.002 * np.sin(3 * t) * u
            y = size * (u - 0.5) + bend
            trim = 0.35 + 0.65 * np.minimum(1.0, np.sin(np.pi * u) * 3.3)
            r = radius * (
                0.992
                + 0.021 * np.sin(np.pi * u)
                + flute * np.cos(4 * pi * u + 0.53 * np.cos(t * 3))
            )
            r *= trim
            mesh = rings(
                np.stack((r * np.cos(t), y, r * np.sin(t)), axis=2)
                @ along(side(axis, k), [0, 0, 1]).T
                + side(at, k)
            )
            actor.sew(mesh, material, bone + j)

        for root, tip, bone, tiers in [
            (
                a.shoulder,
                a.elbow,
                ARM,
                [
                    (0.35, 0.064, 0.092, textile, 0.038),
                    (0.465, 0.034, 0.094, rocket, 0.0),
                    (0.565, 0.023, 0.088, textile, 0.048),
                    (0.745, 0.051, 0.082, textile, 0.051),
                ],
            ),
            (
                a.elbow,
                a.wrist,
                FOREARM,
                [
                    (0.176, 0.075, 0.075, textile, 0.054),
                    (0.69, 0.067, 0.067, textile, 0.12),
                    (0.831, 0.011, 0.061, seal, 0),
                    (0.867, 0.031, 0.062, cuff, 0),
                    (0.942, 0.012, 0.06, seal, 0),
                ],
            ),
            (
                a.hip,
                a.knee,
                THIGH,
                [
                    (0.433, 0.054, 0.107, textile, 0.052),
                    (0.751, 0.095, 0.098, textile, 0.049),
                    (0.864, 0.036, 0.095, rocket, 0),
                    (0.916, 0.026, 0.088, textile, 0.03),
                ],
            ),
            (
                a.knee,
                a.ankle,
                SHIN,
                [
                    (0.123, 0.057, 0.085, textile, 0.067),
                    (0.242, 0.054, 0.088, textile, 0.053),
                    (0.357, 0.05, 0.089, textile, 0.07),
                    (0.434, 0.041, 0.099, cuff, 0.0),
                ],
            ),
        ]:
            for progress, width, radius, mat, flute in tiers:
                band(root + (tip - root) * progress, tip - root, width, radius, mat, bone, flute)
        # Layered gauntlet over the dorsum. The rubber grip stays below it.
        palm = T(side(a.wrist, k))
        palm[:3, :3] = a.hand if k > 0 else np.diag([1, 1, -1]) @ a.hand @ np.diag([1, 1, -1])
        shoe = palm @ T(0.001, -0.059, 0.011 * k)
        actor.sew(cube(0.216, 3).place(shoe @ S(0.086, 0.098, 0.033)), textile, PALM + j)
        actor.sew(
            cube(0.193, 3).place(shoe @ T(0, -0.013, 0.017 * k) @ S(0.069, 0.046, 0.008)),
            cuff,
            PALM + j,
        )
        for r in range(4):
            ridge = shoe @ T(0.0, r * 0.009 - 0.027, 0.022 * k)
            actor.sew(cube(0.25).place(ridge @ S(0.064, 0.005, 0.006)), textile, PALM + j)
        pocket = T(0.005, 0.634, 0.212 * k) @ X(-0.15 * k)
        actor.sew(cube(0.145, 3).place(pocket @ S(0.142, 0.147, 0.05)), textile, THIGH + j)
        actor.sew(
            cube(0.155, 3).place(pocket @ T(0, 0.044, 0.026 * k) @ S(0.138, 0.048, 0.009)),
            cuff,
            THIGH + j,
        )
        actor.sew(
            cube(0.164, 2).place(pocket @ T(0, 0.048, 0.031 * k) @ S(0.048, 0.019, 0.005)),
            textile,
            THIGH + j,
        )
        actor.sew(
            cube(0.155, 2).place(pocket @ T(0, -0.013, 0.028 * k) @ S(0.015, 0.041, 0.005)),
            dark,
            THIGH + j,
        )
        actor.sew(
            cube(0.069).place(pocket @ T(0, -0.027, 0.034 * k) @ S(0.03, 0.017, 0.007)),
            seal,
            THIGH + j,
        )

    def attach():
        suit = T(0.019, 1.549, 0) @ Y(pi / 2) @ S(0.87, 0.884, 0.879)
        for bone, group in zip((HEAD, CHEST, PELVIS), workshop()):

            def anchor(c, i=bone):
                return actor.frame(c).bones[i] @ suit

            with actor.scene.scope(anchor):
                for shape, transform, old, parent, _ in group.items:
                    assert parent == 0
                    tag = old[7]
                    if tag == 480:
                        finish = actor.material(119, "75421a", 0.965, 0.11, wear=0.012)
                    else:
                        fabric = tag in {481, 520, 521, 522, 529, 531}
                        finish = actor.material(
                            105 if fabric else 109,
                            old[:3],
                            old[3],
                            old[4],
                            old[5],
                            0.1 if fabric else 0.055,
                        )
                    actor.scene.add(shape, transform, finish)

    actor.mount(attach)

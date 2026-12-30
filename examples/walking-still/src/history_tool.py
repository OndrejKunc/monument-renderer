"""A socketed field hoe. The patient pace allows a readable head and edge.

All dimensions are in the grip frame of the hunter's spear, including the
diameter through the fingers. The blade is a single backed forging. Its
last few millimetres are ground free of the oxide left on the shoulders.
"""

from math import tau

import numpy as np
from monument.geometry import Shape, ball, drum, gridcols, join, lathe, ribbon, rim
from monument.space import S, T, X, Y, Z, v
from scipy.interpolate import PchipInterpolator


def blade():
    # Stations run outwards from the eye. A long neck widens into a fan.
    # The extra rows bracket the sharpened face and the rounded corners.
    profile = v(
        [
            # x, centre y, half width, half thickness, hollow, forged rib height
            [0.014, 0.0, 0.024, 0.021, 0.0, 0.0],
            [0.029, 0.0, 0.021, 0.020, 0.001, 0.001],
            [0.046, 0.0, 0.019, 0.016, 0.001, 0.004],
            [0.074, -0.002, 0.021, 0.011, 0.002, 0.006],
            [0.106, -0.006, 0.036, 0.008, 0.003, 0.006],
            [0.139, -0.012, 0.063, 0.0055, 0.006, 0.0039],
            [0.17, -0.021, 0.082, 0.004, 0.008, 0.0016],
            [0.213, -0.033, 0.094, 0.003, 0.009, 0.0],
            [0.229, -0.038, 0.095, 0.0024, 0.01, 0.0],
            [0.235, -0.04, 0.092, 0.0018, 0.01, 0.0],
            [0.239, -0.041, 0.087, 0.00047, 0.01, 0.0],
        ]
    )
    dist = np.r_[np.linspace(0.014, 0.229, 37, endpoint=False), 0.229, 0.234, 0.237, 0.239]
    x, h, b, r, camber, spine = PchipInterpolator(profile[:, 0], profile)(dist).T[:, :, None]
    u = np.linspace(-1.0, 1.0, 45)[None, :]
    edge = np.clip((x - 0.185) * 19.0, 0.0, 1.0)
    curve = 0.012 * edge * u**4
    wear = 0.00043 * np.sin(71.0 * u) * np.sin(31.0 * u) * edge**2
    centre = h + camber * u * u + 0.002 * edge * u + wear
    rise = spine * np.exp(-(((b * u) / 0.012) ** 2))
    bevel = r * (1.0 - 0.497 * np.abs(u) ** 10)
    p = np.stack(np.broadcast_arrays(x - curve + wear, centre + rise + bevel, u * b), axis=2)
    q = np.stack(np.broadcast_arrays(x - curve + wear, centre - 0.12 * rise - bevel, u * b), axis=2)
    w = p.shape[1]

    # Duplicate the rim so that the narrow edges have clean, separate normals.
    def face(section, reverse=False):
        idx = gridcols(w, len(section))
        if reverse:
            idx = idx[:, ::-1]
        return Shape(section, idx)

    def wall(a, b):
        strip = np.stack((a, b), axis=1)
        return Shape(strip, gridcols(2, len(strip)))

    body = join(
        face(p[:-3]), face(q[:-3], True), wall(q[:-3, 0], p[:-3, 0]), wall(p[:-3, -1], q[:-3, -1])
    )
    edge = join(
        face(p[-4:]),
        face(q[-4:], True),
        wall(q[-4:, 0], p[-4:, 0]),
        wall(p[-4:, -1], q[-4:, -1]),
        wall(p[-1], q[-1]),
    )
    return body, edge


def hoe(actor, part):
    wood = actor.material(110, "804724", 0.031, 0.561, wear=0.233)
    iron = actor.material(114, "5b5048", 0.738, 0.449, wear=0.371)
    silver = actor.material(114, "c9c1aa", 0.842, 0.273, wear=0.153)
    brass = actor.material(109, "c18543", 0.799, 0.39, wear=0.189)
    rawhide = actor.material(106, "452514", 0.031, 0.681, wear=0.235)
    fibre = actor.material(106, "b77b42", 0.041, 0.733, wear=0.341)
    # The straight hickory shaft flares into a broad wedged head and a
    # palm stop below the working length. It fits the same 28 mm grip.
    handle = lathe(
        [
            (0.0, -1.026),
            (0.012, -1.024),
            (0.018, -1.021),
            (0.02, -1.009),
            (0.02, -0.991),
            (0.018, -0.973),
            (0.0154, -0.926),
            (0.0147, -0.837),
            (0.016, -0.551),
            (0.0141, -0.143),
            (0.014, -0.085),
            (0.014, 0.086),
            (0.0147, 0.176),
            (0.016, 0.313),
            (0.017, 0.385),
            (0.018, 0.437),
            (0.019, 0.488),
            (0.0198, 0.516),
            (0.0178, 0.518),
            (0.0, 0.518),
        ],
        32,
        flutes=5,
        ripple=0.009,
        smoothness=True,
    )
    part(handle, wood)
    # Turn the face a little out of profile so that it catches the sun.
    m = T(0.0, 0.473, 0.0) @ Y(0.644)
    rake = Z(-0.104)
    bare, honed = blade()
    socket = lathe(
        [
            (0.017, -0.052),
            (0.024, -0.052),
            (0.026, -0.049),
            (0.026, -0.039),
            (0.028, -0.033),
            (0.029, -0.021),
            (0.031, 0.01),
            (0.032, 0.025),
            (0.03, 0.03),
            (0.021, 0.03),
            (0.018, 0.021),
            (0.017, -0.052),
        ],
        42,
        flutes=3,
        ripple=0.031,
    )
    part(join(socket, bare.place(rake)).place(m), iron)
    part(honed.place(m @ rake), silver)
    # The faintly proud end grain and metal wedge identify the through eye.
    part(ball(19, 9).place(T(0, 0.517, 0) @ S(0.003, 0.002, 0.017)), silver)
    pin = drum(19, 0.031).place(X(np.pi / 2) @ S(0.006, 0.064, 0.006))
    cap = ball(21, 8)
    part(
        join(
            pin,
            cap.place(T(0.0, 0.0, 0.032) @ S(0.008, 0.008, 0.003)),
            cap.place(T(0.0, 0.0, -0.032) @ S(0.008, 0.008, 0.003)),
        ).place(m),
        brass,
    )
    collars = []
    for y, r in [(-0.047, 0.026), (0.022, 0.0315)]:
        collars.append(rim(0.064, 36, 7).place(m @ T(y=y) @ S(r)))
    part(join(*collars), brass)
    # The pitch of the cord tightens up as it approaches the ferrule.
    t = np.linspace(0.0, 1.0, 319)
    w = tau * (13.28 * t + 0.26 * t * t)
    r = 0.0181 + 0.0021 * t + 0.00034 * np.sin(4 * w)
    wrap = ribbon(np.c_[r * np.cos(w), 0.349 + 0.074 * t, r * np.sin(w)], 0.00289, 8)
    part(wrap, rawhide)
    h = np.linspace(0.0, 1.0, 123)
    lash = []
    for sign in (-1, 1):
        a = h * tau * 2.351 * sign
        r = 0.021 + 0.0025 * h
        lash.append(ribbon(np.c_[r * np.cos(a), 0.358 + 0.053 * h, r * np.sin(a)], 0.00163, 6))
    part(join(*lash), fibre)

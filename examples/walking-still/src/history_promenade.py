"""An exchange of waves between the two passing ships.

The liner is ninety metres from the lens. Model its passengers at the scale
of their own gangway, framed in clear light between the iron stanchions.
"""

from functools import lru_cache
from math import pi, tau

import numpy as np
from monument.geometry import cube, drum, mat
from monument.space import S, T, Y, series, v

from history_cast import bare, shell, wrap
from history_garb import Clothes
from history_motion import CHEST, OTHER, PELVIS, TASSEL, Company, Performer, xyz
from history_people import standing, unladen
from history_silk import shoe, trim

DECKS = ((73.471, 10.37), (66.37, 9.693), (55.46, 8.13))
BASE = 4.914
RISE = 1.603
PLATE = 0.119
CLEAR = RISE - PLATE
RAIL = 0.817
BAY = 1.227


def bays(width):
    count = int((width - 0.17) / BAY)
    return (np.arange(count) - 0.5 * (count - 1)) * BAY


def promenade(s, ivory, navy):
    """Continue each gallery floor beneath the soles, up to the handrail."""
    rng = np.random.default_rng(671)
    lamp = mat("e29c56", 0.117, 0.531, 1.52, 0.213)
    frame = mat("bc9f71", 0.343, 0.497)
    for row, (w, d) in enumerate(DECKS):
        y = BASE + row * RISE
        if row == 0:
            s.box((0.0, y - 0.139, 0.0), (w + 0.391, 0.278, d + 1.822), ivory, 0.011)
        s.box((0.0, y + CLEAR * 0.5, 0.0), (w, CLEAR, d), ivory, 0.013)
        s.box((0.0, y + RISE - PLATE * 0.5, 0.0), (w + 0.741, PLATE, d + 1.829), ivory, 0.011)
        xx = bays(w)
        for k in (-1, 1):
            m = series(np.c_[xx, np.full(len(xx), y), np.full(len(xx), d * 0.5 * k)])
            bright = rng.random(len(m)) < 0.173
            s.add(
                cube(0),
                m @ T(0.0, 0.817, 0.0) @ S(0.647, 0.713, 0.099),
                np.where(bright[:, None], v(lamp), v(navy)),
            )
            s.add(cube(0), m @ T(0.0, 0.817, 0.056 * k) @ S(0.029, 0.716, 0.013), frame)
            z = RAIL * k
            s.add(cube(0), m @ T(0.5 * BAY, 0.5 * CLEAR, z) @ S(0.053, CLEAR, 0.062), ivory)
            s.add(cube(0), m @ T(0.0, 0.749, z) @ S(BAY, 0.069, 0.074), ivory)
            s.add(cube(0), m @ T(0.0, 0.471, z) @ S(BAY, 0.031, 0.051), ivory)
            s.add(cube(0), m @ T(0.0, 0.814, z) @ S(BAY, 0.043, 0.081), frame)
            s.box(
                (xx[0] - 0.5 * BAY, y + 0.5 * CLEAR, d * 0.5 * k + z),
                (0.053, CLEAR, 0.062),
                ivory,
                0.0,
            )
    company = Company(stage="voyage", animate=animate)
    for a, root in crowd():
        company.add(s, a, root, outfit(a.seed))
    company.bind(s)


def crowd():
    rng = np.random.default_rng(911)
    for row, (w, d) in enumerate(DECKS):
        xx = bays(w)
        for i, x in enumerate(xx):
            if row == 0 and abs(x) > 29.917:
                continue
            occupied = 0.509 + 0.207 * np.sin(i * 1.374 + row * 2.18)
            if rng.random() > occupied:
                continue
            seed = 41 + (round(x * 1.46) + row * 3) % 11
            height = rng.uniform(0.717, 0.781)
            theta = rng.uniform(-0.207, 0.229)
            actor = Performer(
                "deck", seed, height, rng.uniform(0.0, tau), x, 1 if (i + row) % 3 else -1
            )
            location = T(x + rng.uniform(-0.071, 0.071), BASE + row * RISE, 0.5 * d + 0.366)
            yield actor, location @ Y(-pi * 0.5 + theta) @ S(height)


def animate(a, t):
    wave = np.sin((4.184 + 0.413 * np.sin(a.seed)) * t + a.phase)
    breath = np.sin(1.621 * t + 0.817 * a.phase)
    scan = np.tanh(0.967 * (t - 0.073 * a.x))
    m = standing(
        a,
        t,
        pitch=-0.046 + 0.036 * breath,
        turn=0.103 * scan + 0.049 * breath,
        nod=0.037 * wave - 0.136,
        glance=0.374 * scan + 0.089 * breath,
        lean=0.071 * breath,
        breath=0.004 * wave,
        height=0.848 + 0.011 * wave,
        sway=0.021 * wave,
    )
    for k in (-1, 1):
        if k == a.attitude and a.seed % 5 < 3:
            hand = xyz(0.227 + 0.036 * wave, 1.591 + 0.071 * wave, k * (0.281 + 0.066 * breath))
            unladen(
                m,
                k,
                hand,
                v([0.17, -0.37, k * 0.83]),
                v([0.013, 0.071, 0.93 * k]),
                xyz(0.111 + 0.19 * wave, 1.0, k * (0.417 * wave)),
                0.391,
            )
        elif a.seed % 3 or k != a.attitude:
            unladen(
                m,
                k,
                xyz(0.089 + 0.041 * wave, 0.879 + 0.033 * breath, k * (0.267 + 0.02 * wave)),
                v([-0.713, -0.12, 0.277 * k]),
                v([1.0, 0.139, 0.091 * k]),
            )
        else:
            unladen(
                m,
                k,
                xyz(0.236, 1.163 + 0.021 * wave, 0.13 * k),
                v([-0.19, -0.783, 0.711 * k]),
                v([0.031, 1.0, 0.112 * k]),
                v([0.174, 0.33, -0.91 * k]),
                0.611,
            )
    return m


@lru_cache(maxsize=12)
def outfit(seed):
    a = Performer("deck", seed)
    suit = Clothes(a, 3)
    dress = seed % 2
    body = "shawl" if dress else "felt" if seed % 3 else "navy"
    trimcolor = ("pale", "wine", "indigo", "cream")[seed % 4]
    suit.put("winter", bare(a, 3, covered=True, grip=False), None)
    suit.coat(body, trimcolor, 0.754)
    suit.shoulders(body, trimcolor)
    if dress:
        skirt = shell(
            [
                (0.059, 0.244, 0.261, 0.266),
                (0.147, 0.227, 0.246, 0.246),
                (0.518, 0.196, 0.197, 0.229),
                (0.777, 0.191, 0.184, 0.217),
                (0.957, 0.174, 0.159, 0.219),
            ],
            11,
            0.0096,
            seed,
            0.024,
        )
        suit.put(body, wrap(skirt, 0.169, 0.829, TASSEL, PELVIS), None)
        suit.put(trimcolor, trim(skirt, 11, 1, 0.013), TASSEL)
        for k, j in ((1, 0), (-1, OTHER)):
            for layer in shoe(k, 3, j):
                suit.put("hide", layer, None)
    else:
        suit.legs("cloak", "hide")
    suit.bead("hair", (0.021, 1.57, 0.0), (0.108, 0.134, 0.097), n=8)
    hat = ("ochre" if seed % 3 else "pale") if dress else ("cream" if seed % 3 else "pitch")
    radius = 0.214 if dress else 0.156
    suit.put(hat, drum(11, 0).place(T(0.034, 1.629, 0.0) @ S(radius, 0.027, radius)))
    suit.put(hat, drum(11, 0).place(T(0.018, 1.694, 0.0) @ S(0.124, 0.139, 0.133)))
    suit.put(
        "wine" if dress else "band",
        drum(11, 0).place(T(0.018, 1.667, 0.0) @ S(0.129, 0.036, 0.136)),
    )
    for k in (-1, 1):
        suit.line(
            trimcolor,
            [[0.039, 1.41, 0.108 * k], [0.162, 1.299, 0.087 * k], [0.173, 1.17, 0.071 * k]],
            [0.043, 0.031, 0.017],
            CHEST,
            5,
        )
    return suit.materialize(6)

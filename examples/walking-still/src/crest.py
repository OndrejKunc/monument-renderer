"""One ridge, two ages.

The mountains and traveller stay in place as the cliff unrolls into a river
valley. Both costumes look out over exactly the same moving ground, fires,
buildings, lighting and weather. Everything is measured from the first metre
of the settled path. Never sample either era as an image.
"""

from copy import copy
from functools import lru_cache

import numpy as np
from monument.geometry import ball, mat, surface
from monument.space import I, T, mix, sat, series, smooth, v

import dawn
import history
from earthwork import land_height, noise, reeds, step, stones
from valley import valley
from crest_eagle import raptor
from history_fields import cooking_fires, fields, terrain
from score import BY_NAME, ENDS, travel


START = BY_NAME["fields"].time
OFFSET = travel(START) - travel(BY_NAME["summit"].time)


def heights(x, z):
    """Two elevations per survey point. Near the track both curves are flat.

    Pin the first eleven metres of grit and shale to the old summit, even
    after the new banks open out below it. The abrasion at the cliff rim is
    sampled on the original earthwork lattice in its original coordinates.
    """
    u = x + OFFSET
    base = land_height(np.minimum(u, 13.36), np.clip(z, -3.09, 3.09), "summit")
    residual = noise(x * 0.72, z * 0.68, 34) * 0.44 + noise(x * 0.22, z * 0.51, 94) * 0.64
    drop = np.hypot(np.maximum(x - 1.74, 0), np.maximum(np.abs(z) - 2.94, 0))
    base = np.maximum(base, -6.33 + residual)
    foot = terrain(x / 0.529, z / 0.529) * 0.529
    stone = step(1.63, 0.78, x) * step(3.57, 2.92, np.abs(z))
    foothold = np.maximum(base, foot - 0.047)
    foot += stone * (foothold - foot)
    foot -= 28.0 * step(37.0, 47.0, -z) + 32.0 * step(48.0, 61.0, x)
    level = step(0.41, 0.21, np.abs(z))
    foot += level * (-0.003 - foot)
    base += level * (-0.003 - base) * step(1.26, 0.89, x)
    return foot, base - drop * (0.96 + 0.034 * residual)


@lru_cache(maxsize=2)
def outcrop(draft):
    # Centimetre spacing near the feet and the break in the cliff. A coarser
    # grid beyond the palms still resolves the pools of individual firelight.
    d = 0.66 if draft else 1.0

    def axis(pieces):
        return np.concatenate([np.linspace(a, b, int(n * d), endpoint=False) for a, b, n in pieces])

    xx = axis([(-36, -13, 61), (-13, 6, 425), (6, 18, 123), (18, 62, 177)])
    zz = axis([(15, 3, 54), (3, -3.5, 194), (-3.5, -17, 114), (-17, -48, 147)])
    x, z = np.meshgrid(xx, zz)
    bank, cliff = heights(x, z)
    mesh = surface(x, bank, z)
    mesh.data[:, 6] = cliff.ravel()
    return mesh


def banks(s, tree, sparks):
    # The second UV and ambient slots address the closest hearth. The shader
    # computes rock occlusion from the actual slope of the deforming strata.
    sheet = outcrop(s.small)
    dist, ids = tree.query(sheet.data[:, [0, 2]] / 0.529)
    sheet.data[:, 7] = sparks[ids, 4]
    sheet.data[:, 8] = dist
    s.add(sheet, I, mat("826044", 0.014, 0.79, wear=0.28, kind=431))


def kindling(s):
    """Wind-blown ash rides the lip of the moving earth out to both banks."""
    rng = np.random.default_rng(6928)
    n = 6481
    r = rng.uniform(0.26, 4.93, n) ** 2
    a = rng.uniform(-0.72, 2.44, n)
    x = r * np.cos(a) + 1.21
    z = -r * np.sin(a) - 1.6
    end, start = heights(x, z)
    width = rng.uniform(0.003, 0.0143, n) * (1.0 + r * 0.039)
    size = np.c_[width, width * rng.uniform(0.91, 2.47, n), width]
    motion = np.c_[start, rng.normal(0.0, 0.092, n), rng.uniform(0.37, 1.58, n), rng.random(n)]
    s.add(
        ball(4, 2),
        series(np.c_[x, end, z], size),
        mat("ff9324", 0.024, 0.67, 8.86, 0.0, 432),
        extra=motion,
    )


def build(s, name):
    with s.scope(T(-OFFSET)):
        valley(s)
        stones(s, "summit", -3.0, 11.76, 1440)
        reeds(s, "summit", -4.0, 11.69, 31100)
    fields(s, banks, heights)
    kindling(s)
    if name == "summit":
        raptor(s)


def rig(c):
    # Keep plate identity intact for wardrobe logic. The ground, including
    # every procedural motion on it, has one origin for the entire shot.
    c.local = c.t - START
    c.distance = c.travel - travel(START)
    c.u = sat(c.local / (ENDS["fields"] - START))
    c.aux[0] = (c.distance, c.step, START, ENDS["fields"])
    summit = copy(c)
    summit.name = "summit"
    summit.light = list(c.light)
    summit.aux = c.aux.copy()
    dawn.rig(summit)
    name = c.name
    c.name = "fields"
    history.rig(c)
    c.name = name
    # Move the key and exposure continuously through a single blue hour.
    u = smooth(49.16, 52.38, c.t)
    c.probe = (5, *mix(v(summit.probe[1:]), v(c.probe[1:]), u))
    for key in ("sun", "sky", "horizon", "key", "fog", "shadow"):
        setattr(c, key, mix(v(getattr(summit, key)), v(getattr(c, key)), u))
    for key in (
        "sunSize",
        "density",
        "ambient",
        "env",
        "exposure",
        "cloud",
        "stars",
        "dust",
        "rays",
        "contrast",
        "reflections",
        "grit",
        "glow",
        "vignette",
        "bloom",
        "penumbra",
    ):
        setattr(c, key, mix(getattr(summit, key), getattr(c, key), u))
    for k in (2, 3):
        c.light[k] = tuple(mix(v(summit.light[k]), v(c.light[k]), u))
    c.aux[1, 1] = summit.aux[1, 0]
    c.aux[1, 2] = u
    # Keep the air beneath the foothold transparent until the tilled
    # terraces physically cover the village lights in the gorge.
    c.density = mix(summit.density, c.density, smooth(51.14, 53.58, c.t))
    blue = smooth(48.94, 50.83, c.t) * smooth(53.42, 52.13, c.t)
    c.fog *= 1.0 - 0.56 * blue
    c.stars *= 1.0 - 0.48 * blue
    gust = smooth(49.16, 50.41, c.t) * smooth(52.29, 50.69, c.t)
    c.lamp(4, (1.08 + 1.86 * (c.t - 50.41), 1.11, -0.71), v([1.51, 0.426, 0.073]) * gust, 0.751)
    # Sun in the windward fur as the crane clears his shoulder.
    edge = smooth(42.58, 43.89, c.t) * smooth(49.73, 48.02, c.t)
    if edge > 0.0:
        c.lamp(1, (0.141, 1.763, -0.526), v([1.116, 0.583, 0.181]) * edge, 0.273)
        original = v(c.light[2])
        c.lamp(2, (-0.584, 1.61, 0.737), (0.317, 0.347, 0.521), 0.568)
        c.light[2] = tuple(mix(original, v(c.light[2]), edge))
    c.aux[5] = cooking_fires()
    # Reflect the first strip of sunlight into the shadow on his hat and coat.
    edge = smooth(51.37, 52.52, c.t) * smooth(56.48, 54.02, c.t)
    if edge > 0.0:
        c.lamp(1, (0.664, 2.537, -0.829), v([3.116, 1.451, 0.516]) * edge, 0.438)
    shoulder = smooth(48.88, 50.12, c.t) * smooth(54.81, 52.36, c.t)
    c.lamp(5, (-0.41, 2.41, -0.89), v([0.613, 0.879, 1.71]) * shoulder, 0.71)

"""Two kingdoms on the same road, with the time of each indivisible stone.

Geometry is tagged before batch packing. The same transform is evaluated in
the shadow and colour passes so the new palace shadows the old paving.
"""

from copy import copy
import numpy as np

from monument.space import T, mix, smooth, v
from score import BY_NAME, ENDS, travel
import history

QUARRY = BY_NAME["nile"].time
COURT = BY_NAME["silk"].time
DELTA = travel(COURT) - travel(QUARRY)


def local_frame(c, name):
    """Supply the local clock expected by a chariot, pulley or footman."""
    q = copy(c)
    q.name = name
    q.begin = BY_NAME[name].time
    q.end = ENDS[name]
    q.local = c.t - q.begin
    q.distance = c.travel - travel(q.begin)
    q.u = min(1.0, max(0.0, q.local / (q.end - q.begin)))
    return q


def build(s, name):
    from history_nile import nile
    from history_courts import silk

    for incoming, age, origin, constructor in (
        (False, "nile", 0.0, nile),
        (True, "silk", DELTA, silk),
    ):
        start = len(s.items)
        with s.scope(T(origin)):
            base = len(s.transforms)
            constructor(s)
        for i in range(base, len(s.transforms)):
            parent, fn = s.transforms[i]
            if callable(fn):
                s.transforms[i] = (parent, lambda c, fn=fn, age=age: fn(local_frame(c, age)))
        for i in range(start, len(s.items)):
            mesh, m, material, parent, extra = s.items[i]
            params = np.asarray(material, dtype="f").copy()
            if not incoming and np.isin(params[..., 11], (-83.0, -84.0, -85.0)).all():
                continue
            if np.any(params[..., 11] != 0.0):
                raise ValueError("Object already owns its fourth shader parameter")
            code = 82.0 if incoming else 81.0
            params[..., 11] = -code
            s.items[i] = (mesh, m, params, parent, extra)
    history.passing_standard(s)


def rig(c):
    era = []
    for name in ("nile", "silk"):
        q = local_frame(c, name)
        q.light = list(c.light)
        q.aux = c.aux.copy()
        history.rig(q)
        era.append(q)
    before, after = era
    c.distance = before.distance
    c.local = before.local
    c.u = before.u
    c.aux[0] = (before.distance, c.step, QUARRY, COURT)
    c.aux[5, 0] = DELTA
    u = smooth(63.94, 65.34, c.t)
    haze = smooth(63.78, 64.57, c.t) * smooth(65.54, 64.64, c.t)
    for key in ("sun", "sky", "horizon", "key", "fog", "shadow"):
        setattr(c, key, mix(v(getattr(before, key)), v(getattr(after, key)), u))
    # The key arcs above the roof before the silk standards pick it up.
    c.sun[1] += 0.444 * haze
    c.probe = (4, *mix(v(before.probe[1:]), v(after.probe[1:]), u))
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
        setattr(c, key, mix(getattr(before, key), getattr(after, key), u))
    # A higher, cooler layer of clear air between the dust and the cap.
    clear = smooth(60.05, 61.77, c.t) * smooth(64.42, 63.18, c.t)
    c.density *= 1.0 - 0.32 * clear
    c.fog = mix(c.fog, v([0.561, 0.424, 0.357]), 0.54 * clear)
    c.density += 0.033 * haze
    c.dust += 0.147 * haze
    c.rays += 0.153 * haze
    c.fog = mix(c.fog, v([0.846, 0.48, 0.201]), haze * 0.573)
    for k in range(2, 6):
        c.light[k] = tuple(mix(v(before.light[k]), v(after.light[k]), u))

"""One street, promenade, bridge and mirror; the same travelling coordinate.

A handle is useful for production batching. Take one finished exposure
across a batch boundary. All motion is staged upstream in the world.
"""

from monument.space import T, mix, smooth, v


def join(a, b, name, phase):
    # Stay with the landing until the wildflowers cover the final deck.
    # Handoff just before the lagged shadow starts to move at 133.32.
    cut = 0.55 if name == "meadow" else 0.50
    return a if phase < cut else b


def rise(first, last, drop, depart=132.18, exit=133.32):
    """Lower the base of a rigid structure below the valley before its cue."""

    def frame(c):
        lower = smooth(last, first, c.t) + smooth(depart, exit, c.t)
        return T(y=-drop * lower)

    return frame


def mark(s, first, batch):
    """Reserve .w of these materials for the moving street and metalwork."""
    for i in range(first, len(s.items)):
        mesh, local, surf, group, extra = s.items[i]
        metal = v(surf).copy()
        metal[..., 11] = batch
        s.items[i] = mesh, local, metal, group, extra


def daylight(c, destination, amount):
    """One lighting rig shared by adjacent sets. The pupil stays on the actor."""
    for item in ("sun", "key", "sky", "horizon", "fog", "shadow"):
        setattr(c, item, mix(v(getattr(c, item)), v(getattr(destination, item)), amount))
    for item in (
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
        "bounce",
    ):
        setattr(c, item, mix(getattr(c, item), getattr(destination, item), amount))
    for k in range(2, 6):
        c.light[k] = tuple(mix(v(c.light[k]), v(destination.light[k]), amount))
    a, b = c.probe, destination.probe
    # Change lighting probes only at zero energy.
    if amount < 0.5:
        c.probe = (a[0], *(v(a[1:]) * smooth(0.50, 0.33, amount)))
    else:
        c.probe = (b[0], *(v(b[1:]) * smooth(0.5, 0.67, amount)))

"""A sun match from the curvature of Earth to the gold visor of a European EVA suit."""

from eva_camera import *
import eva_shell


def build(small=False, suit=True, station=True, *, earth=True):
    s = Scene(small)
    if earth:
        terra.install(s)
    root = s.group(BAY)
    s.under(root)
    if station:
        import kepler

        kepler.install(s)
    s.under(root)
    swing = s.group(lambda c: stance(c.t))
    s.under(swing)
    if suit:
        import evasuit

        evasuit.install(s)
    s.under(swing)
    eva_shell.install(s)
    # Components made independently in work-bay space can reset their parent.
    s.transforms[2:] = [(p or root, m) for p, m in s.transforms[2:]]
    s.items = [(mesh, m, coat, p or root, extra) for mesh, m, coat, p, extra in s.items]
    s.under(0)
    return s


cut_ad = (
    [
        Shot(GATE, "goldglass", build, camera, 16, 0.339),
        Shot(FACE, "outpost", build, camera, 15, 0.439),
        Shot(PATCH, "insignia", build, camera, 16, 0.387),
    ],
    END,
)

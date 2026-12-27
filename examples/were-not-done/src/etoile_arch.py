"""The observation terrace, memorial and assembled Paris monument."""

from etoile_stone import *


def terrace(s, level):
    # A safety grille, bronze map tables, sight lines and the two stair wells.
    deck = T(y=48.311)
    dress(s, deck, (0.0, 0.049, 0.0), (42.317, 0.107, 19.711), TILE)
    dress(s, deck, (0.0, 0.103, 0.0), (32.911, 0.083, 12.181), SHELL)
    for m, w in ((FACES, 42.117), (FLANKS, 19.443)):
        frames = deck @ m @ T(z=-1.173)
        dress(s, frames, (0.0, 0.097, 0.0), (w, 0.197, 0.391), RECESS)
        dress(s, frames, (0.0, 0.21, 0.0), (w, 0.097, 0.243), PEWTER)
        x = np.linspace(-w / 2.0, w / 2.0, round(w / 0.149))
        q = place(frames, series(np.c_[x, x * 0 + 0.834, x * 0]))
        dress(s, q, (0.0, 0.0, 0.0), (0.043, 1.317, 0.061), PEWTER)
        x = np.linspace(-w / 2.0, w / 2.0, round(w / 1.557))
        q = place(frames, series(np.c_[x, x * 0.0, x * 0.0 + 0.057]))
        dress(s, q, (0.0, 0.813, 0.0), (0.086, 1.343, 0.117), RIVET)
        dress(s, q, (0.0, 0.391, 0.0), (0.121, 0.391, 0.179), PEWTER)
        panels = place(frames, [T(x=k * w * 0.267) for k in (-1, 1)])
        for k in (-1, 1):
            dress(s, panels, (1.631 * k, 0.391, -1.081), (0.193, 0.664, 0.337), RIVET)
        q = panels @ T(0.0, 0.813, -1.021) @ X(-0.331)
        dress(s, q, (0.0, 0.0, 0.0), (4.217, 0.129, 0.711), PEWTER, 0.021)
        dress(s, q, (0.0, 0.077, 0.0), (4.073, 0.024, 0.597), RIVET)
        # Recessed amber running lights throw a thin continuous reflection
        # on the grille rather than a luminous outline at the skyline.
        dress(s, frames, (0.0, 0.207, -0.129), (w - 0.11, 0.037, 0.033), HOT)
    stairs = deck @ v([T(-13.457, 0.0, 2.073), T(13.457, 0.0, -2.073) @ Y(pi)])
    dress(s, stairs, (0.0, 0.351, 0.0), (4.611, 0.629, 4.117), RECESS)
    dress(s, stairs, (0.0, 0.693, 0.0), (4.811, 0.097, 4.307), PEWTER)
    dress(s, stairs, (0.0, 0.751, 0.0), (4.161, 0.04, 3.911), RIVET)
    for k in (-1, 1):
        dress(s, stairs, (k * 2.091, 0.877, 0.0), (0.127, 0.419, 4.11), SHELL)
        rods(s, stairs, (2.091 * k, 1.147, -2.061), (2.091 * k, 1.147, 2.061), 0.041, PEWTER)
    for j in range(10):
        dress(s, stairs, (0.0, 0.793, (j - 4.5) * 0.371), (3.817, 0.043, 0.249), PEWTER)
    # Temporary bronze compass rose, laid flush with the paving. Pale
    # dashes around the arc mark the bearings of the avenues below.
    edge = mat("ffbb59", 0.417, 0.431, 1.411, 0.071)
    onyx = mat("283650", 0.413, 0.547, 0.0, 0.117, 273)
    s.add(drum(96, 0.0), deck @ T(y=0.154) @ S(5.357, 0.019, 5.357), onyx)
    for r, w, paint in (
        (5.29, 0.19, edge),
        (4.73, 0.19, LEAF),
        (3.727, 0.211, RIVET),
        (0.617, 0.127, edge),
    ):
        s.add(wheel(1.0 - w / r, 96), deck @ T(y=0.171) @ S(r, 0.016, r), paint)
    dial = deck @ around(12)
    ext = dial @ T(y=0.183)
    p = v(
        [
            [-0.519, 0.0, 1.017],
            [0.0, 0.0, 4.311],
            [0.0, 0.0, 0.347],
            [0.0, 0.0, 0.347],
            [0.0, 0.0, 4.311],
            [0.519, 0.0, 1.017],
        ]
    )
    faces = np.arange(6).reshape(2, 3)
    s.add(Shape(p[:3], faces[:1]), ext, edge)
    s.add(Shape(p[3:], faces[:1]), ext, LEAF)
    dress(s, dial, (0.0, 0.177, 4.647), (0.171, 0.021, 0.677), edge)
    for w, d in ((41.113, 18.677), (37.961, 15.367)):
        rectband(s, deck, w, d, [(0.157, 0.0), (0.171, 0.077), (0.171, 0.194)], edge)
    for k in (-1, 1):
        dress(s, stairs, (k * 2.091, 0.883, 0.0), (0.069, 0.409, 3.713), edge)
    dress(s, stairs, (0.0, 0.767, 0.0), (3.943, 0.069, 3.917), RIVET)
    if level == 0:
        return
    # Telescopes round the viewing platform.
    points = v([(14.0, 8.0), (-14.0, -8.0), (-16.0, 8.0), (16.0, -8.0), (19.0, 2.0), (-19.0, -2.0)])
    view = deck @ series(
        np.c_[points[:, 0], np.zeros(len(points)), points[:, 1]],
        1.0,
        np.arctan2(points[:, 0], points[:, 1]),
    )
    s.add(drum(10), view @ T(y=0.819) @ S(0.117, 1.307, 0.117), PEWTER)
    s.add(drum(10), view @ T(y=0.177) @ S(0.213, 0.121, 0.213), RIVET)
    s.add(drum(12), view @ T(0.0, 1.468, 0.0) @ X(1.81) @ S(0.138, 0.617, 0.138), RIVET)
    s.add(drum(12), view @ T(0.0, 1.411, 0.257) @ X(1.81) @ S(0.171, 0.111, 0.171), PEWTER)


def memorial(s, level):
    # Bronze brazier above the Tomb of the Unknown Soldier. Lamps and the
    # circular guard stones mark the boundary of the quiet central precinct.
    m = T(0.0, 0.0, 5.741)
    dress(s, m, (0.0, 0.033, 0.0), (2.677, 0.067, 4.061), UMBER, 0.013)
    dress(s, m, (0.0, 0.081, 0.0), (2.537, 0.06, 3.937), BEDS, 0.021)
    dress(s, m, (0.0, 0.114, 0.091), (2.31, 0.043, 3.573), RECESS, 0.014)
    disk = m @ T(0.0, 0.137, -2.981)
    s.add(drum(36, 0.027), disk @ S(1.247, 0.273, 1.247), RIVET)
    s.add(drum(36, 0.0), disk @ T(y=0.127) @ S(1.133, 0.139, 1.133), PEWTER)
    s.add(wheel(0.661, 44), disk @ T(y=0.177) @ S(0.697, 0.119, 0.697), LEAF)
    s.add(cube(0.0), disk @ around(32) @ T(0.0, 0.226, 0.903) @ S(0.053, 0.081, 0.543), LEAF)
    if level < 2:
        s.add(
            ball(11, 7),
            disk @ T(0.0, 0.381, 0.0) @ S(0.187, 0.327, 0.164),
            mat("ffb627", 0.11, 0.361, 7.36, 0.017, 274),
        )
        # Ropes hang between the hand rails on each side.
        posts = place(
            m, [T(1.887 * a, 0.0, b) for a in (-1, 1) for b in (-3.937, -2.061, -0.19, 1.691)]
        )
        s.add(drum(9, 0.0), posts @ T(y=0.341) @ S(0.031, 0.687, 0.031), PEWTER)
        s.add(ball(7, 4), posts @ T(y=0.709) @ S(0.051), RIVET)
        t = np.linspace(0.0, 1.0, 11)
        chain = ribbon(np.c_[t * 0, 0.647 - 0.131 * np.sin(t * pi), t * 1.873], 0.016, 6)
        for k in (-1, 1):
            s.add(chain, place(m, [T(k * 1.887, 0.0, b) for b in (-3.937, -2.061, -0.19)]), RIVET)

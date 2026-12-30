"""An operating stone yard, with motions expressed in workpiece coordinates.

The point stays on the marble. The hammer face meets the other end of the
iron, independently of the shape of the man's arm. The second mason puts
his weight behind a rubbing stone. Aloft a tackle crew pulls hand over hand.
"""

from math import pi, tau

import numpy as np
from monument.geometry import Shape, ball, cube, drum, gridcols, mat, ribbon, rim
from monument.space import I, S, T, X, Y, Z, series, unit, v

from history_cast import bare
from history_craft import carrara, iron, oak, shard, timber, wood
from history_garb import Clothes
from history_irons import CAP, FACE, MALLET, TIP, chisel, mallet
from history_motion import OTHER, WEAPON, Company, Performer, place, point, ramp, xyz
from history_people import frame_y, loaded, standing

BLOCK = T(-0.526, 1.233, -3.74) @ Y(-0.237)
FACE_TURN = 0.706
QUOIN = Performer("stone", 87, 1.051, 0.137)
RUBBER = Performer("rub", 72, 0.998, 0.571)
CUT = v([0.713, 1.086, -0.194])
STONE = (
    BLOCK
    @ T(-0.829, CUT[1] * QUOIN.scale - 1.237, 1.1455)
    @ Y(FACE_TURN)
    @ S(QUOIN.scale)
    @ T(-CUT)
)
NORMAL = Y(-FACE_TURN)[:3, 2]
LAMP = point(BLOCK, v([-0.211, -0.641, 1.346]))
BENCH = T(6.217, 0.489, -3.417) @ Y(-0.323)
LEVEL = (1.0195 + 0.004) / RUBBER.scale
TABLE = BENCH @ T(-1.2, -0.493, 0.03) @ S(RUBBER.scale)
BRIDGE = 0.196
CYCLE = 1.127


def stroke(a, t):
    """Slowly gather the hammer, then snap down. The main and secondary
    impacts alternate in force while the iron advances along the guide."""
    cycle = t * CYCLE + a.phase
    h = cycle % 1.0
    amount = 0.964 + 0.136 * np.sin(0.39 + np.floor(cycle) * 2.617)
    gather = ramp(0.129, 0.691, h) ** 1.213
    hit = np.minimum(1.0, np.maximum(0.0, (h - 0.687) / 0.313))
    back = amount * (gather - hit**2.156) + 0.127 * np.sin(pi * np.minimum(1.0, h / 0.173)) ** 2
    chip = np.exp(-(((h - 0.043) / 0.043) ** 2)) * ramp(0.0, 0.034, h)
    return back, chip


def carver(a, t):
    lift, knock = stroke(a, t)
    breath = np.sin(t * 1.771 + a.seed)
    turn = 0.051 - 0.246 * lift + 0.027 * breath
    m = standing(
        a,
        t,
        pitch=-0.338 + 0.147 * lift - 0.045 * knock,
        turn=turn,
        nod=-0.247 - 0.076 * lift + 0.037 * knock,
        glance=0.336 + 0.16 * lift + 0.016 * breath,
        lean=0.063 + 0.029 * lift,
        shift=0.049 - 0.044 * lift,
        sway=-0.041 + 0.069 * lift,
        height=0.853 - 0.011 * knock + 0.009 * lift,
        rock=-0.021 + 0.037 * lift,
        breath=0.003 * breath,
    )
    point0 = CUT + xyz(0.0, 0.017 * np.sin(1.31 * t) - 0.003 * knock, 0.0) + 0.00058 * NORMAL
    # The width of the ground lip is tangent to the wall.
    d = unit(xyz(-0.408 + 0.019 * breath, 0.723 + 0.031 * lift - 0.023 * knock, 0.576))
    tool = frame_y(-d, np.cross(d, NORMAL))
    grip = point0 + d * TIP
    m[:, WEAPON + OTHER] = place(v([0.0, 0.0, 0.0]), grip, tool)
    loaded(m, -1, grip, d, v([-0.131, -0.813, -0.686]))
    # At zero backswing the flat striking end of the mallet is exactly
    # one FACE from its centre, square against the back of the chisel.
    stop = grip + d * CAP
    at_rest = frame_y(d, v([0.013, 0.51, -0.873]))[:, :, 0]
    c, s = np.cos(lift)[:, None], np.sin(lift)[:, None]
    along = d * c - at_rest * s
    handle = at_rest * c + d * s
    center = stop + d * FACE + 0.478 * (handle - at_rest)
    hold = center - handle * MALLET
    m[:, WEAPON] = place(v([0.0, 0.0, 0.0]), hold, frame_y(handle, along))
    loaded(m, 1, hold, handle, v([-0.381, -0.852, 0.481]))
    return m


def polisher(a, t):
    beat = 4.41 * t + tau * a.phase + 0.179 * np.sin(1.48 * t)
    draw = np.sin(beat)
    push = np.cos(beat)
    m = standing(
        a,
        t,
        pitch=-0.491 - 0.091 * draw - 0.019 * push,
        turn=0.037 * push - 0.048,
        nod=0.041 - 0.084 * draw + 0.013 * np.sin(1.18 * t),
        glance=0.036 + 0.063 * np.sin(t),
        lean=0.079 * push,
        shift=0.061 + 0.046 * draw,
        sway=0.033 * push,
        height=0.852 - 0.019 * draw + 0.004 * push,
        rock=0.021 * draw,
        breath=0.006 * push,
    )
    base = xyz(0.711 + 0.074 * draw, LEVEL, 0.027 * push)
    m[:, WEAPON] = place(v([0.0, 0.0, 0.0]), base, I[:3, :3])
    for k in (-1, 1):
        loaded(
            m,
            k,
            base + v([0.0, BRIDGE, 0.093 * k]),
            v([0.0, 0.0, -k]),
            v([-0.173, -0.71, 0.443 * k]),
        )
    return m


def tackle(a, t):
    cycle = 0.696 * t + a.phase
    wave = np.sin(2 * tau * cycle + 0.27)
    pulse = np.cos(tau * cycle)
    m = standing(
        a,
        t,
        pitch=-0.158 + 0.067 * wave,
        turn=0.117 * pulse,
        nod=0.034 - 0.189 * wave,
        glance=-0.127 + 0.137 * pulse,
        lean=0.039 * pulse,
        shift=0.013 - 0.036 * wave,
        sway=0.029 * pulse,
        height=0.829 + 0.038 * wave,
        rock=0.033 * pulse,
    )
    for k in (-1, 1):
        h = (cycle + 0.25 * (1.0 - k)) % 1.0
        release = np.sin(pi * ramp(0.53, 0.978, h))
        level = 1.371 - 0.376 * ramp(0.0, 0.56, h) + 0.376 * ramp(0.56, 1.0, h)
        grip = xyz(0.356 - 0.066 * release, level, 0.089 * k * release)
        loaded(m, k, grip, v([0.0, 1.0, 0.0]), v([-0.361, -0.784, 0.527 * k]))
    return m


def animate(a, t):
    return {"stone": carver, "rub": polisher, "lift": tackle}[a.role](a, np.asarray(t, dtype="f"))


class Mason(Clothes):
    def outfit(self):
        role = self.actor.role
        self.put("skin", bare(self.actor, self.lod, covered=True), None)
        self.face()
        body, cap, leather = {
            "stone": ("cream", "madder", "clay"),
            "rub": ("shawl", "linen", "band"),
            "lift": (
                "linen" if self.seed % 3 else "cloak",
                "ochre" if self.seed % 2 else "madder",
                "band",
            ),
        }[role]
        self.legs("cloak" if self.seed % 3 else "felt", puttee=role == "stone")
        self.coat(body, body)
        self.shoulders(body, "linen", True)
        self.apron(leather)
        self.belt("hide", "bronze")
        self.bonnet(cap, "band" if role == "stone" else "cream", role == "stone")
        if role == "stone":
            for k, mesh in chisel(False):
                self.put(k, mesh, WEAPON + OTHER)
            for k, mesh in mallet(True):
                self.put(k, mesh, WEAPON)
        elif role == "rub":
            # A sandstone dresser with a banded block and a cross grip.
            self.put("sand", cube(0.041, 2).place(T(y=0.023) @ S(0.214, 0.046, 0.289)), WEAPON)
            self.put("shaft", cube(0.067, 2).place(T(y=0.053) @ S(0.205, 0.031, 0.284)), WEAPON)
            self.put(
                "lacing",
                drum(16, 0.079).place(T(y=BRIDGE) @ X(pi / 2) @ S(0.014, 0.336, 0.014)),
                WEAPON,
            )
            for k in (-1, 1):
                self.put(
                    "shaft",
                    cube(0.113, 2).place(T(0.0, 0.13, 0.159 * k) @ S(0.051, 0.176, 0.023)),
                    WEAPON,
                )
                self.bead("bronze", (0.0, BRIDGE, 0.17 * k), (0.011, 0.011, 0.007), WEAPON)
                self.line(
                    "band",
                    [
                        (0.097, 0.037, 0.119 * k),
                        (0.101, 0.057, 0.12 * k),
                        (0.0, 0.072, 0.126 * k),
                        (-0.101, 0.057, 0.12 * k),
                        (-0.097, 0.037, 0.119 * k),
                    ],
                    0.009,
                    WEAPON,
                )
        return self.materialize(5)


def rosette(s, surface):
    """A partially finished wheel in the side of the block. The choir's
    stained-glass pattern starts here, in cut stone, chalk and compass holes."""
    centre = BLOCK @ T(-0.298, -0.083, 1.1455)
    chalk = mat("ece0c8", 0.009, 0.879, wear=0.214)
    stain = mat("574b46", 0.0, 0.883, wear=0.41)
    white = carrara("d3c7b9")
    with s.scope(centre):
        for r, w, h, m in (
            (0.109, 0.021, 0.009, white),
            (0.137, 0.008, 0.003, surface),
            (0.407, 0.016, 0.009, white),
            (0.441, 0.014, 0.0, surface),
            (0.46, 0.005, 0.009, white),
            (0.478, 0.003, 0.001, stain),
            (0.498, 0.0019, 0.001, chalk),
        ):
            s.add(rim(w / r, 87, 9), T(z=h) @ X(pi / 2) @ S(r), m)
        axes = v([Z(i * tau / 12.0) for i in range(12)])
        u = np.linspace(0.0, 1.0, 19)[:, None]
        t = np.linspace(-1.0, 1.0, 13)[None, :]
        outer = np.sin(u * pi) ** 0.731 * (0.049 + 0.039 * u)
        x = outer * t
        y = 0.127 + u * 0.284 + (0.013 - 0.047 * t * t) * np.sin(pi * u)
        z = -0.002 + (0.053 + 0.011 * np.cos(5.1 * t)) * (1.0 - t**2) * np.sin(pi * u) ** 0.47
        leaf = Shape(np.stack((x, y, z), -1), gridcols(t.size, u.size))
        s.add(leaf, axes, white)
        s.add(ribbon(np.c_[x[:, 6], y[:, 6], z[:, 6]], 0.0049, 6), axes, surface)
        s.add(ball(11, 7), axes @ T(0.0, 0.365, 0.039) @ S(0.026, 0.043, 0.018), surface)
        s.add(ball(11, 7), axes @ Z(pi / 12) @ T(0.0, 0.348, 0.0) @ S(0.017, 0.041, 0.016), white)
        s.add(ball(17, 11), T(z=-0.026) @ S(0.112, 0.112, 0.083), white)
        for k in range(2):
            s.add(
                cube(0.0),
                axes @ T(0.0, 0.49, 0.002) @ S(0.003, 0.051, 0.003),
                stain if k else chalk,
            )
            axes = axes @ Z(pi / 12.0)
        # Layout lines near the rough, still uncut left edge.
        for i in range(-6, 7):
            h = 0.116 * i
            s.beam((-0.668, h, 0.001), (-0.519, h + 0.021, 0.001), 0.003, 0.003, stain)
        for i in range(5):
            s.beam(
                (-0.664 + i * 0.034, -0.731, 0.001),
                (-0.636 + i * 0.036, 0.712, 0.001),
                0.0023,
                0.0023,
                chalk,
            )


def fallen_chips(s):
    # The origin lies on the actual cut. Object-space motion in the
    # geometry pass follows the same clock as the backswing.
    hit = point(STONE, CUT) + v([0.003, 0.0, 0.006])
    rng = np.random.default_rng(433)
    for k in range(4):
        n = 15
        mot = np.c_[
            rng.uniform(-0.331, 1.431, n),
            rng.uniform(0.376, 1.71, n),
            rng.uniform(0.541, 1.73, n),
            rng.uniform(0.002, 0.047, n),
        ]
        radius = rng.uniform(0.004, 0.023, n) * (1.0 if k else 1.271)
        roots = series(np.broadcast_to(hit, (n, 3)), radius)
        s.add(shard(171 + k), roots, mat("dacdc1", 0.019, 0.72, wear=0.214, kind=240), extra=mot)


def pulley(s, root, a):
    # Two ends on the same small wheel. Keep the line in the open bay
    # with a suspended sling at the far side, outside the working pose.
    rope = timber("b4966d")
    r = 0.132
    with s.scope(root):
        s.link((0.356, 0.0, 0.0), (0.356, 1.879, 0.0), 0.0141, rope)
        s.cyl((0.356 + r, 1.879, 0.0), r - 0.007, 0.076, oak, X(pi / 2), n=21, b=0.021)
        for k in (-1, 1):
            s.cyl((0.356 + r, 1.879, 0.051 * k), r + 0.011, 0.021, wood, X(pi / 2), n=19)
            s.link((0.356 + r, 1.876, 0.069 * k), (0.356 + r, 2.079, 0.069 * k), 0.023, iron, n=6)
        s.add(rim(0.097, 23, 5), T(0.356 + r, 1.879, 0.0) @ X(pi / 2) @ S(r), rope)
        s.cyl((0.356 + r, 1.879, 0.0), 0.036, 0.189, iron, X(pi / 2), n=11)

        def sling(c):
            h = 0.297 + 0.093 * c.local + 0.024 * np.sin(2 * tau * (0.696 * c.local + a.phase))
            return T(0.356 + 2 * r, h, 0.0)

        def line(c):
            h = sling(c)[1, 3] + 0.265
            return T(0.356 + 2 * r, (h + 1.879) * 0.5, 0.0) @ S(0.013, 1.879 - h, 0.013)

        s.add(drum(7, 0.0), line, rope)
        with s.scope(sling):
            s.box((0.0, 0.0, 0.0), (0.231, 0.171, 0.312), carrara("b1a69a"), 0.037)
            for u in (-1, 1):
                s.link((0.0, 0.263, 0.0), (0.121 * u, 0.091, 0.0), 0.012, rope, n=6)
                s.link((0.121 * u, 0.091, 0.0), (0.121 * u, -0.091, 0.0), 0.012, rope, n=6)
            s.link((-0.121, -0.091, 0.0), (0.121, -0.091, 0.0), 0.012, rope, n=6)


def crew(s, bays, surface):
    company = Company(stage="marble", animate=animate, rate=60)
    for a, root in ((QUOIN, STONE), (RUBBER, TABLE)):
        company.add(s, a, root, Mason(a, 1 if s.small else 0).outfit(), True)
    rosette(s, surface)
    moulding(s, surface)
    fallen_chips(s)
    for i, (bay, slot, level, flip) in enumerate(
        (
            (0, 1, 1, False),
            (0, 0, 2, True),
            (1, 0, 1, True),
            (1, 1, 2, False),
            (2, 1, 1, True),
            (2, 2, 0, False),
        )
    ):
        a = Performer("lift", 21 + i * 7, 0.941, 0.137 + i * 0.347)
        x = 1.683 * slot + (1.232 if flip else 0.443)
        y = 2.187 * level - 0.011 if level else -0.004
        root = bays[bay] @ T(x, y, -0.566) @ Y(pi * int(flip)) @ S(a.scale)
        company.add(s, a, root, Mason(a, 1 if i < 4 and not s.small else 2).outfit())
        pulley(s, root, a)
    company.bind(s)


def moulding(s, surface):
    """Compass layout and fluted rails on the slab being polished."""
    charcoal = mat("675046", 0.013, 0.771, wear=0.253)
    chalk = mat("cdc0aa", 0.019, 0.817)
    with s.scope(BENCH):
        for y in (-0.351, -0.309, 0.309, 0.341, 0.367):
            s.box((0.0, y, 0.509), (1.376, 0.009, 0.006), charcoal, 0.0)
        for k in (-1, 1):
            s.add(cube(0.113, 2), T(0.0, 0.377 * k, 0.51) @ S(1.347, 0.052, 0.045), surface)
            s.link((-0.667, k * 0.414, 0.51), (0.667, k * 0.414, 0.51), 0.019, surface)
        for x in np.linspace(-0.527, 0.527, 7):
            s.box((x, 0.0, 0.509), (0.004, 0.586, 0.005), chalk, 0.0)
            s.add(rim(0.113, 25, 5), T(x, 0.0, 0.514) @ X(pi / 2) @ S(0.067, 0.093, 0.239), surface)
            s.add(ball(11, 7), T(x, 0.0, 0.513) @ S(0.037, 0.193, 0.026), surface)
        for i in range(15):
            s.box(
                (-0.583 + 0.083 * i, 0.451, 0.509),
                (0.009, 0.051 + 0.027 * (i % 2), 0.004),
                charcoal,
                0.0,
            )


def toolbench(s, z):
    from history_craft import bronze

    materials = {
        "shaft": timber("9f653a"),
        "band": timber("4a2718"),
        "brass": bronze("d0a562"),
        "tempered": iron,
        "iron": bronze("74665d"),
        "bright": bronze("cdc5bb"),
        "lacing": oak,
    }
    for k in range(4):
        base = T(2.206 + 0.091 * k, 0.936, z - 0.047) @ Y(0.12 + 0.079 * k) @ X(pi / 2) @ Y(0.073)
        for kind, g in chisel(False):
            s.add(g, base, materials[kind])
    for kind, g in mallet(False):
        s.add(g, T(3.256, 0.981, z - 0.141) @ Y(0.337) @ X(pi / 2), materials[kind])

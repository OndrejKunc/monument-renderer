"""Place Charles de Gaulle. Temporary uplights, bollards, chains and apron."""

from etoile import monument
from etoile_banner import DAIS
from etoile_boulevard import *
from etoile_stone import around, rectband, RECESS, LIGHT, HOT

SILVER = mat("8ac7ff", 0.083, 0.277, 6.17, 0.071)
NAVY = mat("1349c1", 0.071, 0.367, 0.0, 0.057, 278, 1.0)
UPLIGHTS = ((-22.731, 20.313), (8.215, 19.711), (19.317, -18.761), (-9.471, -20.47))
SPOTS = (
    (-30.913, -11.417),
    (-26.461, -19.294),
    (-13.31, -28.217),
    (16.741, -27.181),
    (26.461, -19.294),
    (30.813, -8.737),
)
COMETS = [
    (k * (26.217 + 0.837 * j), SQ + 1.236, 6.317 - 3.013 * j) for j in range(5) for k in (-1, 1)
]


def podium(s):
    # A shallow transition from the circular plaza to the rectangular deck.
    for r, y, d, paint in [
        (31.217, 0.164, 0.057, RECESS),
        (30.477, 0.19, 0.073, STONEWAY),
        (29.771, 0.241, 0.077, DAIS_TILE),
        (28.917, 0.306, 0.093, DAIS_TILE),
    ]:
        s.cyl((0.0, y, 0.0), r, d, paint, n=171, b=0.0)
    rectband(
        s,
        I,
        47.763,
        26.714,
        [
            (0.128, 0.743),
            (0.327, 0.743),
            (0.349, 0.321),
            (0.361, 0.314),
            (0.381, 0.076),
            (0.404, 0.031),
            (0.417, 0.0),
        ],
        STONEWAY,
    )
    s.add(cube(0.0), T(y=0.39) @ S(47.763, 0.114, 26.714), DAIS_TILE)
    # Radial joints around the pedestal.
    m = around(72) @ T(0.0, SQ + 0.009, 36.0)
    dress(s, m, (0.0, 0.0, 1.363), (0.029, 0.013, 12.611), BRASS_LINE)
    for r in (31.77, 34.861, 38.364, 45.21):
        s.add(wheel(1.0 - 0.129 / r, 217), T(y=SQ - 0.014) @ S(r, 0.05, r), JOINT)
    # Narrow recessed blue bands, punctuated with bronze clips. Cast
    # onto the same rain-darkened pavement as the stone slabs.
    for r, w in ((38.597, 0.139), (38.934, 0.081), (45.57, 0.173)):
        s.add(wheel(1.0 - w / r, 216), T(y=SQ - 0.003) @ S(r, 0.051, r), NAVY)


def chains(s, level):
    # Paired stone and bronze posts, interrupted at four access points.
    count = 72
    radius = 36.783
    idx = np.arange(count)
    az = idx * tau / count
    access = (idx % 18 >= 2) & (idx % 18 <= 16)
    q = v([Y(angle) @ T(0.0, SQ, radius) for angle in az[access]])
    s.add(
        lathe(
            [
                (0.0, 0.0),
                (0.217, 0.0),
                (0.236, 0.137),
                (0.18, 0.231),
                (0.137, 0.817),
                (0.136, 0.851),
                (0.113, 0.89),
                (0.0, 0.913),
            ],
            14,
        ),
        q,
        RECESS,
    )
    s.add(drum(12), q @ T(y=0.811) @ S(0.16, 0.111, 0.16), PEWTER)
    s.add(ball(8, 5), q @ T(y=0.924) @ S(0.119), RIVET)
    use = access & np.roll(access, -1)
    seg = v([Y(angle) @ T(y=SQ) for angle in az[use]])
    t = np.linspace(0.0, 1.0, 19 if level < 2 else 9)
    h = 0.871 - 0.411 * (4.0 * t * (1.0 - t))
    path = np.c_[radius * np.sin(t * tau / count), h, radius * np.cos(t * tau / count)]
    s.add(ribbon(path, 0.029, 5), seg, PEWTER)
    if level == 0:
        link = place(seg, [T(p) @ Y(a * tau / count) for p, a in zip(path[1:-1:2], t[1:-1:2])])
        s.add(rim(0.216, 6, 3), link @ X(pi * 0.5) @ S(0.046, 0.021, 0.029), RIVET)


def fixtures(s, level):
    lamps = v([T(x, 0.353, z) @ Y(atan2(-x, -z)) for x, z in UPLIGHTS])
    dress(s, lamps, (0.0, 0.147, 0.0), (1.691, 0.293, 1.114), PEWTER, 0.036)
    for k in (-1, 1):
        dress(s, lamps, (k * 0.617, 0.689, 0.0), (0.117, 0.861, 0.197), RIVET)
    housing = lamps @ T(y=0.911) @ X(-0.617)
    dress(s, housing, (0.0, 0.0, 0.0), (1.131, 0.687, 0.681), PEWTER, 0.071)
    dress(s, housing, (0.0, 0.331, 0.0), (1.041, 0.071, 0.597), RIVET)
    dress(s, housing, (0.0, 0.379, 0.0), (0.971, 0.031, 0.514), HOT)
    # Six independent moving heads for the sweep above the cornice.
    ms = v([T(x, SQ, z) for x, z in SPOTS])
    s.add(drum(12), ms @ T(y=0.119) @ S(0.771, 0.237, 0.771), PEWTER)
    s.add(drum(10), ms @ T(y=0.318) @ S(0.553, 0.171, 0.553), RIVET)
    for k in (-1, 1):
        dress(s, ms, (k * 0.393, 0.689, 0.0), (0.121, 0.831, 0.227), PEWTER, 0.041)
    for i, (x, z) in enumerate(SPOTS):

        def wave(c, i=i, x=x, z=z):
            beam = direction(i, c.t)
            shaft = unit(np.cross(beam, v([0.0, 0.0, 1.0])))
            out = T(x, SQ + 0.897, z)
            out[:3, :3] = np.column_stack([shaft, beam, np.cross(shaft, beam)])
            return out

        prev = s.parent
        s.under(s.group(wave))
        s.add(
            lathe(
                [
                    (0.0, -0.331),
                    (0.274, -0.331),
                    (0.306, -0.114),
                    (0.309, 0.19),
                    (0.347, 0.416),
                    (0.347, 0.447),
                    (0.0, 0.447),
                ],
                15,
            ),
            I,
            PEWTER,
        )
        s.add(drum(16), T(y=0.453) @ S(0.309, 0.019, 0.309), SILVER)
        s.under(prev)
    # Low nozzles, recessed in dark housings outside the chain line.
    ms = v([T(x, y - 1.236, z) for x, y, z in COMETS])
    dress(s, ms, (0.0, 0.141, 0.0), (0.769, 0.284, 0.661), PEWTER, 0.069)
    s.add(drum(9, 0.0), ms @ T(y=0.766) @ S(0.141, 0.939, 0.141), RIVET)
    s.add(drum(9, 0.0), ms @ T(y=1.179) @ S(0.171, 0.121, 0.171), PEWTER)


def direction(i, t):
    # Keep in lockstep with the analytic lens volume in etoile_lens.wgsl.
    side = -1.0 if i < 3 else 1.0
    n = i if i < 3 else 5 - i
    d = t - 76.771
    return unit(
        v(
            [
                side * (0.383 - 0.171 * n + 0.283 * sin(d * 1.173 + n * 0.971)),
                1.0,
                -0.153 + 0.217 * cos(d * 0.861 + n * 0.941),
            ]
        )
    )


def precinct(s, level):
    centre(s)
    podium(s)
    chains(s, level)
    fixtures(s, level)
    base = s.parent
    s.under(s.group(T(y=DAIS)))
    monument(s, level)
    s.under(base)


def cityscape(s, level):
    arrondissement(s, "arc")
    secondary(s)
    plane_trees(s, level)
    avenue_lamps(s, level)

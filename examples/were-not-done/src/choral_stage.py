"""Production floor, low camera barrier and the twelve moving heads."""

from choral_roof import *

DECK = mat("203046", 0.171, 0.53, 0.0, 0.061, 359)
RUBBER = mat("101827", 0.217, 0.533, 0.0, 0.067, 354)
LENS = mat("7bbaff", 0.117, 0.261, 0.0, 0.043, 355, 8.0)

# Locations of real units. Keep in step with choralSweep in the lens pass.
HEADS = tuple(
    (a * x, b * z)
    for x, z in [(13.67, 36.237), (37.17, 35.917), (56.791, 15.711)]
    for a, b in [(-1, -1), (1, -1), (-1, 1), (1, 1)]
)
JETS = tuple((x, k * 34.113) for x in np.linspace(-41.0, 41.0, 9) for k in (-1, 1))


def floorboards(s):
    s.box((0.0, -0.071, 0.0), (164.0, 0.141, 111.0), DECK)
    # Subtle expansion joints on a temporary stage.
    for sign in (-1, 1):
        for z in (31.911, 33.113, 38.771):
            s.box((0.0, 0.003, z * sign), (93.117, 0.009, 0.071), FACIA, b=0.0)
        for x in (47.117, 49.071):
            s.box((x * sign, 0.003, 0.0), (0.081, 0.009, 65.917), FACIA, b=0.0)
    # Three delineated lanes separate the crew and camera rails from
    # the outer barrier. Lights face along the side of each extrusion.
    for r, w, paint in (
        (22.617, 0.141, CORNICE),
        (23.143, 0.211, RUBBER),
        (23.917, 0.313, FACIA),
        (24.417, 0.157, RIBBON),
    ):
        band(s, r, 0.027, w, 0.061, paint)
    band(s, 25.717, 0.397, 0.317, 0.811, NIGHT)
    band(s, 25.53, 0.1, 0.041, 0.093, CORNICE)
    band(s, 25.49, 0.117, 0.037, 0.039, CABLE)
    band(s, 25.487, 0.711, 0.039, 0.043, CABLE)
    panel_strip(s, 25.541, 0.417, 0.453, PAINT, 112)
    m = ring(I, 25.431, 0.0, 160, 0.5)
    dress(s, m, (0.0, 0.421, 0.0), (0.137, 0.841, 0.11), FACIA)
    dress(s, m, (0.0, 0.531, -0.081), (0.127, 0.191, 0.113), DIODE)
    # A service line on foam-mounted supports.
    m = ring(I, 24.731, 0.0, 96)
    dress(s, m, (0.0, 0.093, 0.0), (0.671, 0.183, 0.367), RUBBER, 0.061)
    dress(s, m, (0.0, 0.317, 0.0), (0.211, 0.547, 0.171), CABLE)
    band(s, 24.731, 0.617, 0.073, 0.077, STEEL)


def direction(i, t):
    x, z = HEADS[i]
    time = t - 126.731
    b = i // 4
    sign = 1.0 if x * z > 0.0 else -1.0
    turn = 0.791 + 0.371 * sin(time * 1.871 + b * 0.617)
    tilt = 0.531 + 0.237 * cos(2.31 * time - 0.913 * b)
    f = unit(v([x, 0.0, z]))
    d = f * turn + v([f[2], 0.0, -f[0]]) * tilt * sign
    return unit(v([d[0], 1.0, d[2]]))


def lighting_floor(s):
    base = s.parent
    m = v([T(x, 0.0, z) for x, z in HEADS])
    dress(s, m, (0.0, 0.091, 0.0), (1.131, 0.181, 1.017), CABLE, 0.047)
    s.add(drum(16, 0.0), m @ T(y=0.273) @ S(0.413, 0.223, 0.413), FACIA)
    for k in (-1, 1):
        dress(s, m, (k * 0.441, 0.617, 0.0), (0.137, 0.693, 0.157), STEEL, 0.061)
    for i, (x, z) in enumerate(HEADS):

        def power(c, i=i, x=x, z=z):
            beam = direction(i, c.t)
            shaft = unit(np.cross(beam, v([0.0, 0.0, 1.0])))
            out = T(x, 0.913, z)
            out[:3, :3] = np.column_stack([shaft, beam, np.cross(shaft, beam)])
            return out

        s.under(s.group(power, base))
        s.add(
            lathe(
                [
                    (0.0, -0.49),
                    (0.211, -0.49),
                    (0.339, -0.391),
                    (0.317, 0.131),
                    (0.391, 0.43),
                    (0.391, 0.5),
                    (0.0, 0.5),
                ],
                21,
            ),
            I,
            FACIA,
        )
        s.add(drum(19, 0.03), T(y=0.501) @ S(0.317, 0.017, 0.317), LENS)
    s.under(base)
    links = v([T(x, 0.0, z) for x, z in JETS])
    dress(s, links, (0.0, 0.119, 0.0), (0.839, 0.237, 0.677), CABLE, 0.063)
    s.add(drum(11, 0.0), links @ T(y=0.371) @ S(0.111, 0.417, 0.111), STEEL)
    s.add(drum(11, 0.0), links @ T(y=0.577) @ S(0.147, 0.113, 0.147), FACIA)
    s.add(drum(12, 0.0), links @ T(y=0.633) @ S(0.113, 0.039, 0.113), RUBBER)


def staging(s):
    floorboards(s)
    lighting_floor(s)

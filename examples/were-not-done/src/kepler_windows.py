"""Axial observation post. Two pressure seals on each of six sloping
fanlights, a separate top port and folded micrometeoroid shutters.
"""

from kepler_shop import *


def port_blank(a, b, h, c):
    # A faceted pane, with a larger sealing land along the outer sill.
    chamfer = 0.5 * c
    return [
        (-a + c, -h),
        (a - c, -h),
        (a - chamfer, -h + chamfer),
        (a, -h + c),
        (b, h - c),
        (b - 0.37 * c, h - 0.34 * c),
        (b - c, h),
        (-b + c, h),
        (-b + 0.37 * c, h - 0.34 * c),
        (-b, h - c),
        (-a, -h + c),
        (-a + chamfer, -h + chamfer),
    ]


def flange(s, m, r):
    # Wide pressure transition. These creased annular blankets terminate
    # beneath the rolled metallic lip rather than sitting on a flat cover.
    profile = [
        (0.0, 0.0),
        (r - 0.117, 0.0),
        (r - 0.159, 0.093),
        (r - 0.242, 0.104),
        (1.921, 0.104),
        (1.49, 0.301),
        (1.39, 0.327),
        (0.0, 0.327),
    ]
    s.add(lathe(profile, 96), m @ X(pi * 0.5), graphite)
    ring(s, m @ T(0.0, 0.0, 0.077), r - 0.196, r - 0.106, 0.087, dural, 96)
    ring(s, m @ T(0.0, 0.0, 0.097), r - 0.161, r - 0.103, 0.061, iron, 96)
    ring(s, m @ T(0.0, 0.0, 0.109), 1.849, 1.937, 0.031, satin, 96)
    step = tau / 16
    for j in range(4):
        x, y, h = pleats(0.641, 0.436, 13 + j)
        a = x / 1.697
        y = y + 0.218
        z = 0.121 + 0.481 * y + h
        ra = 1.907 - y + 0.354 * h
        patch = surface(ra * np.sin(a), ra * np.cos(a), z, uv=np.stack((x, y), axis=-1))
        q = v([m @ Z((j + 4 * i) * step) for i in range(4)])
        s.add(patch, q, kapton if j != 2 else mirrored)
    ribs = v([m @ Z((i + 0.5) * step) for i in range(16)])
    rod(s, ribs, [0.0, 1.491, 0.351], [0.0, 1.924, 0.149], 0.026, alloy)
    screws(s, ribs @ T(0.0, 1.927, 0.143), 0.022, satin)
    ring(s, m @ T(0.0, 0.0, 0.316), 1.367, 1.524, 0.077, iron)
    ring(s, m @ T(0.0, 0.0, 0.361), 1.423, 1.517, 0.049, dural)
    ring(s, m @ T(0.0, 0.0, 0.379), 1.127, 1.403, 0.073, grey)
    bolts(s, m @ T(0.0, 0.0, 0.427), 1.33, 30, 0.023, graphite)
    # Handhold arcs are carried on individual gussets off the cast flange.
    for i in range(5):
        a0 = tau * (i + 0.079) / 5.0
        a1 = a0 + tau * 0.843 / 5.0
        a = np.linspace(a0, a1, 25)
        points = v(np.stack((2.113 * np.cos(a), 2.113 * np.sin(a), a * 0.0 + 0.234), axis=-1))
        s.add(ribbon(points, 0.033, 10), m, alloy if i in (0, 2, 4) else satin)
        stands = v([m @ Z(u) for u in (a0, (a0 + a1) * 0.5, a1)])
        rod(s, stands, [2.113, 0.0, 0.234], [1.98, 0.0, 0.119], 0.031, alloy)
        box(s, stands @ T(2.121, 0.0, 0.231), 0.087, 0.077, 0.081, iron)
        box(s, stands @ T(1.979, 0.0, 0.161), 0.114, 0.149, 0.061, dural, 0.043)
        screws(
            s, chain_m(stands @ T(1.981, 0.0, 0.197), Z(pi * 0.5) @ line(2, 0.079)), 0.017, graphite
        )
    # A service feed winds around the visible side of the pressure collar.
    a = np.linspace(-2.39, 0.977, 49)
    for k in (-1, 1):
        radius = 1.891 - 0.067 * k
        q = np.stack((radius * np.cos(a), radius * np.sin(a), a * 0.0 + 0.233 + 0.043 * k), axis=-1)
        s.add(ribbon(q, 0.021, 8), m, gilt if k > 0 else alloy)
    brackets = v([m @ Z(u) for u in a[::6]])
    box(s, brackets @ T(1.861, 0.0, 0.181) @ Y(0.347), 0.317, 0.044, 0.057, indium)
    box(s, brackets @ T(1.923, 0.0, 0.147), 0.117, 0.067, 0.071, iron)


def fanlights(s, m, r0, r1, z0, z1):
    slant = hypot(r0 - r1, z1 - z0)
    angle = atan2(r0 - r1, z1 - z0)
    frames = v([m @ Z((j + 0.5) * pi / 3) for j in range(6)])
    base = frames @ T(0.0, 0.5 * (r0 + r1), 0.5 * (z0 + z1)) @ X(angle - pi * 0.5)

    def cut(margin):
        return port_blank(
            r1 * 0.577 - margin * 0.61,
            r0 * 0.577 - margin * 1.14,
            slant * 0.5 - margin,
            0.037 + 0.211 * margin,
        )

    # Window face sits behind the rolled lip. Include two narrow seal
    # grooves and the polished inner aperture.
    s.add(solid(cut(0.0), 0.093), base, iron)
    s.add(solid(cut(0.134), 0.019), base @ T(0.0, 0.0, 0.053), glass)
    for outside, inside, z, d, coat in [
        (0.0, 0.051, 0.056, 0.03, alloy),
        (0.049, 0.091, 0.069, 0.041, dural),
        (0.089, 0.117, 0.086, 0.04, seal),
        (0.114, 0.141, 0.073, 0.031, indium),
        (0.139, 0.161, 0.064, 0.021, black),
    ]:
        s.add(solid(cut(outside), d, [cut(inside)]), base @ T(0.0, 0.0, z), coat)
    screws(s, chain_m(base @ T(0.0, -slant * 0.5 + 0.067, 0.094), line(4, 0.131)), 0.015, graphite)
    screws(s, chain_m(base @ T(0.0, slant * 0.5 - 0.067, 0.094), line(8, 0.133)), 0.015, graphite)
    for k in (-1, 1):
        q = base @ T(k * 0.481, 0.0, 0.091) @ Z(-k * 0.254)
        screws(s, chain_m(q, Z(pi * 0.5) @ line(6, 0.137)), 0.016, graphite)
        # Axial ribs between the panes conceal the double glazing edge.
        rib = frames @ Z(k * pi / 6.0)
        a = v([k * 0.023, r0 / cos(pi / 6), z0 + 0.079])
        b = v([k * 0.023, r1 / cos(pi / 6), z1 + 0.019])
        rod(s, rib, a, b, 0.023, satin)
        for t in (0.11, 0.82):
            rod(s, rib, mix(a, b, t), mix(a, b, t + 0.061), 0.037, iron, 10)
    return frames


def shutters(s, frames, r0, z0):
    # Latches stop at several parked angles. The larger one on the near
    # side exposes its edge, hex fasteners and the foil behind the plate.
    for j, angle in enumerate((0.27, 0.13, 0.31, 0.06, 0.237, 0.077)):
        h = frames[j] @ T(0.0, r0 + 0.147, z0 + 0.086)
        rod(s, h, [-0.551, 0.0, 0.0], [0.551, 0.0, 0.0], 0.047, alloy, 16)
        p = h @ line(2, 0.871)
        box(s, p @ T(0.0, 0.007, -0.039), 0.133, 0.164, 0.177, dural, 0.073)
        rod(s, p, [-0.091, 0.0, 0.0], [0.091, 0.0, 0.0], 0.071, graphite, 18)
        rod(s, p, [-0.073, 0.0, 0.0], [0.073, 0.0, 0.0], 0.074, satin, 18)
        leaf = h @ X(angle) @ T(0.0, 0.37, 0.017)
        s.add(solid(port_blank(0.574, 0.344, 0.369, 0.047), 0.077), leaf, iron)
        s.add(solid(port_blank(0.557, 0.327, 0.353, 0.039), 0.041), leaf @ T(0.0, 0.0, 0.04), grey)
        s.add(
            solid(port_blank(0.523, 0.291, 0.317, 0.057), 0.027),
            leaf @ T(0.0, 0.0, 0.069),
            porcelain,
        )
        box(s, leaf @ T(0.0, -0.043, 0.093), 0.057, 0.513, 0.031, dural, 0.071)
        box(s, leaf @ T(0.0, -0.047, 0.113), 0.041, 0.409, 0.021, grey, 0.031)
        screws(s, leaf @ T(0.0, 0.24, 0.086) @ line(3, 0.23), 0.019, iron)
        screws(s, leaf @ T(0.0, -0.199, 0.086) @ line(4, 0.241), 0.019, iron)
        t = leaf @ T(0.0, 0.317, 0.059)
        box(s, t, 0.134, 0.077, 0.117, alloy, 0.091)
        rod(s, t, [-0.091, 0.0, 0.057], [0.091, 0.0, 0.057], 0.033, satin, 12)
        for k in (-1, 1):
            rod(s, leaf, [k * 0.469, -0.237, 0.093], [k * 0.276, 0.264, 0.093], 0.017, alloy, 9)
            # Diagonal push rods articulate from the fixed rim.
            a = v([k * 0.537, -0.176, -0.116])
            b = (X(angle) @ T(k * 0.313, 0.493, -0.011))[:3, 3]
            rod(s, h, a, b, 0.026, indium)
            rod(s, h, a, mix(a, b, 0.537), 0.041, iron)
        if j in (3, 4, 5):
            pipe(
                s,
                h,
                [
                    (-0.507, -0.227, -0.079),
                    (-0.593, -0.057, 0.037),
                    (-0.591, 0.077, 0.057),
                    (-0.513, 0.091, 0.039),
                ],
                0.023,
                bronze,
                8,
                2,
            )


def zenith(s, m):
    # The outer pane sits below a stepped pressure collar. Looking into the
    # port obliquely reveals the near wall, the secondary seal and the
    # narrow turned edge of the inner liner on the opposite side.
    a = tau * np.arange(6) / 6.0
    h = tau * np.arange(72) / 72.0
    outer = 0.741 * np.stack((np.cos(a), np.sin(a)), axis=-1)
    opening = 0.539 * np.stack((np.cos(h), np.sin(h)), axis=-1)
    s.add(solid(outer, 0.141, [opening]), m, iron)
    ring(s, m @ T(0.0, 0.0, 0.067), 0.491, 0.674, 0.071, dural, 72)
    ring(s, m @ T(0.0, 0.0, 0.111), 0.587, 0.661, 0.047, iron, 72)
    ring(s, m @ T(0.0, 0.0, 0.153), 0.553, 0.651, 0.073, grey, 72)
    ring(s, m @ T(0.0, 0.0, 0.189), 0.531, 0.571, 0.047, indium, 72)
    ring(s, m @ T(0.0, 0.0, 0.141), 0.483, 0.553, 0.041, seal, 72)
    # Three shoulders behind the sacrificial rim. The dark gap between
    # the outer two is a separate gasket, not a painted line on the lip.
    drumline = [
        (0.509, -0.037),
        (0.509, 0.071),
        (0.482, 0.104),
        (0.461, 0.104),
        (0.457, 0.093),
        (0.457, 0.081),
        (0.439, 0.059),
        (0.439, 0.031),
        (0.416, 0.017),
        (0.413, -0.01),
        (0.437, -0.024),
        (0.509, -0.037),
    ]
    s.add(lathe(drumline, 72), m @ X(pi * 0.5), alloy)
    ring(s, m @ T(0.0, 0.0, 0.142), 0.469, 0.491, 0.087, graphite, 72)
    ring(s, m @ T(0.0, 0.0, 0.172), 0.473, 0.519, 0.023, dural, 72)
    ring(s, m @ T(0.0, 0.0, 0.071), 0.434, 0.461, 0.014, indigo, 72)
    ring(s, m @ T(0.0, 0.0, 0.044), 0.419, 0.447, 0.009, satin, 72)
    ring(s, m @ T(0.0, 0.0, 0.001), 0.381, 0.429, 0.027, black, 72)
    disk(s, m @ T(0.0, 0.0, -0.013), 0.404, 0.031, optic, 72)
    rolled(s, m @ T(0.0, 0.0, 0.021), 0.401, 0.011, iron, 72)
    ring(s, m @ T(0.0, 0.0, 0.191), 0.493, 0.531, 0.023, graphite, 72)
    bolts(s, m @ T(0.0, 0.0, 0.196), 0.611, 21, 0.021, iron)
    # Round faceplate release handle and two restraint clips.
    for angle in (0.328, 2.117, 4.914):
        pivot = m @ Z(angle)
        box(s, pivot @ T(0.0, 0.659, 0.108), 0.233, 0.149, 0.183, iron, 0.09)
        rod(s, pivot, [-0.109, 0.641, 0.173], [0.109, 0.641, 0.173], 0.057, satin)
        box(s, pivot @ T(0.0, 0.611, 0.211), 0.129, 0.193, 0.041, dural, 0.057)
        screws(s, pivot @ T(0.0, 0.59, 0.237), 0.039, graphite)


def observatory(s, m, r):
    flange(s, m, r)
    r0, r1, z0, z1 = 1.143, 0.641, 0.353, 1.327
    windows = fanlights(s, m, r0, r1, z0, z1)
    shutters(s, windows, r0, z0)
    zenith(s, m @ T(0.0, 0.0, z1))

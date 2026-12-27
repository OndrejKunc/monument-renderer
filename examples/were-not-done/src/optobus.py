"""A three point optical port at the front of the inspection bay.
The three bell shapes in the sealed hangar continue here as ferrules.
"""

from mechatronics import *
from edit import camera
from embers import spray


def port():
    s = Scene()
    # Vertical multilayer backplane with milled cooling channels.
    s.box((0, 0, -0.52), (8.2, 12.0, 0.663), aluminium, 0.035)
    s.box((0, 0.2, -0.188), (7.7, 11.0, 0.101), basalt, 0.051)
    rng = np.random.default_rng(4331)
    for k in range(2):
        rot = S((-1) ** k, 1, 1)
        s.add(cube(0.042), rot @ T(1.611, 0.11, 0.015) @ S(0.214, 9.3, 0.373), chrome)
        s.add(cube(0.111), rot @ T(1.459, 0.14, -0.037) @ S(0.074, 9.1, 0.213), basalt)
        s.add(cube(0.025), rot @ T(2.56, 0.11, 0.179) @ S(0.769, 8.4, 0.661), carbon)
        s.add(cube(0.111), rot @ T(2.314, 0.11, 0.514) @ S(0.086, 8.3, 0.075), prism)
        for t in range(8):
            x = 1.791 + t * 0.034
            s.add(cube(0.034), rot @ T(x, 0, 0.048) @ S(0.022, 6.481, 0.179), rail)
        # Exposed copper traces, bus contacts and alternating ceramic capacitors.
        ms = []
        legs = []
        for i in range(-48, 49):
            x = 0.858
            r = rng.uniform(-0.046, 0.041)
            y = i * 0.085
            ms.append(rot @ T(x + 0.398 + r, y, -0.101) @ S(0.189, 0.066, 0.136))
            for j in range(4):
                legs.append(
                    rot
                    @ T(x + 0.366 + 0.096 * (j % 2) + r, y + (-1) ** (j // 2) * 0.031, -0.052)
                    @ S(0.049, 0.019, 0.106)
                )
        s.add(cube(0.016), v(ms), titanium)
        s.add(cube(0.028), v(legs), bronzed)
        s.add(
            cube(0),
            v([rot @ T(0.937, y, -0.119) @ S(0.33, 0.009, 0.05) for y in np.linspace(-4, 4, 451)]),
            rail,
        )
    # Inspection valves, staggered in depth to allow the cables to fan out.
    for i, (x, y) in enumerate([(0, 0.303), (-0.39, -0.242), (0.39, -0.242)]):
        orig = T(x, y, 0.0)
        s.under(s.group(orig))
        # Unpainted stepped casing, double interlock and segmented light.
        disc(s, 0.342, -0.037, 0.152, titanium, 64)
        disc(s, 0.312, 0.061, 0.118, basalt, 72)
        tube(s, 0.311, 0.021, 0.118, 0.049, chrome, 80)
        tube(s, 0.267, 0.096, 0.153, 0.083, rail, 72)
        edge(s, 0.266, 0.013, 0.193, iridium, 88)
        tube(s, 0.201, 0.031, 0.199, 0.073, basalt, 72)
        tube(s, 0.173, 0.013, 0.205, 0.053, bronzed, 64)
        tube(s, 0.151, 0.023, 0.226, 0.069, rubber, 72)
        edge(s, 0.13, 0.011, 0.251, prism, 72)
        disc(s, 0.109, 0.246, 0.097, basalt, 72)
        s.add(cube(0.062), array(32, 0, 0.225, 0.199) @ S(0.023, 0.037, 0.012), navy)
        screw(s, array(6, 0, 0.284, 0.141, 0.42) @ S(0.019), steelblue)
        for j in range(5):
            s.add(
                arch(0.264, 0.291, 0.007, 0.211 + j * tau / 5, j * tau / 5 + 0.834, 24),
                T(z=0.144),
                helium,
            )
        count = 31
        for j in range(count):
            angle = j * 2.39996323
            q = sqrt(j + 0.21) * 0.016
            rx, ry = q * cos(angle), q * sin(angle)
            s.cyl((rx, ry, 0.305), 0.0163, 0.038, bronzed, rot=X(pi / 2), n=10, b=0.057)
            # Ferrule bend and a second twist retain the ordering through the comb.
            xt = [0.0, -0.733, 0.733][i]
            side = [0, -1, 1][i]
            zrow = [0.632, 1.173, 1.173][i]
            x0 = rx + xt - x
            y0 = ry - y
            points = [
                (rx, ry, 0.317),
                (rx, ry, 0.404),
                (rx * 1.07, ry * 1.04, 0.446),
                (x0 * 0.37 + 0.56 * rx, ry + 0.033, 0.482 if i == 0 else 0.927),
                (x0 + 0.2 * rx, 0.701 + 2 * ry - y, zrow),
                (x0 + 0.2 * rx, 0.984 - y, zrow + ry * 1.44),
                (x0 + rx, 2.073 - y, zrow + 0.146 + ry * 2),
                (0.672 * x0 + 0.8 * rx, 2.972 - y, zrow + 0.071 + ry * 1.9),
                (0.226 * x0 + 1.52 * rx, 3.874 - y, 0.922 + ry * 1.7),
                (0.29 * x0 + 2.0 * rx, 5.0 - y, 0.071 + ry * 2),
            ]
            wires(
                s,
                points,
                0.01171,
                fibre if j % 5 else twill,
                n=83,
                sides=8,
                phase=(12.81, rng.uniform(0.05, 1.0), 0.083 * i + 0.081 * j, 0),
            )
        s.under(0)
    # The guide for the harness is bolted down to the board.
    for y in [1.667, 3.519]:
        s.box((0, y, 0.19), (3.48, 0.117, 0.199), titanium, 0.089)
        for side in (-1, 1):
            s.box((side * 1.536, y, 0.778), (0.117, 0.109, 1.261), rail, 0.083)
        s.box((0, y, 1.493), (3.223, 0.134, 0.161), iridium, 0.073)
        s.box((0, y, 1.582), (2.681, 0.081, 0.013), navy, 0.073)
        screw(s, v([T(x, y, 1.581) @ S(0.041) for x in (-1.52, 1.52)]), titanium)
    spray(
        s,
        186,
        spread=(1.571, 2.112, 0.891),
        pos=(0, 0.919, 1.017),
        vel=(0.141, 0.053, 0.077),
        variation=(0.02, 0.08, 0.096),
        color=(0.689, 0.83, 1.28),
        r=0.00134,
        life=1.617,
        mode=0,
        seed=434,
    )
    return s


def handshake(c):
    t = c.t
    u = c.u
    c.type = 380.0
    c.key = (1.306, 1.533, 2.783)
    c.sun = (0.41, 0.671, 0.517)
    c.penumbra = 0.027
    c.probe = (3, 0.244, 0.093)
    c.yaw = -0.179
    c.env = 0.38
    c.exposure = 0.718
    c.bloom = 0.801
    c.dust = 0.0
    c.ambient = 0.37
    c.interior = 1.0
    c.sky = (0.041, 0.076, 0.133)
    c.horizon = (0.106, 0.151, 0.194)
    c.fog = (0.017, 0.043, 0.071)
    c.density = 0.028
    c.contrast = 1.136
    c.shadow = (-0.036, 0.324, 0.347, 1.94)
    c.blades = 2
    power = smooth(111.219, 111.421, t)
    c.aux[1] = (0.188 + 0.812 * power, 0.832 * power, (1.0 - power) * 0.333, 1)
    c.lamp(0, (-1.718, 0.61, 1.697), (1.142, 1.33, 1.694), 0.321, 0.001)
    c.lamp(1, (1.89, 0.48, 1.391), (3.03, 1.376, 0.694), 0.421, 0.0)
    c.lamp(2, (-0.2, 0.713 + u * 1.172, 1.12), v([0.016, 0.587, 1.78]) * power, 0.277, 0.017)
    c.shade(0, 0.477)
    c.shade(1, 0.51)
    c.rays = 0.041
    q = 0.49 * u + 0.51 * u * u
    # The camera travels almost along the last bend.
    st = ((0.156, -0.394, 4.27), (0, 0.068, 0.343), 39.0 if c.tall else 28.5, 2.0)
    en = ((-1.979, 1.971, 2.438), (-0.701, 1.113, 1.138), 39.0 if c.tall else 25.0, -25.0)
    camera(c, st, en, q, aperture=0.034 + 0.008 * q, near=0.012, far=64.0)

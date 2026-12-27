"""Line 7. A workcell comprises a double rail, an inspection gate and two
suspended calibration bridges, with moving carriages on both sides."""

from automata import *
from embers import spray

PITCH = 8.616
sterile = mat("9db1bd", 0.51, 0.293, 0.0, 0.158, 380)
lamp = mat("cedef5", 0.0, 0.291, 0.02, 0.0, 385, 7.14)
dim_lamp = mat("abcbe9", 0.0, 0.367, 0.07, 0.0, 385, 2.44)
superconduct = mat("186ba7", 0.0, 0.297, 0.14, 0.0, 385, 4.413)
inspection = mat("fb8131", 0.0, 0.291, 0.14, 0.0, 385, 5.831)
greyguard = mat("667780", 0.64, 0.292, 0.0, 0.234, 381)
clad = mat("364550", 0.55, 0.29, 0.0, 0.129, 381)


def belt(t):
    if t < 125.0:
        b = 115.037
        a = 115.338
        # Brake to a captive stop at the current bay.
        q = min(t, b) - b
        return 2.118 * (q - 0.5 * (a - b) * (1.0 - sat((t - b) / (a - b))) ** 2) + 1.62
    # In the reprise the brake releases on the downbeat.
    q = max(0.0, t - 136.79)
    return 1.94 * max(0.0, q - 0.19) if q >= 0.38 else 1.94 * q * q / 0.76


@lru_cache(None)
def shoe(lod=False):
    s = Scene()
    s.box((0, -6.609, -0.217), (5.884, 0.366, 3.823), navy, 0.071)
    s.box((0, -6.842, -0.217), (5.706, 0.186, 3.798), titanium, 0.017)
    s.box((0, -6.641, 1.724), (4.167, 0.143, 0.087), basalt, 0.051)
    s.box((0, -6.616, 1.771), (3.897, 0.038, 0.031), prism, 0.082)
    for k in (-1, 1):
        m = T(k * 1.531, 0.0, 0.0)
        s.add(drum(24), m @ T(0, -6.361, -0.21) @ S(0.38, 0.121, 0.38), titanium)
        s.add(drum(24), m @ T(0, -6.184, -0.21) @ S(0.176, 0.242, 0.176), basalt)
        s.add(drum(24), m @ T(k * 0.399, -6.108, -0.21) @ S(0.35, 0.294, 0.35), basalt)
        s.add(cube(0.09), m @ T(k * 0.207, -6.195, -0.21) @ S(0.731, 0.234, 0.531), rail)
        s.box((k * 1.971, -6.922, -0.21), (0.817, 0.477, 2.971), rubber, 0.114)
        s.cyl((k * 1.987, -6.109, -0.21), 0.315, 0.338, section)
        s.box((k * 2.514, -6.84, 1.777), (0.377, 0.25, 0.074), basalt, 0.073)
        if not lod:
            s.add(cube(0.052), m @ T(k * 0.741, -6.379, 0.876) @ S(0.714, 0.161, 0.329), signal)
            s.add(
                drum(16, 0.015),
                v(
                    [
                        T(k * 2.024, -6.957, -1.207 + j * 0.608)
                        @ Z(pi / 2)
                        @ S(0.238, 0.956, 0.238)
                        for j in range(4)
                    ]
                ),
                iridium,
            )
            screw(
                s, v([T(x, -6.778, 1.799) @ S(0.061) for x in (2.483 * k, 1.791 * k)]), titanium, 1
            )
    return bake(s)


@lru_cache(None)
def bridge(lod=False):
    """Fixed metrology gate. The multiple metres of travel happen on the belt."""
    s = Scene()
    s.box((0, -8.163, -4.76), (7.412, 0.971, 1.971), basalt, 0.035)
    s.box((0, -2.083, -5.063), (2.817, 11.878, 1.94), greyguard, 0.055)
    s.box((0, -1.685, -4.172), (2.268, 10.17, 0.529), carbon, 0.014)
    s.box((0, -1.786, -3.873), (0.883, 9.738, 0.214), titanium, 0.061)
    s.box((0, -1.361, -3.694), (0.627, 9.117, 0.244), basalt, 0.077)
    s.box((0, -1.286, -3.536), (0.262, 8.96, 0.14), dim_lamp, 0.041)
    for kind in (-1.0, 1.0):
        x = kind * 0.864
        s.cyl((x, -1.687, -3.981), 0.18, 10.832, titanium, n=16)
        s.cyl((x, -1.16, -3.971), 0.211, 3.312, carbon, n=16)
        s.cyl((x, -2.968, -3.971), 0.248, 0.32, ceramic, n=16)
        s.cyl((x, 0.648, -3.971), 0.248, 0.33, ceramic, n=16)
    s.box((0, 3.536, -2.271), (2.538, 1.241, 7.728), navy, 0.099)
    s.box((0, 3.122, -1.621), (2.182, 0.51, 5.817), greyguard, 0.051)
    s.box((0, 3.486, 1.691), (1.916, 0.611, 0.241), aluminium, 0.094)
    s.box((0, 3.523, 1.808), (1.734, 0.231, 0.117), basalt, 0.091)
    s.box((0, 3.539, 1.857), (1.413, 0.094, 0.069), helium, 0.077)
    for side in (-1.0, 1.0):
        x = side * 1.214
        s.box((x, 3.298, -1.812), (0.161, 0.659, 6.035), aluminium, 0.081)
        s.box((x, 2.981, -1.726), (0.136, 0.129, 4.623), lamp, 0.069)
        x = side * 2.41
        s.box((x, -2.147, -3.051), (0.87, 10.291, 0.838), carbon, 0.037)
        s.box((x, -1.949, -2.728), (0.694, 9.646, 0.328), navy, 0.084)
        s.box((x, -1.132, -2.524), (0.431, 6.837, 0.14), basalt, 0.089)
        s.box((x, -0.89, -2.437), (0.189, 5.674, 0.071), dim_lamp, 0.052)
        s.box((x, 2.533, -2.911), (1.283, 0.492, 1.644), greyguard, 0.093)
        s.box((x, 2.761, -3.02), (1.511, 0.131, 1.741), titanium, 0.042)
        s.link((x, 2.413, -3.241), (0.421 * side, 3.6, -4.061), 0.171, rail, n=12)
        s.link((x, 2.536, -2.721), (0.637 * side, 3.7, -2.172), 0.11, rail, n=12)
        if not lod:
            # Braided cable chains and the guide rollers.
            a = v([side * 1, 1, 1])
            for kz in range(3):
                path = v(
                    [
                        [0.716, 3.34, -5.821],
                        [1.16, 4.632, -4.854],
                        [2.133, 4.132, -4.481],
                        [2.394, 3.589, -3.74],
                        [2.394, 2.461, -3.048],
                    ]
                )
                path[:, 2] += kz * 0.216
                wires(s, path * a, 0.081, [signal, basalt, rubber][kz], n=23, sides=8)
            stacks = v([T(x, y, -2.352) for y in (1.711, -3.791, -5.771)])
            s.add(cube(0.031), stacks @ S(0.81, 0.543, 0.427), greyguard)
            screw(s, stacks @ T(z=0.239) @ S(0.123), aluminium, 1)
            s.add(
                cube(0.011),
                v([T(side * 1.734, y, -3.53) for y in np.arange(-5.3, 1.7, 0.67)])
                @ S(0.214, 0.046, 0.777),
                rail,
            )
            s.box((x, -1.807, -2.341), (0.181, 1.173, 0.137), inspection, 0.061)
            s.box((x, -0.889, -2.362), (0.162, 0.431, 0.091), lamp, 0.053)
        s.cyl((side * 0.781, 2.79, 0.511), 0.213, 0.299, carbon, n=20)
        s.cyl((side * 0.781, 2.663, 0.511), 0.171, 0.152, dim_lamp, n=20)
    return bake(s)


def cleanroom(s, extent=6, seed=1772):
    """Service stairs and longitudinal crane rails extend beyond both gates."""
    rng = np.random.default_rng(seed)
    n = extent * 2 + 1
    length = n * PITCH
    s.box((0.0, -13.961, 0.0), (length * 1.6, 0.358, 103.65), clad, 0.0)
    s.box((0.0, 22.171, -3.67), (length * 1.6, 0.413, 117.0), carbon, 0.0)
    for j in range(-4, 5):
        z = j * 8.01 - 3.61
        s.box((0.0, 16.768, z), (length * 1.41, 0.671, 1.068), section, 0.0)
        s.box((0.0, 16.862, z + 0.122), (length * 1.41, 0.947, 0.241), rail, 0.0)
        s.box((0.0, 15.968, z + 0.131), (length * 1.41, 0.615, 0.437), dim_lamp, 0.01)
    s.box((0.0, -8.991, -0.198), (length, 3.778, 3.638), basalt, 0.012)
    for side in (-1, 1):
        s.box((0.0, -7.151, side * 1.777 - 0.217), (length, 0.158, 0.241), iridium, 0.011)
        s.box((0.0, -7.321, side * 1.841 - 0.217), (length, 0.116, 0.216), lightgrey, 0.011)
        s.box((0.0, -8.177, side * 1.823 - 0.217), (length, 0.218, 0.221), greyguard, 0.003)
        s.box((0.0, -8.177, side * 1.913 - 0.217), (length, 0.071, 0.121), superconduct, 0.01)
    # Back wall and inspection room glazing with wafer-tight access panels.
    for depth in [-31.26, -18.48]:
        s.box(
            (0, 4.51, depth - 1.0), (length * 1.7, 38.0, 1.13), navy if depth < -20 else clad, 0.0
        )
        for x in np.arange(-length * 0.73, length * 0.75, 12.531):
            s.box((x, 1.91, depth + 0.647), (0.481, 26.8, 1.115), aluminium, 0.04)
            s.box((x + 0.391, 1.91, depth + 0.41), (0.322, 26.1, 1.132), carbon, 0.04)
            s.box((x + 1.414, 3.71, depth + 0.451), (0.431, 21.42, 1.171), superconduct, 0.01)
            s.box((x + 6.721, 0.13, depth + 0.181), (8.343, 8.961, 0.183), basalt, 0.05)
            s.box((x + 6.421, 0.11, depth + 0.314), (7.211, 8.751, 0.131), navy, 0.01)
            s.box((x + 6.621, 4.761, depth + 1.0), (7.617, 0.361, 1.031), dim_lamp, 0.042)
            s.box((x + 6.621, 4.261, depth + 1.461), (7.618, 0.17, 0.271), lamp, 0.05)
            s.add(
                cube(0.01),
                v(
                    [
                        T(x + i * 1.32, -1.27, depth + 0.681) @ S(0.118, 10.651, 0.211)
                        for i in range(2, 8)
                    ]
                ),
                greyguard,
            )
    for x in np.arange(-length * 0.57, length * 0.61, 10.923):
        s.box((x, 1.03, -12.631), (0.781, 27.61, 1.037), sterile, 0.084)
        s.box((x, 1.03, -12.043), (0.436, 27.61, 0.274), titanium, 0.073)
        s.box((x, 3.281, -11.871), (0.096, 8.739, 0.103), inspection, 0.037)
        s.box((x, 15.617, -0.173), (0.761, 0.777, 52.842), carbon, 0.021)
        s.beam((x - 0.343, 6.73, -12.412), (x - 0.343, 15.316, -0.271), 0.374, 0.371, rail)
    # Lit ducts, extraction runs, behind the line.
    for j in range(9):
        y = 5.314 + j * 0.657
        z = -7.621 - j * 0.378
        s.cyl(
            (0, y, z),
            rng.uniform(0.116, 0.38),
            length * 1.26,
            [rail, navy, basalt, dim_lamp, titanium][j % 5],
            rot=Z(pi / 2),
            n=18,
            b=0.0,
        )
        s.add(
            drum(16),
            v(
                [
                    T(x, y, z) @ Z(pi / 2) @ S(0.489, 0.197, 0.489)
                    for x in np.arange(-length * 0.55, length * 0.57, 6.301)
                ]
            ),
            carbon,
        )
    for j in range(-1, 2, 2):
        x = j * length * 0.573
        s.box((x, 1.036, -4.0), (1.34, 36.73, 88.36), carbon, 0.0)
        for k in range(-4, 5):
            s.box((x - j * 1.171, 3.446, k * 6.0), (0.321, 15.571, 0.716), dim_lamp, 0.017)
        for i in range(7):
            s.box((x - j * 1.861, -9.6 + i * 3.48, 0.0), (0.719, 0.394, 77.637), basalt, 0.021)
    # Status pinpoints in the control cabinets. Firmware runs, then halts.
    n = 960
    grid = v(
        np.c_[
            rng.uniform(-length * 0.46, length * 0.46, n),
            rng.uniform(-6.0, 3.8, n),
            rng.uniform(-15.0, -13.0, n),
        ]
    )
    grid[:, :2] = np.round(grid[:, :2] * v([1.62, 3.16])) / v([1.62, 3.16])
    spots = series(grid, rng.uniform(0.016, 0.052, n))
    for k, m in enumerate([inspection, superconduct, dim_lamp]):
        s.add(ball(7, 5), spots[k::3], m)
    spray(
        s,
        1863,
        spread=(37.0, 6.0, 11.0),
        pos=(0, 0, -0.416),
        vel=(0.121, 0.126, -0.037),
        color=(1.68, 1.913, 2.2),
        r=0.0041,
        life=8.19,
        mode=0,
        seed=9173,
    )


def assembly():
    s = Scene()
    cleanroom(s)
    for side in range(-6, 7):
        x = side * PITCH
        install(s, bridge(abs(side) > 2), T(x=x + 1.62))
        lod = 0 if not side else (1 if abs(side) < 3 else 2)
        g = s.group(lambda c, x=x: T(x=x + belt(c.t)))
        s.under(g)
        install(s, shoe(lod > 0))
        unit_cell(s, I, lod, 0.066 * (3 * side % 5))
        s.under(0)
    return s
